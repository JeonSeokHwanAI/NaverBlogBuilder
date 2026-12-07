"""
내 글 성적표 — 블로그의 최근 글이 검색에서 어느 정도이고 무엇을 보완하면 좋을지, 그리고 주제 다양성.

공식 API 중심:
  - 블로그 검색(API HUB): 내 글의 검색 순위(상위 100위), 상위 10개 글 비교
  - 검색광고: 목표 키워드(제목에서 추정) 월 검색량
공개 화면(비공식, 바뀔 수 있음):
  - RSS 글 목록·카테고리, 모바일 글 본문, 공감 수

사용법:
    python -X utf8 .claude/skills/blogstat/scripts/report_card.py myblog [--limit 10]
데이터: docs/20.working/21.scraped/{blog_id}/{blog_id}_성적표_{YYYYMMDD}.json
화면:   docs/90.reference/99.private/블로그통계/{blog_id}_성적표_{YYYYMMDD}.html
"""
import os
import re
import sys
import json
import time
import html as H
import argparse
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from collections import Counter

# 검색·검색광고 API와 상위 글 분석은 keyword 스킬의 모듈을 재사용한다
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "keyword", "scripts"))
import keyword_cli as K  # noqa: E402
import keyword_store as S  # noqa: E402

UA = S.MOBILE_UA


def rss_posts(blog_id, limit):
    r = K._requests().get(f"https://rss.blog.naver.com/{blog_id}.xml", headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    out = []
    for it in root.findall(".//item")[:limit]:
        link = (it.findtext("link") or "").split("?")[0]
        m = re.search(r"/(\d+)$", link)
        dt = parsedate_to_datetime(it.findtext("pubDate")) if it.findtext("pubDate") else None
        out.append({"title": H.unescape(it.findtext("title") or ""), "link": link, "logNo": m.group(1) if m else "",
                    "category": it.findtext("category") or "", "date": dt.strftime("%Y-%m-%d") if dt else ""})
    return out


def sympathy(blog_id, log_no):
    """공감 수 — 모바일 화면이 쓰는 공개 주소(비공식)."""
    try:
        r = K._requests().get(f"https://m.blog.naver.com/api/blogs/{blog_id}/posts/{log_no}/sympathy-users?itemCount=1",
                              headers=dict(UA, Referer=f"https://m.blog.naver.com/{blog_id}/{log_no}"), timeout=10)
        return r.json().get("result", {}).get("totalCount")
    except Exception:
        return None


def guess_keyword(title, body_norm):
    """제목 단어·단어쌍 중 네이버 검색량이 있고 본문에 2번 이상 나오는 것을 목표 키워드로 추정."""
    toks = [w for w in S._words(title) if not re.fullmatch(r"[0-9]+", w)][:6]
    cands = list(dict.fromkeys(toks + [a + b for a, b in zip(toks, toks[1:])]))[:10]
    vol = {}
    for i in range(0, len(cands), 5):
        try:
            for r in K.searchad(cands[i:i + 5]):
                vol[r["keyword"].lower()] = r["total"]
        except SystemExit:
            pass
        time.sleep(0.2)
    scored = [(vol.get(c.lower(), 0), body_norm.count(c.lower()), c) for c in cands]
    good = [x for x in scored if x[0] > 0 and x[1] >= 2]
    pick = max(good or [x for x in scored if x[0] > 0] or scored or [(0, 0, title[:10])])
    return pick[2], int(pick[0])


def rank_of(link_part, kw):
    # display=100 은 정확도순 순서가 달라 30개씩 받는다 (serp_check.api_check 와 같음)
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
    for i, it in enumerate(items, 1):
        if link_part in (it.get("link") or ""):
            return i, items
    return None, items


def _rows(block):
    """통계 응답의 열 방향 데이터를 행 목록으로."""
    if not block or "rows" not in block:
        return []
    r = block["rows"]
    keys = list(r.keys())
    return [dict(zip(keys, vals)) for vals in zip(*[r[k] for k in keys])]


def load_stat(blog_id):
    """stat_collect.py가 저장한 가장 최근 월간 통계."""
    d = os.path.join(K.ROOT, "docs", "20.working", "21.scraped", blog_id)
    files = sorted(f for f in os.listdir(d) if f.startswith("stat_") and f.endswith(".json")) if os.path.isdir(d) else []
    if not files:
        return None
    with open(os.path.join(d, files[-1]), encoding="utf-8") as f:
        return json.load(f)


def stat_summary(blog_id, st):
    """통계 → 성적표용 요약 + 검색 유입어별 내 글 검색 순위·월 검색량."""
    D = st["data"]
    views = _rows(D["views"].get("cv"))
    views = sorted(views, key=lambda x: x["date"])
    last = views[-1] if views else {}
    yoy = next((v for v in views if v["date"][:7] == f"{int(st['month'][:4]) - 1}{st['month'][4:]}"), None)
    uv = (_rows(D["visitors"].get("uv")) or [{}])[0].get("total")
    dur = (_rows(D["duration"].get("averageDuration")) or [{}])[0].get("total")
    avg = ((D["average"].get("upperGroup") or {}).get("value") or {})
    rev = (_rows(D["revisit"].get("revisit")) or [{}])[0].get("total_p")
    dev = (_rows(D["device"].get("device")) or [{}])[0]
    demo = _rows(D["demo"].get("demo"))
    ref = _rows(D["referer"].get("refererTotal"))
    google = sum(r["cv_p"] for r in ref if "Google" in r["referrerDomain"])
    naver = sum(r["cv_p"] for r in ref if "네이버" in r["referrerDomain"])
    home = sum(r["cv_p"] for r in ref if "홈판" in r["referrerDomain"] or "주제판" in r["referrerDomain"])
    ai_tab = sum(r["cv_p"] for r in ref if "AI탭" in r["referrerDomain"])
    top_posts = _rows(D["rank_views"].get("rankCv"))[:10]
    queries = _rows(D["search"].get("refererSearch"))[:15]
    # 검색 유입어별: 네이버 월 검색량 + 내 글의 블로그 검색 순위
    vol = {}
    qs = [q["searchQuery"] for q in queries]
    for i in range(0, len(qs), 5):
        try:
            for r in K.searchad(qs[i:i + 5]):
                vol[r["keyword"].lower()] = r["total"]
        except SystemExit:
            pass
        time.sleep(0.2)
    qmap = {}
    for q in queries:
        rk, items = rank_of(f"{blog_id}/", q["searchQuery"])
        post = None
        if rk:
            post = re.search(r"/(\d+)", (items[rk - 1].get("link") or "").split(blog_id)[-1])
        q["volume"] = vol.get(q["searchQuery"].replace(" ", "").lower())
        q["my_rank"] = rk
        q["post"] = post.group(1) if post else None
        if q["post"]:
            qmap.setdefault(q["post"], q["searchQuery"])
        time.sleep(0.15)
    return {"month": st["month"], "collected_at": st["collected_at"], "views_series": views,
            "views": last.get("total"), "views_yoy": yoy.get("total") if yoy else None, "visitors": uv,
            "duration": dur, "duration_avg": ((avg.get("duration") or {}).get("service_avg")),
            "revisit_p": rev, "mobile_p": dev.get("mobile_p"), "demo": demo, "google_p": google, "naver_p": naver, "home_p": home, "ai_tab_p": ai_tab,
            "referer": ref[:8], "top_posts": top_posts, "queries": queries, "query_map": qmap}


def build(blog_id, limit):
    posts = rss_posts(blog_id, limit)
    st = load_stat(blog_id)
    stat = stat_summary(blog_id, st) if st else None
    post_views = {re.search(r"/(\d+)$", p["uri"]).group(1): p["cv"] for p in (stat or {}).get("top_posts", [])
                  if re.search(r"/(\d+)$", p["uri"])} if stat else {}
    if st:  # 순위 전체(상위 10 너머)에서 조회수 맵
        for p in _rows(st["data"]["rank_views"].get("rankCv")):
            m = re.search(r"/(\d+)$", p["uri"])
            if m:
                post_views.setdefault(m.group(1), p["cv"])
    strip = lambda s: H.unescape(re.sub(r"<[^>]+>", "", s or ""))
    top_cache, rows = {}, []
    for p in posts:
        st = S._post_stats(p["link"], "") or {}
        words = st.pop("_words", {}) or {}
        body_norm = " ".join(f"{w} " * c for w, c in words.items()).lower().replace(" ", "")
        real_q = (stat or {}).get("query_map", {}).get(p["logNo"])
        if real_q:  # 실제 검색 유입어가 이 글로 들어온 경우 그걸 목표 키워드로
            kw = real_q
            try:
                vol = int(next((r["total"] for r in K.searchad([kw]) if r["keyword"] == kw.replace(" ", "")), 0))
            except SystemExit:
                vol = 0
        else:
            kw, vol = guess_keyword(p["title"], body_norm)
        st2 = S._post_stats(p["link"], kw) or {}
        mywords = set((st2.pop("_words", {}) or {}).keys())
        rank, items = rank_of(f"{blog_id}/{p['logNo']}", kw)
        if kw not in top_cache:
            tops = [{"title": strip(i.get("title")), "link": i.get("link"), "blogger": i.get("bloggername"),
                     "date": i.get("postdate")} for i in items[:10]]
            top_cache[kw] = S.top_analysis(kw, tops) if tops else None
        ta = top_cache[kw]
        missing = [c["word"] for c in (ta or {}).get("co_keywords", []) if c["word"] not in mywords][:5]
        tips = []
        if ta and ta.get("avg_chars") and st2.get("chars", 0) < ta["avg_chars"] * 0.8:
            tips.append(f"답이 빠진 질문이 있는지 확인 (참고: 상위 평균 {ta['avg_chars']:,}자, 글자 수를 맞추지는 않기)")
        if ta and ta.get("avg_photos") is not None and st2.get("photos", 0) < ta["avg_photos"] - 1:
            tips.append(f"과정·결과를 보여 줄 사진이 빠졌는지 확인 (참고: 상위 평균 {ta['avg_photos']}장)")
        if ta and ta.get("avg_kw") and st2.get("kw_count", 0) < max(2, ta["avg_kw"] // 2):
            tips.append(f"'{kw}' 본문 {st2.get('kw_count', 0)}회 — 소제목·첫 문단에 자연스럽게 들어갔는지 확인")
        if missing:
            tips.append("상위 글 주요 검색어 추가: " + ", ".join(missing[:3]))
        if vol and vol < 100:
            tips.append(f"목표 키워드 월 검색 {vol}회로 적음 → 검색량 있는 표현을 제목에 함께")
        rows.append({**p, "keyword": kw, "keyword_src": "유입 검색어" if real_q else "제목 추정",
                     "month_views": post_views.get(p["logNo"]), "volume": vol, "rank": rank, "chars": st2.get("chars"),
                     "photos": st2.get("photos"), "kw_count": st2.get("kw_count"), "sympathy": sympathy(blog_id, p["logNo"]),
                     "top": {k: (ta or {}).get(k) for k in ("avg_chars", "avg_photos", "avg_kw")}, "missing": missing, "tips": tips})
        time.sleep(0.2)
    # 다양성
    cats = Counter(r["category"] or "(없음)" for r in rows)
    kws = Counter(r["keyword"] for r in rows)
    dates = sorted(r["date"] for r in rows if r["date"])
    gaps = [(datetime.strptime(b, "%Y-%m-%d") - datetime.strptime(a, "%Y-%m-%d")).days for a, b in zip(dates, dates[1:])]
    title_types = Counter()
    for r in rows:
        t = r["title"]
        title_types["질문형(?)"] += "?" in t
        title_types["숫자 포함"] += bool(re.search(r"\d", t))
        title_types["모집·홍보"] += bool(re.search(r"모집|신청|오픈|할인|이벤트", t))
        title_types["후기·경험"] += bool(re.search(r"후기|해보니|써보니|경험|직접", t))
        title_types["정리·방법"] += bool(re.search(r"정리|방법|하는\s?법|가이드|총정리|팁", t))
    return {"blog_id": blog_id, "date": datetime.now().strftime("%Y-%m-%d"), "time": datetime.now().strftime("%H:%M"),
            "stat": stat, "posts": rows, "diversity": {"categories": cats.most_common(), "keywords": kws.most_common(),
                                         "avg_gap_days": round(sum(gaps) / len(gaps), 1) if gaps else None,
                                         "title_types": title_types.most_common()}}


def render(d):
    e = H.escape
    rows = d["posts"]
    ranked = [r for r in rows if r["rank"]]
    top10 = [r for r in rows if r["rank"] and r["rank"] <= 10]

    def rank_pill(r):
        if r["rank"] and r["rank"] <= 10:
            return f'<span class="pill p-now">{r["rank"]}위</span>'
        if r["rank"]:
            return f'<span class="pill p-later">{r["rank"]}위</span>'
        return '<span class="pill p-skip">100위 밖</span>'

    def cmp(v, avg, unit=""):
        if v is None:
            return "-"
        if not avg:
            return f"{v:,}{unit}"
        cls = "ok" if v >= avg * 0.8 else "low"
        return f'<span class="{cls}">{v:,}{unit}</span> <span class="muted">/ {avg:,}</span>'

    trs = "".join(
        f'<tr><td class="num muted">{e(r["date"][5:].replace("-", "."))}</td>'
        f'<td><a href="{e(r["link"])}" target="_blank" rel="noopener">{e(r["title"])}</a>'
        f'<div class="muted small">목표 키워드({e(r.get("keyword_src", "제목 추정"))}) <b>{e(r["keyword"])}</b> · 월 {r["volume"]:,}회 · {e(r["category"])}</div>'
        + (f'<ul class="tips">{"".join(f"<li>{e(t)}</li>" for t in r["tips"])}</ul>' if r["tips"] else '<div class="muted small">보완할 점 없음</div>')
        + f'</td><td>{rank_pill(r)}</td><td class="num">{cmp(r["chars"], r["top"]["avg_chars"], "자")}</td>'
        f'<td class="num">{cmp(r["photos"], r["top"]["avg_photos"], "장")}</td><td class="num">{cmp(r["kw_count"], r["top"]["avg_kw"], "회")}</td>'
        f'<td class="num">{"-" if r.get("month_views") is None else r["month_views"]}</td><td class="num">{"-" if r["sympathy"] is None else r["sympathy"]}</td></tr>' for r in rows)

    s = d.get("stat")
    stat_html = ""
    if s:
        ser = s["views_series"]
        mx = max((v["total"] for v in ser), default=1) or 1
        W, Hh, L, B = 900, 220, 10, 28
        bw = (W - 2 * L) / max(len(ser), 1)
        bars_svg = "".join(
            f'<rect x="{L + i * bw + 4:.1f}" y="{Hh - B - v["total"] / mx * (Hh - B - 20):.1f}" width="{bw - 8:.1f}" '
            f'height="{v["total"] / mx * (Hh - B - 20):.1f}" fill="{"var(--now)" if i == len(ser) - 1 else "var(--accent)"}" rx="3"></rect>'
            f'<text x="{L + i * bw + bw / 2:.1f}" y="{Hh - B - v["total"] / mx * (Hh - B - 20) - 5:.1f}" text-anchor="middle" font-size="11" fill="var(--muted)">{v["total"]:,}</text>'
            f'<text x="{L + i * bw + bw / 2:.1f}" y="{Hh - 8}" text-anchor="middle" font-size="11" fill="var(--muted)">{v["date"][2:7].replace("-", ".")}</text>'
            for i, v in enumerate(ser))
        yoy = (f'{(s["views"] / s["views_yoy"] - 1) * 100:+.0f}%' if s.get("views_yoy") else "-")
        dur_txt = (f'{s["duration"] / 60:.1f}분' if s.get("duration") else "-")
        dur_avg = (f'전체 블로그 평균 {s["duration_avg"] / 60:.1f}분' if s.get("duration_avg") else "")
        demo = {x["age"]: x for x in s["demo"]}
        tot = demo.get("total", {})
        AGE = {"01": "0-12", "02": "13-18", "03": "19-24", "04": "25-29", "05": "30-34", "06": "35-39",
               "07": "40-44", "08": "45-49", "09": "50-54", "10": "55-59", "11": "60+"}
        ages = [(AGE[k], (demo[k]["m_p"] + demo[k]["f_p"])) for k in AGE if k in demo]
        amax = max((v for _, v in ages), default=1) or 1
        age_bars = "".join(f'<div class="bar"><span>{a}</span><span class="track"><span class="fill{" hot" if v >= 10 else ""}" '
                           f'style="width:{v / amax * 100:.0f}%"></span></span><span>{v:.0f}%</span></div>' for a, v in ages)
        ref_rows = "".join(f'<div class="bar wide"><span>{e(r["referrerDomain"])}</span><span class="track"><span class="fill" '
                           f'style="width:{r["cv_p"]:.0f}%"></span></span><span>{r["cv_p"]:.0f}%</span></div>' for r in s["referer"])
        tp = "".join(f'<tr><td class="num">{p["rank"]}</td><td><a href="{e(p["uri"])}" target="_blank" rel="noopener">{e(p["title"])}</a></td>'
                     f'<td class="num">{p["cv"]:,}</td><td class="num muted">{e(p["createDate"][:10])}</td></tr>' for p in s["top_posts"])
        qr = "".join(
            f'<tr><td>{e(q["searchQuery"])}</td><td class="num">{q["cv"]}</td>'
            f'<td class="num">{"-" if not q.get("volume") else format(int(q["volume"]), ",")}</td>'
            f'<td>{rank_pill({"rank": q.get("my_rank")})}</td></tr>'
            for q in s["queries"])
        stat_html = f"""<section class="sum">
 <div><span class="big">{(s["views"] or 0):,}</span><span class="muted">{e(s["month"])} 조회수 · 전년 동월 {yoy}</span></div>
 <div><span class="big">{(s["visitors"] or 0):,}</span><span class="muted">순방문자</span></div>
 <div><span class="big">{dur_txt}</span><span class="muted">평균 사용 시간 · {dur_avg}</span></div>
 <div><span class="big">{(s["google_p"] or 0):.0f}% : {(s["naver_p"] or 0):.0f}%</span><span class="muted">유입 구글 : 네이버</span></div>
 <div><span class="big">{s.get("home_p", 0):.1f}% · {s.get("ai_tab_p", 0):.1f}%</span><span class="muted">홈판·주제판 · 네이버 AI탭 유입</span></div>
</section>
<section class="panel"><h2>월별 조회수 (최근 13개월)</h2><svg class="chart" viewBox="0 0 {W} {Hh}" role="img" aria-label="월별 조회수">{bars_svg}</svg></section>
<section class="grid2">
 <div class="panel"><h2>유입 경로</h2><div class="bars">{ref_rows}</div></div>
 <div class="panel"><h2>독자 성별·연령 <span class="muted" style="font-size:13px;font-weight:400">조회수 기준</span></h2>
  <div class="gender"><div style="width:{tot.get("m_p", 50):.0f}%;background:var(--any)">남 {tot.get("m_p", 0):.0f}</div><div style="width:{tot.get("f_p", 50):.0f}%;background:var(--now)">여 {tot.get("f_p", 0):.0f}</div></div>
  <div class="bars" style="margin-top:10px">{age_bars}</div></div>
</section>
<section class="panel"><h2>효자 글 TOP 10 <span class="muted" style="font-size:13px;font-weight:400">{e(s["month"])} 조회수</span></h2>
<div class="tablebox"><table><thead><tr><th>#</th><th>글</th><th>조회</th><th>작성일</th></tr></thead><tbody>{tp}</tbody></table></div></section>
<section class="panel"><h2>검색 유입어 TOP 15</h2>
<div class="tablebox"><table><thead><tr><th>검색어</th><th>유입</th><th>네이버 월 검색</th><th>내 글 블로그 검색 순위</th></tr></thead><tbody>{qr}</tbody></table></div>
<p class="note">유입 = {e(s["month"])} 이 검색어로 들어온 조회수 · 순위 = 지금 네이버 블로그 검색(정확도순) 100위 안 내 글 · 구글 유입은 검색어가 제공되지 않습니다.</p></section>"""

    dv = d["diversity"]
    bar = lambda items, total: "".join(
        f'<div class="bar"><span>{e(str(k))}</span><span class="track"><span class="fill" style="width:{v / total * 100:.0f}%"></span></span><span>{v}</span></div>'
        for k, v in items)
    n = len(rows) or 1
    cat_top = dv["categories"][0] if dv["categories"] else ("-", 0)
    notes = []
    if cat_top[1] / n < 0.5:
        notes.append(f"카테고리가 흩어져 있습니다 (가장 많은 '{cat_top[0]}' {cat_top[1]}/{n}개). 주제 기둥 3개 안으로 모으면 전문 채널로 보이기 쉽습니다.")
    promo = dict(dv["title_types"]).get("모집·홍보", 0)
    if promo / n >= 0.3:
        notes.append(f"모집·홍보형 제목이 {promo}/{n}개입니다. 정보·방법형 글을 섞으면 검색 유입이 늘기 쉽습니다.")
    if dv["avg_gap_days"] and dv["avg_gap_days"] > 7:
        notes.append(f"평균 발행 간격이 {dv['avg_gap_days']}일입니다. 주 1회 이상이면 꾸준함 신호가 됩니다.")
    if not notes:
        notes.append("주제와 제목 유형이 고르게 분포되어 있습니다.")

    css = S.CSS + """
.ok{color:var(--accent);font-weight:700}.low{color:var(--now);font-weight:700}.small{font-size:12.5px}
ul.tips{margin:4px 0 0;padding-left:18px;font-size:13px;color:var(--now)}
.sum{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.sum>div{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px}
.bar.wide{grid-template-columns:170px 1fr 40px}@media (max-width:480px){.bar.wide{grid-template-columns:120px 1fr 36px}}
.sum .big{font-size:24px;font-weight:700;display:block;font-variant-numeric:tabular-nums}"""
    page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(d["blog_id"])} 성적표</title><style>{css}</style></head><body><div class="wrap">
<header><div class="eyebrow">NaverBlogBuilder · 내 글 성적표 · {e(d["date"])} {e(d["time"])}</div>
<h1>{e(d["blog_id"])} 성적표</h1>
<div class="muted">{"블로그 통계(" + e(s["month"]) + ") + " if s else ""}최근 글 {len(rows)}개 분석 · 목표 키워드는 실제 검색 유입어를 우선, 없으면 제목에서 추정</div></header>
<details class="guide"><summary>📖 성적표 보는 법</summary><div class="guide-body">
<ol class="steps"><li><b>순위</b>: 추정 목표 키워드로 네이버 블로그 검색(정확도순) 했을 때 내 글의 순위. 10위 안이면 초록, 100위 밖이면 회색.</li>
<li><b>글자·사진·키워드</b>: <b>내 글 / 상위 10개 평균</b>. 평균의 80%에 못 미치면 주황색.</li>
<li><b>보완할 점</b>: 제목 아래 주황 글씨. 위에서부터 하나씩 고쳐 보세요.</li>
<li><b>목표 키워드</b>: "유입 검색어"는 블로그 통계에서 실제로 그 글로 들어온 검색어, "제목 추정"은 제목에서 자동으로 고른 것이라 실제 의도와 다를 수 있습니다.</li><li><b>효자 글·검색 유입어</b>: 네이버 블로그 통계(로그인 수집, 비공식) 지난달 기준.</li></ol></div></details>
{stat_html}
<section class="sum">
 <div><span class="big">{len(top10)}/{len(rows)}</span><span class="muted">검색 10위 안 글</span></div>
 <div><span class="big">{len(ranked)}/{len(rows)}</span><span class="muted">100위 안 글</span></div>
 <div><span class="big">{sum(1 for r in rows if r["tips"])}</span><span class="muted">보완할 점이 있는 글</span></div>
 <div><span class="big">{dv["avg_gap_days"] if dv["avg_gap_days"] is not None else "-"}일</span><span class="muted">평균 발행 간격</span></div>
</section>
<h2 style="margin:8px 0 -8px">최근 글 성적</h2>
<section class="panel"><h2 style="display:none">최근 글 성적</h2><div class="tablebox"><table>
<thead><tr><th>날짜</th><th>글 · 보완할 점</th><th>순위</th><th>글자 (내 글 / 상위)</th><th>사진</th><th>키워드</th><th>지난달 조회</th><th>공감</th></tr></thead>
<tbody>{trs}</tbody></table></div>
<p class="note">순위·상위 글: 네이버 블로그 검색 API · 월 검색: 검색광고 API · 글 목록·본문·공감 수: 공개 화면(비공식, 바뀔 수 있음) · 댓글 수는 가져올 수 없음</p></section>
<section class="panel"><h2>다양성</h2>
<ul class="reasons">{"".join(f"<li>{e(x)}</li>" for x in notes)}</ul>
<div class="grid2" style="margin-top:12px">
 <div><h3 class="subh">카테고리</h3><div class="bars">{bar(dv["categories"], n)}</div></div>
 <div><h3 class="subh">제목 유형</h3><div class="bars">{bar([x for x in dv["title_types"] if x[1]], n)}</div></div>
</div>
<h3 class="subh">목표 키워드 분포</h3><div class="cochips">{"".join(f'<span class="cochip"><b>{e(k)}</b> <span class="muted">{v}개</span></span>' for k, v in dv["keywords"])}</div>
</section></div></body></html>"""
    out = os.path.join(K.ROOT, "docs", "90.reference", "99.private", "블로그통계", f"{d['blog_id']}_성적표_{d['date'].replace('-', '')}.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blog_id")
    ap.add_argument("--limit", type=int, default=10)
    a = ap.parse_args()
    d = build(a.blog_id, a.limit)
    data = os.path.join(K.ROOT, "docs", "20.working", "21.scraped", a.blog_id, f"{a.blog_id}_성적표_{d['date'].replace('-', '')}.json")
    os.makedirs(os.path.dirname(data), exist_ok=True)
    with open(data, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    out = render(d)
    for r in d["posts"]:
        print(f"- {r['date']} [{r['rank'] or '100+'}] {r['title'][:36]} | kw={r['keyword']}({r['volume']}) | "
              f"{r['chars']}자/{r['top']['avg_chars']} 사진{r['photos']}/{r['top']['avg_photos']} 공감{r['sympathy']}")
    print("다양성:", d["diversity"]["categories"], d["diversity"]["title_types"])
    print("화면:", os.path.relpath(out, K.ROOT))


if __name__ == "__main__":
    main()
