"""
keyword 스킬용: 네이버 API 호출 (IO 전용)

- 검색광고 키워드 도구 API (api.searchad.naver.com/keywordstool) → 월간 검색량·연관 키워드·경쟁도
- 네이버 검색 API → 블로그 문서수
    NAVER API HUB (naverapihub.apigw.ntruss.com/search/v1/blog) 우선,
    없으면 구 개발자센터 (openapi.naver.com/v1/search/blog — 신규발급 2026-07-31 종료, 호출 2027-06-30 종료)
- golden: 위 둘을 합쳐 경쟁강도(문서수/월간검색량) 계산

해석·콘텐츠 추천은 LLM이 담당한다.

사용법:
    python -X utf8 keyword_cli.py config
    python -X utf8 keyword_cli.py searchad "키워드1,키워드2" [--limit 30] [--json]
    python -X utf8 keyword_cli.py blogcount "키워드1,키워드2"
    python -X utf8 keyword_cli.py golden "키워드1,키워드2" [--limit 20] [--json]

설정: config/keyword_config.json
    NAVER_APIHUB_CLIENT_ID / NAVER_APIHUB_CLIENT_SECRET  (console.ncloud.com → NAVER API HUB → Application → 인증 정보)
    NAVER_BLOG_CLIENT_ID / NAVER_BLOG_CLIENT_SECRET   (레거시: developers.naver.com — 검색 API)
    NAVER_AD_API_KEY / NAVER_AD_SECRET_KEY / NAVER_AD_CUSTOMER_ID   (searchad.naver.com → 도구 → API 사용 관리)
"""

import os
import sys
import json
import time
import hmac
import base64
import hashlib
import argparse
import urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
CFG = os.path.join(ROOT, "config", "keyword_config.json")

AD_BASE = "https://api.searchad.naver.com"
PLACEHOLDER_PREFIX = "YOUR_"


CFG_LOCAL = os.path.join(ROOT, "config", "keyword_config.local.json")  # 실제 키 (gitignore)
ENV_KEYS = ("NAVER_APIHUB_CLIENT_ID", "NAVER_APIHUB_CLIENT_SECRET",
            "NAVER_BLOG_CLIENT_ID", "NAVER_BLOG_CLIENT_SECRET",
            "NAVER_AD_API_KEY", "NAVER_AD_SECRET_KEY", "NAVER_AD_CUSTOMER_ID")

APIHUB_BASE = "https://naverapihub.apigw.ntruss.com"


def search_endpoint(kind="blog"):
    """검색 API 엔드포인트+헤더. NAVER API HUB 키 우선, 없으면 구 개발자센터 키(2027-06-30 종료)."""
    c = read_cfg()
    hid, hsec = c.get("NAVER_APIHUB_CLIENT_ID"), c.get("NAVER_APIHUB_CLIENT_SECRET")
    if _ok(hid) and _ok(hsec):
        return (f"{APIHUB_BASE}/search/v1/{kind}",
                {"X-NCP-APIGW-API-KEY-ID": hid, "X-NCP-APIGW-API-KEY": hsec}, "API HUB")
    cid, sec = c.get("NAVER_BLOG_CLIENT_ID"), c.get("NAVER_BLOG_CLIENT_SECRET")
    if _ok(cid) and _ok(sec):
        return (f"https://openapi.naver.com/v1/search/{kind}",
                {"X-Naver-Client-Id": cid, "X-Naver-Client-Secret": sec}, "개발자센터(레거시)")
    return None


def read_cfg():
    """우선순위: 환경변수 > keyword_config.local.json > keyword_config.json(템플릿)"""
    cfg = {}
    for path in (CFG, CFG_LOCAL):
        if os.path.exists(path):
            with open(path, encoding="utf-8-sig") as f:
                cfg.update(json.load(f))
    for k in ENV_KEYS:
        if os.environ.get(k):
            cfg[k] = os.environ[k]
    return cfg


def _ok(v):
    return bool(v) and not str(v).startswith(PLACEHOLDER_PREFIX)


def _requests():
    try:
        import requests
        return requests
    except ImportError:
        sys.exit("requests 미설치 — pip install -r .claude/skills/setup-env/requirements.txt")


def _split(s):
    return [k.strip() for k in s.split(",") if k.strip()]


def _num(v):
    """검색광고 API는 10 미만이면 '< 10' 문자열을 준다 → 5로 근사."""
    if isinstance(v, (int, float)):
        return v
    s = str(v).replace(",", "").strip()
    if s.startswith("<"):
        return 5
    try:
        return float(s)
    except ValueError:
        return 0


# ---------------------------------------------------------------- 검색광고
def searchad(keywords, extra=None):
    """extra: 키워드 도구의 다른 조회 기준 (month=1~12, event=시즌테마ID, biztpId=업종ID)"""
    c = read_cfg()
    key, sec, cust = c.get("NAVER_AD_API_KEY"), c.get("NAVER_AD_SECRET_KEY"), c.get("NAVER_AD_CUSTOMER_ID")
    if not (_ok(key) and _ok(sec) and _ok(cust)):
        sys.exit("검색광고 API 키 미설정 — config/keyword_config.json의 NAVER_AD_* 3개를 채우세요.")
    requests = _requests()

    uri = "/keywordstool"
    ts = str(int(time.time() * 1000))
    sig = base64.b64encode(
        hmac.new(sec.encode(), f"{ts}.GET.{uri}".encode(), hashlib.sha256).digest()
    ).decode()
    headers = {"X-Timestamp": ts, "X-API-KEY": key, "X-Customer": str(cust), "X-Signature": sig}
    # hintKeywords: 최대 5개, 공백 불가
    params = {"showDetail": 1}
    hints = ",".join(k.replace(" ", "") for k in (keywords or [])[:5])
    if hints:
        params["hintKeywords"] = hints
    params.update(extra or {})
    try:
        r = requests.get(AD_BASE + uri, params=params, headers=headers, timeout=15)
    except Exception as e:
        sys.exit(f"검색광고 API 호출 실패: {e}")
    if r.status_code != 200:
        sys.exit(f"검색광고 API 오류 {r.status_code}: {r.text[:300]}")

    rows = []
    for it in r.json().get("keywordList", []):
        pc, mo = _num(it.get("monthlyPcQcCnt")), _num(it.get("monthlyMobileQcCnt"))
        rows.append({
            "keyword": it.get("relKeyword"),
            "pc": pc, "mobile": mo, "total": pc + mo,
            "pc_raw": it.get("monthlyPcQcCnt"), "mobile_raw": it.get("monthlyMobileQcCnt"),
            "comp": it.get("compIdx"),
            "ad_depth": it.get("plAvgDepth"),
            "clk_pc": _num(it.get("monthlyAvePcClkCnt")), "clk_mo": _num(it.get("monthlyAveMobileClkCnt")),
            "ctr_pc": _num(it.get("monthlyAvePcCtr")), "ctr_mo": _num(it.get("monthlyAveMobileCtr")),
        })
    return rows


# ---------------------------------------------------------------- 검색 API
def blogcount(keyword):
    ep = search_endpoint("blog")
    if not ep:
        return None
    url, headers, _ = ep
    requests = _requests()
    try:
        r = requests.get(url, params={"query": keyword, "display": 1},
                         headers=headers, timeout=10)
        r.raise_for_status()
        return r.json().get("total", 0)
    except Exception as e:
        print(f"[경고] 블로그 문서수 조회 실패({keyword}): {e}", file=sys.stderr)
        return None


def judge(total, docs):
    if total < 500:
        return "❌ 수요없음"
    if docs is None:
        return "-"
    ratio = docs / total if total else float("inf")
    if ratio < 0.5:
        return "⭐⭐⭐ 골든"
    if ratio < 1.0:
        return "⭐⭐ 좋음"
    if ratio <= 3.0:
        return "⭐ 진입가능"
    return "🔴 레드오션"


# ---------------------------------------------------------------- commands
def cmd_config():
    c = read_cfg()
    ep = search_endpoint("blog")
    ad = all(_ok(c.get(k)) for k in ("NAVER_AD_API_KEY", "NAVER_AD_SECRET_KEY", "NAVER_AD_CUSTOMER_ID"))
    print(f"네이버 검색 API (문서수):        {'설정됨 — ' + ep[2] if ep else '미설정'}")
    print(f"네이버 검색광고 API (검색량):    {'설정됨' if ad else '미설정'}")


def cmd_searchad(args):
    kws = _split(args.keywords)
    rows = sorted(searchad(kws), key=lambda x: -x["total"])[: args.limit]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2)); return
    print(f"## 검색광고 키워드 도구: {', '.join(kws[:5])}\n")
    print("| # | 키워드 | PC | 모바일 | 합계 | 경쟁도 |")
    print("|---|--------|----|--------|------|--------|")
    for i, x in enumerate(rows, 1):
        print(f"| {i} | {x['keyword']} | {x['pc_raw']} | {x['mobile_raw']} | {int(x['total']):,} | {x['comp']} |")


def cmd_blogcount(args):
    for k in _split(args.keywords):
        n = blogcount(k)
        print(f"- {k}: {'미설정/실패' if n is None else f'{n:,}건'}")


def cmd_golden(args):
    kws = _split(args.keywords)
    all_rows = searchad(kws)
    rows = sorted(all_rows, key=lambda x: -x["total"])[: args.limit]
    # 입력 키워드는 상위에 없더라도 반드시 포함
    seeds = {k.replace(" ", "") for k in kws}
    seen = {r["keyword"] for r in rows}
    for r in all_rows:
        if r["keyword"] in seeds and r["keyword"] not in seen:
            rows.insert(0, r)
    for r in rows:
        r["docs"] = blogcount(r["keyword"])
        r["ratio"] = round(r["docs"] / r["total"], 2) if r["docs"] is not None and r["total"] else None
        r["verdict"] = judge(r["total"], r["docs"])
        time.sleep(0.1)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2)); return
    print(f"## 골든키워드 판정: {', '.join(kws[:5])}\n")
    print("| 키워드 | 월간검색량 | 블로그 문서수 | 경쟁강도 | 광고경쟁 | 판정 |")
    print("|--------|-----------|--------------|----------|----------|------|")
    for r in rows:
        docs = "-" if r["docs"] is None else f"{r['docs']:,}"
        ratio = "-" if r["ratio"] is None else r["ratio"]
        print(f"| {r['keyword']} | {int(r['total']):,} | {docs} | {ratio} | {r['comp']} | {r['verdict']} |")


# ---------------------------------------------------------------- report (키워드 종합 리포트)
def _search(kind, params):
    ep = search_endpoint(kind)
    if not ep:
        return None
    url, headers, _ = ep
    r = _requests().get(url, params=params, headers=headers, timeout=10)
    r.raise_for_status()
    return r.json()


def recent_posts(keyword, days=30):
    """최신순 블로그 검색으로 최근 N일 발행량 집계. API 상한(start<=1000) 때문에 최대 약 1,100건."""
    from datetime import datetime, timedelta
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y%m%d")
    n, oldest = 0, None
    for start in range(1, 1001, 100):
        data = _search("blog", {"query": keyword, "display": 100, "start": start, "sort": "date"})
        items = (data or {}).get("items", [])
        if not items:
            return n, None
        for it in items:
            if it.get("postdate", "") >= cutoff:
                n += 1
                oldest = it.get("postdate")
            else:
                return n, None
        time.sleep(0.1)
    return n, oldest  # oldest가 있으면 상한 도달: n건이 oldest~오늘 사이에 발행됨


def datalab_daily(keyword, days=395):
    """API HUB 데이터랩 일별 지수 (trend_cli와 같은 키 사용)."""
    from datetime import datetime, timedelta
    c = read_cfg()
    hid, hsec = c.get("NAVER_APIHUB_CLIENT_ID"), c.get("NAVER_APIHUB_CLIENT_SECRET")
    if not (_ok(hid) and _ok(hsec)):
        return None
    end = datetime.now() - timedelta(days=1)
    body = {"startDate": (end - timedelta(days=days)).strftime("%Y-%m-%d"),
            "endDate": end.strftime("%Y-%m-%d"), "timeUnit": "date",
            "keywordGroups": [{"groupName": keyword, "keywords": [keyword]}]}
    r = _requests().post(f"{APIHUB_BASE}/search-trend/v1/search", json=body, timeout=15,
                         headers={"X-NCP-APIGW-API-KEY-ID": hid, "X-NCP-APIGW-API-KEY": hsec,
                                  "Content-Type": "application/json"})
    r.raise_for_status()
    res = r.json().get("results", [])
    return res[0].get("data", []) if res else []


def cmd_report(args):
    from datetime import datetime, timedelta
    from collections import OrderedDict
    kw = args.keyword.strip()
    hint = kw.replace(" ", "")
    rows = searchad([kw])
    main_row = next((r for r in rows if r["keyword"] == hint), None)
    total = main_row["total"] if main_row else 0

    docs = blogcount(kw)
    recent, capped = recent_posts(kw)
    daily = datalab_daily(kw) or []

    # 월별 추정: 최근 30일 지수 합을 검색광고 월간검색량에 맞춰 환산
    monthly = OrderedDict()
    cutoff = (datetime.now() - timedelta(days=31)).strftime("%Y-%m-%d")
    s30 = sum(p["ratio"] for p in daily if p["period"] >= cutoff)
    # 데이터랩은 지수 0인 날을 생략하므로 최근 13개월을 0으로 먼저 채운다
    d = datetime.now().replace(day=1)
    for _ in range(13):
        monthly[d.strftime("%Y-%m")] = 0.0
        d = (d - timedelta(days=1)).replace(day=1)
    monthly = OrderedDict(sorted(monthly.items()))
    for p in daily:
        if p["period"][:7] in monthly:
            monthly[p["period"][:7]] += p["ratio"]
    est = OrderedDict((m, int(v / s30 * total)) if s30 else (m, None) for m, v in monthly.items())

    top = (_search("blog", {"query": kw, "display": 10, "sort": "sim"}) or {}).get("items", [])
    related = sorted([r for r in rows if r["keyword"] != hint], key=lambda x: -x["total"])[: args.related]

    import re
    strip = lambda s: re.sub(r"<[^>]+>", "", s or "")
    sat = round(recent / total * 100, 1) if total and recent is not None else None

    print(f"# 키워드 리포트: {kw}  ({datetime.now():%Y-%m-%d})\n")
    print("## 1. 검색량 (검색광고 API, 최근 30일)")
    if main_row:
        r = main_row
        print(f"- PC {r['pc_raw']} / 모바일 {r['mobile_raw']} / **합계 {int(total):,}**  · 광고경쟁 {r['comp']} · 노출광고 {r['ad_depth']}개")
        clk = r["clk_pc"] + r["clk_mo"]
        ctr = (clk / total * 100) if total else 0
        kind = "정보성(블로그 유리)" if ctr < 1 else "혼합" if ctr < 3 else "상업성(광고 클릭 多)"
        print(f"- 월평균 광고클릭 PC {r['clk_pc']:g} / 모바일 {r['clk_mo']:g} · 클릭률 PC {r['ctr_pc']:g}% / 모바일 {r['ctr_mo']:g}%"
              f" → 검색 대비 광고클릭 {ctr:.1f}% : {kind}")
    else:
        print("- 검색광고 DB에 없는 키워드 (검색량 매우 적음)")
    print("\n## 2. 발행량 (API HUB 블로그 검색)")
    print(f"- 누적 블로그 문서: {docs:,}건" if docs is not None else "- 누적: 조회 실패")
    if capped:
        span = (datetime.now() - datetime.strptime(capped, "%Y%m%d")).days + 1
        print(f"- 최근 발행: {recent:,}건이 최근 {span}일 사이({capped}~) — API 상한, 30일 기준이면 더 많음")
    else:
        print(f"- 최근 30일 발행: {recent:,}건")
    if sat is not None:
        lvl = "낮음(기회)" if sat < 30 else "보통" if sat < 100 else "높음(포화)"
        print(f"- 콘텐츠 포화도(최근30일 발행 ÷ 월검색량): {sat}%{' 이상' if capped else ''} → {lvl}")
    print("\n## 3. 월별 검색량 추정 (데이터랩 지수 × 월간검색량)")
    if est and s30:
        print("| 월 | 추정 검색량 |\n|----|-----------|")
        for m, v in est.items():
            print(f"| {m} | {v:,} |")
        print("(첫·마지막 달은 일부 기간만 포함)")
    else:
        print("- 데이터랩 데이터 없음 (검색량이 너무 적거나 키 미설정)")
    print("\n## 4. 연관 키워드 (검색광고)")
    print("| 키워드 | 월검색량 | 경쟁 |\n|--------|---------|------|")
    for r in related:
        print(f"| {r['keyword']} | {int(r['total']):,} | {r['comp']} |")
    print("\n## 5. 블로그 상위 노출 (정확도순 10)")
    for i, it in enumerate(top, 1):
        print(f"{i}. {strip(it.get('title'))} — {it.get('bloggername')} ({it.get('postdate')})")


# 시즌 테마 ID — 2026-11-23 실측 탐색 결과에서 상위 키워드로 추정한 이름 (공식 명칭 아님)
SEASON_THEMES = {
    3: "가전(가습기·냉장고)", 5: "장마·우천", 6: "난방용품", 7: "방역·해충", 8: "냉방가전",
    10: "키즈·육아", 12: "자동차·보험", 14: "시험·자격증", 16: "뜨개·공예", 17: "낚시·섬여행",
    18: "꽃·선물", 20: "공연·문화", 22: "겨울침구·매트", 23: "겨울패션·방한", 26: "건강·검진",
    29: "야구", 30: "등산·산행",
}


def cmd_season(args):
    if args.themes:
        print("| ID | 추정 테마 (실측 상위 키워드 기준) |\n|----|------|")
        for k_, v in SEASON_THEMES.items():
            print(f"| {k_} | {v} |")
        return
    extra = {}
    if args.month:
        extra["month"] = args.month
    if args.theme:
        extra["event"] = args.theme
    if not extra:
        sys.exit("--month 1~12 또는 --theme ID 중 하나는 필요합니다. (--themes로 ID 목록)")
    rows = searchad(_split(args.hint) if args.hint else [], extra)
    rows = sorted(rows, key=lambda x: -x["total"])[: args.limit]
    label = " / ".join(filter(None, [f"{args.month}월" if args.month else "",
                                     f"테마 {args.theme}({SEASON_THEMES.get(args.theme, '?')})" if args.theme else ""]))
    print(f"## 시즌 키워드: {label}\n")
    print("| # | 키워드 | 월검색량 | 광고클릭 | 경쟁 |\n|---|--------|---------|---------|------|")
    for i, x in enumerate(rows, 1):
        print(f"| {i} | {x['keyword']} | {int(x['total']):,} | {int(x['clk_pc'] + x['clk_mo']):,} | {x['comp']} |")


def main():
    ap = argparse.ArgumentParser(description="keyword 네이버 API (IO 전용)")
    pp = argparse.ArgumentParser(add_help=False)
    pp.add_argument("--persona", default=None, help="저장·화면 폴더 페르소나 (기본: 활성 페르소나, 없으면 '공통')")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("config")
    for name, lim in (("searchad", 30), ("golden", 20)):
        sp = sub.add_parser(name)
        sp.add_argument("keywords")
        sp.add_argument("--limit", type=int, default=lim)
        sp.add_argument("--json", action="store_true")
    sp = sub.add_parser("blogcount")
    sp.add_argument("keywords")
    sp = sub.add_parser("report")
    sp.add_argument("keyword")
    sp.add_argument("--related", type=int, default=10)
    sp = sub.add_parser("season")
    sp.add_argument("--month", type=int, choices=range(1, 13))
    sp.add_argument("--theme", type=int)
    sp.add_argument("--hint", default="")
    sp.add_argument("--limit", type=int, default=30)
    sp.add_argument("--themes", action="store_true", help="테마 ID 목록")
    sp = sub.add_parser("track", parents=[pp], help="분석 결과를 누적 저장하고 키워드목록·상세 HTML 갱신")
    sp.add_argument("keywords", help="쉼표로 여러 개")
    sp = sub.add_parser("plan", parents=[pp], help="글 계획(제목+일정) 관리")
    sp.add_argument("action", choices=["add", "done", "list"])
    sp.add_argument("--title", default="")
    sp.add_argument("--keyword", default="")
    sp.add_argument("--start", default="", help="YYYY-MM-DD")
    sp.add_argument("--end", default="", help="YYYY-MM-DD")
    sub.add_parser("index", parents=[pp], help="키워드목록.html 다시 만들기")
    sp = sub.add_parser("yt", parents=[pp], help="저장된 키워드에 유튜브 상위 10개 영상 분석 추가")
    sp.add_argument("keywords")
    sp = sub.add_parser("expand", parents=[pp], help="유튜브 제목·태그·댓글 → 네이버 검색량 검증 → 확장 키워드·소제목·FAQ")
    sp.add_argument("keywords")
    sp = sub.add_parser("cafe", parents=[pp], help="저장된 키워드에 네이버 카페 데이터를 붙임")
    sp.add_argument("keywords")
    sp = sub.add_parser("kin", parents=[pp], help="저장된 키워드에 지식iN 질문을 붙임")
    sp.add_argument("keywords")
    sp = sub.add_parser("cand", parents=[pp], help="후보함: pick(상세 화면에서 체크한 것 담기) / add \"a,b\" / remove \"a,b\" / list")
    sp.add_argument("action", choices=["pick", "add", "remove", "list"])
    sp.add_argument("words", nargs="?", default="")
    sub.add_parser("todo", parents=[pp], help="오늘 할 일(순위 재기·다시 조사·다시 쓸지)과 만드는 과정 글감")
    sp = sub.add_parser("home", parents=[pp], help="저장된 키워드에 최신 홈판 기록(home_look.py)을 다시 붙임")
    sp.add_argument("keywords")
    sp = sub.add_parser("advise", parents=[pp], help="최종 추천(적합도·결론·추천 제목 5종) 붙이기 — JSON 파일 {키워드: advice}")
    sp.add_argument("json_file")
    args = ap.parse_args()
    if getattr(args, "persona", None) is not None or args.cmd in ("track", "plan", "index", "yt", "expand", "advise", "home", "todo", "cand", "cafe", "kin"):
        import keyword_store as S
        S.use_persona(getattr(args, "persona", None))
    if args.cmd == "cafe":
        import keyword_store as S
        import cafe_data
        for kw in _split(args.keywords):
            c = cafe_data.pack(kw)
            S._patch(kw, cafe=c)
            print(f"- {kw}: 카페 최신 {c['n_recent']}(질문 {c['n_recent_q']}) · 물어본 것 {c['n_asked']}")
        return
    if args.cmd == "kin":
        import keyword_store as S
        import kin_data
        for kw in _split(args.keywords):
            k = kin_data.pack(kw)
            S._patch(kw, kin=k)
            print(f"- {kw}: 지식iN 질문 {k['n']} (낱말 모두 {k['n_all']}, 6개월 안 {k['n_recent']})")
        return
    if args.cmd == "cand":
        import keyword_store as S
        import keyword_manage as M
        known = {r["keyword"] for r, _ in S.load_records()}
        if args.action in ("pick", "add"):
            words, src = _split(args.words), "직접"
            if args.action == "pick":
                p = os.path.join(ROOT, "docs", "20.working", "22.state", ".cand_pick.json")  # 글쓰기 선택(.keyword_pick.json)을 덮지 않는다
                with open(p, encoding="utf-8-sig") as f:
                    d = json.load(f)
                words, src = d.get("words", []) + d.get("angles", []), f"{d['keyword']} 화면에서"
                if not words:
                    sys.exit("체크한 낱말이 없습니다")
            added, skip = M.cand_add(S.PERSONA, words, src, known)
            for c in added:
                print(f"- 담음: {c['keyword']} (월 {M.vol_text(c['volume'])})")
            for w, why in skip:
                print(f"- 건너뜀: {w} — {why}")
        elif args.action == "remove":
            print(f"후보에서 뺀 것 {M.cand_remove(S.PERSONA, _split(args.words))}개")
        for c in M.candidates(S.PERSONA, known):
            print(f"  후보: {c['keyword']} · 월 {M.vol_text(c['volume'])} · {c['src']} · {c['added']}")
        S.rebuild_all()
        return
    if args.cmd == "todo":
        import keyword_store as S
        import keyword_manage as M
        seen = {}
        for r, _ in S.load_records():
            seen.setdefault(r["keyword"], r)
        td = M.todos(list(seen.values()), M.tracks(S.PERSONA), S.big_change)
        print(f"오늘 할 일 {len(td)}개")
        for _, kind, what, why, kw in td:
            print(f"- [{kind}] {what} — {why}")
        for m in M.materials():
            print(f"  글감: {m['date']} {m['title']} (막힌 이야기 {m['trouble']})")
        return
    if args.cmd == "home":
        import keyword_store as S
        for kw in _split(args.keywords):
            h = S.add_home(kw)
            print(f"- {kw}: " + ("홈판 기록 없음 — home_look.py 먼저" if not h else f"홈판 {h['at']} · 그대로 {h['levels'][0]} · 낱말 모두 {h['levels'][1]} · 이어지는 말 {h['levels'][2]} · 우리 분야 {len(h['topic'])} · 낱말 {[(w['word'], w['volume']) for w in h['words'][:6]]}"))
        S.render_index()
        return
    if args.cmd == "expand":
        import keyword_store as S
        for kw in _split(args.keywords):
            x = S.add_expansion(kw)
            print(f"- {kw}: 확장 키워드 {[(k['word'], int(k['volume'])) for k in x['keywords'][:6]]}")
            print(f"    소제목 재료 {[a['word'] for a in x['angles'][:8]]}")
            print(f"    유튜브 질문 {len(x['faq_youtube'])}개 · 카페 질문 {len(x['faq_naver'])}개")
        return
    if args.cmd == "yt":
        import keyword_store as S
        for kw in _split(args.keywords):
            y = S.add_youtube(kw)
            print(f"- {kw}: 영상 {len(y['videos'])}개 · 최근30일 업로드 {y['recent_30d_uploads']} · "
                  f"조회수 중앙값 {y['median_views']} · 쇼츠 {y['shorts_ratio']}%")
        return
    if args.cmd == "advise":
        import keyword_store as S
        with open(args.json_file, encoding="utf-8-sig") as f:
            data = json.load(f)
        for kw, adv in data.items():
            print(f"- {kw}: {S.set_advice(kw, adv)}")
        S.render_index()
        return
    if args.cmd in ("track", "plan", "index"):
        import keyword_store as S
        if args.cmd == "track":
            for kw in _split(args.keywords):
                rec, fn = S.track(kw)
                print(f"- {rec['date']} {kw}: {rec['summary']}")
                p, ch = S.changes(rec)
                if p:
                    print(f"  지난 조사({p['date']})와 비교: " + " · ".join(f"{n} {a} → {b}" for n, a, b, t, _ in ch if t != "그대로"))
                    new, gone, stay = S.top_moves(rec, p)
                    print(f"  상위 10개: {stay}개 그대로, {len(new)}개 새로 들어옴")
                if (rec.get("advice") or {}).get("carried"):
                    print("  추천은 지난 조사 것 — 새 데이터로 다시 쓰기(advise)")
                print(f"  상세: {os.path.relpath(os.path.join(S.DETAIL_DIR, fn + '.html'), ROOT)}")
            print(f"페르소나: {S.PERSONA}")
            print(f"목록: {os.path.relpath(os.path.join(S.OUT_DIR, '키워드목록.html'), ROOT)}")
        elif args.cmd == "plan":
            if args.action == "add":
                if not (args.title and args.start):
                    sys.exit("--title 과 --start 는 필수")
                S.plan_add(args.title, args.keyword, args.start, args.end, S.PERSONA)
            elif args.action == "done":
                S.plan_done(args.title)
            for i in sorted([x for x in S.load_plan() if (x.get("persona") or S.DEFAULT_PERSONA) == S.PERSONA], key=lambda x: x["start"]):
                print(f"- [{i['status']}] {i['start']}~{i['end']} {i['title']} ({i['keyword']})")
            S.render_index()
        else:
            S.rebuild_all()
            print("페르소나별 키워드목록.html + 상세/ 갱신:", ", ".join(S.all_personas()))
        return
    {"config": lambda: cmd_config(), "searchad": lambda: cmd_searchad(args),
     "blogcount": lambda: cmd_blogcount(args), "golden": lambda: cmd_golden(args),
     "report": lambda: cmd_report(args), "season": lambda: cmd_season(args)}[args.cmd]()


if __name__ == "__main__":
    main()
