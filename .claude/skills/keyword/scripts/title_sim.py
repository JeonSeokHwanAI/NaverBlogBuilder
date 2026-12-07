"""내가 발행한 글 제목과의 유사 비율 — 두 글자 조각 TF-IDF 코사인 (2026-11-29 내 제목으로 여러 방법을 견줘 고름).

표기를 합치고(Claude=클로드), 자주 쓴 글자는 적게 세고, [공유] 글은 뺀다.
25% 미만 낮음 · 25~39% 주의 · 40% 이상 높음(추천하지 않음). 네이버 점수가 아니라 우리가 쓰는 자이며, 말을 완전히 바꾼 같은 뜻은 놓친다.
자료: 21.scraped/{blog_id}/my_titles.json (my_titles.py, 하루가 지나면 다시 모음)
"""
import json
import math
import os
import re
import sys
from collections import Counter
from datetime import datetime

import keyword_manage as M
import my_titles

WARN, HIGH = 25, 40
ALIAS = [("chatgpt", "챗gpt"), ("챗지피티", "챗gpt"), ("claude", "클로드"), ("gemini", "제미나이"), ("photoshop", "포토샵"), ("photocraft", "포토크래프트"),
         ("skill", "스킬"), ("excel", "엑셀"), ("code", "코드"), ("windows", "윈도우")]
_cache = {}


def norm(s):
    s = re.sub(r"\((?:feat|faet)\.?[^()]*\)", "", (s or "").lower())
    s = re.sub(r"\[(?:공유|공지)\]", "", s)
    s = re.sub(r"[^0-9a-z가-힣]", "", s)
    for a, b in ALIAS:
        s = s.replace(a, b)
    return s


def grams(s):
    s = norm(s)
    return Counter(s[i:i + 2] for i in range(len(s) - 1))


def load(persona):
    """[(제목, 날짜, 주소)] — 오늘 모은 것이 아니면 다시 모은다(실패하면 지난 것)"""
    b = M.blog_id(persona)
    if not b:
        return []
    if b in _cache:
        return _cache[b]
    p, d = my_titles.path(b), None
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
    if not d or d["at"][:10] != datetime.now().strftime("%Y-%m-%d"):
        try:
            my_titles.update(b)
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
        except Exception as ex:
            print(f"[경고] 내 제목을 다시 모으지 못해 지난 것을 씁니다: {ex}", file=sys.stderr)
    _cache[b] = [(x["title"], x["date"], f"https://blog.naver.com/{b}/{x['logNo']}") for x in (d or {}).get("posts", []) if not x["title"].startswith("[공유]")]
    return _cache[b]


def closest(title, persona, top=1):
    """[{ratio(%), title, date, url}] 높은 순"""
    posts = load(persona)
    if not posts:
        return []
    if ("df", persona) not in _cache:
        _cache["df", persona] = Counter(g for t, _, _ in posts for g in set(grams(t)))
    df, n = _cache["df", persona], len(posts)
    vec = lambda s: {g: c * (math.log((n + 1) / (df[g] + 1)) + 1) for g, c in grams(s).items()}
    size = lambda v: math.sqrt(sum(x * x for x in v.values()))
    a = vec(title)
    out = []
    for t, d, u in posts:
        b = vec(t)
        z = size(a) * size(b)
        out.append({"ratio": round(100 * sum(w * b.get(g, 0) for g, w in a.items()) / z) if z else 0, "title": t, "date": d, "url": u})
    return sorted(out, key=lambda x: -x["ratio"])[:top]


def grade(r):
    return "높음" if r >= HIGH else "주의" if r >= WARN else "낮음"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for t in sys.argv[2:]:
        print(t)
        for x in closest(t, sys.argv[1], 3):
            print(f"  {x['ratio']}% {grade(x['ratio'])} | {x['date']} {x['title']}")
