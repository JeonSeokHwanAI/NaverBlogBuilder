"""추천 제목 검증 — 데이터가 다 모였는지, 제목마다 근거·낱말·길이·유사·해 본 일·약속을 확인한다.

「고침」이 하나라도 있으면 저장하지 않는다(set_advice). 「확인」은 저장하되 화면에 표시한다.
기계가 볼 수 있는 것만 본다. 근거 글이 실제로 그런 뜻인지, 답 문장이 맞는지는 사람이 판단한다.

제목 1개 = {"title", "refs": [근거가 된 글의 주소들 (수집 데이터에 있는 것, 여러 곳일수록 셈)], "why": 근거 한 줄,
  "surprise": 놀라운 사실, "question": 읽는 사람이 물을 것, "reason": 누를 이유, "payoff": 본문 앞 20%에서 밝힐 한 문장,
  "evidence": [{"file","text"} | {"image": 장부 번호} | {"git": 커밋}], "who": 작성자|시킴|Claude|모름, "need_images": [없어서 받아야 할 이미지],
  "info_only": 경험 없이 정보만 전하는 제목이면 true}
제목·놀라운 사실·갚을 문장에 기록에 없는 마음(싫어서·답답해서 등)이나 결과를 지어내지 않는다. 기계가 못 잡으므로 쓰는 쪽이 지킨다.
"""
import difflib
import json
import os
import re
import sys
from datetime import datetime

import keyword_cli as K
import title_search
import title_sim
import cafe_data
import evidence

sys.path.insert(0, os.path.join(K.ROOT, ".claude", "skills", "write", "scripts"))
import post_check as P  # noqa: E402

SOURCES = ("블로그", "유튜브", "홈판", "카페", "지식iN")
# 2026-11-29 실측: AI 키워드 5개 검색 상위 50개 중 「후기」 0개, 홈판 공감 가운데값 후기 8.5 · 후기·방법 아님 13. 방법형은 검색에서 아직 쓰임(25개/50)이라 막지 않고 확인만.
FLAT_END = re.compile(r"(후기|과정|기록|까닭|이야기|정리|총정리)\s*[.!]*$")
SOFT_END = re.compile(r"(방법|[가-힣]는 법|이유|사용법|활용법|것|곳|말)\s*[.!]*$")
EXP = re.compile(r"제가|저는|직접|후기|(써|해|시켜|만들어|맡겨|돌려|찍어|재|앉혀)\s?(봤|본|보니|보았)|확인했|안 씁니다|씁니다|만들었|겪은|실패")
norm = lambda s: re.sub(r"\s+", "", s or "").lower()


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "write", "scripts"))
import ai_words  # noqa: E402

# 문맥 = 읽는 사람에게 무엇을 주나 (2026-11-29 사용자: 「후기나 배운것이나 글자만 틀리지 문맥은 같은 의미」)
ANGLES = ("막힘 해결", "뒤집기", "나눈 말", "궁금증", "권유", "질문", "숫자", "맡길까", "경험담")
TOLD = re.compile(r"(했더니|겼더니|켰더니|[았었]더니|해 ?봤|써 ?봤|봤습니다|했습니다|겼습니다|만들었습니다|해 ?본|써 ?본|배운)")



def series_part(t, persona):
    """페르소나 title_frame 의 고정 토막(시리즈 표시)을 찾아 (고정 토막, 나머지)를 돌려준다. 없으면 ("", t).
    틀: 「게임 이름 {몬스터} {그 화 한마디} | 시리즈 이름 {N}화」 (작성자 12-04) — 「 | 」 뒤가 고정 토막."""
    if not persona:
        return "", t
    p = os.path.join(K.ROOT, "config", "personas", f"{persona}.json")
    try:
        with open(p, encoding="utf-8") as f:
            frame = (json.load(f).get("title_frame") or {}).get("frame", "")
    except Exception:
        return "", t
    if " | " not in frame:
        return "", t
    tail = frame.split(" | ", 1)[1]
    pat = r"\s*\|\s*" + r"\d{1,3}".join(re.escape(x) for x in re.split(r"\{[^}]*\}", tail)) + r"$"
    m = re.search(pat, t)
    return (m.group(0), t[:m.start()].strip()) if m else ("", t)


def angle(x):
    """글자가 「내가 해 봤다」면 적어 낸 갈래와 상관없이 경험담"""
    a = x.get("angle")
    return "경험담" if a in ANGLES and TOLD.search(x.get("title", "")) else a if a in ANGLES else None


def arrange(ts):
    """센 순서를 지키되 같은 문맥은 앞 5개에 한 번만. 모자라면 센 것부터 채우되 경험담은 더 넣지 않는다"""
    ts = sorted(ts, key=lambda x: not (isinstance(x, dict) and x.get("by") == "작성자"))  # 작성자가 준 제목은 먼저
    first, rest, used = [], [], set()
    for x in ts:
        a = angle(x)
        if len(first) < SHOW and a and a not in used:
            used.add(a)
            first.append(x)
        else:
            rest.append(x)
    fill = [x for x in rest if angle(x) != "경험담"][:SHOW - len(first)]
    first = sorted(first, key=lambda x: -(x.get("score") or 0))
    return first + fill + [x for x in rest if x not in fill]


MIN_CAND, SHOW = 5, 5  # 2026-12-03 사용자: 「왜 제목을 하나만 주노? 강력한 제목을 달라 그랬는데」 — 검증 통과한 센 제목 여러 개(문맥이 서로 다른 5개). 11-29 「제대로 된 제목」은 질이지 개수 1개가 아님
MIN_VOL = 300  # 제목에 그대로 든 말(두 낱말 이상)의 월 검색량 문턱


def _days(d):
    try:
        return (datetime.now() - datetime.strptime(re.sub(r"\D", "", d)[:8], "%Y%m%d")).days
    except (TypeError, ValueError):
        return 9999


def refs(rec):
    """근거로 쓸 수 있는 글 {주소: (출처, 제목, 세기)} — 세기는 이 키워드와의 가까움 × 최신성. 이어지지 않는 홈판 글은 넣지 않는다"""
    out = {}
    for p in rec.get("top_posts", []):
        out[p["link"]] = ("블로그", p["title"], 1.5 if _days(p.get("date")) <= 30 else 1.0)
    for v in (rec.get("youtube") or {}).get("videos", []):
        n, d = v.get("views") or 0, _days(v.get("date"))
        out["https://www.youtube.com/watch?v=" + v["id"]] = ("유튜브", v["title"], round((1.5 if n >= 100000 else 1.0 if n >= 10000 else 0.5) * (1 if d <= 90 else 0.6 if d <= 365 else 0.3), 2))
    for i in (rec.get("home") or {}).get("match", []):
        if cafe_data.AD.search(i["title"]) or re.search(r"학원|학교|클래스|분양|모집", i["title"]):  # 홍보 글은 근거로 쓰지 않는다
            continue
        out[i["url"]] = ("홈판", i["title"], float(i["level"]))
    c = rec.get("cafe") or {}
    for i in c.get("recent", []):
        out[i["link"]] = ("카페", i["title"], 2.5 if i.get("q") else 1.5)
    for i in c.get("asked", []):
        out[i["link"]] = ("카페", i["title"], 0.7)  # 날짜 모름
    for i in (rec.get("kin") or {}).get("items", []):
        m = i["months"]
        out[i["link"]] = ("지식iN", i["title"], (3.0 if m <= 3 else 2.0 if m <= 6 else 1.0 if m <= 12 else 0.5) * (1 if i["all"] else 0.5))
    return out


def score(rec, x, check):
    """근거의 세기. 출처마다 5점까지만 세고(한 곳을 많이 달아 부풀리지 못하게), 다른 출처가 겹치면 하나에 +1"""
    R, by = refs(rec), {}
    for u in dict.fromkeys(x.get("refs") or []):
        if u in R:
            by[R[u][0]] = by.get(R[u][0], 0) + R[u][2]
    s = sum(min(v, 5) for v in by.values()) + max(0, len(by) - 1)
    for c in check:
        if c["lv"] == "확인":
            s -= 2 if c["what"] == "해 본 일" else 0 if c["what"] in ("증거", "누가") else 1
    g = evidence.judge(x)[0]
    s += 1 if g == 4 else 0.5 if g == 3 else 0
    return round(s, 1)


def labels(rec, x):
    """[(출처, 근거 수)] 많은 순"""
    R, by = refs(rec), {}
    for u in dict.fromkeys(x.get("refs") or []):
        if u in R:
            by[R[u][0]] = by.get(R[u][0], 0) + 1
    return sorted(by.items(), key=lambda z: -z[1])


def data_gate(rec, adv):
    """제목을 만들기 전에 모여 있어야 하는 것. 빠진 것 목록"""
    miss, today = [], datetime.now().strftime("%Y-%m-%d")
    if rec["date"] != today:
        miss.append(f"오늘 조사한 기록이 아님 ({rec['date']}) → track")
    if not rec.get("top_posts"):  # NAVER API 자료만 요구한다 (2026-11-30 사용자)
        miss.append("블로그 검색 상위 글 없음")
    if not rec.get("cafe"):
        miss.append("카페 데이터 없음 → keyword_cli.py cafe")
    if not rec.get("kin"):
        miss.append("지식iN 데이터 없음 → keyword_cli.py kin")
    return miss


def check_title(rec, x, others):
    out = []
    add = lambda lv, what, msg: out.append({"lv": lv, "what": what, "msg": msg})
    t, kw = x.get("title", "").strip(), rec["keyword"]
    R = refs(rec)
    us = list(dict.fromkeys(x.get("refs") or []))
    bad_u = [u for u in us if u not in R]
    if not us:
        add("고침", "근거", "근거 글이 없음")
    elif bad_u:
        add("고침", "근거", f"수집 데이터에 없거나 이 키워드와 이어지지 않는 글 {len(bad_u)}개: {bad_u[0][:60]}")
    else:
        for u in us:
            add("통과", "근거", f"{R[u][0]} 「{R[u][1][:44]}」 (세기 {R[u][2]:g})")
    mine = x.get("by") == "작성자"
    fr, body = series_part(t, rec.get("persona"))  # 작성자가 정한 시리즈 틀(페르소나 title_frame) — 시리즈 표시는 고정
    miss = [w for w in kw.split() if norm(w) not in norm(t)]
    add(("확인" if mine else "고침") if len(miss) == len(kw.split()) else "확인" if miss else "통과", "낱말", f"빠진 낱말 {', '.join(miss)}" if miss else "키워드 낱말 모두")
    if fr:  # 시리즈 제목은 시리즈 표시를 뺀 본문 길이만 잰다
        back = body
        add("통과" if 15 <= len(back) <= 40 else "고침" if len(back) > 45 or len(back) < 12 else "확인", "길이", f"시리즈 표시 뺀 본문 {len(back)}자 (전체 {len(t)}자)")
    else:
        add("통과" if 15 <= len(t) <= 40 else "고침" if len(t) > 45 or len(t) < 12 else "확인", "길이", f"{len(t)}자")
    hit = [] if mine else [h for h in ai_words.find(body, title=True)]
    add("고침" if hit else "통과", "AI 말", f"쓰지 않는 말 {', '.join(hit)}" if hit else "AI가 쓰는 말 없음")
    s = title_search.check(t, kw)
    best = max([(n, p) for n, p in s["spec"]] + [(n, p) for p, n in s["big"] if " " in p], default=(0, ""))
    add("통과" if best[0] >= MIN_VOL else "확인" if mine else "고침", "찾는 말", f"제목에 든 「{best[1]}」 월 {best[0]:,}회" + ("" if best[0] >= MIN_VOL else f" — {MIN_VOL}회가 안 됨, 찾는 사람이 거의 없는 제목"))
    add("통과", "제목 그대로 검색", f"상위 10개 중 같은 말을 다룬 글 {s['front']}개 · 홈판 기록 {len(s['home'])}개")
    # 초보에게 아무도 안 쓴 자리는 위험하다(2026-11-29 사용자). 이미 통하는 제목을 본으로 삼고 그 안에 내 이야기를 넣는다. 카페·지식iN 은 본으로 세지 않는다.
    model = [u for u in us if u in R and R[u][0] in ("블로그", "유튜브", "통합검색", "홈판")]
    add("통과" if len(model) >= 3 else "확인" if mine else "고침", "본으로 삼은 제목", " / ".join(R[u][1][:40] for u in model[:5]) if model else "없음")
    for k, n in (("form", "빌린 제목 꼴"), ("only", "내 이야기")):
        if len((x.get(k) or "").strip()) < 15:
            add("고침", n, "잰 근거가 비어 있음")
        else:
            add("통과", n, x[k])
    flat, soft = FLAT_END.search(t), SOFT_END.search(t)
    add("고침" if flat else "확인" if soft else "통과", "끝말", f"「{(flat or soft).group(1)}」로 끝남 → 결과·반전·실제 말·질문으로 끝내기" if flat or soft else "결과·반전·말·질문으로 끝남")
    bad = re.search(P.CLICKBAIT, t) or re.search(P.BANNED["공포 압박"], t) or re.search(P.BANNED["당신"], t)
    if bad:
        add("고침", "쓰지 않는 말", bad.group(0))
    sims = sorted(((difflib.SequenceMatcher(None, norm(t), norm(v[1])).ratio(), v) for v in R.values()), key=lambda z: z[0], reverse=True)
    if sims:
        s, v = sims[0]
        add("고침" if s >= 0.6 else "확인" if s >= 0.5 else "통과", "비슷함", f"가장 비슷한 글 {s:.0%} ({v[0]} 「{v[1][:30]}」)")
    me = title_sim.closest(t, rec.get("persona"))
    if me:
        m = me[0]
        g = title_sim.grade(m["ratio"])
        add({"높음": "고침", "주의": "확인", "낮음": "통과"}[g], "내 글 유사", f"{m['ratio']}% {g} — {m['date']} 「{m['title'][:40]}」")
    else:
        add("확인", "내 글 유사", "내 발행 제목을 읽지 못해 재지 못함")
    for o in others:  # 시리즈 표시(「 | 시리즈 이름 N화」)는 모두 같으니 빼고 견준다
        s = difflib.SequenceMatcher(None, norm(body), norm(series_part(o, rec.get("persona"))[1])).ratio()
        if s >= 0.7:
            add("고침", "서로 비슷", f"{s:.0%} 「{o[:26]}」")
    for k, n in (("surprise", "놀라운 사실"), ("question", "물을 것"), ("reason", "누를 이유"), ("payoff", "갚을 문장"), ("why", "근거 설명")):
        if len((x.get(k) or "").strip()) < 8:
            add("고침", n, "비어 있음")
    if x.get("payoff"):
        add("통과", "갚을 문장", x["payoff"])
    if not x.get("info_only") or EXP.search(t):  # 이 블로그는 해 본 것만 쓴다
        g, got, who = evidence.judge(x)
        for lv, msg in got:
            add("통과" if lv >= 2 else "확인" if lv == 1 else "고침", "증거", f"[{evidence.NAME[lv]}] {msg}")
        if g == 0:
            add("확인", "해 본 일", "증거가 없음 → 작성자 확인 필요")
        elif g == 1:
            add("확인", "해 본 일", "Claude가 쓴 빌드 로그뿐 → 작성자 확인 필요")
        else:
            add("통과", "해 본 일", f"{evidence.NAME[g]}까지 있음")
        add("통과" if g == 4 and who in ("작성자", "시킴") else "확인", "누가", ("" if g == 4 or who in ("모름", "Claude") else "작성자 확인 전 — ") + {"작성자": "작성자가 직접", "시킴": "작성자가 시키고 Claude가 함", "Claude": "Claude가 한 일 — 제목·본문에서 작성자가 한 것처럼 쓰지 않기", "모름": "누가 했는지 적지 않음"}[who])
        if not any("image" in e for e in x.get("evidence") or []) and not x.get("need_images"):
            add("확인", "이미지", "보여 줄 이미지가 없고, 받아야 할 이미지도 적지 않음")
    return out


def check(rec, adv):
    """(통과 여부, 줄 목록, 제목별 결과)"""
    lines = [f"[데이터] {m}" for m in data_gate(rec, adv)]
    ts = adv.get("titles") or []
    if len(ts) < MIN_CAND:
        lines.append(f"[제목] 후보가 {MIN_CAND}개보다 적음 ({len(ts)}개) — 후보를 넉넉히 만들고 센 것 {SHOW}개를 고른다")
    res = []
    for i, x in enumerate(ts, 1):
        if not isinstance(x, dict):
            lines.append(f"[{i}] 예전 형식")
            continue
        r = check_title(rec, x, [o["title"] for o in ts[:i - 1] if isinstance(o, dict)])
        res.append(r)
        lines += [f"[{i}] {c['what']}: {c['msg']} — 「{x['title'][:30]}」" for c in r if c["lv"] == "고침"]
    kinds = {angle(x) for x in ts if isinstance(x, dict)}
    if None in kinds:
        lines.append(f"[제목] angle(문맥)이 없는 제목이 있음 — {', '.join(ANGLES)}")
    return not lines, lines, res
