"""추천 제목을 실제로 검색해 본다 — 지어 놓고 끝내지 않기 (2026-11-29 사용자: 「풀 키워드로 검색은 해봤는지」).

  1. 검색어: 제목에서 이어지는 낱말 1~4개를 모두 뽑아 검색광고 API 로 월 검색량을 묻는다.
     큰 말(키워드 그 자체)은 어느 제목에나 들어 있으니 따로 두고, **구체 말**(키워드에 다른 낱말이 더 붙은 말, 또는 다른 주제 말)로 판정한다.
  2. 제목 전체: 블로그 검색 API 정확도순 상위 10개가 같은 궁금증을 다루나 (낱말 겹침) · 카페·지식iN 에서 그 말로 묻나
  3. 홈판: 모아 둔 홈판 글에 제목의 구체 낱말이 함께 나온 것이 있나 (모은 화면 일부라 0 이 「없다」는 뜻은 아님)

사용: py -3.12 -X utf8 title_search.py "제목1" "제목2" --kw "클로드 코드"
"""
import argparse
import re
import sys
import time

import cafe_data as C
import home_data as H
import keyword_cli as K

JOSA = re.compile(r"(에게|에서|까지|부터|보다|으로|처럼|라면|다면|이라면|에는|[은는이가을를에로의도만와과])$")
WEAK = set("때 일 것 왜 안 준 한 할 수 볼 여기 먼저 다른 통한 하기 까 는 은 와 과 후 더 중".split())
VERBY = re.compile(r"(다|요|까|세요|려면|하면|기면|는|던|한|된|될|할|날|준|간|려|고|면|기|지|니|서|게)$")


def tokens(t):
    out = []
    for w in re.sub(r"[^0-9A-Za-z가-힣 ]", " ", t).split():
        b = JOSA.sub("", w)
        out.append(b if len(b) >= 2 else w)
    return out


def grams(t):
    ws = tokens(t)
    out = []
    for n in (4, 3, 2, 1):
        for i in range(len(ws) - n + 1):
            g = ws[i:i + n]
            if any(w in WEAK for w in (g[0], g[-1])) or (n == 1 and (len(g[0]) < 3 or VERBY.search(g[0]))) or len("".join(g)) > 18:
                continue
            out.append(" ".join(g))
    return list(dict.fromkeys(out))


_vol = {}


def volumes(phrases):
    """{말: 월 검색량 | None(조회되지 않음)}"""
    todo = [p for p in dict.fromkeys(x.replace(" ", "").upper() for x in phrases) if p not in _vol]
    for i in range(0, len(todo), 5):
        part = todo[i:i + 5]
        got = {}
        try:
            got = {r["keyword"].replace(" ", "").upper(): r["total"] for r in K.searchad(part)}
        except SystemExit:  # 한 말이 거부되면 다섯이 함께 실패하므로 하나씩
            for p in part:
                try:
                    got.update({r["keyword"].replace(" ", "").upper(): r["total"] for r in K.searchad([p])})
                except SystemExit:
                    pass
                time.sleep(0.2)
        for p in part:
            _vol[p] = got.get(p)
        time.sleep(0.25)
    return {p: _vol.get(p.replace(" ", "").upper()) for p in phrases}


def content(t, kw):
    k = C._n(kw)
    return [w for w in tokens(t) if w not in WEAK and not VERBY.search(w) and C._n(w) not in k and len(w) >= 2]


def check(t, kw):
    head = {C._n(kw), *(C._n(w) for w in kw.split())}
    v = {p: n for p, n in volumes(grams(t)).items() if n and n > 20}  # 10 은 「10 미만」
    big = {p: n for p, n in v.items() if C._n(p) in head}
    spec = sorted(((n, p) for p, n in v.items() if C._n(p) not in head and " " in p), reverse=True)  # 한 낱말(썸네일·컴퓨터)은 그 제목을 찾는 말이 아니다
    both = [(n, p) for n, p in spec if all(C._n(w) in C._n(p) for w in kw.split()[:1])]
    items = (K._search("blog", {"query": t, "display": 10, "sort": "sim"}) or {}).get("items", [])
    ws = content(t, kw)
    rows = []
    for it in items:
        b = C._n(C._c(it["title"]))
        rows.append((sum(C._n(w) in b for w in ws), C._c(it["title"]), it.get("link")))
    cafe = sum(all(C._n(w) in C._n(C._c(i["title"])) for w in ws[:2]) for i in (K._search("cafearticle", {"query": t, "display": 30, "sort": "sim"}) or {}).get("items", [])) if ws else 0
    kin = sum(any(C._n(w) in C._n(C._c(i["title"])) for w in ws) and C._n(kw.split()[0]) in C._n(C._c(i["title"])) for i in (K._search("kin", {"query": t, "display": 30, "sort": "sim"}) or {}).get("items", [])) if ws else 0
    home = [i["title"] for i in H.items() if sum(C._n(w) in C._n(i["title"]) for w in ws) >= 2]
    best = spec[0][0] if spec else 0
    return {"title": t, "big": sorted(big.items(), key=lambda x: -x[1]), "spec": spec, "both": both, "words": ws, "front": sum(h >= 2 for h, _, _ in rows), "top": rows, "cafe": cafe, "kin": kin, "home": home,
            "verdict": "찾는 말 있음" if best >= 100 else "찾는 사람 적음" if best >= 10 else "찾는 사람 없음"}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("titles", nargs="+")
    ap.add_argument("--kw", required=True)
    a = ap.parse_args()
    for t in a.titles:
        r = check(t, a.kw)
        print(f"\n■ {t}\n  판정 {r['verdict']} | 큰 말 {r['big']} | 구체 말 {[(p, n) for n, p in r['spec'][:6]]}")
        print(f"  제목 전체 검색: 상위 10개 중 같은 궁금증(낱말 {r['words']} 2개 이상) {r['front']} · 카페 {r['cafe']} · 지식iN {r['kin']} · 홈판 {len(r['home'])}")
        for h, x, _ in r["top"][:4]:
            print(f"    {h} {x[:64]}")
