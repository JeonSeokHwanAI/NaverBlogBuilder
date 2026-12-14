"""
키워드 추적(누적) — 검색할 때마다 분석 데이터를 저장하고, 목록(index)·상세 HTML을 갱신한다.

페르소나별로 분리한다 (활성 페르소나, 없으면 '공통'. --persona 로 지정 가능):
데이터: docs/20.working/21.scraped/keywords/{페르소나}/{YYYYMMDD}_{키워드}.json   (중간 데이터, 누적)
화면:   docs/30.output/33.reports/keywords/{페르소나}/키워드목록.html            (목록)
        docs/30.output/33.reports/keywords/{페르소나}/상세/{YYYYMMDD}_{키워드}.html (상세)
        docs/30.output/33.reports/keywords/키워드목록.html                        (페르소나 고르기)

판정은 규칙 기반(결정적). '왜/글 방향' 같은 해석은 스킬(LLM)이 notes 필드에 추가할 수 있다.
"""
import os
import re
import sys
import json
import time
import html as H
from datetime import datetime, timedelta
from collections import defaultdict

import keyword_cli as K
import home_data
import keyword_manage as M
import cafe_data
import kin_data
import title_check
import title_sim

ROOT = K.ROOT
BASE_DATA = os.path.join(ROOT, "docs", "20.working", "21.scraped", "keywords")
BASE_OUT = os.path.join(ROOT, "docs", "30.output", "33.reports", "keywords")
REPORTS_DIR = os.path.join(ROOT, "docs", "30.output", "33.reports")
STATE = os.path.join(ROOT, "docs", "20.working", "22.state")
DEFAULT_PERSONA = "공통"


def active_persona():
    ap = os.path.join(STATE, ".active_persona.json")
    if os.path.exists(ap):
        with open(ap, encoding="utf-8-sig") as f:
            return json.load(f).get("active") or DEFAULT_PERSONA
    return DEFAULT_PERSONA


def _folder(name):
    return re.sub(r'[\/:*?"<>|]', "_", (name or DEFAULT_PERSONA).strip()) or DEFAULT_PERSONA


def use_persona(name=None):
    """이후 저장·화면 경로를 이 페르소나 폴더로 바꾼다."""
    global PERSONA, DATA_DIR, OUT_DIR, DETAIL_DIR
    PERSONA = name or active_persona()
    DATA_DIR = os.path.join(BASE_DATA, _folder(PERSONA))
    OUT_DIR = os.path.join(BASE_OUT, _folder(PERSONA))
    DETAIL_DIR = os.path.join(OUT_DIR, "상세")  # 키워드별 상세 페이지 (목록과 분리)


def all_personas():
    if not os.path.isdir(BASE_DATA):
        return []
    return sorted(d for d in os.listdir(BASE_DATA) if os.path.isdir(os.path.join(BASE_DATA, d)))


use_persona()

ANCHORS = ["날씨", "뉴스", "유튜브"]
AGES = {"2": "13-18", "3": "19-24", "4": "25-29", "5": "30-34", "6": "35-39",
        "7": "40-44", "8": "45-49", "9": "50-54", "10": "55-59"}


# ------------------------------------------------------------------ 수집
def _datalab(body):
    c = K.read_cfg()
    r = K._requests().post(f"{K.APIHUB_BASE}/search-trend/v1/search", json=body, timeout=15,
                           headers={"X-NCP-APIGW-API-KEY-ID": c["NAVER_APIHUB_CLIENT_ID"],
                                    "X-NCP-APIGW-API-KEY": c["NAVER_APIHUB_CLIENT_SECRET"],
                                    "Content-Type": "application/json"})
    r.raise_for_status()
    time.sleep(0.12)
    return r.json().get("results", [])


def monthly_3y(kw):
    now = datetime.now()
    start = now.replace(year=now.year - 3, day=1)
    res = _datalab({"startDate": start.strftime("%Y-%m-%d"),
                    "endDate": (now - timedelta(days=1)).strftime("%Y-%m-%d"), "timeUnit": "month",
                    "keywordGroups": [{"groupName": kw, "keywords": [kw]}]})
    got = {p["period"][:7]: p["ratio"] for p in (res[0]["data"] if res else [])}
    out, d = [], start
    while d <= now:
        m = d.strftime("%Y-%m")
        out.append([m, round(got.get(m, 0.0), 1)])
        d = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    return out


def _rel(kw, flt, recent=False):
    """recent=True: 최신성 키워드 — 최근 45일만 본다(급등 전 1년치는 잡음)."""
    if recent:
        end = datetime.now() - timedelta(days=1)
        start, unit = end - timedelta(days=45), "date"
    else:
        end = datetime.now().replace(day=1) - timedelta(days=1)
        start, unit = end.replace(year=end.year - 1) + timedelta(days=1), "month"
    res = _datalab({"startDate": start.strftime("%Y-%m-%d"), "endDate": end.strftime("%Y-%m-%d"),
                    "timeUnit": unit, **flt,
                    "keywordGroups": [{"groupName": kw, "keywords": [kw]}] +
                                     [{"groupName": a, "keywords": [a]} for a in ANCHORS]})
    s = {r["title"]: sum(p["ratio"] for p in r["data"]) for r in res}
    b = sum(s.get(a, 0) for a in ANCHORS)
    return s.get(kw, 0) / b if b else 0


def target(kw, recent=False):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        fg = {x: ex.submit(_rel, kw, {"gender": x}, recent) for x in ("f", "m")}
        fa = {lab: ex.submit(_rel, kw, {"ages": [code]}, recent) for code, lab in AGES.items()}
    g = {k: v.result() for k, v in fg.items()}
    tot = sum(g.values())
    a = {k: v.result() for k, v in fa.items()}
    mean = sum(a.values()) / len(a) if a else 0
    if not tot or not mean:
        return None
    return {"female": round(g["f"] / tot * 100), "male": round(g["m"] / tot * 100),
            "ages": {lab: round(v / mean, 2) for lab, v in a.items()}}


# ------------------------------------------------------------------ 판정 (규칙 기반)
def classify(kw, months, total):
    now = datetime.now()
    cur = now.strftime("%Y-%m")
    full = [(m, v) for m, v in months if m != cur]
    vals = [v for _, v in full]
    mean = sum(vals) / len(vals) if vals else 0
    reasons = []

    # 최신성: 과거엔 거의 없다가 최근 3개월에 급등, 또는 키워드에 연도
    # 이번 달(진행 중)까지 포함해 '최근 3개월' 급등을 본다 — 이번 달에 터진 이슈를 놓치지 않도록
    allv = [v for _, v in months]
    prev, recent = allv[:-3], allv[-3:]
    prev_mean = sum(prev) / len(prev) if prev else 0
    year_kw = re.search(r"20\d\d", kw)
    is_new = (prev_mean < 5 and max(recent or [0]) >= 30)

    # 시즌성: 달력 월별 평균 프로파일 + 해마다 피크 월 일치 여부
    prof = defaultdict(list)
    for m, v in full:
        prof[int(m[5:])].append(v)
    profile = {mm: sum(v) / len(v) for mm, v in prof.items()}
    pmean = sum(profile.values()) / len(profile) if profile else 0
    peak_m = max(profile, key=profile.get) if profile else None
    strength = (profile[peak_m] / pmean) if pmean else 0
    yearly_peaks = []
    for y in sorted({m[:4] for m, _ in full}):
        ys = [(int(m[5:]), v) for m, v in full if m[:4] == y]
        if len(ys) == 12 and max(v for _, v in ys) > 0:
            yearly_peaks.append(max(ys, key=lambda t: t[1])[0])
    consistent = len(yearly_peaks) >= 2 and all(min(abs(p - peak_m), 12 - abs(p - peak_m)) <= 1 for p in yearly_peaks)
    is_season = strength >= 1.6 and consistent

    if is_new or year_kw:
        kind = "최신성"
        if year_kw:
            reasons.append(f"키워드에 연도({year_kw.group(0)})가 있어 해가 바뀌면 수요가 사라짐")
        if is_new:
            reasons.append("이전 기간엔 검색이 거의 없다가 최근 3개월에 급등")
    elif is_season:
        kind = "시즌형"
        reasons.append(f"해마다 {peak_m}월 전후로 피크 (피크/평균 {strength:.1f}배, 연도별 피크 월 {yearly_peaks})")
    else:
        kind = "상시형"
        reasons.append(f"월별 변동이 크지 않음 (피크/평균 {strength:.1f}배)")

    # 추세 (최근 12개월 vs 그 이전 12개월)
    if len(vals) >= 24 and sum(vals[-24:-12]) > 0:
        chg = sum(vals[-12:]) / sum(vals[-24:-12]) - 1
        trend = "상승" if chg > .3 else "하락" if chg < -.3 else "유지"
        reasons.append(f"최근 1년 검색 {'+' if chg >= 0 else ''}{chg * 100:.0f}% ({trend})")
    else:
        trend = "-"

    # 시점
    cm = now.month
    write = None
    if total < 50:
        verdict = "피하기"
        reasons.append(f"월 검색량 {int(total)}회로 수요가 너무 적음")
    elif kind == "최신성":
        last = allv[-1] if allv else 0
        if is_new and max(recent) > 0 and last < 0.3 * max(recent):
            verdict = "피하기"
            reasons.append("이미 급등 후 꺾이는 중 (지금 쓰면 늦음)")
        else:
            verdict = "당장"
    elif kind == "시즌형":
        until = (peak_m - cm) % 12
        if until <= 1 or profile.get(cm, 0) >= 0.7 * profile[peak_m]:
            verdict = "당장"
            reasons.append(f"지금({cm}월)이 피크 시즌이거나 직전")
        else:
            rise = peak_m
            for _ in range(11):
                prv = (rise - 2) % 12 + 1
                if profile.get(prv, 0) >= pmean:
                    rise = prv
                else:
                    break
            write = (rise - 2) % 12 + 1
            verdict = f"{write}월 하순"
            reasons.append(f"검색이 오르기 시작하는 {rise}월 전에 미리 작성")
    else:
        verdict = "언제든"
    return {"kind": kind, "verdict": verdict, "peak_month": peak_m if kind == "시즌형" else None,
            "strength": round(strength, 2), "trend": trend, "reasons": reasons}


def target_text(t):
    if not t:
        return "-"
    g = "여성" if t["female"] >= 60 else "남성" if t["male"] >= 60 else "남녀 비슷"
    top = sorted([(a, v) for a, v in t["ages"].items() if v >= 1.0], key=lambda x: -x[1])[:2]
    return f"{g} " + "·".join(f"{a}세" for a, _ in top) if top else g


def compete(total, docs, recent, capped):
    if not total:
        return "-"
    sat = recent / total * 100 if recent is not None else None
    if sat is None:
        return "-"
    lvl = "낮음" if sat < 30 else "보통" if sat < 100 else "높음"
    return f"{lvl}" + (" 이상" if capped else "")


# ------------------------------------------------------------------ 상위 10개 글 분석
SPONSOR_RE = re.compile(r"체험단|원고료|소정의|제공\s*받|협찬|업체로부터|유료\s*광고|대가를\s*받")
MOBILE_UA = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 "
                           "(KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1"}


def _post_stats(link, kw):
    """네이버 블로그 글 1개: 글자 수(공백 제외)·본문 사진 수·검색어 사용 횟수·체험단 여부."""
    m = re.search(r"blog\.naver\.com/([^/?#]+)/(\d+)", link or "")
    if not m:
        return None  # 네이버 블로그가 아닌 결과(카페·외부 등)
    from bs4 import BeautifulSoup
    r = K._requests().get(f"https://m.blog.naver.com/{m.group(1)}/{m.group(2)}", headers=MOBILE_UA, timeout=10)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    body = soup.find("div", class_="se-main-container") or soup.find("div", id="postViewArea") \
        or soup.find("div", class_="post_ct")
    if not body:
        return None
    text = re.sub(r"[​‌‍﻿]", "", body.get_text(" ", strip=True))
    imgs = {i.get("data-lazy-src") or i.get("src") or "" for i in body.find_all("img")}
    photos = len([s for s in imgs if "postfiles" in s or "blogfiles" in s or "pstatic.net/MjA" in s
                  or ("pstatic" in s and "sticker" not in s and "profile" not in s)])
    norm = lambda s: re.sub(r"\s+", "", s)
    kwc = norm(text).count(norm(kw))
    return {"chars": len(norm(text)), "photos": photos, "kw_count": kwc, "sponsored": bool(SPONSOR_RE.search(text)),
            "_words": _words(text)}


# 조사·어미를 떼어 단어 원형에 가깝게 (형태소 분석기 없이 쓰는 간단한 규칙)
JOSA = sorted(["에서는", "으로는", "에게는", "까지는", "부터는", "이라는", "이라고", "입니다", "합니다", "했어요", "해요", "에서",
               "으로", "에게", "까지", "부터", "처럼", "보다", "이나", "이랑", "하고", "라는", "라고", "은", "는", "이", "가",
               "을", "를", "에", "로", "과", "와", "의", "도", "만", "나", "들"], key=len, reverse=True)
STOP = set("""있는 있습니다 있어요 없는 하는 하고 해서 했던 그리고 그래서 하지만 그런데 정말 너무 이번 오늘 저는 제가 우리 이렇게
그렇게 때문 경우 생각 이제 지금 같은 많은 다른 모든 가장 바로 함께 통해 대한 위해 대해 아니라 아니 그냥 조금 많이 이런 그런 어떤
그것 이것 저것 여기 거기 사실 하나 정도 부분 내용 관련 이후 이전 다시 계속 한번 혹시 물론 또한 특히 역시 아직 이미 모두 각각 다음 이상
이하 사람 분들 블로그 포스팅 댓글 공감 이웃 사진 출처 클릭 링크 네이버 오늘은 그럼 감사합니다 안녕하세요
따라 따른 하지 다만 실제 실제로 이용한 이용 위한 통한 대한 관한 있다 없다 된다 한다 보면 보니 되는 되어 되면 하면 했다
있는지 없는지 하는지 되는지 그러나 그러면 따라서 결국 우선 먼저 마지막 마지막으로 이렇 그렇 어떻게 무엇 정말로 진짜 아주 매우 더욱 바랍니다 드립니다""".split())
DATEISH = re.compile(r"[0-9]+(일|월|년|시|분|초|명|개|회|번|장|살|세|주|차)")


def _words(text):
    out = defaultdict(int)
    for w in re.findall(r"[가-힣A-Za-z0-9]{2,}", text):
        if re.fullmatch(r"[0-9]+", w):
            continue
        for j in JOSA:
            if w.endswith(j) and len(w) - len(j) >= 2:
                w = w[: -len(j)]
                break
        if w not in STOP and len(w) >= 2 and not DATEISH.fullmatch(w):
            out[w] += 1
    return out


def co_keywords(kw, posts, top_n=10):
    """상위 글 본문에 공통으로 많이 쓰인 단어 + 그 단어의 월 검색량(검색광고)."""
    kw_parts = {p for p in re.findall(r"[가-힣A-Za-z0-9]+", kw)} | {re.sub(r"\s+", "", kw)}
    df, tf = defaultdict(int), defaultdict(int)
    for p in posts:
        for w, c in (p.get("_words") or {}).items():
            if w in kw_parts:
                continue
            df[w] += 1
            tf[w] += c
    cands = [w for w in sorted(df, key=lambda w: (-df[w], -tf[w])) if df[w] >= 3][:25]
    vol = {}
    for i in range(0, len(cands), 5):
        try:
            for r in K.searchad(cands[i:i + 5]):
                vol[r["keyword"]] = r["total"]
        except SystemExit:
            pass
        time.sleep(0.2)
    rows = [{"word": w, "docs": df[w], "count": tf[w], "volume": vol.get(w)} for w in cands]
    # 검색되는 단어(월 10회 이상) 우선, 그다음 많이 쓰인 순
    rows.sort(key=lambda x: (x["volume"] is None or x["volume"] < 10, -x["docs"], -(x["volume"] or 0)))
    return rows[:top_n]


def top_analysis(kw, top_posts):
    """상위 노출 글 10개의 모습(참고용) — 맞춰야 하는 기준이 아니다."""
    try:
        import bs4  # noqa: F401
    except ImportError:  # 없으면 본문 분석이 통째로 비므로 조용히 넘기지 않는다
        raise SystemExit("beautifulsoup4 가 없어 상위 글 본문을 읽을 수 없습니다 → python -m pip install beautifulsoup4")
    cutoff = (datetime.now() - timedelta(days=30)).strftime("%Y%m%d")
    posts = []
    for p in top_posts[:10]:
        st = None
        try:
            st = _post_stats(p["link"], kw)
        except Exception:
            st = None
        posts.append(dict(p, **(st or {}), ok=bool(st), recent=(p.get("date") or "") >= cutoff))
        time.sleep(0.3)
    ok = [p for p in posts if p["ok"]]
    if posts and not ok:
        print(f"[경고] 상위 글 본문을 하나도 읽지 못했습니다 ({kw}) — 평균·주요 검색어가 비어 있습니다", file=sys.stderr)
    avg = lambda k: round(sum(p[k] for p in ok) / len(ok)) if ok else None
    words = defaultdict(int)
    kwset = set(re.findall(r"[0-9A-Za-z가-힣]+", kw))
    for p in posts:
        for w in set(re.findall(r"[0-9A-Za-z가-힣]{2,}", p.get("title", ""))):
            if w not in kwset:
                words[w] += 1
    co = co_keywords(kw, ok)
    for p in posts:
        p.pop("_words", None)  # 단어 빈도 원본은 저장하지 않음
    return {
        "co_keywords": co,
        "checked": len(ok), "total": len(posts),
        "avg_chars": avg("chars"), "avg_photos": avg("photos"), "avg_kw": avg("kw_count"),
        "recent_ratio": round(sum(p["recent"] for p in posts) / len(posts) * 100) if posts else None,
        "sponsored_ratio": round(sum(p.get("sponsored", False) for p in ok) / len(ok) * 100) if ok else None,
        "title_words": [w for w, c in sorted(words.items(), key=lambda x: -x[1]) if c >= 2][:10],
        "posts": posts,
    }


# ------------------------------------------------------------------ 유튜브 (YouTube Data API v3)
YT = "https://www.googleapis.com/youtube/v3"


def _yt_key():
    return os.environ.get("YOUTUBE_API_KEY") or K.read_cfg().get("YOUTUBE_API_KEY")


def _iso_sec(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return None
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd * 86400 + h * 3600 + mi * 60 + s


def youtube(kw):
    """상위 10개 영상(관련도순) + 최근 30일 업로드 수. 쿼터: 약 202 units/키워드 (일 10,000)."""
    key = _yt_key()
    if not K._ok(key):
        return None
    req = K._requests()
    base = {"key": key, "part": "snippet", "type": "video", "q": kw, "regionCode": "KR", "relevanceLanguage": "ko"}
    s = req.get(f"{YT}/search", params=dict(base, maxResults=10, order="relevance"), timeout=15)
    s.raise_for_status()
    ids = [i["id"]["videoId"] for i in s.json().get("items", [])]
    since = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    # totalResults는 단어 하나만 걸려도 세는 대략치라 쓰지 않는다 → 최신순 50개 중 제목에 키워드가 들어간 영상만 센다
    rc = req.get(f"{YT}/search", params=dict(base, maxResults=50, order="date", publishedAfter=since), timeout=15)
    rc.raise_for_status()
    nk = re.sub(r"\s+", "", kw).lower()
    recent_items = rc.json().get("items", [])
    recent_total = sum(nk in re.sub(r"\s+", "", H.unescape(i["snippet"]["title"])).lower() for i in recent_items)
    recent_capped = len(recent_items) >= 50 and recent_total >= 50
    vids = []
    if ids:
        v = req.get(f"{YT}/videos", params={"key": key, "part": "snippet,statistics,contentDetails", "id": ",".join(ids)}, timeout=15)
        v.raise_for_status()
        by = {i["id"]: i for i in v.json().get("items", [])}
        for vid in ids:
            i = by.get(vid)
            if not i:
                continue
            sec = _iso_sec(i["contentDetails"].get("duration"))
            st = i.get("statistics", {})
            vids.append({"id": vid, "title": i["snippet"]["title"], "channel": i["snippet"]["channelTitle"],
                         "date": i["snippet"]["publishedAt"][:10], "views": int(st.get("viewCount", 0)),
                         "likes": int(st.get("likeCount", 0)) if "likeCount" in st else None,
                         "seconds": sec, "shorts": sec is not None and sec <= 60})
    cutoff = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    views = sorted(x["views"] for x in vids)
    return {
        "videos": vids, "recent_30d_uploads": recent_total, "recent_30d_capped": recent_capped,
        "median_views": views[len(views) // 2] if views else None,
        "shorts_ratio": round(sum(x["shorts"] for x in vids) / len(vids) * 100) if vids else None,
        "recent_ratio": round(sum(x["date"] >= cutoff for x in vids) / len(vids) * 100) if vids else None,
    }


# ------------------------------------------------------------------ 블로그 확장 (유튜브 → 네이버 검증)
QUESTION_RE = re.compile(r"\?|까요|나요|가요|ㄹ까|을까|할까|될까|되나|있나|인가요|어떻게|얼마|언제|어디|뭐가|무엇|맞나|괜찮")
# 유튜브 댓글은 감탄·잡담이 많아 '진짜 질문' 표현이 있어야 통과
REAL_Q = re.compile(r"어떻게|얼마|언제|몇\s?[월살등시개번년]|어디|어떤|뭐가|무엇|할까요|될까요|되나요|있나요|하나요|인가요|좋을까|괜찮을까|맞나요|가능한가|가능할까|해야\s?하나")
YT_STOP = {"shorts", "short", "쇼츠", "youtube", "유튜브", "구독", "좋아요", "영상", "채널", "라이브", "full", "ver", "kbs",
           "mbc", "sbs", "jtbc", "ytn", "news", "뉴스", "자막뉴스", "속보", "이슈play"}


def _yt_get(path, params):
    r = K._requests().get(f"{YT}/{path}", params=dict(params, key=_yt_key()), timeout=15)
    r.raise_for_status()
    return r.json()


def _cafe_questions(kw, n=30):
    """네이버 카페 글 중 질문형 제목 (API HUB 카페 검색). 실패하면 빈 목록."""
    try:
        data = K._search("cafearticle", {"query": kw, "display": n, "sort": "sim"}) or {}
    except Exception:
        return []
    strip = lambda s: H.unescape(re.sub(r"<[^>]+>", "", s or ""))
    out = []
    for it in data.get("items", []):
        t = strip(it.get("title"))
        if QUESTION_RE.search(t):
            out.append({"q": t, "link": it.get("link"), "cafe": it.get("cafename")})
    return out[:10]


def api_expansion(rec):
    """NAVER API만으로 만든 고를 거리: 연관 키워드(검색광고), 상위 10개 글 제목에 겹친 말(블로그 검색), 카페 질문."""
    own = set(re.findall(r"[0-9A-Za-z가-힣]+", rec["keyword"]))
    words = defaultdict(int)
    for p in rec["top_posts"]:
        for w in set(re.findall(r"[0-9A-Za-z가-힣]{2,}", p["title"])) - own:
            words[w] += 1
    return {"keywords": [{"word": r["keyword"], "volume": r["total"], "src": "검색광고 연관"} for r in rec["related"] if r["total"] >= 30][:12],
            "angles": [{"word": w, "src": "블로그 제목"} for w, c in sorted(words.items(), key=lambda x: -x[1]) if c >= 2][:12],
            "faq_youtube": [], "faq_naver": _cafe_questions(rec["keyword"]), "api_only": True}


def expansion(rec):
    """유튜브 상위 영상의 제목·태그·댓글 질문에서 블로그 확장 후보를 뽑고 네이버 검색량으로 검증한다."""
    kw = rec["keyword"]
    y = rec.get("youtube") or {}
    vids = y.get("videos") or []
    if not vids or not K._ok(_yt_key()):
        return None
    nk = re.sub(r"\s+", "", kw)
    # 관련성 판단용 조각: 두 글자 단위로 끊음 (독학재수학원 → 독학·재수·학원). '수학'처럼 경계를 걸친 조각은 만들지 않음
    grams = {nk[i:i + 2] for i in range(0, len(nk) - 1, 2)} | ({nk[-2:]} if len(nk) >= 2 else set())
    related = lambda s: any(g in s for g in grams)
    # 채널(유튜버) 이름은 후보에서 제외
    chan = {re.sub(r"\s+", "", v["channel"]).lower() for v in vids}
    is_channel = lambda s: any(s.lower() in c or c in s.lower() for c in chan if len(c) >= 2)
    # 1) 태그 (videos.list 1 unit) — 원래 키워드와 글자가 겹치거나 2개 이상 영상에 나온 태그만
    info = _yt_get("videos", {"part": "snippet", "id": ",".join(v["id"] for v in vids)}).get("items", [])
    tags = defaultdict(int)
    for i in info:
        for t in i["snippet"].get("tags", [])[:20]:
            t2 = re.sub(r"\s+", "", t).lower()
            if 2 <= len(t2) <= 20 and t2 not in YT_STOP and not t2.startswith("#") and not is_channel(t2):
                tags[t2] += 1
    tags = {t: c for t, c in tags.items() if related(t)}  # 관련 없는 태그(강사·유튜버 이름 등)는 제외
    # 2) 제목 단어 → 원래 키워드와 붙인 복합어로 검증 (예: 분위기 → 재수학원분위기)
    words = defaultdict(int)
    for v in vids:
        for w in _words(v["title"]):
            if w.lower() not in YT_STOP and not is_channel(w) and not re.fullmatch(r"[0-9]+", w):
                words[w] += 1
    # 3) 댓글 질문 — 조회수 상위 3개 영상 (commentThreads 1 unit씩)
    faq = []
    ta0 = rec.get("top_analysis") or {}
    topic = {c["word"] for c in ta0.get("co_keywords", [])} | set(ta0.get("title_words", []))
    on_topic = lambda s: related(re.sub(r"\s+", "", s)) or any(t in s for t in topic)
    for v in sorted(vids, key=lambda x: -x["views"])[:5]:  # 진짜 질문이 적어 상위 5개 영상까지 (5 units)
        try:
            cs = _yt_get("commentThreads", {"part": "snippet", "videoId": v["id"], "maxResults": 100,
                                            "order": "relevance", "textFormat": "plainText"}).get("items", [])
        except Exception:
            continue  # 댓글 사용 중지된 영상 등
        for c in cs:
            s = c["snippet"]["topLevelComment"]["snippet"]
            txt = re.sub(r"\s+", " ", s.get("textDisplay", "")).strip()
            if (8 <= len(txt) <= 150 and REAL_Q.search(txt) and on_topic(txt)
                    and txt.count("ㅋ") < 3 and txt.count("ㄷ") < 3 and not re.search(r"https?://", txt)):
                faq.append({"q": txt, "likes": s.get("likeCount", 0), "video": v["id"]})
            # 댓글 단어는 잡담이 많아 확장 키워드 후보에 쓰지 않는다 (FAQ 질문으로만 사용)
    faq = sorted(faq, key=lambda x: -x["likes"])[:10]
    # 4) 블로그 쪽에 이미 있는 단어는 제외 → '유튜브에만 있는' 후보
    ta = rec.get("top_analysis") or {}
    blog_words = set(ta.get("title_words", [])) | {c["word"] for c in ta.get("co_keywords", [])}
    blog_words |= {re.sub(r"\s+", "", kw)} | set(re.findall(r"[가-힣A-Za-z0-9]+", kw))
    blog_words |= {w for p in rec.get("top_posts", []) for w in re.findall(r"[0-9A-Za-z가-힣]{2,}", p["title"])}
    blog_low = {b.lower() for b in blog_words}
    cand = [t for t in sorted(tags, key=lambda t: -tags[t]) if t not in blog_low and t != nk.lower()][:15]
    compound = set()
    for w in sorted(words, key=lambda w: -words[w]):
        if w in blog_words or words[w] < 2:
            continue
        c = w.lower() if related(w) else (nk + w).lower()  # 관련 없는 단어는 키워드와 붙여 복합어로
        if c not in cand and c != nk.lower():
            cand.append(c)
            if not related(w):
                compound.add(c)
        if len(cand) >= 25:
            break
    # 5) 네이버 검색량 검증 (검색광고, 5개씩)
    vol = {}
    for i in range(0, len(cand), 5):
        try:
            for r in K.searchad(cand[i:i + 5]):
                vol[r["keyword"].lower()] = r["total"]
        except SystemExit:
            pass
        time.sleep(0.2)
    keywords, angles = [], []
    for c in cand:
        v = vol.get(c.lower())
        src = "태그" if c in tags else "제목"
        label = (nk + " " + c[len(nk):]) if c in compound else c  # 내가 붙인 복합어만 띄어 쓰기: 재수학원분위기 → 재수학원 분위기
        if v and v >= 30:
            keywords.append({"word": label, "volume": v, "src": src})
        else:
            angles.append({"word": label, "src": src})
    keywords.sort(key=lambda x: -x["volume"])
    return {"keywords": keywords[:12], "angles": angles[:12], "faq_youtube": faq, "faq_naver": _cafe_questions(kw)}


def add_expansion(keyword):
    hist = history_for(keyword)
    if not hist:
        raise SystemExit(f"기록 없음: {keyword}")
    r, fn = hist[0]
    x = expansion(r)
    if x is None:
        raise SystemExit("유튜브 데이터 또는 YOUTUBE_API_KEY 없음 — 먼저 yt 실행")
    r["expansion"] = x
    with open(os.path.join(DATA_DIR, fn + ".json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    render_detail(r, fn)
    return x


def add_youtube(keyword):
    hist = history_for(keyword)
    if not hist:
        raise SystemExit(f"기록 없음: {keyword}")
    r, fn = hist[0]
    y = youtube(keyword)
    if y is None:
        raise SystemExit("YOUTUBE_API_KEY 미설정 — config/keyword_config.local.json에 넣으세요.")
    r["youtube"] = y
    with open(os.path.join(DATA_DIR, fn + ".json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    render_detail(r, fn)
    return y


def gender_text(t):
    if not t:
        return "-"
    if t["female"] >= 60:
        return f"여성 {t['female']}%"
    if t["male"] >= 60:
        return f"남성 {t['male']}%"
    return f"비슷 (여{t['female']}:남{t['male']})"


def age_text(t):
    """평균(1.0) 이상인 연령대를 나이순으로 — 학생·학부모 같은 두 봉우리가 모두 보이게."""
    if not t:
        return "-"
    hi = [a for a, v in t["ages"].items() if v >= 1.0]
    return " · ".join(hi) if hi else "고르게"


def golden(rec):
    """골든키워드 = 검색 수요 대비 '요즘 새로 올라오는 글'이 적은 키워드.
    공급지수 = 최근 30일 블로그 발행 ÷ 월 검색량 (누적 문서수는 몇 년치가 쌓여 있어 비교 불가라 쓰지 않음).
    반환: (등급, 공급지수 문자열)"""
    total = rec["volume"]["total"]
    n = rec.get("recent_posts")
    if not total or n is None:
        return "-", "-"
    days = 30
    if rec.get("recent_capped_since"):  # 상한(약 1,000건)에 걸리면 그 기간의 발행 속도로 30일 환산(추정)
        span = (datetime.strptime(rec["date"], "%Y-%m-%d") -
                datetime.strptime(rec["recent_capped_since"], "%Y%m%d")).days + 1
        days = max(span, 1)
    supply = n * (30 / days) / total
    grade = ("골든" if supply < 0.3 else "좋음" if supply < 1 else "보통" if supply < 3 else "레드오션")
    if total < 100:  # 검색은 적지만 지역·세부 롱테일일 수 있어 등급은 그대로 보여준다
        grade += "·소량"
    est = " 추정" if rec.get("recent_capped_since") else ""
    return grade, f"{supply:.2f}{est}"


# ------------------------------------------------------------------ 실행
def same_kw(kw):
    """띄어쓰기만 다른 키워드는 같은 키워드 — 앞서 조사한 이름을 그대로 쓴다 (2026-12-04 「게임 이름」·「게임와일즈」 두 줄)."""
    key = kw.replace(" ", "")
    for r, _ in load_records():
        if r["keyword"].replace(" ", "") == key:
            return r["keyword"]
    return kw


def track(kw):
    kw = same_kw(kw.strip())
    now = datetime.now()
    hint = kw.replace(" ", "")
    rows = K.searchad([kw])
    main = next((r for r in rows if r["keyword"] == hint), None)
    total = main["total"] if main else 0
    from concurrent.futures import ThreadPoolExecutor
    ex_ = ThreadPoolExecutor(6)
    f_docs, f_recent, f_months = ex_.submit(K.blogcount, kw), ex_.submit(K.recent_posts, kw), ex_.submit(monthly_3y, kw)
    f_yt, f_cafe, f_kin = ex_.submit(youtube, kw), ex_.submit(cafe_data.pack, kw), ex_.submit(kin_data.pack, kw)
    docs, (recent, capped) = f_docs.result(), f_recent.result()
    try:
        months, datalab_err = f_months.result(), None
    except Exception as e:  # 데이터랩이 서버 오류를 내도 나머지 조사는 끝낸다 (2026-12-04)
        months, datalab_err = [], f"데이터랩 오류: {getattr(getattr(e, 'response', None), 'text', '') or e}"[:200]
        print("⚠️ " + datalab_err + " — 3년 추이·타겟 없이 저장")
    prev = next((r for r, _ in load_records() if r["keyword"] == kw and r.get("trend_months")), None) if datalab_err else None
    if prev:  # 데이터랩이 죽으면 지난 조사의 추이를 빌려 온다 (날짜 표시)
        months = prev["trend_months"]
        datalab_err += f" — 추이·타겟은 {prev['date']} 조사 것"
    cls = classify(kw, months, total)
    if datalab_err:
        cls.setdefault("reasons", []).append(datalab_err if prev else "데이터랩 오류로 추이 판정 못 함 — 나중에 다시 조사")
    try:
        tgt = (prev or {}).get("target") if datalab_err else (target(kw, recent=(cls["kind"] == "최신성")) if total >= 50 else None)
    except Exception as e:
        tgt = None; print(f"⚠️ 타겟 조회 실패: {e}"[:200])
    if tgt and cls["kind"] == "최신성":
        cls["reasons"].append("타겟은 급등 이후 최근 45일 기준")
    top = (K._search("blog", {"query": kw, "display": 10, "sort": "sim"}) or {}).get("items", [])
    strip = lambda s: H.unescape(re.sub(r"<[^>]+>", "", s or ""))
    related = sorted([r for r in rows if r["keyword"] != hint], key=lambda x: -x["total"])[:15]
    persona = PERSONA

    rec = {
        "keyword": kw, "date": now.strftime("%Y-%m-%d"), "time": now.strftime("%H:%M"), "persona": persona,
        "volume": {"pc": main["pc"] if main else 0, "mobile": main["mobile"] if main else 0, "total": total,
                   "comp": main["comp"] if main else "-", "ad_depth": main["ad_depth"] if main else None,
                   "clicks": round(main["clk_pc"] + main["clk_mo"], 1) if main else 0},
        "docs": docs, "recent_posts": recent, "recent_capped_since": capped,
        "competition": compete(total, docs, recent, capped),
        "trend_months": months, "target": tgt, "classify": cls,
        "summary": "",
        "related": [{"keyword": r["keyword"], "total": r["total"], "comp": r["comp"]} for r in related],
        "top_posts": [{"title": strip(i.get("title")), "link": i.get("link"), "blogger": i.get("bloggername"),
                       "date": i.get("postdate")} for i in top],
        "notes": "",
    }
    # 조사는 API로만 한다 (2026-11-30 사용자): 네이버 + 유튜브 API. 글 본문 읽기·통합검색 화면은 없앴다. 홈판은 저장된 기록을 붙인다
    rec["top_analysis"] = None
    try:
        rec["youtube"] = f_yt.result()  # 키가 없으면 None
    except Exception as ex:
        print(f"[경고] 유튜브 조회 실패({kw}): {type(ex).__name__}", file=sys.stderr)  # 오류 글에 키가 들어 있어 이름만 적는다
        rec["youtube"] = None
    try:
        rec["expansion"] = expansion(rec) or api_expansion(rec)
    except Exception as ex:
        print(f"[경고] 확장 키워드 실패({kw}): {type(ex).__name__}", file=sys.stderr)
        rec["expansion"] = api_expansion(rec)
    try:
        rec["cafe"] = f_cafe.result()
    except Exception as ex:
        print(f"[경고] 카페 데이터 실패({kw}): {ex}", file=sys.stderr)
        rec["cafe"] = None
    try:
        rec["kin"] = f_kin.result()
    except Exception as ex:
        print(f"[경고] 지식iN 데이터 실패({kw}): {ex}", file=sys.stderr)
        rec["kin"] = None
    old = [x for x, _ in history_for(kw)]
    if old and old[0].get("advice"):  # 다시 조사해도 지난 추천을 잃지 않는다 (작성일은 그대로 보임)
        rec["advice"] = dict(old[0]["advice"], carried=True)
    try:
        rec["home"] = home_data.pack(kw, rec)
    except Exception as ex:
        print(f"[경고] 홈판 데이터 실패({kw}): {ex}", file=sys.stderr)
        rec["home"] = None
    g, s = golden(rec)
    rec["summary"] = (f"{cls['verdict']} · {cls['kind']} · 골든 {g} · {gender_text(tgt)} · "
                      f"{age_text(tgt)} · 월 {int(total):,}회")
    os.makedirs(DATA_DIR, exist_ok=True)
    fname = f"{now:%Y%m%d}_{safe(kw)}"
    with open(os.path.join(DATA_DIR, fname + ".json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=2)
    render_detail(rec, fname)
    render_index()
    return rec, fname


def safe(s):
    return re.sub(r"[\\/:*?\"<>|\s]+", "_", s).strip("_")


# ------------------------------------------------------------------ HTML
CSS = """
:root{--bg:#f6f7f5;--surface:#fff;--fg:#1d2420;--muted:#5d6a63;--line:#dfe4e0;--accent:#1f7a52;--accent-soft:#e3f2ea;
--now:#c2410c;--now-soft:#fdeee4;--later:#a16207;--later-soft:#fdf6dc;--skip:#6b7280;--skip-soft:#eef0f2;--any:#2f5fb3;--any-soft:#e6eefb;
--font:"Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",system-ui,sans-serif;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#121614;--surface:#1a201d;--fg:#e6ece8;--muted:#9aa8a0;--line:#2c3530;
--accent:#5cc796;--accent-soft:#1d3329;--now:#f08a55;--now-soft:#3a2418;--later:#e0b54a;--later-soft:#352c14;--skip:#9ca3af;--skip-soft:#24282c;--any:#8eb0f0;--any-soft:#1c2638;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#121614;--surface:#1a201d;--fg:#e6ece8;--muted:#9aa8a0;--line:#2c3530;
--accent:#5cc796;--accent-soft:#1d3329;--now:#f08a55;--now-soft:#3a2418;--later:#e0b54a;--later-soft:#352c14;--skip:#9ca3af;--skip-soft:#24282c;--any:#8eb0f0;--any-soft:#1c2638;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 var(--font)}
.wrap{max-width:980px;margin:0 auto;padding-block:28px 56px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:grid;gap:22px}
a{color:var(--accent)}h1{font-size:26px;line-height:1.3;margin:2px 0 6px;text-wrap:balance}h2{font-size:18px;margin:0 0 10px}
.eyebrow{font-size:12px;letter-spacing:.08em;color:var(--muted)}.muted,.note{color:var(--muted);font-size:13px}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px;min-width:0}
.pill{display:inline-block;font-size:12.5px;font-weight:700;padding:2px 10px;border-radius:999px;white-space:nowrap}
.p-now{background:var(--now-soft);color:var(--now)}.p-later{background:var(--later-soft);color:var(--later)}
.p-skip{background:var(--skip-soft);color:var(--skip)}.p-any{background:var(--any-soft);color:var(--any)}
.tablebox{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{color:var(--muted);font-size:12.5px;font-weight:600;white-space:nowrap}
td.num{text-align:right;white-space:nowrap}.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}
.kv{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;font-size:14px;font-variant-numeric:tabular-nums}.kv dt{color:var(--muted)}.kv dd{margin:0}
.bar{display:grid;grid-template-columns:64px 1fr 40px;align-items:center;gap:8px;font-size:13px;font-variant-numeric:tabular-nums}
.track{height:12px;background:var(--skip-soft);border-radius:4px;overflow:hidden;display:block}.fill{display:block;height:100%;background:var(--accent);border-radius:4px}.fill.hot{background:var(--now)}
.gender{display:flex;height:24px;border-radius:6px;overflow:hidden;font-size:12.5px;font-weight:700;color:#fff}.gender div{display:flex;align-items:center;justify-content:center}
.chart{width:100%;height:auto;display:block}ul.reasons{margin:6px 0 0;padding-left:18px}
input.search{width:100%;padding:9px 12px;border:1px solid var(--line);border-radius:8px;background:var(--surface);color:var(--fg);font:inherit}
input.search:focus{outline:2px solid var(--accent);outline-offset:1px}
.todo ul,ul.todo{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:8px}.panel.todo{border-top:4px solid var(--accent)}
.shots{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0}.shots img{height:76px;border-radius:8px;border:1px solid var(--line);display:block}.sim{font-size:13px;margin:2px 0}.sim-low{background:var(--accent-soft);color:var(--accent)}.sim-warn{background:var(--later-soft);color:var(--later)}.sim-high{background:var(--now-soft);color:var(--now)}
.plan.now{border-top:4px solid var(--now)}.plan.later{border-top:4px solid var(--later)}
ul.plan{list-style:none;margin:0;padding:0;display:grid;gap:10px}
ul.plan li{display:grid;grid-template-columns:150px 1fr;gap:10px;align-items:baseline}
ul.plan .when{font-size:13px;font-weight:700;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
ul.plan .when.late{color:var(--now)}ul.plan .ttl{min-width:0}
@media (max-width:480px){ul.plan li{grid-template-columns:1fr;gap:0}}
.mstrip{display:grid;grid-template-columns:repeat(12,1fr);gap:4px}.mcell{display:flex;flex-direction:column;align-items:center;gap:2px;padding:8px 0;border-radius:8px;background:color-mix(in srgb,var(--accent) calc(var(--a,0)*100%),transparent);font-size:12px}.mcell b{font-size:12px}.mcell span{font-variant-numeric:tabular-nums;color:var(--muted)}.mcell.hot{outline:2px solid var(--accent)}.mcell.hot span{color:inherit;font-weight:700}@media(max-width:600px){.mstrip{grid-template-columns:repeat(6,1fr)}}
.personas{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px;font-size:14px}.personas a{padding:6px 12px;border:1px solid var(--line);border-radius:999px;text-decoration:none;color:inherit}
.personas a.on{background:var(--accent);color:var(--surface);border-color:var(--accent);font-weight:700}
.btn-list{display:inline-flex;align-items:center;gap:6px;padding:10px 18px;border-radius:10px;background:var(--accent);color:var(--surface);
font-weight:700;font-size:15px;text-decoration:none}.btn-list:hover{filter:brightness(1.08)}.btn-list:focus-visible{outline:3px solid var(--fg);outline-offset:2px}
.toolbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:10px}
.toolbar .search{flex:1 1 220px;width:auto}
.tabs{display:flex;gap:6px;flex-wrap:wrap}
.tab{font:inherit;font-size:14px;padding:7px 14px;border-radius:999px;border:1px solid var(--line);background:var(--surface);color:var(--muted);cursor:pointer}
.tab b{margin-left:4px;font-variant-numeric:tabular-nums}.tab.on{background:var(--accent);border-color:var(--accent);color:var(--surface);font-weight:700}
.tab:focus-visible,.sort:focus-visible{outline:2px solid var(--fg);outline-offset:2px}
.sort{font:inherit;font-size:12.5px;font-weight:600;color:var(--muted);background:none;border:0;padding:0;cursor:pointer}
details.more{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 18px}
details.more summary{cursor:pointer;font-weight:600}details.more[open] summary{margin-bottom:8px}
.panel details.more{border:0;padding:8px 0 0;background:none}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin-bottom:10px}
.stats>div{display:grid;gap:2px;background:var(--bg);border-radius:10px;padding:10px 12px}
.stats .big{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums}.stats .muted{font-size:12px}
.expand{border-top:4px solid var(--any)}ul.faq{margin:0;padding-left:18px;display:grid;gap:5px;font-size:14px}
.src{display:inline-block;font-size:11.5px;font-weight:700;padding:1px 8px;border-radius:999px;vertical-align:2px;margin-right:4px}
.src-blog{background:var(--accent-soft);color:var(--accent)}.src-yt{background:var(--now-soft);color:var(--now)}.src-both{background:var(--any-soft);color:var(--any)}
ol.titles .why{font-size:12.5px;margin-top:1px}
img.thumb{display:block;width:160px;max-width:40vw;height:auto;aspect-ratio:16/9;border-radius:6px;background:var(--skip-soft);object-fit:cover}
table.yt td{vertical-align:middle}
.subh{font-size:15px;margin:10px 0 6px}.cochips{display:flex;flex-wrap:wrap;gap:6px}
.cochip{border:1px solid var(--line);border-radius:999px;padding:3px 11px;font-size:13.5px;background:var(--surface)}.cochip .muted{font-size:12px}
label.pick{cursor:pointer}.cochip.pick{display:inline-flex;align-items:center;gap:5px}.cochip.pick:has(input:checked){border-color:var(--now);background:color-mix(in srgb,var(--now) 14%,var(--surface))}
.titles label.pick{display:inline-flex;align-items:baseline;gap:6px}.titles input,.cochip input{accent-color:var(--now);margin:0}
.titles li:has(input:checked){font-weight:700}.pickhint{margin:12px 0 4px;padding:9px 12px;border-radius:10px;background:color-mix(in srgb,var(--now) 10%,var(--surface));font-size:14px}
.tip{background:var(--accent-soft);border-radius:8px;padding:10px 12px;margin:0 0 8px}
details.guide{background:var(--accent-soft);border-radius:12px;padding:12px 18px}
details.guide summary{cursor:pointer;font-weight:700;color:var(--accent)}details.guide summary:focus-visible{outline:2px solid var(--fg);outline-offset:2px}
.guide-body{display:grid;gap:8px;margin-top:10px}.guide-body h3{font-size:15px;margin:8px 0 0}
ol.steps{margin:0;padding-left:20px;display:grid;gap:4px}.guide-body .kv{gap:6px 14px}
.advice{border-top:4px solid var(--accent)}ol.titles{margin:0;padding-left:22px;display:grid;gap:6px;font-size:15.5px}
"""


def pill(verdict):
    cls = "p-now" if verdict == "당장" else "p-skip" if verdict == "피하기" else "p-any" if verdict == "언제든" else "p-later"
    return f'<span class="pill {cls}">{H.escape(verdict)}</span>'


def gold_pill(g):
    cls = {"골든": "p-now", "좋음": "p-later", "보통": "p-any"}.get(g.split("·")[0], "p-skip")
    return f'<span class="pill {cls}">{H.escape(g)}</span>'


def _month_strip(months):
    """1~12월 평균 지수 띠 — 시즌형 키워드가 '몇 월'에 뜨는지 한눈에. 진행 중인 이번 달은 제외."""
    cur = datetime.now().strftime("%Y-%m")
    by = defaultdict(list)
    for ym, v in months:
        if ym != cur:
            by[int(ym[5:7])].append(v)
    avg = {m: sum(v) / len(v) for m, v in by.items() if v}
    if not avg:
        return ""
    mean = sum(avg.values()) / len(avg)
    if mean <= 0:
        return '<p class="muted">데이터랩 검색 추이가 거의 없습니다 (검색량이 매우 적은 키워드).</p>'
    top = max(avg.values()) or 1
    cells = []
    for m in range(1, 13):
        v = avg.get(m)
        if v is None:
            cells.append(f'<div class="mcell"><b>{m}월</b><span>-</span></div>')
            continue
        hot = v >= mean * 1.3
        alpha = 0.08 + 0.72 * (v / top)
        cells.append(f'<div class="mcell{" hot" if hot else ""}" style="--a:{alpha:.2f}" '
                     f'title="{m}월 평균 {v:.0f} (전체 평균의 {v / mean:.1f}배)"><b>{m}월</b><span>{v:.0f}</span></div>')
    peaks = [f"{m}월" for m in sorted(avg, key=lambda m: -avg[m]) if avg[m] >= mean * 1.3][:3]
    msg = (f"검색이 몰리는 달: <b>{', '.join(peaks)}</b> — 그 전달 하순에 미리 써 두세요."
           if peaks else "달마다 큰 차이가 없습니다 (상시형).")
    return (f'<h3 style="margin:18px 0 8px;font-size:15px">월별 평균 (3년)</h3>'
            f'<div class="mstrip">{"".join(cells)}</div><p class="note">{msg} 진한 칸일수록 검색이 많음 · 이번 달(진행 중)은 평균에서 제외</p>')


def front_posts(r):
    """상위 10개 제목에 키워드를 그대로 쓴 글 수 / 낱말이 모두 든 글 수 (정면으로 답한 글이 적은지 보는 값)."""
    nz = lambda s: re.sub(r"\s+", "", s or "").lower()
    ts = [nz(p.get("title")) for p in r.get("top_posts", [])[:10]]
    return (sum(nz(r["keyword"]) in t for t in ts), sum(all(nz(w) in t for w in r["keyword"].split()) for t in ts), len(ts))


def home_html(r):
    """홈판에서 본 것 — 키워드와 이어지는 글, 우리 분야로 뜬 글, 그 낱말의 네이버 검색량"""
    e, h = H.escape, r.get("home")
    if not h:
        return ('<section class="panel"><h2>홈판에서 본 것</h2><p class="muted">홈판 기록이 없습니다. '
                'Claude에게 "홈판 다시 읽어"라고 하면 모아서 붙입니다.</p></section>')

    def row(i, why=True):
        age = "-" if i.get("age") is None else "오늘" if i["age"] == 0 else f'{i["age"]}일 전'
        t = e(i["title"])
        link = f'<a href="{e(i["url"])}" target="_blank" rel="noopener">{t}</a>' if i["url"].startswith("http") else t
        return (f'<tr><td>{e(i["src"])} · {e(i["type"])}</td><td>{link}{("<div class=muted>" + e(i["why"]) + "</div>") if why else ""}</td>'
                f'<td class="num">{age}</td><td class="num">{"-" if i.get("likes") is None else i["likes"]}</td></tr>')
    head = "<thead><tr><th>어디</th><th>제목</th><th>올린 날</th><th>공감</th></tr></thead>"
    m = "".join(row(i) for i in h["match"]) or '<tr><td colspan="4" class="muted">이 키워드와 이어지는 것을 찾지 못했습니다 (없다는 뜻이 아니라 읽은 범위에 없음)</td></tr>'
    tp = "".join(row(i, False) for i in h["topic"]) or '<tr><td colspan="4" class="muted">없음</td></tr>'
    w = "".join(f'<label class="cochip pick"><input type="checkbox" name="pick-word" value="{e(x["word"])}" aria-label="검색어: {e(x["word"])}">'
                f'<b>{e(x["word"])}</b> <span class="muted">네이버 월 {x["volume"]:,}</span></label>' for x in h["words"]) or '<span class="muted">검색량이 확인된 낱말 없음</span>'
    k = " · ".join(f"{a} {b}" for a, b in h["kinds"].items())
    stale = f' <span class="pill p-later">{h["old_days"]}일 지난 기록</span>' if h["old_days"] > 1 else ""
    return f"""<section class="panel"><h2>홈판에서 본 것{stale}</h2>
<div class="stats"><div><span class="big">{h["levels"][0]}</span><span class="muted">키워드 그대로</span></div>
 <div><span class="big">{h["levels"][1]}</span><span class="muted">낱말 모두</span></div>
 <div><span class="big">{h["levels"][2]}</span><span class="muted">이어지는 말</span></div>
 <div><span class="big">{h["total"]}</span><span class="muted">읽은 항목 ({e(k)})</span></div></div>
<h3 class="subh">이 키워드와 이어지는 것</h3><div class="tablebox"><table>{head}<tbody>{m}</tbody></table></div>
<h3 class="subh">우리 분야로 홈판에 뜬 것 <span class="muted" style="font-weight:400">키워드와 상관없이 지금 보이는 글감</span></h3><div class="tablebox"><table>{head}<tbody>{tp}</tbody></table></div>
<h3 class="subh">그 제목의 낱말 · 네이버 검색량</h3><div class="cochips">{w}</div>
<p class="note">홈판 기록 {e(h["at"])} · 최근 30일 기록을 합침 · 홈판 검색 API가 없어 작업창 탭의 홈판(추천·카테크 주변 판)을 읽은 것입니다. 로그인한 사람의 취향이 섞인 일부라 순위나 전체가 아닙니다.</p></section>"""


def add_home(keyword):
    hist = history_for(keyword)
    if not hist:
        raise SystemExit(f"기록 없음: {keyword} — 먼저 track 하세요")
    r, fn = hist[0]
    r["home"] = home_data.pack(keyword, r)
    with open(os.path.join(DATA_DIR, fn + ".json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    render_detail(r, fn)
    return r["home"]


def _patch(keyword, **kv):
    """가장 최근 기록에 값을 붙이고 화면을 다시 그린다"""
    hist = history_for(keyword)
    if not hist:
        raise SystemExit(f"기록 없음: {keyword} — 먼저 track 하세요")
    r, fn = hist[0]
    r.update(kv)
    with open(os.path.join(DATA_DIR, fn + ".json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    render_detail(r, fn)
    return r


def cafe_html(r):
    e, c = H.escape, r.get("cafe")
    if not c:
        return ""
    li = lambda xs: "".join(f'<li><a href="{e(x["link"])}" target="_blank" rel="noopener">{e(x["title"])}</a> <span class="muted">{e(x["cafe"])}</span></li>' for x in xs) or '<li class="muted">찾지 못함</li>'
    return f"""<section class="panel"><h2>네이버 카페에서 본 것</h2>
<h3 class="subh">새로 올라온 글 <span class="muted" style="font-weight:400">최신순 {c["read_recent"]}개에서 홍보를 거르고 {c["n_recent"]}개 (질문 {c["n_recent_q"]})</span></h3><ul class="faq">{li(c["recent"])}</ul>
<h3 class="subh">사람들이 물어본 것 <span class="muted" style="font-weight:400">날짜 모름 — 오래된 글일 수 있어 말투와 궁금한 점만 참고</span></h3><ul class="faq">{li(c["asked"])}</ul>
<p class="note">공식 카페글 검색 API · 전체 {c["total"]:,}건 · API가 날짜와 조회수를 주지 않습니다 · 홍보 글은 낱말로 걸러 일부 남거나 빠질 수 있습니다</p></section>"""


def kin_html(r):
    e, k = H.escape, r.get("kin")
    if not k:
        return ""
    rows = "".join(f'<tr><td class="num">{e(x["when"])}</td><td><a href="{e(x["link"])}" target="_blank" rel="noopener">{e(x["title"])}</a>'
                   f'{"" if x["all"] else " <span class=muted>(낱말 일부)</span>"}</td></tr>' for x in k["items"]) or '<tr><td colspan="2" class="muted">찾지 못함</td></tr>'
    return f"""<section class="panel"><h2>지식iN에서 묻는 것</h2>
<div class="stats"><div><span class="big">{k["n"]}</span><span class="muted">질문 (2년 안)</span></div><div><span class="big">{k["n_recent"]}</span><span class="muted">6개월 안</span></div>
<div><span class="big">{k["n_all"]}</span><span class="muted">키워드 낱말 모두</span></div></div>
<div class="tablebox"><table><thead><tr><th>올린 때 (추정)</th><th>질문</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">공식 지식iN 검색 API · 전체 {k["total"]:,}건 중 정확도순 {k["read"]}개를 읽음 · 질문 제목만 씁니다(답변은 광고가 많아 쓰지 않음) · API가 날짜를 주지 않아 질문 번호로 시기를 추정했습니다</p></section>"""


def sim_badge(title):
    """내 발행 제목과의 유사 비율 배지 + 가장 비슷한 내 글"""
    e, me = H.escape, title_sim.closest(re.sub(r"\(실제 사례로 작성\)", "", title), PERSONA)
    if not me:
        return ""
    m = me[0]
    g = title_sim.grade(m["ratio"])
    cls = {"높음": "sim-high", "주의": "sim-warn", "낮음": "sim-low"}[g]
    return (f'<div class="sim"><span class="pill {cls}">내 글 유사 {m["ratio"]}% · {g}</span> '
            f'<a class="muted" href="{e(m["url"])}" target="_blank" rel="noopener">{e(m["title"])}</a> <span class="muted">{e(m["date"])}</span></div>')


def serp_html(r):
    e, s = H.escape, r.get("serp")
    if not s:
        return ""
    b = s.get("briefing")
    brief = "없음" if b is None else f'있음 — 출처 {len(b["sources"])}개 중 블로그 {b["blogs"]} · 내 글 {"인용됨" if b["mine"] else "없음"}'
    return f"""<section class="panel"><h2>통합검색 화면</h2><dl class="kv">
<dt>블로그 자리</dt><dd><b>{s["blog_slots"]}</b> · {e(s["verdict"])} · 카페 {s["cafe_slots"]}</dd><dt>글 나이</dt><dd>날짜 읽은 {s["dated"]}개 중 30일 안 {s["recent_30d"]} · 1년 넘음 {s["old_1y"]}</dd>
<dt>AI 브리핑</dt><dd>{brief}</dd></dl><p class="note">{e(s["at"])} 작업창 탭에서 읽음 · 지식iN·플레이스는 화면 확인</p></section>"""


def render_detail(r, fname):
    e = H.escape
    fr = front_posts(r)
    v, c = r["volume"], r["classify"]
    g, supply = golden(r)
    r = dict(r, summary=f"{c['verdict']} · {c['kind']} · 골든 {g} · {gender_text(r['target'])} · "
                        f"{age_text(r['target'])} · 월 {int(v['total']):,}회")
    t = r["target"]
    gender = (f'<div class="gender"><div style="width:{t["female"]}%;background:var(--now)">여 {t["female"]}</div>'
              f'<div style="width:{t["male"]}%;background:var(--any)">남 {t["male"]}</div></div>') if t else '<p class="note">검색량이 적어 타겟 추정 생략</p>'
    ages = ""
    if t:
        mx = max(t["ages"].values()) or 1
        ages = "".join(f'<div class="bar"><span>{a}세</span><span class="track"><span class="fill{" hot" if val >= 1 else ""}" style="width:{val / mx * 100:.0f}%"></span></span><span>{val:.1f}</span></div>'
                       for a, val in t["ages"].items())
    recent = (f'{r["recent_posts"]:,}건 (최근 {(datetime.strptime(r["date"], "%Y-%m-%d") - datetime.strptime(r["recent_capped_since"], "%Y%m%d")).days + 1}일, API 상한)'
              if r["recent_capped_since"] else f'{r["recent_posts"]:,}건')
    rel = "".join(f'<tr><td>{e(x["keyword"])}</td><td class="num">{int(x["total"]):,}</td><td>{e(str(x["comp"]))}</td></tr>' for x in r["related"]) or '<tr><td colspan="3" class="muted">연관 키워드 없음</td></tr>'
    posts = "".join(f'<tr><td><a href="{e(p["link"])}" target="_blank" rel="noopener">{e(p["title"])}</a></td><td>{e(p["blogger"] or "")}</td><td class="num">{e(p["date"] or "")}</td></tr>' for p in r["top_posts"])
    notes = f'<section class="panel"><h2>분석 메모</h2><div>{e(r["notes"]).replace(chr(10), "<br>")}</div></section>' if r.get("notes") else ""
    ta = r.get("top_analysis")
    if ta and ta.get("checked"):
        fmt = lambda v, u="": "-" if v is None else f"{v:,}{u}"
        sp_tag = ' <span class="pill p-later">체험단</span>'
        trs = "".join(
            f'<tr><td class="num">{i}</td><td><a href="{e(p["link"])}" target="_blank" rel="noopener">{e(p["title"])}</a>'
            f'{sp_tag if p.get("sponsored") else ""}</td>'
            f'<td class="num">{fmt(p.get("chars"))}</td><td class="num">{fmt(p.get("photos"))}</td>'
            f'<td class="num">{fmt(p.get("kw_count"))}</td><td class="num">{e(p.get("date") or "")}</td></tr>'
            if p.get("ok") else
            f'<tr><td class="num">{i}</td><td><a href="{e(p["link"])}" target="_blank" rel="noopener">{e(p["title"])}</a></td>'
            f'<td colspan="3" class="muted">본문 확인 불가</td><td class="num">{e(p.get("date") or "")}</td></tr>'
            for i, p in enumerate(ta["posts"], 1))
        tw = " · ".join(e(w) for w in ta["title_words"]) or "-"
        co = ta.get("co_keywords") or []
        chips = "".join(
            f'<label class="cochip pick"><input type="checkbox" name="pick-word" value="{e(c["word"])}" aria-label="검색어: {e(c["word"])}">'
            f'<b>{e(c["word"])}</b> <span class="muted">{c["docs"]}/{ta["checked"]}개 글'
            f'{" · 월 " + format(int(c["volume"]), ",") if c.get("volume") else " · 검색량 적음"}</span></label>' for c in co)
        co_html = (f'<h3 class="subh">함께 쓰면 좋은 주요 검색어</h3><div class="cochips">{chips}</div>'
                   f'<p class="note" style="margin:4px 0 10px">상위 글 본문에 공통으로 많이 나온 단어 · '
                   f'몇 개 글에 나왔는지 / 그 단어의 월 검색량(검색광고). 본문에 자연스럽게 함께 넣으세요.</p>') if co else ""
        top_html = f"""<section class="panel"><h2>상위 10개 글 분석</h2>
<div class="stats">
 <div><span class="big">{fmt(ta["avg_chars"], "자")}</span><span class="muted">평균 글자 수 (공백 제외)</span></div>
 <div><span class="big">{fmt(ta["avg_photos"], "장")}</span><span class="muted">평균 사진 수</span></div>
 <div><span class="big">{fmt(ta["avg_kw"], "회")}</span><span class="muted">검색어 평균 사용</span></div>
 <div><span class="big">{fmt(ta["recent_ratio"], "%")}</span><span class="muted">최근 30일 글 비율</span></div>
 <div><span class="big">{fmt(ta["sponsored_ratio"], "%")}</span><span class="muted">체험단·협찬 글 비율</span></div>
</div>
<p class="tip">이 키워드로 상위에 오른 글은 평균 <b>{fmt(ta["avg_chars"], "자")}</b>, 사진 <b>{fmt(ta["avg_photos"], "장")}</b>, 검색어 <b>{fmt(ta["avg_kw"], "회")}</b>입니다. 맞출 기준이 아니라 참고입니다. 답이 끝나면 거기서 끝내세요.</p>
{co_html}
<p class="muted" style="margin:0">상위 글 제목에 자주 나온 단어: {tw}</p>
<div class="tablebox" style="margin-top:10px"><table><thead><tr><th>#</th><th>제목</th><th>글자</th><th>사진</th><th>검색어</th><th>날짜</th></tr></thead>
<tbody>{trs}</tbody></table></div>
<p class="note">네이버 블로그 검색 정확도순 상위 10개 · 본문 확인 {ta["checked"]}/{ta["total"]}개 · 체험단은 본문의 '체험단·원고료·제공받아·협찬' 등 문구로 판별</p></section>"""
    else:
        top_html = ""
    y = r.get("youtube")
    if y and y.get("videos"):
        def dur(s):
            return "-" if s is None else (f"{s // 60}:{s % 60:02d}" if s < 3600 else f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}")
        short_tag = ' <span class="pill p-later">쇼츠</span>'
        ytrows = "".join(
            f'<tr><td class="num">{i}</td>'
            f'<td><a href="https://www.youtube.com/watch?v={e(v["id"])}" target="_blank" rel="noopener">'
            f'<img class="thumb" src="https://i.ytimg.com/vi/{e(v["id"])}/mqdefault.jpg" alt="" loading="lazy" width="160" height="90"></a></td>'
            f'<td><a href="https://www.youtube.com/watch?v={e(v["id"])}" target="_blank" rel="noopener">{e(v["title"])}</a>'
            f'{short_tag if v["shorts"] else ""}</td><td>{e(v["channel"])}</td><td class="num">{v["views"]:,}</td>'
            f'<td class="num">{dur(v["seconds"])}</td><td class="num">{e(v["date"])}</td></tr>'
            for i, v in enumerate(y["videos"], 1))
        fmtn = lambda v, u="": "-" if v is None else f"{v:,}{u}"
        yt_html = f"""<section class="panel"><h2>유튜브 상위 10개 영상</h2>
<div class="stats">
 <div><span class="big">{fmtn(y["recent_30d_uploads"], "개")}{"+" if y.get("recent_30d_capped") else ""}</span><span class="muted">최근 30일 새 영상 (제목에 키워드)</span></div>
 <div><span class="big">{fmtn(y["median_views"], "회")}</span><span class="muted">상위 영상 조회수 중앙값</span></div>
 <div><span class="big">{fmtn(y["recent_ratio"], "%")}</span><span class="muted">상위 중 최근 30일 영상</span></div>
 <div><span class="big">{fmtn(y["shorts_ratio"], "%")}</span><span class="muted">쇼츠 비율 (60초 이하)</span></div>
</div>
<div class="tablebox"><table class="yt"><thead><tr><th>#</th><th>썸네일</th><th>제목</th><th>채널</th><th>조회수</th><th>길이</th><th>날짜</th></tr></thead><tbody>{ytrows}</tbody></table></div>
<p class="note">YouTube Data API · 한국 지역·한국어 관련도순 상위 10개 · 최근 30일 새 영상은 최신순 50개 중 제목에 키워드가 들어간 수(50개 꽉 차면 '+')</p></section>"""
    else:
        yt_html = ""
    x = r.get("expansion")
    if x:
        kchips = "".join(f'<label class="cochip pick"><input type="checkbox" name="pick-word" value="{e(k["word"])}" aria-label="검색어: {e(k["word"])}">'
                         f'<b>{e(k["word"])}</b> <span class="muted">네이버 월 {int(k["volume"]):,} · {e(k["src"])}</span></label>'
                         for k in x["keywords"]) or '<span class="muted">네이버 검색량이 확인된 확장 키워드 없음</span>'
        achips = "".join(f'<label class="cochip pick"><input type="checkbox" name="pick-angle" value="{e(a["word"])}" aria-label="소제목: {e(a["word"])}">{e(a["word"])}</label>' for a in x["angles"]) or '<span class="muted">없음</span>'
        yq = "".join(f'<li>{e(q["q"])} <a class="muted" href="https://www.youtube.com/watch?v={e(q["video"])}" target="_blank" rel="noopener">영상 · 좋아요 {q["likes"]:,}</a></li>'
                     for q in x["faq_youtube"]) or '<li class="muted">질문형 댓글 없음</li>'
        nq = "".join(f'<li><a href="{e(q["link"])}" target="_blank" rel="noopener">{e(q["q"])}</a> <span class="muted">{e(q.get("cafe") or "")}</span></li>'
                     for q in x["faq_naver"]) or '<li class="muted">질문형 카페 글 없음</li>'
        exp_html = f"""<section class="panel expand"><h2>블로그 확장 — 유튜브에서 찾고 네이버로 검증</h2>
<p class="note" style="margin-top:-4px">블로그 상위 글에는 없고 유튜브(제목·태그·댓글)에 있는 표현을 모은 뒤, 네이버 검색광고로 월 검색량을 확인했습니다.</p>
<h3 class="subh">① 확장 키워드 <span class="muted" style="font-weight:400">네이버에서도 검색됨 → 제목·소제목에 활용, 따로 분석할 만함</span></h3>
<div class="cochips">{kchips}</div>
<h3 class="subh">② 차별화 소제목 재료 <span class="muted" style="font-weight:400">네이버 검색량은 적지만 유튜브에서 자주 나온 주제</span></h3>
<div class="cochips">{achips}</div>
<h3 class="subh">③ FAQ 후보 — 네이버 카페에 실제로 올라온 질문</h3><ul class="faq">{nq}</ul>
<p class="note">블로그 글 끝 '자주 묻는 질문' 소제목으로 답하세요. 질문은 원문 그대로이니 다듬어서 쓰세요.</p>
<details class="more" style="margin-top:8px"><summary>참고: 유튜브 인기 영상 댓글 (감상·의견 포함, 원문)</summary><ul class="faq">{yq}</ul>
<p class="note">댓글은 질문보다 감상·경험담이 많습니다. 독자의 고민·감정을 파악하는 참고 자료로 보세요.</p></details></section>"""
        if x.get("api_only"):
            exp_html = f"""<section class="panel expand"><h2>블로그 확장 (NAVER API)</h2>
<h3 class="subh">① 확장 키워드 <span class="muted" style="font-weight:400">검색광고 연관 키워드와 월 검색량</span></h3><div class="cochips">{kchips}</div>
<h3 class="subh">② 소제목 재료 <span class="muted" style="font-weight:400">상위 10개 글 제목에 두 번 이상 나온 말</span></h3><div class="cochips">{achips}</div>
<h3 class="subh">③ FAQ 후보 <span class="muted" style="font-weight:400">네이버 카페 질문 원문</span></h3><ul class="faq">{nq}</ul></section>"""
    else:
        exp_html = ""
    hist = history_for(r["keyword"]) if os.path.isdir(DATA_DIR) else []
    if len(hist) > 1:
        hrows = "".join(
            f'<tr><td class="num">{e(h["date"])}</td><td>{pill(h["classify"]["verdict"])}</td>'
            f'<td>{gold_pill(golden(h)[0])}</td><td class="num">{int(h["volume"]["total"]):,}</td>'
            f'<td><a href="{e(hf)}.html">보기</a></td></tr>' for h, hf in hist)
        history = (f'<section class="panel"><h2>검색 이력 ({len(hist)}회)</h2><div class="tablebox"><table>'
                   f'<thead><tr><th>검색일</th><th>시점</th><th>골든</th><th>월 검색</th><th></th></tr></thead>'
                   f'<tbody>{hrows}</tbody></table></div></section>')
    else:
        history = ""
    adv = r.get("advice")
    if adv:
        fitcls = {"높음": "p-now", "중간": "p-later"}.get(adv.get("fit"), "p-skip")
        def title_li(x):
            if isinstance(x, str):  # 예전 형식(문자열만)
                return f"<li>{e(x)}</li>"
            src = " · ".join(f"{a} {b}" for a, b in x.get("labels") or []) or x.get("src", "")
            cls = {"블로그": "src-blog", "유튜브": "src-yt"}.get(src, "src-both")
            why = f'<div class="why muted">{e(x.get("why", ""))}</div>' if x.get("why") else ""
            t = e(x.get("title", ""))
            why = sim_badge(x.get("title", "")) + why
            ck = x.get("check")
            if not ck or adv.get("carried"):  # 검증하지 않았거나 지난 조사 때 것은 고를 수 없다
                return (f'<li class="muted"><span class="pill p-skip">검증 전</span> <span class="src {cls}">{e(src)}</span> {t}{why}</li>')
            warn = [c for c in ck if c["lv"] == "확인"]
            why += (f'<details class="more"><summary>확인표 {sum(c["lv"] == "통과" for c in ck)}개 통과'
                    f'{" · 확인할 것 " + str(len(warn)) if warn else ""}</summary><ul class="faq">'
                    + "".join(f'<li><span class="pill {"p-later" if c["lv"] == "확인" else "p-any"}">{e(c["what"])}</span> {e(c["msg"])}</li>' for c in ck)
                    + f'<li><span class="pill p-any">누를 이유</span> {e(x.get("reason", ""))}</li></ul></details>')
            pics = [(n, title_check.evidence.image(n)) for n in (ev["image"] for ev in x.get("evidence") or [] if "image" in ev)]
            shots = "".join(f'<a href="/{e(v["paths"][0])}" target="_blank" title="{e(v["what"])}"><img loading="lazy" src="/{e(v["paths"][0])}" alt="{e(v["what"])}"></a>' for n, v in pics[:5] if v and v.get("paths"))
            if shots:
                why = f'<div class="shots">{shots}</div>' + why
            if x.get("need_images"):
                why += f'<div class="sim"><span class="pill p-later">받을 이미지</span> {e(" · ".join(x["need_images"]))}</div>'
            if x.get("score") is not None:
                why = f'<div class="sim"><span class="pill p-any">근거 {x["score"]:g}</span></div>' + why
            why = "".join(f' <span class="pill p-later">{e(c["what"])} 확인</span>' for c in warn if c["what"] != "증거") + why
            return (f'<li><label class="pick"><input type="radio" name="pick-title" value="{t}" aria-label="제목: {t}">'
                    f'<span class="src {cls}">{e(src)}</span> {t}</label>{why}</li>')
        all_t = adv.get("titles", [])
        scored = bool(all_t) and isinstance(all_t[0], dict) and all_t[0].get("score") is not None
        show = title_check.arrange(all_t)[:title_check.SHOW] if scored else all_t
        titles = "".join(title_li(x) for x in show)
        rest = ""
        if scored and len(all_t) > len(show):
            rest = ('<details class="more"><summary>근거가 약해 뒤로 간 후보 ' + str(len(all_t) - len(show)) + '개</summary><ul class="faq">'
                    + "".join(f'<li>{e(x["title"])} <span class="muted">근거 {x["score"]:g} · {e(" · ".join(f"{a} {b}" for a, b in x["labels"]))}</span></li>' for x in all_t[len(show):]) + "</ul></details>")
        guide = "".join(f"<dt>{n}</dt><dd>{' · '.join(e(x) for x in adv[k])}</dd>"
                        for k, n in (("must", "꼭 넣을 것"), ("avoid", "넣지 않을 것"), ("verify", "확인할 것")) if adv.get(k))
        advice = f"""<section class="panel advice"><h2>최종 추천</h2>
<dl class="kv"><dt>시점</dt><dd>{pill(c["verdict"])} {e(c["kind"])}</dd>
<dt>골든</dt><dd>{gold_pill(g)}</dd>
<dt>페르소나 적합도</dt><dd><span class="pill {fitcls}">{e(adv.get("fit", "-"))}</span> {e(adv.get("fit_reason", ""))}</dd>
<dt>결론</dt><dd><b>{e(adv.get("decision", ""))}</b></dd>{guide}</dl>
<h2 style="margin-top:16px">추천 제목 <span class="muted" style="font-size:13px;font-weight:400">개수를 채우지 않고 검증을 다 통과한 것만 (많이 찾는 말 · 이미 통하는 제목 3개 이상 · 내 이야기) · 내 글 유사: 25% 미만 낮음, 25~39% 주의, 40% 이상은 추천 안 함</span></h2><ol class="titles">{titles}</ol>{rest}
<p class="pickhint">📌 체크한 낱말을 나중에 조사하려면 Claude에게 <b>"담아"</b>라고 말하세요 (후보함으로).<br>✍️ 쓸 제목을 ◉ 하나 고르고, 아래 「함께 쓰면 좋은 주요 검색어」·「확장 키워드」·「소제목 재료」에서 넣고 싶은 것을 ☑ 체크한 뒤 Claude에게 <b>"골랐어"</b>라고 말하세요. (새로 고침하면 선택이 지워집니다)</p>
<p class="note">페르소나 {e(r.get("persona") or "-")} 기준 · 작성 {e(adv.get("at", ""))}{" · <b>지난 조사 때의 제목이라 고를 수 없습니다. 새 데이터로 다시 만들어야 합니다</b>" if adv.get("carried") else ""}</p></section>"""
    else:
        advice = ('<section class="panel advice"><h2>최종 추천</h2><p class="muted">아직 작성되지 않았습니다. '
                  '/keyword 스킬이 페르소나를 보고 적합도·결론·추천 제목을 채웁니다.</p></section>')
    page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(r["keyword"])} · 키워드 기록</title><style>{CSS}</style></head><body><div class="wrap">
<nav><a class="btn-list" href="../키워드목록.html">← 키워드 목록으로</a></nav>
<header><div class="eyebrow">검색일 {e(r["date"])} {e(r["time"])} · 페르소나 {e(r["persona"] or "-")}</div>
<h1>{e(r["keyword"])}</h1><div>{pill(c["verdict"])} <span class="muted">{e(r["summary"])}</span></div></header>
{advice}
{_posted_html(r)}
{_change_html(r)}
{_group_html(r)}
<section class="panel"><h2>판정 근거</h2><ul class="reasons">{"".join(f"<li>{e(x)}</li>" for x in c["reasons"])}</ul></section>
<section class="grid2">
 <div class="panel"><h2>검색량 · 경쟁</h2><dl class="kv">
  <dt>월 검색량</dt><dd><b>{int(v["total"]):,}</b> (PC {int(v["pc"]):,} / 모바일 {int(v["mobile"]):,})</dd>
  <dt>월 광고클릭</dt><dd>{v["clicks"]} · 광고경쟁 {e(str(v["comp"]))}</dd>
  <dt>블로그 누적</dt><dd>{(r["docs"] or 0):,}건</dd><dt>최근 발행</dt><dd>{recent}</dd>
  <dt>골든</dt><dd>{gold_pill(g)} 공급지수 {e(supply)} (최근 30일 발행 ÷ 월 검색)</dd><dt>정면 글</dt><dd>상위 {fr[2]}개 중 <b>{fr[0]}</b> (제목에 키워드 그대로) · 낱말 모두 {fr[1]}</dd><dt>유형 · 추세</dt><dd>{e(c["kind"])} · {e(c["trend"])}</dd></dl></div>
 <div class="panel"><h2>누가 검색하나</h2>{gender}<div style="display:grid;gap:5px;margin-top:12px">{ages}</div>
  <p class="note">기준 키워드(날씨·뉴스·유튜브) 대비 상대값 · 연령 평균=1.0</p></div>
</section>
<section class="panel"><h2>3년 월별 검색 추이 (데이터랩 지수)</h2><svg id="tr" class="chart" viewBox="0 0 900 290" role="img" aria-label="월별 검색 추이"></svg>
<p class="note">최고점=100 · 점에 마우스를 올리면 월·값 · 주황 점 = 이번 달(진행 중)</p>
{_month_strip(r["trend_months"])}</section>
{top_html or f'<section class="panel"><h2>관련 자료 · 상위 노출 글</h2><div class="tablebox"><table><thead><tr><th>제목</th><th>블로그</th><th>날짜</th></tr></thead><tbody>{posts}</tbody></table></div></section>'}
{home_html(r)}
{kin_html(r)}
{cafe_html(r)}
{serp_html(r)}
{yt_html}
{exp_html}
<section class="panel"><h2>연관 키워드</h2><div class="tablebox"><table><thead><tr><th>키워드</th><th>월 검색</th><th>경쟁</th></tr></thead><tbody>{rel}</tbody></table></div></section>{notes}
{history}
<nav><a class="btn-list" href="../키워드목록.html">← 키워드 목록으로</a></nav>
<footer class="note">데이터: docs/20.working/21.scraped/keywords/{e(fname)}.json</footer></div>
<script>
const M={json.dumps(r["trend_months"], ensure_ascii=False)};const NS="http://www.w3.org/2000/svg";const s=document.getElementById("tr");
function el(t,a,x){{const n=document.createElementNS(NS,t);for(const k in a)n.setAttribute(k,a[k]);if(x!=null)n.textContent=x;s.appendChild(n);return n}}
const W=900,Hh=290,L=36,R=14,T=12,B=50,mx=Math.max(1,...M.map(d=>d[1]));const X=i=>L+i*(W-L-R)/Math.max(1,M.length-1),Y=v=>T+(mx-v)*(Hh-T-B)/mx;
[0,.5,1].forEach(f=>{{el("line",{{x1:L,x2:W-R,y1:Y(mx*f),y2:Y(mx*f),stroke:"var(--line)"}});el("text",{{x:L-6,y:Y(mx*f)+4,"text-anchor":"end","font-size":11,fill:"var(--muted)"}},Math.round(mx*f))}});
const base=Hh-B;
M.forEach((d,i)=>{{const m=+d[0].slice(5,7);
  if(m===1){{el("line",{{x1:X(i),x2:X(i),y1:T,y2:base+22,stroke:"var(--line)","stroke-dasharray":"3 3"}});
    el("text",{{x:X(i)+3,y:Hh-6,"font-size":12,"font-weight":700,fill:"var(--fg)"}},d[0].slice(0,4)+"년")}}
  el("text",{{x:X(i),y:base+16,"text-anchor":"middle","font-size":10,fill:m===1?"var(--fg)":"var(--muted)"}},m)}});
el("text",{{x:L-6,y:base+16,"text-anchor":"end","font-size":10,fill:"var(--muted)"}},"월");
el("polyline",{{points:M.map((d,i)=>X(i)+","+Y(d[1])).join(" "),fill:"none",stroke:"var(--accent)","stroke-width":2.5,"stroke-linejoin":"round"}});
M.forEach((d,i)=>{{const last=i===M.length-1;const c=el("circle",{{cx:X(i),cy:Y(d[1]),r:last?4.5:3,fill:last?"var(--now)":"var(--accent)"}});
  const t=document.createElementNS(NS,"title");t.textContent=d[0].slice(0,4)+"년 "+(+d[0].slice(5,7))+"월: "+Math.round(d[1])+(last?" (진행 중)":"");c.appendChild(t)}});
</script></body></html>"""
    os.makedirs(DETAIL_DIR, exist_ok=True)
    with open(os.path.join(DETAIL_DIR, fname + ".html"), "w", encoding="utf-8") as f:
        f.write(page)


# ------------------------------------------------------------------ 글 계획 (제목 + 일정, 누적)
PLAN = os.path.join(STATE, ".content_plan.json")
WD = "월화수목금토일"


def load_plan():
    if os.path.exists(PLAN):
        with open(PLAN, encoding="utf-8-sig") as f:
            return json.load(f).get("items", [])
    return []


def save_plan(items):
    os.makedirs(STATE, exist_ok=True)
    with open(PLAN, "w", encoding="utf-8") as f:
        json.dump({"items": items}, f, ensure_ascii=False, indent=2)


def plan_add(title, keyword, start, end, persona=None):
    items = [i for i in load_plan() if i["title"] != title]
    items.append({"title": title, "keyword": keyword, "start": start, "end": end or start,
                  "persona": persona, "status": "예정", "added": datetime.now().strftime("%Y-%m-%d")})
    save_plan(items)


def plan_done(title):
    items = load_plan()
    for i in items:
        if i["title"] == title:
            i["status"] = "완료"
    save_plan(items)


def _d(s):
    d = datetime.strptime(s, "%Y-%m-%d")
    return f"{d.month}.{d.day}({WD[d.weekday()]})"


STALE_DAYS = 30
AGE_ORDER = list(AGES.values())


def load_records():
    """[(rec, fname)] 전체 — 최신순."""
    recs = []
    if os.path.isdir(DATA_DIR):
        for fn in os.listdir(DATA_DIR):
            if fn.endswith(".json"):
                with open(os.path.join(DATA_DIR, fn), encoding="utf-8") as f:
                    recs.append((json.load(f), fn[:-5]))
    recs.sort(key=lambda x: (x[0]["date"], x[0].get("time", "")), reverse=True)
    return recs


def history_for(keyword):
    return [(r, fn) for r, fn in load_records() if r["keyword"] == keyword]


def age_short(t):
    """평균 이상 연령대를 붙어 있는 구간끼리 합쳐 짧게: 13-18·19-24·45-49·50-54 → 13-24 · 45-54"""
    if not t:
        return "-"
    hi = [a for a in AGE_ORDER if t["ages"].get(a, 0) >= 1.0]
    if not hi:
        return "고르게"
    groups, cur = [], [hi[0]]
    for a in hi[1:]:
        if AGE_ORDER.index(a) == AGE_ORDER.index(cur[-1]) + 1:
            cur.append(a)
        else:
            groups.append(cur); cur = [a]
    groups.append(cur)
    return " · ".join(f"{g[0].split('-')[0]}-{g[-1].split('-')[1]}" for g in groups)


def gender_short(t):
    if not t:
        return "-"
    if t["female"] >= 60:
        return f"여 {t['female']}%"
    if t["male"] >= 60:
        return f"남 {t['male']}%"
    return "비슷"


def bucket(r, done_keywords, posted=False):
    """지금 쓰기 / 발행함 / 시즌 대기 / 보관"""
    if posted:
        return "posted", ""
    v = r["classify"]["verdict"]
    age = (datetime.now() - datetime.strptime(r["date"], "%Y-%m-%d")).days
    if r["keyword"] in done_keywords:
        return "archive", "작성 완료"
    if age > STALE_DAYS:
        return "archive", "다시 조사 필요"
    if v == "피하기":
        return "archive", "피하기"
    if r["classify"]["kind"] == "최신성" and golden(r)[0].startswith("레드오션"):
        return "archive", "이미 포화"
    if v.endswith("하순"):
        m = int(v.split("월")[0])
        return ("now", "") if m == datetime.now().month else ("wait", "")
    return "now", ""


def _rank(r):
    v = r["classify"]["verdict"]
    vr = 0 if v == "당장" else 1 if v.endswith("하순") else 2 if v == "언제든" else 3
    gr = {"골든": 0, "좋음": 1, "보통": 2, "레드오션": 3}.get(golden(r)[0].split("·")[0], 4)
    return (vr, gr, -r["volume"]["total"])  # 데이터만으로 정렬 (페르소나 무관)


def _plan_html(latest):
    today = datetime.now().date()
    week_end = today + timedelta(days=7)
    items = [i for i in sorted(load_plan(), key=lambda x: x["start"])
             if i.get("status") != "완료" and (i.get("persona") or DEFAULT_PERSONA) == PERSONA]

    def li(i):
        late = datetime.strptime(i["end"], "%Y-%m-%d").date() < today
        when = _d(i["start"]) if i["start"] == i["end"] else f"{_d(i['start'])} ~ {_d(i['end'])}"
        title = H.escape(i["title"])
        if i["keyword"] in latest:
            title = f'<a href="상세/{H.escape(latest[i["keyword"]])}.html">{title}</a>'
        return (f'<li><span class="when{" late" if late else ""}">{when}{" · 지남" if late else ""}</span>'
                f'<span class="ttl">{title}</span></li>')

    week = [i for i in items if datetime.strptime(i["start"], "%Y-%m-%d").date() <= week_end]
    shown, rest = week[:5], week[5:] + [i for i in items if i not in week]
    more = (f'<details class="more"><summary>전체 일정 보기 ({len(rest)})</summary><ul class="plan">'
            f'{"".join(li(i) for i in rest)}</ul></details>') if rest else ""
    body = "".join(li(i) for i in shown) or '<li class="muted">이번 주 일정 없음</li>'
    return f'<section class="panel plan now"><h2>이번 주 쓸 글</h2><ul class="plan">{body}</ul>{more}</section>'


def vol_move(r):
    p = previous(r)
    if not p or not p["volume"]["total"]:
        return ""
    d = (r["volume"]["total"] - p["volume"]["total"]) / p["volume"]["total"] * 100
    return "" if abs(d) < 1 else f'<div class="muted" style="font-size:12.5px">{"▲" if d > 0 else "▼"}{abs(d):.0f}%</div>'


def _todo_html(records, ts, latest):
    """맨 위 「오늘 할 일」 — 없으면 한 줄"""
    e = H.escape
    td = M.todos(records, ts, big_change)
    cls = {0: "p-now", 1: "p-later", 2: "p-any"}

    def li(x):
        lv, kind, what, why, kw = x
        t = f'<a href="상세/{e(latest[kw])}.html">{e(what)}</a>' if kw in latest else e(what)
        return f'<li><span class="pill {cls[lv]}">{e(kind)}</span> <span class="ttl">{t}</span> <span class="muted">{e(why)}</span></li>'
    body = "".join(li(x) for x in td[:6]) or '<li class="muted">지금 할 일이 없습니다</li>'
    more = f'<details class="more"><summary>나머지 {len(td) - 6}개</summary><ul class="todo">{"".join(li(x) for x in td[6:])}</ul></details>' if len(td) > 6 else ""
    return f'<section class="panel todo"><h2>오늘 할 일 <span class="muted" style="font-weight:400;font-size:14px">{len(td)}개</span></h2><ul class="todo">{body}</ul>{more}</section>'


def _material_html():
    """만드는 과정 글감 — 아직 글로 바꾸지 않은 빌드 로그"""
    e, ms = H.escape, M.materials()
    if not ms or PERSONA != "샘플페르소나":
        return ""
    li = "".join(f'<li><span class="when">{e(m["date"][5:].replace("-", "."))}</span><span class="ttl">{e(m["title"])}'
                 f'<span class="muted"> · 막힌 이야기 {m["trouble"]}개</span>'
                 + (f'<div class="muted">{"<br>".join(e(x) for x in m["ideas"][:8])}</div>' if m["ideas"] else "") + '</span></li>' for m in ms)
    return (f'<section class="panel"><details class="more"><summary><b>만드는 과정 글감 {len(ms)}개</b> '
            f'<span class="muted">아직 글로 쓰지 않은 빌드 로그 · /buildpost 로 글이 됩니다</span></summary><ul class="plan">{li}</ul></details></section>')


def _posted_html(r):
    e = H.escape
    mine = M.posts_of(r["keyword"], M.tracks(PERSONA))
    if not mine:
        return ""
    rows = "".join(f'<tr><td><a href="{e(t["url"])}" target="_blank" rel="noopener">{e(t["title"])}</a></td><td class="num">{e(t["published"])}</td>'
                   f'<td>{e(" → ".join(f"D+{d} {M.rank_word(k)}" for d, k in M.points(t)) or "아직 안 잼")}</td></tr>' for t in mine)
    return (f'<section class="panel"><h2>이 키워드로 발행한 글</h2><div class="tablebox"><table><thead><tr><th>글</th><th>발행</th><th>순위</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div><p class="note">블로그 검색 정확도순(공식 API, 100위까지) · 발행 뒤 1·3·7·30일에 잽니다</p></section>')


def previous(r):
    """같은 키워드의 바로 앞 조사 (다른 날짜)"""
    old = [x for x, _ in history_for(r["keyword"]) if x["date"] < r["date"]]
    return old[0] if old else None


def changes(r, p=None):
    """지난 조사 → 이번 조사. [(항목, 지난, 이번, 변화 글, 좋고 나쁨 +1/0/-1)]. 값이 없는 쪽이 있으면 비교하지 않는다"""
    p = p or previous(r)
    if not p:
        return None, []
    rows = []

    def num(name, a, b, unit="", good_up=None, pct=False):
        if a is None or b is None:
            return
        d = b - a
        if not d:
            txt, sign = "그대로", 0
        else:
            txt = f"{'▲' if d > 0 else '▼'} {abs(d):,.2f}".rstrip("0").rstrip(".") + unit
            if pct and a:
                txt += f" ({d / a * 100:+.0f}%)"
            sign = 0 if good_up is None else (1 if (d > 0) == good_up else -1)
        f = lambda v: f"{v:,.2f}".rstrip("0").rstrip(".") + unit
        rows.append((name, f(a), f(b), txt, sign))
    num("월 검색량", p["volume"]["total"], r["volume"]["total"], "회", True, True)
    sup = lambda x: None if golden(x)[1] == "-" else float(golden(x)[1].split()[0])
    num("공급지수 (낮을수록 쓰기 쉬움)", sup(p), sup(r), "", False)
    fp, fr = front_posts(p), front_posts(r)
    if fp[2] and fr[2]:
        num(f"정면 글 (상위 {fr[2]}개 제목에 그대로)", fp[0], fr[0], "개", False)
    ta = lambda x, k: (x.get("top_analysis") or {}).get(k)
    if ta(p, "checked") and ta(r, "checked"):
        num("상위 글 중 최근 30일", ta(p, "recent_ratio"), ta(r, "recent_ratio"), "%")
        num("상위 글 평균 글자", ta(p, "avg_chars"), ta(r, "avg_chars"), "자")
        num("상위 글 평균 사진", ta(p, "avg_photos"), ta(r, "avg_photos"), "장")
    hp, hr = p.get("home"), r.get("home")
    if hp and hr and hp["at"][:10] != hr["at"][:10]:
        num("홈판 (그대로+낱말 모두)", hp["levels"][0] + hp["levels"][1], hr["levels"][0] + hr["levels"][1], "개")
    for name, a, b in (("시점", p["classify"]["verdict"], r["classify"]["verdict"]), ("추세", p["classify"]["trend"], r["classify"]["trend"]), ("골든", golden(p)[0], golden(r)[0])):
        if a != b:
            rows.append((name, a, b, "바뀜", 0))
    return p, rows


def top_moves(r, p):
    """상위 10개 글: (새로 들어온 것, 빠진 것, 남은 수)"""
    key = lambda x: re.sub(r"^https?://(m\.)?", "", x["link"] or "")
    a, b = {key(x): x for x in p.get("top_posts", [])}, {key(x): x for x in r.get("top_posts", [])}
    return [b[k] for k in b if k not in a], [a[k] for k in a if k not in b], len(set(a) & set(b))


def big_change(r):
    """눈여겨볼 변화 한 줄 (없으면 None)"""
    p, rows = changes(r)
    if not p:
        return None
    out = []
    a, b = p["volume"]["total"], r["volume"]["total"]
    if a >= 100 and abs(b - a) / a >= 0.3:
        out.append(f"검색량 {(b - a) / a * 100:+.0f}%")
    fa, fb = front_posts(p), front_posts(r)
    if fa[2] and fb[2] and abs(fa[0] - fb[0]) >= 3:
        out.append(f"정면 글 {fa[0]} → {fb[0]}")
    out += [f"{n} {x} → {y}" for n, x, y, t, _ in rows if t == "바뀜" and n in ("시점", "골든")]
    return " · ".join(out) or None


def _change_html(r):
    e = H.escape
    p, rows = changes(r)
    if not p:
        return ""
    cls = {1: "p-now", -1: "p-skip", 0: "p-any"}
    tr = "".join(f'<tr><td>{e(n)}</td><td class="num">{e(str(a))}</td><td class="num"><b>{e(str(b))}</b></td><td><span class="pill {cls[g]}">{e(t)}</span></td></tr>' for n, a, b, t, g in rows)
    new, gone, stay = top_moves(r, p)
    li = lambda xs: "".join(f'<li><a href="{e(x["link"])}" target="_blank" rel="noopener">{e(x["title"])}</a> <span class="muted">{e(x.get("date") or "")}</span></li>' for x in xs) or '<li class="muted">없음</li>'
    days = (datetime.strptime(r["date"], "%Y-%m-%d") - datetime.strptime(p["date"], "%Y-%m-%d")).days
    return f"""<section class="panel"><h2>지난 조사와 비교 <span class="muted" style="font-weight:400;font-size:14px">{e(p["date"][5:].replace("-", "."))} → {e(r["date"][5:].replace("-", "."))} · {days}일 사이</span></h2>
<div class="tablebox"><table><thead><tr><th>항목</th><th>지난</th><th>이번</th><th>변화</th></tr></thead><tbody>{tr}</tbody></table></div>
<h3 class="subh">상위 10개 글: {stay}개 그대로 · {len(new)}개 새로 들어옴</h3><ul class="faq">{li(new)}</ul>
<details class="more"><summary>빠진 글 {len(gone)}개</summary><ul class="faq">{li(gone)}</ul></details>
<p class="note">월 검색량은 최근 30일 합계라 며칠 사이에는 조금만 움직입니다 · 회색 = 우리에게 불리한 쪽, 파랑 = 참고</p></section>"""


def _group_html(r):
    """같은 묶음의 키워드 (위·아래)"""
    e = H.escape
    recs = {}
    for x, fn in load_records():
        recs.setdefault(x["keyword"], (x, fn))
    cands = {c["keyword"]: c for c in M.candidates(PERSONA, recs)}
    names = list(recs) + list(cands)
    kw = r["keyword"]
    up, down = M.parent_of(kw, names), [k for k in names if M.parent_of(k, names) == kw]
    if not up and not down:
        return ""

    def li(k):
        if k in recs:
            return f'<a class="cochip" href="{e(recs[k][1])}.html"><b>{e(k)}</b> <span class="muted">월 {int(recs[k][0]["volume"]["total"]):,}</span></a>'
        return f'<span class="cochip"><b>{e(k)}</b> <span class="muted">후보 · 월 {M.vol_text(cands[k]["volume"])}</span></span>'
    return ('<section class="panel"><h2>키워드 묶음</h2>' + (f'<h3 class="subh">큰 키워드</h3><div class="cochips">{li(up)}</div>' if up else "")
            + (f'<h3 class="subh">작은 키워드</h3><div class="cochips">{"".join(li(k) for k in down)}</div>' if down else "") + "</section>")


def home_short(r):
    h = r.get("home")
    return "-" if not h else f'{h["levels"][0] + h["levels"][1]} / {h["levels"][2]}'


def render_index():
    e = H.escape
    recs = load_records()
    latest_rec, latest, count = {}, {}, defaultdict(int)
    for r, fn in recs:  # 최신순 → 키워드별 첫 번째가 최신
        count[r["keyword"]] += 1
        if r["keyword"] not in latest_rec:
            latest_rec[r["keyword"]], latest[r["keyword"]] = r, fn
    plans = [i for i in load_plan() if (i.get("persona") or DEFAULT_PERSONA) == PERSONA]
    done_kw = {k for k in {i["keyword"] for i in plans}
               if all(i["status"] == "완료" for i in plans if i["keyword"] == k)}

    ts = M.tracks(PERSONA)
    rows, tabs = [], defaultdict(int)
    cands = {c["keyword"]: c for c in M.candidates(PERSONA, latest_rec)}
    # 같은 대상을 조사한 키워드는 한 줄로 (12-08) — 대표 = 추천 제목이 있는 가장 최근 기록, 나머지는 그 줄 안 칩
    mates = {}
    for g in M.same_subject(list(latest_rec)):
        adv = lambda k: (latest_rec[k].get("advice") or {})
        rep = max(g, key=lambda k: (bool(adv(k)) and not adv(k).get("carried"), adv(k).get("at", ""), latest_rec[k]["date"] + latest_rec[k].get("time", ""), latest_rec[k]["volume"]["total"]))
        mates[rep] = [k for k in g if k != rep]
    names = list(mates) + [k for k in cands if k not in latest_rec]
    order = M.tree(names, lambda k: (0,) + _rank(latest_rec[k]) if k in latest_rec else (1, 0, 0, -cands[k]["volume"]))
    for kw, depth in order:
        pad = f' style="padding-left:{16 + depth * 22}px"' if depth else ""
        up = f'<div class="muted" style="font-size:12.5px">{e(M.parent_of(kw, names))} 묶음</div>' if depth else ""
        if kw in cands:
            c = cands[kw]
            tabs["cand"] += 1
            rows.append(f'<tr data-k="{e(kw)}" data-b="cand" data-d="{e(c["added"])}" data-v="{c["volume"]}"><td{pad}><b>{e(kw)}</b>{up}</td>'
                        f'<td colspan="2"><span class="pill p-any">조사 전</span> <span class="muted">{e(c["src"])}</span></td><td class="num">{M.vol_text(c["volume"])}</td>'
                        f'<td class="num">-</td><td>-</td><td>-</td><td class="num">-</td><td class="num muted">{e(c["added"][5:].replace("-", "."))}</td></tr>')
            continue
        r, fn = latest_rec[kw], latest[kw]
        mine = M.posts_of(kw, ts)
        b, why = bucket(r, done_kw, bool(mine))
        tabs[b] += 1
        g, _ = golden(r)
        c = r["classify"]
        hist = f' <span class="muted">· {count[kw]}회</span>' if count[kw] > 1 else ""
        flag = f' <span class="pill p-skip">{e(why)}</span>' if why else ""
        mate = mates.get(kw) or []
        also = ('<div class="muted" style="font-size:12.5px">함께 조사: ' + " · ".join(
            f'<a href="상세/{e(latest[k])}.html">{e(k)}</a> {int(latest_rec[k]["volume"]["total"]):,}' for k in mate) + "</div>") if mate else ""
        rows.append(
            f'<tr data-k="{e(" ".join([kw] + mate))}" data-b="{b}" data-d="{e(r["date"])}" data-v="{int(r["volume"]["total"])}">'
            f'<td{pad}><a href="상세/{e(fn)}.html"><b>{e(kw)}</b></a>{hist}{flag}{up}{also}</td>'
            f'<td title="{e(c["kind"])}">{pill(c["verdict"])}</td><td>{gold_pill(g)}</td>'
            f'<td class="num">{int(r["volume"]["total"]):,}{vol_move(r)}</td><td class="num" title="홈판 기록에서 키워드 그대로+낱말 모두 / 이어지는 말">{home_short(r)}</td><td>{e(gender_short(r["target"]))}</td>'
            f'<td>{e(age_short(r["target"]))}</td><td class="num">{"<br>".join(e(M.rank_text(t)) for t in mine[:2]) or "-"}</td><td class="num muted">{e(r["date"][5:].replace("-", "."))}</td></tr>')
    rows_html = "".join(rows) or '<tr><td colspan="9" class="muted">아직 기록이 없습니다. keyword_cli.py track "키워드" 로 추가하세요.</td></tr>'

    page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>키워드 목록</title><style>{CSS}</style></head><body><div class="wrap">
<nav class="personas">{_persona_nav()}</nav>
<header><div class="eyebrow">NaverBlogBuilder · 키워드 가이드 · 페르소나 {e(PERSONA)}</div><h1>{e(PERSONA)} 키워드 목록</h1>
<div class="muted">키워드 {len(latest_rec)}개 (같은 대상은 한 줄 · {len(mates)}줄) · 검색 {len(recs)}회 · 갱신 {datetime.now():%Y-%m-%d %H:%M}</div></header>
<details class="guide" id="guide"><summary>📖 이 페이지 보는 법 (처음이라면 먼저 읽어 주세요)</summary>
<div class="guide-body">
<h3>3단계로 쓰기</h3>
<ol class="steps">
 <li><b>맨 위 '이번 주 쓸 글'</b>부터 봅니다. 날짜가 적힌 글이 이번 주에 쓸 글입니다. 제목을 누르면 그 키워드의 상세 페이지로 갑니다.</li>
 <li>새 글감이 필요하면 <b>'지금 쓰기' 탭</b>을 봅니다. 위에 있을수록 먼저 쓰기 좋은 키워드입니다.</li>
 <li>키워드 이름을 눌러 <b>상세 페이지</b>에서 검색 추이·누가 검색하는지·상위 노출 글을 확인하고 글을 씁니다.</li>
</ol>
<h3>탭</h3>
<dl class="kv">
 <dt>지금 쓰기</dt><dd>지금 검색이 많아지는 중이거나 이번 달에 쓸 키워드</dd>
 <dt>후보</dt><dd>담아만 두고 아직 조사하지 않은 키워드. 상세 화면에서 체크하고 "담아"라고 하면 들어옵니다. 조사하면 '지금 쓰기'로 옮겨집니다</dd>
 <dt>발행함</dt><dd>이 키워드로 글을 발행해 순위를 추적하는 것</dd>
 <dt>시즌 대기</dt><dd>매년 특정 시기에 뜨는 키워드. 적힌 달이 되면 자동으로 '지금 쓰기'로 올라옵니다</dd>
 <dt>보관</dt><dd>쓰지 않는 게 좋은 키워드(수요 없음·이미 포화), 글을 다 쓴 키워드, {STALE_DAYS}일이 지나 다시 조사가 필요한 기록</dd>
</dl>
<h3>표의 칸</h3>
<dl class="kv">
 <dt>시점</dt><dd><b>당장</b> 지금 써야 함 · <b>○월 하순</b> 그때 미리 써 두기 · <b>언제든</b> 1년 내내 비슷 · <b>피하기</b> 쓰지 않기<br>
  <span class="muted">마우스를 올리면 유형이 보입니다: 최신성(반짝 이슈) / 시즌형(매년 반복) / 상시형</span></dd>
 <dt>골든</dt><dd>검색하는 사람에 비해 새 글이 얼마나 적은지. <b>골든 → 좋음 → 보통 → 레드오션</b> 순으로 쓰기 쉬움<br>
  <span class="muted">최근 30일 블로그 발행 ÷ 월 검색량: 0.3 미만 골든 · 1 미만 좋음 · 3 미만 보통 · 그 이상 레드오션. '·소량'은 월 100회 미만(지역·세부 키워드일 수 있음)</span></dd>
 <dt>월 검색</dt><dd>최근 30일 네이버 검색 횟수(PC+모바일). 제목을 누르면 많은 순으로 정렬</dd>
 <dt>홈판</dt><dd>홈판 기록에서 찾은 수. 앞 숫자는 키워드가 그대로·낱말 모두 든 것, 뒤는 이어지는 말. '-'는 홈판 기록 없이 조사한 것</dd>
 <dt>성별</dt><dd>더 많이 검색하는 성별. '비슷'은 6:4 이내</dd>
 <dt>연령</dt><dd>평균보다 많이 검색하는 연령대. 예) 13-24 · 45-54 = 학생과 학부모</dd>
 <dt>내 글 순위</dt><dd>발행한 글의 블로그 검색 순위(공식 API, 정확도순). (D+7)은 발행 7일째 값, ▲▼는 지난번과의 차이</dd>
 <dt>최근 검색</dt><dd>이 키워드를 마지막으로 조사한 날. 같은 키워드를 여러 번 조사하면 '· 2회'처럼 표시되고, 이전 결과는 상세 페이지 '검색 이력'에 있습니다</dd>
</dl>
<p class="muted">순서와 탭은 데이터(시점 → 골든 → 검색량)로만 정해집니다. 성별·연령과 골든은 네이버 공개 데이터로 추정한 값이라 참고용입니다.</p>
</div></details>
{_todo_html(list(latest_rec.values()), ts, latest)}
{_plan_html(latest)}
{_material_html()}
<section class="panel">
 <div class="toolbar">
  <div class="tabs" role="tablist">
   <button class="tab on" data-t="now" role="tab">지금 쓰기 <b>{tabs["now"]}</b></button>
   <button class="tab" data-t="cand" role="tab">후보 <b>{tabs["cand"]}</b></button>
   <button class="tab" data-t="posted" role="tab">발행함 <b>{tabs["posted"]}</b></button>
   <button class="tab" data-t="wait" role="tab">시즌 대기 <b>{tabs["wait"]}</b></button>
   <button class="tab" data-t="archive" role="tab">보관 <b>{tabs["archive"]}</b></button>
  </div>
  <input class="search" id="q" placeholder="키워드 찾기 (전체에서)" aria-label="키워드 찾기">
 </div>
 <div class="tablebox"><table><thead><tr><th>키워드</th><th>시점</th><th>골든</th>
  <th><button class="sort" data-s="v">월 검색 ↕</button></th><th>홈판</th><th>성별</th><th>연령</th><th>내 글 순위</th><th><button class="sort" data-s="d">최근 검색 ↕</button></th></tr></thead>
 <tbody id="rows">{rows_html}</tbody></table></div>
 <p class="note" id="empty" hidden>이 칸에 해당하는 키워드가 없습니다.</p>
</section>
</div>
<script>
const rows=[...document.querySelectorAll("#rows tr[data-k]")],tabs=[...document.querySelectorAll(".tab")],q=document.getElementById("q");
let cur="now";
function show(){{const s=q.value.trim();let n=0;rows.forEach(tr=>{{const ok=s?tr.dataset.k.includes(s):tr.dataset.b===cur;tr.hidden=!ok;if(ok)n++}});
document.getElementById("empty").hidden=n>0||!rows.length;tabs.forEach(b=>b.classList.toggle("on",!s&&b.dataset.t===cur))}}
tabs.forEach(b=>b.addEventListener("click",()=>{{cur=b.dataset.t;q.value="";show()}}));q.addEventListener("input",show);
let dir={{}};document.querySelectorAll(".sort").forEach(b=>b.addEventListener("click",()=>{{const k=b.dataset.s;dir[k]=-(dir[k]||1);
const tb=document.getElementById("rows");rows.slice().sort((a,c)=>{{const x=k==="v"?+a.dataset.v:a.dataset.d,y=k==="v"?+c.dataset.v:c.dataset.d;return (x>y?1:x<y?-1:0)*dir[k]}}).forEach(r=>tb.appendChild(r))}}));
show();
</script></body></html>"""
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "키워드목록.html"), "w", encoding="utf-8") as f:
        f.write(page)
    render_root()


def _persona_nav():
    links = ['<a href="../키워드목록.html">← 페르소나 선택</a>']
    for p in all_personas():
        cls = ' class="on"' if p == _folder(PERSONA) else ""
        links.append(f'<a{cls} href="../{H.escape(p)}/키워드목록.html">{H.escape(p)}</a>')
    return " ".join(links)


def render_root():
    """keywords/키워드목록.html — 페르소나별 목록으로 가는 첫 화면."""
    cur = PERSONA
    cards = []
    for p in all_personas():
        use_persona(p)
        recs = load_records()
        kws = {r["keyword"] for r, _ in recs}
        last = recs[0][0]["date"] if recs else "-"
        n_plan = len([i for i in load_plan() if (i.get("persona") or DEFAULT_PERSONA) == p and i.get("status") != "완료"])
        cards.append(f'<a class="pcard" href="{H.escape(p)}/키워드목록.html"><b>{H.escape(p)}</b>'
                     f'<span class="muted">키워드 {len(kws)}개 · 쓸 글 {n_plan}개 · 최근 {H.escape(last)}</span></a>')
    use_persona(cur)
    body = "".join(cards) or '<p class="muted">아직 기록이 없습니다.</p>'
    page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>키워드 목록</title><style>{CSS}
.pcards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;margin-top:16px}}
.pcard{{display:flex;flex-direction:column;gap:6px;padding:18px;border:1px solid var(--line);border-radius:12px;text-decoration:none;color:inherit;background:var(--card,transparent)}}
.pcard b{{font-size:18px}} .pcard:hover{{border-color:var(--accent)}}</style></head><body><div class="wrap">
<header><div class="eyebrow">NaverBlogBuilder · 키워드 가이드</div><h1>키워드 목록</h1>
<div class="muted">페르소나(블로그)마다 키워드와 글 계획을 따로 모읍니다. 고르세요.</div></header>
<div class="pcards">{body}</div></div></body></html>"""
    os.makedirs(BASE_OUT, exist_ok=True)
    with open(os.path.join(BASE_OUT, "키워드목록.html"), "w", encoding="utf-8") as f:
        f.write(page)


def add_top_analysis(keyword):
    """이미 저장된 최신 기록에 상위 10개 글 분석만 추가 (API 재호출 없이 글 본문만 읽음)."""
    hist = history_for(keyword)
    if not hist:
        raise SystemExit(f"기록 없음: {keyword}")
    r, fn = hist[0]
    r["top_analysis"] = top_analysis(keyword, r["top_posts"])
    with open(os.path.join(DATA_DIR, fn + ".json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    render_detail(r, fn)
    return r["top_analysis"]


def set_advice(keyword, advice):
    """키워드의 최신 기록에 최종 추천(적합도·결정·추천 제목)을 붙이고 페이지를 다시 만든다.
    advice = {"fit": "높음|중간|낮음", "fit_reason": str, "decision": str, "titles": [dict x5 — title_check.py 형식],
    title_check 를 통과해야 저장된다.
    (선택) "must": [꼭 넣을 것], "avoid": [넣지 않을 것], "verify": [쓰기 전에 확인할 것]}"""
    cands = []
    for fn in os.listdir(DATA_DIR):
        if fn.endswith(".json"):
            with open(os.path.join(DATA_DIR, fn), encoding="utf-8") as f:
                r = json.load(f)
            if r["keyword"] == keyword:
                cands.append((r["date"] + r.get("time", ""), fn, r))
    if not cands:
        raise SystemExit(f"기록 없음: {keyword} — 먼저 track 하세요")
    _, fn, r = max(cands)
    ok, lines, res = title_check.check(r, advice)
    if not ok:
        raise SystemExit(f"「{keyword}」 추천을 저장하지 않았습니다 — 고칠 것 {len(lines)}개\n  " + "\n  ".join(lines))
    ts = [dict(x, check=c, score=title_check.score(r, x, c), labels=title_check.labels(r, x)) for x, c in zip(advice["titles"], res)]
    advice = dict(advice, titles=sorted(ts, key=lambda t: -t["score"]))
    r["advice"] = dict(advice, at=datetime.now().strftime("%Y-%m-%d %H:%M"))
    with open(os.path.join(DATA_DIR, fn), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    render_detail(r, fn[:-5])
    return fn


def rebuild_all():
    """저장된 데이터로 모든 페르소나의 상세 페이지·목록을 다시 만든다."""
    cur = PERSONA
    for p in all_personas() or [cur]:
        use_persona(p)
        if os.path.isdir(DATA_DIR):
            for fn in os.listdir(DATA_DIR):
                if fn.endswith(".json"):
                    with open(os.path.join(DATA_DIR, fn), encoding="utf-8") as f:
                        render_detail(json.load(f), fn[:-5])
        render_index()
    use_persona(cur)