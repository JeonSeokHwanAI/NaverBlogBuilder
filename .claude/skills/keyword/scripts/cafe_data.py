"""키워드 검색에 붙이는 네이버 카페 데이터 (공식 카페글 검색 API).

API 는 날짜·조회수를 주지 않는다. 그래서 둘로 나눈다.
  최신순(recent): 새 글이지만 홍보가 많다 → 판매·분양·강의 홍보를 거르고 제목에 키워드가 든 것만
  정확도순(asked): 질문이 많지만 언제 글인지 모른다 → 「날짜 모름」으로 표시하고 말투·궁금한 점만 참고
"""
import html
import re
import sys
import time

import keyword_cli as K

AD = re.compile(r"중고|판매|팝니다|삽니다|분양|구인|모집|수강|특강|강의\s?후기|강좌\s?안내|쿠폰|할인|최저가|크레딧|계정\s?공유|구독\s?공유|이벤트|체험단|대출|부업|알바|상담|과외|학원|무료\s?나눔|홍보|수업|졸업|기수|\d기\b|출석|인증|과제|스터디|가입\s?인사|가입했|가입합|제휴|파트너|바로가기|상품\s?정보|\d[\d,]*\s?원")
AD_CAFE = re.compile(r"중고나라|번개|분양|장터|마켓|맞구독|품앗이|서이추|이웃늘리|홍보")
Q = re.compile(r"\?|어떻게|무엇|뭐가|어떤\s?(게|거|걸)|있나요|있을까요|되나요|될까요|하나요|할까요|인가요|알려\s?주|추천\s?(좀|해|부탁)|도와|궁금|모르겠|안\s?되|안\s?돼|쓰시나요|없나요|가능한가요|해야\s?하")


def _c(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def _n(s):
    return re.sub(r"\s+", "", s or "").lower()


def _row(it):
    return {"title": _c(it.get("title")), "desc": _c(it.get("description"))[:90], "link": it.get("link"), "cafe": _c(it.get("cafename"))}


def _ok(r):
    return not AD.search(r["title"]) and not AD_CAFE.search(r["cafe"]) and not AD.search(r["desc"][:45])


def pack(kw, pages=4):
    words = [_n(w) for w in kw.split()]
    total, asked, recent, seen = None, [], [], set()
    d = K._search("cafearticle", {"query": kw, "display": 100, "start": 1, "sort": "sim"}) or {}
    total = d.get("total")
    for it in d.get("items", []):
        r = _row(it)
        t = _n(r["title"])
        if sum(w in t for w in words) < max(1, len(words) - 1) or not Q.search(r["title"]) or not _ok(r) or t in seen:
            continue
        seen.add(t)
        asked.append(r)
    raw = 0
    for p in range(pages):
        d = K._search("cafearticle", {"query": kw, "display": 100, "start": 1 + p * 100, "sort": "date"}) or {}
        items = d.get("items", [])
        raw += len(items)
        for it in items:
            r = _row(it)
            t = _n(r["title"])
            if not all(w in t for w in words) or t in seen or not _ok(r):
                continue
            seen.add(t)
            recent.append(dict(r, q=bool(Q.search(r["title"]))))
        if len(items) < 100:
            break
        time.sleep(0.15)
    recent.sort(key=lambda r: not r["q"])
    return {"total": total, "read_recent": raw, "recent": recent[:12], "asked": asked[:12],
            "n_recent": len(recent), "n_recent_q": sum(r["q"] for r in recent), "n_asked": len(asked)}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for kw in (x.strip() for x in " ".join(sys.argv[1:]).split(",")):
        p = pack(kw)
        print(f"## {kw} 전체 {p['total']:,} · 최신 {p['read_recent']}개 중 {p['n_recent']}(질문 {p['n_recent_q']}) · 물어본 것 {p['n_asked']}")
        for k in ("recent", "asked"):
            for r in p[k]:
                print(f"  [{'최신' if k == 'recent' else '날짜 모름'}] {r['title'][:64]} | {r['cafe'][:20]}")
