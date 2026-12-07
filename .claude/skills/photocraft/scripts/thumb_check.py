"""대표사진 점검 — 네이버에서 실제로 보이는 크기로 잘라 보고, 같은 키워드 상위 글 대표사진과 나란히 놓는다.

사용:
    python -X utf8 .claude/skills/photocraft/scripts/thumb_check.py <이미지> --out <시트.png> [--keyword 키워드]
    python -X utf8 .claude/skills/photocraft/scripts/thumb_check.py --url <발행한 글 주소> --out <시트.png> [--keyword 키워드]
시트: 첫 줄 = 내 것(정사각 · PC 검색 6:5 · 아주 작게), 아래 = 상위 글 대표사진(6:5).
--url 은 발행된 글의 대표사진이 정말 그 썸네일인지 확인할 때 쓴다 (2026-11-29: 영상 장면이 대표로 잡힌 사고).
"""
import argparse
import io
import re
import sys
from html import unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "keyword" / "scripts"))
import keyword_cli as K  # noqa: E402
import keyword_store as S  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


def crop(im, r):
    w, h = im.size
    if w / h > r:
        nw = int(h * r)
        return im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
    nh = int(w / r)
    return im.crop((0, (h - nh) // 2, w, (h + nh) // 2))


def og_image(link):
    m = re.search(r"blog\.naver\.com/([^/?#]+)/(\d+)", link or "")
    if not m:
        return None
    rq = K._requests()
    r = rq.get(f"https://m.blog.naver.com/{m.group(1)}/{m.group(2)}", headers=S.MOBILE_UA, timeout=12)
    r.raise_for_status()
    u = re.search(r'property="og:image"\s+content="([^"]+)"', r.text)
    if not u:
        return None
    b = rq.get(unescape(u.group(1)), headers=dict(S.MOBILE_UA, Referer="https://m.blog.naver.com/"), timeout=12)
    b.raise_for_status()
    return Image.open(io.BytesIO(b.content)).convert("RGB")


def font(size):
    for f in ("C:/Windows/Fonts/malgun.ttf", "/System/Library/Fonts/AppleSDGothicNeo.ttc"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("image", nargs="?")
    ap.add_argument("--url")
    ap.add_argument("--keyword")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not (a.image or a.url):
        sys.exit("이미지 경로나 --url 이 필요합니다")
    im = Image.open(a.image).convert("RGB") if a.image else og_image(a.url)
    if im is None:
        sys.exit("대표사진을 찾지 못했습니다")
    w, h = im.size
    r = w / h
    print(f"크기 {w}×{h} (가로:세로 {r:.2f})")
    if abs(r - 1) <= 0.03:
        print("[통과] 정사각")
    elif r > 1:
        print(f"[확인] 가로형 — 정사각 자리에서 좌우 {(1 - 1 / r) / 2:.0%}씩 잘림. 핵심이 가운데 {1 / r:.0%} 안에 있어야 함")
    else:
        print(f"[고침] 세로형 — 검색 6:5에서 위아래 {(1 - r / 1.2) / 2:.0%}씩 잘림. 얼굴·글자가 잘리기 쉬움")
    if min(w, h) < 600 and a.image:
        print("[확인] 짧은 변 600px 미만 — 화질이 낮음")

    rivals = []
    if a.keyword:
        items = (K._search("blog", {"query": a.keyword, "display": 10, "sort": "sim"}) or {}).get("items", [])
        for it in items:
            try:
                o = og_image(it.get("link"))
            except Exception as ex:
                print(f"[경고] 상위 글 대표사진 읽기 실패: {ex}", file=sys.stderr)
                o = None
            if o:
                rivals.append((re.sub(r"<[^>]+>", "", it.get("title", "")), o))
        sq = sum(abs(o.size[0] / o.size[1] - 1) <= 0.03 for _, o in rivals)
        print(f"상위 글 대표사진 {len(rivals)}장 (정사각 {sq}장)")

    W, cell = 1640, 310
    rows = (len(rivals) + 4) // 5
    sheet = Image.new("RGB", (W, 400 + rows * 310), "white")
    d, f = ImageDraw.Draw(sheet), font(20)
    d.text((20, 8), "내 대표사진: 정사각 332 · PC 검색 250×208(크게) · 모바일 작게 96", fill="black", font=f)
    sheet.paste(crop(im, 1).resize((332, 332)), (20, 44))
    sheet.paste(crop(im, 250 / 208).resize((400, 333)), (380, 44))
    sheet.paste(crop(im, 1).resize((96, 96)), (810, 44))
    if rivals:
        d.text((20, 384), f"'{a.keyword}' 상위 글 대표사진", fill="black", font=f)
    for i, (t, o) in enumerate(rivals):
        x, y = 20 + (i % 5) * (cell + 14), 416 + (i // 5) * 305
        sheet.paste(crop(o, 250 / 208).resize((cell, 258)), (x, y))
        d.text((x, y + 262), f"{i + 1}. {unescape(t)[:20]}", fill="black", font=font(16))
    sheet.save(a.out)
    print(f"시트: {a.out}")


if __name__ == "__main__":
    main()
