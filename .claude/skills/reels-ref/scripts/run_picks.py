"""분야 폴더마다 picks.json(고른 표지 번호)대로 릴스 컷을 캡처한다. 이어서 하기 가능.

사용: py -3 run_picks.py --date 20261127 [--only 맛집,음악] [--retries 2]
- docs/90.reference/92.clips/reels/{date}_*/picks.json  예) [3, 4, 6, 8]
- covers/_tiles.tsv 의 그 번호 → 릴스 주소. 릴스 번호(no)는 고른 순서 1..N
- reels.jsonl 에 이미 있는 no 는 건너뜀 → 끊겨도 다시 돌리면 남은 것만
- 실패(이동 실패·다른 창이 앞으로 옴 등)는 retries 만큼 다시 시도, 그래도 실패면 failed.txt 에 남김
- 각 레코드에 topic/group 을 넣는다 (topic.json)
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REELS = ROOT / "docs/90.reference/92.clips/reels"


def keep_awake():
    """캡처 동안 화면 꺼짐·자동 잠금을 막는다 (ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED). 프로세스가 끝나면 자동 해제."""
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001 | 0x00000002)


def locked() -> bool:
    """Windows 잠금 화면이 떠 있으면 True (LogonUI 실행 중)."""
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq LogonUI.exe", "/NH"], capture_output=True, text=True, errors="replace")
    return "LogonUI.exe" in r.stdout


def wait_unlocked():
    if not locked():
        return
    print("PC가 잠겨 있음 — 잠금이 풀릴 때까지 기다림", flush=True)
    while locked():
        time.sleep(20)
    print("잠금 해제됨 — 이어서 캡처", flush=True)
    time.sleep(3)


def done_nos(col: Path):
    f = col / "reels.jsonl"
    if not f.exists():
        return set()
    return {json.loads(l)["no"] for l in f.open(encoding="utf-8") if l.strip()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--block-wait", type=int, default=1200, help="흰 화면이 연달아 나오면 쉴 시간(초)")
    ap.add_argument("--max-pauses", type=int, default=6)
    a = ap.parse_args()
    block_streak = blocked_pauses = 0
    only = set(filter(None, a.only.split(",")))
    keep_awake()
    cols = sorted(p for p in REELS.glob(f"{a.date}_*") if (p / "picks.json").exists())
    total_ok = total_fail = 0
    for col in cols:
        topic = col.name.split("_", 1)[1]
        if only and topic not in only:
            continue
        meta = json.loads((col / "topic.json").read_text(encoding="utf-8")) if (col / "topic.json").exists() else {}
        picks = json.loads((col / "picks.json").read_text(encoding="utf-8"))
        tiles = {}
        for line in (col / "covers/_tiles.tsv").read_text(encoding="utf-8-sig").splitlines():
            c = line.split("\t")
            if len(c) >= 2:
                tiles[int(c[0])] = c[1]
        have = done_nos(col)
        # excluded.json: 다시 찍지 않을 표지 번호 (19금·선정적·잘못 섞인 릴스 등). 번호(no) 순서는 그대로 두고 건너뛴다
        excluded = set(json.loads((col / "excluded.json").read_text(encoding="utf-8"))) if (col / "excluded.json").exists() else set()
        failed = []
        for no, cover in enumerate(picks, 1):
            if no in have or cover in excluded:
                continue
            rid = tiles[cover].rstrip("/").split("/")[-1]
            # /reel/{id}/ (단수)는 2026-11-28 오후부터 흰 화면 → /reels/{id}/ (복수)로 연다
            url = f"https://www.instagram.com/reels/{rid}/"
            ok = False
            last = ""
            for t in range(a.retries + 1):
                wait_unlocked()
                r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "reel_scenes.py"), url, "--out", str(col), "--no", str(no)],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
                last = (r.stdout.strip().splitlines() or ["?"])[-1]
                if r.returncode == 0:
                    ok = True
                    print(f"[{topic}] {no:02d} (표지 {cover}) OK {last}", flush=True)
                    break
                if locked():  # 잠금 때문에 실패한 것은 횟수에 넣지 않고 풀린 뒤 다시
                    wait_unlocked()
                    continue
                print(f"[{topic}] {no:02d} 실패 {t + 1}회: {last}", flush=True)
                time.sleep(3)
            if ok:
                total_ok += 1
                block_streak = 0
            elif "NO_PLAYER" in last:
                # 릴스 페이지가 흰 화면 = 인스타가 잠시 막음(요청 과다)일 수 있다. 서로 다른 릴스가 연달아 막히면 쉬었다가 재시도
                block_streak += 1
                failed.append(f"{no}\t{cover}\t{url}")
                total_fail += 1
                if block_streak >= 3:
                    print(f"BLOCKED? 릴스 {block_streak}개 연속 흰 화면 — {a.block_wait // 60}분 쉬었다가 다시 시도", flush=True)
                    time.sleep(a.block_wait)
                    block_streak = 0
                    blocked_pauses += 1
                    if blocked_pauses > a.max_pauses:
                        print("STOP 계속 막힘 — 나중에 다시 실행하세요 (이어서 하기 가능)", flush=True)
                        break
            else:
                total_fail += 1
                failed.append(f"{no}\t{cover}\t{url}")
        # topic/group 필드 채우기
        f = col / "reels.jsonl"
        if f.exists():
            recs = [json.loads(l) for l in f.open(encoding="utf-8") if l.strip()]
            for rec in recs:
                rec.setdefault("topic", meta.get("topic", topic))
                rec.setdefault("group", meta.get("group", ""))
                rec.setdefault("cover", picks[rec["no"] - 1] if rec["no"] - 1 < len(picks) else None)
            recs.sort(key=lambda x: x["no"])
            f.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in recs), encoding="utf-8")
        (col / "failed.txt").write_text("\n".join(failed), encoding="utf-8") if failed else (col / "failed.txt").unlink(missing_ok=True)
        print(f"== {topic}: {len(done_nos(col))}/{len(picks)} 완료" + (f", 실패 {len(failed)}" if failed else ""), flush=True)
    print(f"DONE ok={total_ok} fail={total_fail}")


if __name__ == "__main__":
    main()
