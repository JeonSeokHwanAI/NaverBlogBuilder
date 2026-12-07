"""네이버 블로그 글(강좌)을 본문 텍스트 + 본문 이미지로 내려받는다. (WebFetch는 네이버가 막혀 있음)

usage: python -X utf8 naver_post.py <blogId> <logNo> <OUT_DIR> [--no-images] [--links]
       python -X utf8 naver_post.py <글 URL> <OUT_DIR> ...

OUT_DIR/text.txt  : 제목 + 본문(이미지 자리는 [IMGn]) — 설정값이 스크린샷에만 있는 경우가 많으니 이미지도 본다
OUT_DIR/NN.png    : 본문 이미지(스티커·광고 제외)
--links           : 본문에 걸린 같은 블로그 글 링크(logNo, 제목)도 출력 — 목차 글에서 강좌 목록 뽑을 때
"""
import os, re, sys
import requests
from bs4 import BeautifulSoup

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if args and args[0].startswith("http"):
    m = re.search(r"blog\.naver\.com/(?:PostView\.naver\?blogId=)?([A-Za-z0-9_-]+)(?:/|&logNo=)(\d+)", args[0])
    if not m:
        sys.exit("URL에서 blogId/logNo를 못 찾음")
    blog, log, out = m.group(1), m.group(2), args[1]
else:
    blog, log, out = args[0], args[1], args[2]
os.makedirs(out, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
     "Referer": "https://blog.naver.com/"}
r = requests.get(f"https://blog.naver.com/PostView.naver?blogId={blog}&logNo={log}", headers=H, timeout=25)
r.raise_for_status()
s = BeautifulSoup(r.text, "html.parser")
title = (s.find("title").get_text(strip=True) if s.find("title") else "").replace(" : 네이버 블로그", "")

mains = s.select(".se-main-container") or s.select(".se_component_wrap") or s.select("#postViewArea")
SKIP = ("storep-phinf", "dthumb-phinf", "blogpfthumb", "ssl.pstatic.net/static", "spc.gif", "sticker")
lines, n, seen = [f"TITLE: {title}", f"URL: https://blog.naver.com/{blog}/{log}"], 0, set()
for main in mains:
    for el in main.descendants:
        name = getattr(el, "name", None)
        if name == "img":
            src = el.get("data-lazy-src") or el.get("src") or ""
            if "pstatic" not in src or any(k in src for k in SKIP) or src in seen:
                continue
            seen.add(src); n += 1
            url = re.sub(r"\?type=.*$", "", src) + "?type=w966"
            lines.append(f"[IMG{n}]")
            if "--no-images" not in sys.argv:
                try:
                    open(os.path.join(out, f"{n:02d}.png"), "wb").write(requests.get(url, headers=H, timeout=25).content)
                except Exception as e:
                    lines.append(f"  (이미지 실패: {e})")
        elif isinstance(el, str) and el.parent.name not in ("script", "style"):
            t = el.strip()
            if t and not t.startswith(("SE3-TEXT", "SE_DOC_", "}")) and t not in ("​",):
                lines.append(t)
# 연속 중복 줄 정리
clean = []
for l in lines:
    if not clean or clean[-1] != l:
        clean.append(l)
open(os.path.join(out, "text.txt"), "w", encoding="utf-8").write("\n".join(clean))
print(f"{title} | images={n} | {out}")

if "--links" in sys.argv:
    found = {}
    for a in s.find_all("a", href=True):
        m = re.search(rf"{blog}(?:/|.*logNo=)(\d{{9,}})", a["href"])
        if m and m.group(1) != log:
            t = a.get_text(" ", strip=True)
            if t and len(t) > len(found.get(m.group(1), "")):
                found[m.group(1)] = t
    for k, v in found.items():
        print(f"LINK {k}\t{v}")
