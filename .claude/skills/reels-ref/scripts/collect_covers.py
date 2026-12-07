"""분야별 해시태그에서 릴스 표지를 모으고, 고르기용 표지 모음(contact sheet)을 만든다. 이어서 하기 가능.

사용: py -3 collect_covers.py --date 20261127 [--per 18] [--only 맛집,IT·컴퓨터] [--sheets <스크래치 폴더>]
- 분야 목록: ../references/topics.json
- 결과: docs/90.reference/92.clips/reels/{date}_{분야}/covers/img/NNNN.jpg + _tiles.tsv
  (이미 per 개 이상 있으면 건너뜀. 첫 태그에서 모자라면 다음 태그로 채움)
- --sheets 를 주면 분야별 표지 모음 JPG(번호 표시)를 그 폴더에 만든다 → Claude가 보고 고른다
"""
import argparse
import json
import subprocess
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WB = HERE.parent.parent / "vscode-browser" / "scripts"
REELS = ROOT / "docs/90.reference/92.clips/reels"


def ps(script, *args, timeout=240):
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(script), *args],
                           capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:  # 한 태그가 멈춰도 다음 태그·분야로 계속
        out = (e.stdout or b"").decode("utf-8", "replace").strip()
        return out + "\nTIMEOUT"
    return r.stdout.decode("utf-8", "replace").strip()


def keep_awake():
    """수집 동안 화면 꺼짐·자동 잠금을 막는다. 프로세스가 끝나면 자동 해제."""
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001 | 0x00000002)


def locked() -> bool:
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq LogonUI.exe", "/NH"], capture_output=True, text=True, errors="replace")
    return "LogonUI.exe" in r.stdout


def wait_unlocked():
    """잠긴 PC에서는 Enter·화면 캡처가 막혀 엉뚱한 표지가 들어간다(2026-11-28 15분야 사고) → 풀릴 때까지 기다림."""
    if not locked():
        return
    print("PC가 잠겨 있음 — 잠금이 풀릴 때까지 기다림", flush=True)
    while locked():
        time.sleep(20)
    print("잠금 해제됨 — 이어서 수집", flush=True)
    time.sleep(3)


def tiles(cov: Path):
    f = cov / "_tiles.tsv"
    if not f.exists():
        return []
    rows = []
    for line in f.read_text(encoding="utf-8-sig").splitlines():
        c = line.split("\t")
        if len(c) >= 3:
            rows.append(c)
    return rows


def sheet(cov: Path, out: Path, title: str, start: int = 1):
    from PIL import Image, ImageDraw, ImageFont
    rows = [c for c in tiles(cov) if c[0].isdigit() and int(c[0]) >= start]
    if not rows:
        return
    W, H, cols = 200, 267, 6
    img = Image.new("RGB", (cols * W, 30 + ((len(rows) + cols - 1) // cols) * (H + 22)), "white")
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype("malgun.ttf", 18)
    except OSError:
        f = ImageFont.load_default()
    d.text((6, 4), title, fill="black", font=f)
    for i, c in enumerate(rows):
        p = cov / "img" / c[2]
        if not p.exists():
            continue
        x, y = (i % cols) * W, 30 + (i // cols) * (H + 22)
        img.paste(Image.open(p).convert("RGB").resize((W, H)), (x, y + 22))
        d.text((x + 4, y + 2), c[0], fill="red", font=f)
    img.save(out, quality=82)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--per", type=int, default=18)
    ap.add_argument("--only", default="")
    ap.add_argument("--sheets", default="")
    ap.add_argument("--sheet-from", type=int, default=1, help="표지 모음에 이 번호부터만 (추가 수집 때 새 표지만 보기)")
    a = ap.parse_args()
    topics = json.loads((HERE.parent / "references/topics.json").read_text(encoding="utf-8"))
    only = set(filter(None, a.only.split(",")))
    keep_awake()
    for group, tmap in topics.items():
        if group.startswith("_"):
            continue
        for topic, tags in tmap.items():
            if only and topic not in only:
                continue
            col = REELS / f"{a.date}_{topic}"
            cov = col / "covers"
            cov.mkdir(parents=True, exist_ok=True)
            meta = col / "topic.json"
            if not meta.exists():
                meta.write_text(json.dumps({"group": group, "topic": topic, "tags": tags}, ensure_ascii=False), encoding="utf-8")
            for tag in tags:
                have = len(tiles(cov))
                if have >= a.per:
                    break
                url = f"https://www.instagram.com/explore/tags/{urllib.parse.quote(tag)}/"
                wait_unlocked()
                g = ps(WB / "wb_goto.ps1", "-Url", url, "-WaitSec", "6")
                if not any(l.startswith("GOTO ") for l in g.splitlines()):
                    print(f"[{topic}] #{tag} 이동 실패: {g[-120:]}")
                    continue
                out = ps(WB / "wb_capture_links.ps1", "-OutDir", str(cov), "-NameEquals", "Reel", "-Folder", ROOT.name,
                         "-Max", str(a.per - have), "-StartNo", str(have + 1), "-Skip", ",".join(c[1].rstrip('/').split('/')[-1] for c in tiles(cov)) or "_")
                print(f"[{topic}] #{tag}: {out.splitlines()[-1] if out else '?'}")
            n = len(tiles(cov))
            print(f"== {topic}: 표지 {n}개")
            if a.sheets:
                sheet(cov, Path(a.sheets) / f"{topic}.jpg", f"{topic} ({group}) — {n} (표시: {a.sheet_from}번부터)", a.sheet_from)


if __name__ == "__main__":
    main()
