"""수집 폴더 하나의 릴스를 한 줄씩(번호·초 표시) 늘어놓은 컷 모음 JPG를 만든다 — 훅 문구·틀 판정용.

사용: py -3 strip_sheet.py <수집 폴더> <출력 jpg> [--per 8] [--w 150]
- 한 줄 = 릴스 1개: 앞쪽 컷 per 장 (첫 장면 = 훅이 가장 중요)
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("col")
    ap.add_argument("out")
    ap.add_argument("--per", type=int, default=8)
    ap.add_argument("--w", type=int, default=150)
    ap.add_argument("--untagged", action="store_true", help="hook 이 없는(아직 태깅 안 된) 릴스만")
    a = ap.parse_args()
    col = Path(a.col)
    recs = sorted((json.loads(l) for l in (col / "reels.jsonl").open(encoding="utf-8") if l.strip()), key=lambda r: r["no"])
    if a.untagged:
        recs = [r for r in recs if not r.get("hook")]
    W, H = a.w, int(a.w * 16 / 9)
    try:
        f = ImageFont.truetype("malgun.ttf", 16)
    except OSError:
        f = ImageFont.load_default()
    sheet = Image.new("RGB", (40 + a.per * W, len(recs) * (H + 22)), "white")
    d = ImageDraw.Draw(sheet)
    for i, r in enumerate(recs):
        y = i * (H + 22)
        d.text((4, y + H // 2), str(r["no"]), fill="red", font=f)
        for j, s in enumerate(r["shots"][: a.per]):
            p = col / s["file"]
            if p.exists():
                sheet.paste(Image.open(p).convert("RGB").resize((W, H)), (40 + j * W, y + 20))
            d.text((44 + j * W, y + 2), f'{s["t"]}s', fill="black", font=f)
    sheet.save(a.out, quality=80)
    print("WROTE", a.out)


if __name__ == "__main__":
    main()
