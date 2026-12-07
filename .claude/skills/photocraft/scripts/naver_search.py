"""네이버 블로그 검색(프로젝트의 NAVER API HUB 키 사용) — 강좌 글 찾기용. WebSearch는 blog.naver.com을 거부함.

usage: python -X utf8 naver_search.py "포토샵 이중노출 만들기" ["검색어2" ...] [--n 12]
출력: 제목 | 링크 | 요약 앞부분  → 링크는 scripts/naver_post.py 로 본문·설정 화면 내려받기
"""
import html, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/keyword/scripts"))
import keyword_cli as k
import requests

n = 12
qs = []
it = iter(sys.argv[1:])
for a in it:
    if a == "--n":
        n = int(next(it))
    else:
        qs.append(a)
url, h, _ = k.search_endpoint("blog")
for q in qs:
    r = requests.get(url, params={"query": q, "display": n, "sort": "sim"}, headers=h, timeout=10).json()
    print("##", q)
    for x in r.get("items", []):
        t = html.unescape(re.sub("<.*?>", "", x["title"]))
        d = html.unescape(re.sub("<.*?>", "", x["description"]))[:90]
        print(" -", t, "|", x["link"], "|", d)
