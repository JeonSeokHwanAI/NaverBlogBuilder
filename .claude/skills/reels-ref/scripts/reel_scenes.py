"""Instagram 릴스 하나를 VS Code 내장 브라우저 탭에서 열고, 화면이 바뀌는 순간(컷)만 시간과 함께 저장한다.

영상 전체를 녹화하지 않는다. 영상 영역을 초당 약 8번 보다가 앞 장면과 크게 달라진 순간만 JPG로 남긴다.
한 바퀴 돌아 처음 장면으로 돌아오면(릴스는 반복 재생) 멈춘다.

사용:
    py -3 reel_scenes.py <릴스 주소> --out <저장 폴더> [--no 1] [--max-shots 12] [--max-sec 90]

결과:
    <out>/img/<NN>_<SS.s>s.jpg   컷 이미지 (NN=릴스 번호, SS.s=영상 시작 기준 대략 초)
    <out>/reels.jsonl           릴스 1줄 = {no, url, account, caption, likes, ..., duration, shots:[{t, file, score}]}
"""
import argparse
import ctypes
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import ImageGrab

HERE = Path(__file__).resolve().parent
WB = HERE.parent.parent / "vscode-browser" / "scripts"

ctypes.windll.user32.SetProcessDPIAware()


def ps(script: Path, *args: str, timeout=90) -> str:
    r = subprocess.run(
        ["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(script), *args],
        capture_output=True, timeout=timeout,
    )
    return r.stdout.decode("utf-8", "replace").strip()


def front_ok() -> bool:
    """맨 앞 창이 VS Code(NaverBlogBuilder)의 인스타 탭인지 — 아니면 다른 화면을 찍게 되므로 중단."""
    u = ctypes.windll.user32
    h = u.GetForegroundWindow()
    buf = ctypes.create_unicode_buffer(512)
    u.GetWindowTextW(h, buf, 512)
    t = buf.value
    return "NaverBlogBuilder - Visual Studio Code" in t and "Instagram" in t


def sig(img) -> np.ndarray:
    """작은 흑백 축소본 — 장면 비교용."""
    return np.asarray(img.convert("L").resize((36, 64)), dtype=np.float32)


def diff(a, b) -> float:
    return float(np.abs(a - b).mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no", type=int, default=1)
    ap.add_argument("--max-shots", type=int, default=12)
    ap.add_argument("--max-sec", type=float, default=90)
    ap.add_argument("--cut", type=float, default=16.0, help="이 값보다 크게 바뀌면 컷으로 봄 (0~255 평균 차이)")
    ap.add_argument("--fps", type=float, default=8)
    a = ap.parse_args()

    out = Path(a.out)
    (out / "img").mkdir(parents=True, exist_ok=True)

    g = ps(WB / "wb_goto.ps1", "-Url", a.url, "-WaitSec", "1")
    print(g)
    if not g.splitlines() or not g.splitlines()[-1].startswith("GOTO "):
        print("ERROR goto failed — 다른 화면을 찍지 않도록 중단")
        sys.exit(4)
    t0 = time.time()  # 페이지 이동 직후 = 영상 시작 근처
    info = json.loads(ps(HERE / "reel_info.ps1") or "{}")
    if "error" in info:
        print("ERROR", info)
        sys.exit(2)
    # 한국어 없는 릴스는 표시만 해 둔다 → 검사 때 "여자 혼자 + 한글 없음 + 노출 50%↑"이면 삭제 (사용자 기준 2026-11-28)
    non_korean = not re.search(r"[가-힣]", info.get("caption") or "")
    box = (info["x"], info["y"], info["x"] + info["w"], info["y"] + info["h"])

    frames = []  # (t, img, sig)
    step = 1.0 / a.fps
    first = None
    loop_at = None
    far = 0.0  # 처음 장면과 가장 크게 달랐던 정도
    static = False  # 정지 이미지형으로 판단해 일찍 끝냈는지
    # 릴스가 끝나면 인스타가 다음(엉뚱한) 릴스로 자동으로 넘어갈 수 있다 → 몇 초마다 주소를 확인해,
    # 다른 릴스로 바뀌었으면 그 확인을 시작한 시점 이후 프레임은 버리고 끝낸다 (2026-11-28 다른 계정 선정적 영상이 섞인 사고)
    rid = a.url.rstrip("/").split("/")[-1].lower()
    chk, chk_t, next_chk = None, 0.0, 4.0
    advanced = False
    while True:
        t = time.time() - t0
        if t > a.max_sec:
            break
        if chk is None and t >= next_chk:
            chk = subprocess.Popen(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File",
                                    str(WB / "wb_url.ps1"), "-Folder", HERE.parents[3].name], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            chk_t = t
        if chk is not None and chk.poll() is not None:
            cur = (chk.stdout.read() or b"").decode("utf-8", "replace").strip().lower()
            chk = None
            next_chk = t + 4.0
            if cur.startswith("http") and rid not in cur:
                frames = [f for f in frames if f[0] < chk_t - 1.0]
                advanced = True
                print(f"ADVANCED — 다른 릴스로 넘어감({cur[-30:]}), {chk_t:.1f}s 이후 버림")
                break
        if not front_ok():
            print("ERROR FOREGROUND_LOST — VS Code 인스타 탭이 맨 앞이 아님, 이 릴스는 기록하지 않음")
            sys.exit(5)
        img = ImageGrab.grab(bbox=box, all_screens=True)
        s = sig(img)
        frames.append((t, img, s))
        if first is None and t > 0.3:
            first = len(frames) - 1
        # 한 바퀴 돌아 처음 장면으로 돌아왔는지: 처음 두 장과 연속으로 거의 같으면 반복 시작
        # 단, 처음과 크게 다른 장면이 한 번은 나온 뒤여야 한다 (첫 몇 초 정지 화면을 한 바퀴로 착각하지 않게)
        if first is not None:
            far = max(far, diff(s, frames[first][2]))
        # 정지 이미지형(카드 한 장 + 음악): 20초 동안 처음 화면에서 거의 안 바뀌면 더 볼 것이 없다 → 바로 끝냄
        if first is not None and t > 20 and far < a.cut:
            static = True
            break
        if first is not None and t > 5 and far > a.cut * 2 and len(frames) - 1 > first + 2:
            f0, f1 = frames[first][2], frames[first + 1][2]
            if diff(s, f1) < 4 and diff(frames[-2][2], f0) < 4:
                loop_at = frames[-2][0]
                frames = frames[:-2]
                break
        time.sleep(max(0, step - ((time.time() - t0) - t)))

    if not frames:
        print("NO_FRAMES")
        sys.exit(3)

    # 컷 후보: 직전 장면 대비 크게 바뀐 순간 + 맨 처음 장면
    cands = [(frames[0][0], 999.0, 0)]
    last_kept = frames[0][2]
    for i in range(1, len(frames)):
        d_prev = diff(frames[i][2], frames[i - 1][2])
        d_kept = diff(frames[i][2], last_kept)
        if d_prev > a.cut or d_kept > a.cut * 2.2:
            # 전환 중간 프레임(흐림·디졸브)을 피하려고 바로 다음 프레임을 쓴다
            j = min(i + 1, len(frames) - 1)
            if frames[j][0] - cands[-1][0] < 0.6:  # 바로 앞 컷과 0.6초 안이면 같은 전환으로 보고 나중 장면으로 교체
                prev = cands.pop()
                cands.append((frames[j][0], max(prev[1], d_prev), j) if prev[2] != 0 else prev)
                if prev[2] == 0:
                    cands.append((frames[j][0], max(d_prev, d_kept / 2.2), j))
                last_kept = frames[j][2]
                continue
            cands.append((frames[j][0], max(d_prev, d_kept / 2.2), j))
            last_kept = frames[j][2]
    n_cuts = len(cands)
    # 너무 많으면 변화가 큰 순서로 고르고 시간순 정렬
    if len(cands) > a.max_shots:
        cands = [cands[0]] + sorted(cands[1:], key=lambda c: -c[1])[: a.max_shots - 1]
    cands.sort(key=lambda c: c[0])

    shots = []
    for t, score, idx in cands:
        name = f"{a.no:02d}_{t:05.1f}s.jpg"
        frames[idx][1].convert("RGB").save(out / "img" / name, quality=88)
        shots.append({"t": round(t, 1), "file": f"img/{name}", "score": round(score, 1)})

    rec = {"no": a.no, "url": a.url, **{k: info.get(k, "") for k in
           ("account", "caption", "likes", "comments", "reposts", "shares")},
           "duration": round(loop_at, 1) if loop_at else None,
           "observed_sec": round(frames[-1][0], 1), "static": static, "advanced": advanced, "non_korean": non_korean,
           "cuts_detected": n_cuts, "shots": shots}
    with open(out / "reels.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(json.dumps({k: rec[k] for k in ("no", "account", "duration", "cuts_detected")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
