"""네이버 통합검색 화면 점검 — 글을 쓰기 전에 '이 키워드에 블로그 자리가 있는가'를 실제 화면으로 본다.

보는 것 7가지: 블로그 자리 수 / 최신 글인가 오래된 글인가 / 어떤 블로그인가 / AI 브리핑이 뜨는가(인용된 출처) /
카페·지식iN이 같이 뜨는가 / 플레이스가 뜨는가 / 내 글은 몇 번째인가.
AI 브리핑이 뜨면 인용된 블로그 글의 구조(글자·사진·소제목·표·질문문)도 잰다.

숫자(글 나이·내 순위)는 공식 블로그 검색 API로 잰다. 통합검색 화면은 스크립트로 요청하지 않는다
(2026-11-29 네이버가 403으로 거부 → 우회하지 않음). 화면은 작업창 탭에 열어(open_tab.py) 사람과 함께 보고 판정하거나,
브라우저에서 저장한 HTML 을 --html 로 넘기면 자리·AI 브리핑 출처까지 읽는다.

사용:
    python -X utf8 .claude/skills/keyword/scripts/serp_check.py "키워드1,키워드2" [--me myblog]
    python -X utf8 .claude/skills/keyword/scripts/serp_check.py "키워드" --html 저장한화면.html [--cited]
"""
import argparse
import json
import os
import re
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import keyword_cli as K  # noqa: E402

MOBILE_UA = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 "
                           "(KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1"}
BLOG = re.compile(r"https?://(?:m\.)?blog\.naver\.com/([A-Za-z0-9_\-]+)/(\d{6,})")
CAFE = re.compile(r"https?://(?:m\.)?cafe\.naver\.com/[A-Za-z0-9_\-]+/\d+")
DATE = re.compile(r"(\d{4})\.\s?(\d{1,2})\.\s?(\d{1,2})\.|(\d+)(분|시간|일|주|개월|년) 전|어제")
PLACE = ("place", "local", "nplace", "loc")


def _age_days(text):
    m = DATE.search(text)
    if not m:
        return None
    if m.group(0) == "어제":
        return 1
    if m.group(1):
        try:
            return (datetime.now() - datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))).days
        except ValueError:
            return None
    n, u = int(m.group(4)), m.group(5)
    return {"분": 0, "시간": 0, "일": n, "주": n * 7, "개월": n * 30, "년": n * 365}[u]


def _briefing(html):
    """AI 브리핑 출처 목록. 브리핑이 없으면 None."""
    i = html.find('data-block-id="ai-briefing/')
    if i < 0:
        return None
    m = re.search(r"정보출처(.*?)AI브리핑에서", html[i:i + 80000], re.S)
    src = []
    if m:
        for no, name, url in re.findall(r'\[(\d+)\] (.*?), (https?://[^\s"\\]+)', m.group(1)):
            b = BLOG.match(url)
            src.append({"no": int(no), "name": name, "url": url, "blog_id": b.group(1) if b else None})
    return src


def api_check(kw, me=None):
    """공식 블로그 검색 API: 정확도순 상위 30개 글 나이와 100위 안 내 글."""
    # display=100 으로 한 번에 받으면 정확도순 순서가 달라진다 (2026-11-29 실측, 10·30은 같음) → 30개씩 받는다
    items, seen = [], set()
    for start in (1, 31, 61, 91):
        got = (K._search("blog", {"query": kw, "display": 30, "start": start, "sort": "sim"}) or {}).get("items", [])
        for it in got:
            if it.get("link") not in seen:
                seen.add(it.get("link"))
                items.append(it)
        if len(got) < 30:
            break
        time.sleep(0.15)
    items = items[:100]
    if not items:
        raise RuntimeError("블로그 검색 API 결과가 없습니다 (키 설정 확인)")
    ages = []
    for it in items[:30]:
        try:
            ages.append((datetime.now() - datetime.strptime(it["postdate"], "%Y%m%d")).days)
        except (KeyError, ValueError):
            pass
    low = (me or "").lower()
    mine = [i for i, it in enumerate(items, 1) if low and f"blog.naver.com/{low}/" in (it.get("link") or "").lower()]
    nz = lambda s: re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", s or "")).lower()
    titles = [nz(it.get("title")) for it in items[:10]]
    front = sum(nz(kw) in t for t in titles)
    words = sum(all(nz(w) in t for w in kw.split()) for t in titles)
    n = len(ages)
    rec, old = sum(a <= 30 for a in ages), sum(a > 365 for a in ages)
    kind = "최신성" if n and rec / n >= 0.6 else "깊이" if n and old / n >= 0.4 else "혼합"
    return {"keyword": kw, "at": datetime.now().strftime("%Y-%m-%d %H:%M"), "n": n, "recent_30d": rec, "old_1y": old,
            "median_age": sorted(ages)[n // 2] if n else None, "kind": kind, "my_rank": mine[:3],
            "front": front, "words": words, "titles": len(titles),
            "links": [it.get("link") or "" for it in items]}


KIND_TIP = {"최신성": "최신성 키워드 — 바뀐 날짜·버전·가격을 첫머리에 쓰고, 낡으면 글을 갱신한다.",
            "깊이": "깊이 키워드 — 오래된 글이 버틴다. 경험·비교·판단 기준을 깊게 쓴다.",
            "혼합": "혼합 — 최신 정보는 짧게 맞추고 경험 깊이로 차이를 낸다."}


def api_text(r):
    mine = ", ".join(map(str, r["my_rank"])) + "위" if r["my_rank"] else "100위 밖"
    return "\n".join([
        f"## {r['keyword']} — {r['kind']} 키워드",
        f"- 상위 {r['n']}개 글: 30일 안 {r['recent_30d']} · 1년 넘음 {r['old_1y']} · 가운데 {r['median_age']}일",
        f"- 정면 글(제목에 키워드 그대로): 상위 {r['titles']}개 중 {r['front']} · 낱말 모두 {r['words']} (적을수록 빈틈, 검색량과 함께 볼 것)",
        f"- 내 글(블로그 검색): {mine}", f"  → {KIND_TIP[r['kind']]}"])


def parse(kw, html, me=None):
    from bs4 import BeautifulSoup
    marks = [(m.start(), m.group(1)) for m in re.finditer(r'data-block-id="([^"]+)"', html)]
    if not marks:
        raise RuntimeError("검색 화면 구조를 읽지 못했습니다 (네이버 개편 가능성)")
    slots, order = [], []
    for i, (pos, bid) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else min(len(html), pos + 60000)
        kind = "ad" if "powercontents" in bid else bid.split("/")[0]
        order.append(kind)
        if kind != "review":
            continue
        visible = re.sub(r"<script.*?</script>", " ", html[pos:end], flags=re.S)
        found = [x for x in (BLOG.search(visible), CAFE.search(visible)) if x]
        if not found:
            continue
        first = min(found, key=lambda m: m.start())
        soup = BeautifulSoup(visible[visible.find(">") + 1:], "html.parser")
        title = ""
        for a in soup.find_all("a", href=True):
            t = a.get_text(" ", strip=True)
            if a["href"].split("?")[0] == first.group(0) and len(title) < len(t) < 90:
                title = t
        row = {"type": "cafe" if "cafe.naver" in first.group(0) else "blog", "url": first.group(0), "title": title,
               "age": _age_days(soup.get_text(" ", strip=True))}
        row["title"] = row["title"].replace("새 창 열림", "").strip()
        if row["type"] == "blog":
            row["blog_id"], row["log_no"] = first.group(1), first.group(2)
        if row["url"] not in [s["url"] for s in slots]:
            slots.append(row)
    blogs = [s for s in slots if s["type"] == "blog"]
    ages = sorted(s["age"] for s in blogs if s["age"] is not None)
    brief = _briefing(html)
    low = (me or "").lower()
    first_blog = order.index("review") if "review" in order else len(order)
    res = {
        "keyword": kw, "at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "blog_slots": len(blogs), "cafe_slots": len(slots) - len(blogs), "web": order.count("web"),
        "kin": "kin" in order, "clip": "clip" in order, "video": "video" in order, "news": "news" in order,
        "place": any(k in PLACE for k in order), "before_blog": list(dict.fromkeys(order[:first_blog])),
        "recent_30d": sum(a <= 30 for a in ages), "old_1y": sum(a > 365 for a in ages), "dated": len(ages),
        "median_age": ages[len(ages) // 2] if ages else None,
        "briefing": None if brief is None else {
            "sources": brief, "blogs": sum(1 for s in brief if s["blog_id"]),
            "mine": any(low and (s["blog_id"] or "").lower() == low for s in brief)},
        "my_positions": [i for i, s in enumerate(blogs, 1) if low and s["blog_id"].lower() == low],
        "slots": slots, "order": order,
    }
    res["verdict"], res["advice"] = judge(res)
    return res


def judge(r):
    adv, n = [], r["blog_slots"]
    v = "블로그 자리 넉넉" if n >= 8 else "블로그 자리 보통" if n >= 4 else "블로그 자리 적음" if n else "블로그 자리 없음"
    if not n:
        adv.append("블로그 글이 통합검색에 보이지 않습니다. 다른 표현의 키워드를 찾으세요.")
    b = r["briefing"]
    if b:
        adv.append(f"AI 브리핑이 뜹니다 (출처 {len(b['sources'])}개 중 블로그 {b['blogs']}개). "
                   "질문에 바로 답하는 문단과 소제목으로 인용될 구조를 만드세요.")
    if r["dated"]:
        if r["recent_30d"] / r["dated"] >= 0.6:
            adv.append("최근 30일 글이 대부분 → 최신성 키워드: 바뀐 날짜·버전·가격을 앞에, 오래되면 갱신.")
        elif r["old_1y"] / r["dated"] >= 0.4:
            adv.append("1년 넘은 글이 많이 버팀 → 깊이 키워드: 경험·비교·판단 기준을 깊게.")
        else:
            adv.append("최신 글과 오래된 글이 섞임 → 경험 깊이와 최신 정보를 함께.")
    if r["cafe_slots"] >= 4:
        adv.append("카페 글이 많음 → 실제 질문·후기 말투의 제목과 소제목이 어울림.")
    if r["place"]:
        adv.append("플레이스가 뜸 → 지역·매장 의도가 섞인 키워드.")
    return v, adv


def post_structure(url):
    """블로그 글 1개의 구조: 글자·사진·소제목(인용구·소제목·굵은 한 줄)·표·질문문."""
    from bs4 import BeautifulSoup
    m = BLOG.match(url)
    if not m:
        return None
    r = K._requests().get(f"https://m.blog.naver.com/{m.group(1)}/{m.group(2)}", headers=MOBILE_UA, timeout=10)
    r.raise_for_status()
    body = BeautifulSoup(r.text, "html.parser").find("div", class_="se-main-container")
    if not body:
        return None
    paras = [re.sub("[​‌‍﻿]", "", p.get_text(" ", strip=True)) for p in body.select(".se-text-paragraph")]
    paras = [p for p in paras if p]
    bold = 0
    for p in body.select(".se-section-text .se-text-paragraph"):
        t = p.get_text("", strip=True)
        b = "".join(x.get_text("", strip=True) for x in p.find_all(["b", "strong"]))
        if 3 <= len(t) <= 40 and len(b) >= len(t) * 0.8:
            bold += 1
    return {"chars": len(re.sub(r"\s+", "", "".join(paras))),
            "photos": len(body.select(".se-section-image img, .se-section-imageGroup img, .se-section-imageStrip img")),
            "heads": len(body.select(".se-section-quotation")) + len(body.select(".se-section-sectionTitle")) + bold,
            "tables": len(body.select(".se-section-table")),
            "questions": sum(1 for p in paras if p.rstrip().endswith("?")),
            "exp": len(re.findall(r"제가|저는|저도|직접|해 ?봤|써 ?봤|만들어 ?봤|해 ?보니|써 ?보니|막혔|막힌", " ".join(paras))),
            "para_avg": round(sum(len(p) for p in paras) / len(paras)) if paras else 0,
            "cards": len(body.select(".se-section-oglink")),
            "tail_q": any(re.search(r"(\?|까요|나요|세요\?|신가요)[.,]?$", p.strip()) for p in paras[-6:])}


def cited_structure(res, limit=6):
    rows = []
    for s in (res.get("briefing") or {}).get("sources", []):
        if not s["blog_id"] or len(rows) >= limit:
            continue
        try:
            st = post_structure(s["url"])
        except Exception as ex:
            print(f"[경고] 인용 글 읽기 실패 {s['url']}: {ex}", file=sys.stderr)
            st = None
        if st:
            rows.append({**s, **st})
        time.sleep(0.4)
    if not rows:
        return None
    keys = ("chars", "photos", "heads", "tables", "questions", "para_avg")
    return {"n": len(rows), "rows": rows, **{k: sorted(r[k] for r in rows)[len(rows) // 2] for k in keys}}


def text(r):
    b, yn = r["briefing"], lambda x: "화면 확인" if x is None else "있음" if x else "없음"
    mine = ", ".join(map(str, r["my_positions"])) + "번째" if r["my_positions"] else "통합검색에 없음"
    out = [f"## {r['keyword']} — {r['verdict']}",
           f"- 블로그 {r['blog_slots']} · 카페 {r['cafe_slots']} · 웹 {r['web']} · 지식iN {yn(r['kin'])} · "
           f"클립 {yn(r['clip'])} · 플레이스 {yn(r['place'])}",
           f"- 블로그보다 먼저 뜨는 것: {', '.join(r['before_blog']) or '없음'}",
           f"- 글 나이: 30일 안 {r['recent_30d']} · 1년 넘음 {r['old_1y']} (날짜 읽은 {r['dated']}개, 가운데 {r['median_age']}일)",
           "- AI 브리핑: " + ("없음" if b is None else f"있음 — 출처 {len(b['sources'])}개(블로그 {b['blogs']}) · 내 글 {'인용됨' if b['mine'] else '없음'}"),
           f"- 내 글: {mine}"]
    c = r.get("cited")
    if c:
        out.append(f"- 인용된 블로그 글 {c['n']}개 가운데값: {c['chars']:,}자 · 사진 {c['photos']} · 소제목 {c['heads']} · "
                   f"표 {c['tables']} · 질문문 {c['questions']} · 문단 평균 {c['para_avg']}자")
    return "\n".join(out + [f"  → {a}" for a in r["advice"]])


def default_me():
    try:
        with open(os.path.join(K.ROOT, "docs", "20.working", "22.state", ".active_persona.json"), encoding="utf-8") as f:
            st = json.load(f)
        name = next(str(st[k]) for k in ("name", "persona", "active", "active_persona") if st.get(k))
        with open(os.path.join(K.ROOT, "config", "personas", f"{name}.json"), encoding="utf-8") as f:
            return json.load(f).get("blog_id")
    except Exception:
        return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("keywords")
    ap.add_argument("--me", default=None, help="내 블로그 ID (기본: 활성 페르소나의 blog_id)")
    ap.add_argument("--cited", action="store_true", help="AI 브리핑에 인용된 글의 구조까지")
    ap.add_argument("--html", help="브라우저에서 저장한 통합검색 화면 HTML (키워드 1개일 때)")
    ap.add_argument("--json")
    a = ap.parse_args()
    me, out = a.me or default_me(), []
    if not me:
        print("[경고] 내 블로그 ID를 몰라 내 글 위치는 확인하지 못합니다 (--me 로 지정)")
    kws = [k.strip() for k in a.keywords.split(",") if k.strip()]
    for kw in kws:
        try:
            r = {"api": api_check(kw, me)}
            print(api_text(r["api"]))
            if a.html and len(kws) == 1:
                with open(a.html, encoding="utf-8") as f:
                    r["screen"] = parse(kw, f.read(), me)
                if a.cited:
                    r["screen"]["cited"] = cited_structure(r["screen"])
                print(text(r["screen"]))
            print()
        except Exception as ex:
            print(f"## {kw} — 읽기 실패: {type(ex).__name__}: {ex}")
            continue
        out.append(r)
        time.sleep(0.3)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
