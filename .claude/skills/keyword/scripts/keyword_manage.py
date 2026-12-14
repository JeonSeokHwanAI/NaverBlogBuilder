"""키워드 관리 — 발행한 글·순위를 키워드에 잇고, 오늘 할 일과 글감(빌드 로그)을 뽑는다. 화면은 keyword_store 가 그린다.

근거 자료: 21.scraped/{blog_id}/post_track.json (post_track.py) · 키워드 기록 · 40.buildlog/*.md (posted 가 빈 것)
"""
import glob
import json
import os
import re
from datetime import date, datetime

import keyword_cli as K

CHECK_DAYS = (1, 3, 7, 30)   # 발행 뒤 순위를 재는 날
FRESH_DAYS, STALE_DAYS = 7, 30  # 다시 조사: 최신성 키워드 / 나머지


def norm(s):
    return re.sub(r"\s+", "", s or "").lower()


def blog_id(persona):
    try:
        with open(os.path.join(K.ROOT, "config", "personas", f"{persona}.json"), encoding="utf-8") as f:
            return json.load(f).get("blog_id")
    except (OSError, ValueError):
        return None


def tracks(persona):
    """[{logNo, title, published, keyword, days{날짜:{d,rank}}, url}] 최신 발행순"""
    b = blog_id(persona)
    p = os.path.join(K.ROOT, "docs", "20.working", "21.scraped", b or "-", "post_track.json")
    if not b or not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    out = [dict(v, logNo=k, url=f"https://blog.naver.com/{b}/{k}") for k, v in d.items()]
    return sorted(out, key=lambda x: x["published"], reverse=True)


def age(t):
    return (date.today() - datetime.strptime(t["published"][:10], "%Y-%m-%d").date()).days


def points(t):
    """이 글의 지금 키워드로 잰 값만, 날짜순 [(D+n, 순위 또는 None)]"""
    return [(v["d"], v["rank"]) for _, v in sorted(t["days"].items()) if norm(v["keyword"]) == norm(t["keyword"])]


def posts_of(kw, ts):
    return [t for t in ts if t.get("keyword") and norm(t["keyword"]) == norm(kw)]


def rank_word(r):
    return f"{r}위" if r else "100위 밖"


def rank_text(t):
    p = points(t)
    if not p:
        return "순위 안 잼"
    d, r = p[-1]
    s = rank_word(r)
    if len(p) > 1 and r and p[-2][1]:
        diff = p[-2][1] - r
        s += f" ▲{diff}" if diff > 0 else f" ▼{-diff}" if diff < 0 else " ="
    return f"{s} (D+{d})"


def fresh(r):
    """최신성 키워드인가: 데이터랩 유형이 최신성이거나 상위 글이 대부분 최근 30일 글"""
    return r["classify"]["kind"] == "최신성" or ((r.get("top_analysis") or {}).get("recent_ratio") or 0) >= 60


def due_rank(t):
    """지나간 확인 날 중 아직 안 잰 가장 최근 것"""
    past = [c for c in CHECK_DAYS if age(t) >= c]
    if not past or not t.get("keyword"):
        return None
    return past[-1] if not any(d >= past[-1] for d, _ in points(t)) else None


def todos(records, ts, moved=None):
    """records: 키워드별 최신 기록. 반환 [(급함 0~2, 종류, 글, 까닭, 키워드)]"""
    out = []
    for t in ts:
        c = due_rank(t)
        if c:
            out.append((0, "순위 재기", t["title"], f"발행 {age(t)}일째 · D+{c} 확인 안 함", t["keyword"]))
        p = points(t)
        if p and age(t) >= 30 and (p[-1][1] is None or p[-1][1] > 30):
            out.append((1, "다시 쓸지 보기", t["title"], f"30일 지났는데 {rank_text(t)}", t["keyword"]))
    for r in records:
        n = (date.today() - datetime.strptime(r["date"], "%Y-%m-%d").date()).days
        lim = FRESH_DAYS if fresh(r) else STALE_DAYS
        if n > lim:
            out.append((1, "다시 조사", r["keyword"], f"{n}일 지남 ({'최신성은' if lim == FRESH_DAYS else '보통은'} {lim}일)", r["keyword"]))
    for r in records:
        n = (date.today() - datetime.strptime(r["date"], "%Y-%m-%d").date()).days
        why = moved(r) if moved and n <= 3 else None
        if why:
            out.append((0, "크게 변함", r["keyword"], why, r["keyword"]))
    return sorted(out, key=lambda x: x[0])


def materials():
    """아직 글로 바꾸지 않은 빌드 로그 = 만드는 과정 글감"""
    out = []
    for f in sorted(glob.glob(os.path.join(K.ROOT, "docs", "40.buildlog", "*.md")), reverse=True):
        with open(f, encoding="utf-8") as h:
            s = h.read()
        g = lambda k: ((re.search(rf'^{k}:\s*"?(.*?)"?\s*(?:#.*)?$', s, re.M) or [None, ""])[1]).strip().strip('"')
        if g("posted") or not g("title"):
            continue
        trouble = len(re.findall(r"^- \*\*문제\*\*", s, re.M))
        m = re.search(r"^## 글감\s*\n(.*?)(?=^## |\Z)", s, re.M | re.S)
        ideas = re.findall(r"^- (.+)$", m.group(1), re.M) if m else []
        out.append({"title": g("title"), "date": g("date"), "file": os.path.relpath(f, K.ROOT).replace("\\", "/"), "trouble": trouble, "ideas": ideas})
    return out


# ------------------------------------------------------------------ 후보함 (조사 전)
CAND = os.path.join(K.ROOT, "docs", "20.working", "22.state", ".keyword_candidates.json")


def vol_text(v):
    """검색광고는 10회 미만을 10 으로 어림해 주므로 20 미만은 숫자로 쓰지 않는다"""
    return f"{v:,}" if v >= 20 else "20 미만"


def _cand_all():
    if not os.path.exists(CAND):
        return []
    with open(CAND, encoding="utf-8-sig") as f:
        return json.load(f).get("items", [])


def _cand_save(items):
    os.makedirs(os.path.dirname(CAND), exist_ok=True)
    with open(CAND, "w", encoding="utf-8") as f:
        json.dump({"items": items}, f, ensure_ascii=False, indent=1)


def candidates(persona, known=()):
    """이미 조사한 키워드는 후보에서 뺀다"""
    k = {norm(x) for x in known}
    return [c for c in _cand_all() if c.get("persona") == persona and norm(c["keyword"]) not in k]


def cand_add(persona, words, src, known=()):
    """검색량을 재서 담는다. 반환 (담은 것, 건너뛴 것[(낱말, 까닭)])"""
    items, added, skip = _cand_all(), [], []
    have = {norm(c["keyword"]) for c in items if c.get("persona") == persona}
    done = {norm(x) for x in known}
    todo = []
    for w in dict.fromkeys(x.strip() for x in words if x.strip()):
        if norm(w) in done:
            skip.append((w, "이미 조사함"))
        elif norm(w) in have:
            skip.append((w, "이미 후보"))
        else:
            todo.append(w)
    for i in range(0, len(todo), 5):
        part = todo[i:i + 5]
        vol = {norm(r["keyword"]): r["total"] for r in K.searchad(part)}
        for w in part:
            c = {"keyword": w, "persona": persona, "src": src, "added": date.today().isoformat(), "volume": int(vol.get(norm(w), 0))}
            items.append(c)
            added.append(c)
    _cand_save(items)
    return added, skip


def cand_remove(persona, words):
    d = {norm(w) for w in words}
    items = _cand_all()
    left = [c for c in items if not (c.get("persona") == persona and norm(c["keyword"]) in d)]
    _cand_save(left)
    return len(items) - len(left)


# ------------------------------------------------------------------ 묶음 (큰 키워드 ▸ 작은 키워드)
def parent_of(kw, names):
    """낱말이 모두 kw 안에 들어 있는 더 짧은 키워드 중 가장 긴 것"""
    best = ""
    for p in names:
        if norm(p) != norm(kw) and len(norm(p)) < len(norm(kw)) and all(norm(w) in norm(kw) for w in p.split()) and len(norm(p)) > len(norm(best)):
            best = p
    return best or None


GENERIC = {"공략", "약점", "후기", "추천", "방법", "초보", "입문", "솔플", "솔로", "혼자", "대검", "무기", "세팅", "장비", "정리", "뜻", "가격"}


def same_subject(names):
    """같은 대상(몬스터·가게 등)을 조사한 키워드끼리 묶음 — [[키워드…]] (2026-12-08 사용자 「중첩되어 있는 키워드 … 하나로 합칠수는 없나?」)
    거의 모든 키워드에 든 공통 앞말(「게임 이름」)과 흔한 꾸밈말(공략·약점…)은 묶는 근거로 쓰지 않는다.
    「우드 투나」=「우드투나 공략」처럼 띄어쓰기만 다른 것도 같은 대상."""
    names = list(dict.fromkeys(names))
    if len(names) < 2:
        return [[n] for n in names]
    toks = {}
    for k in names:
        w = k.split()
        toks[k] = {norm(x) for x in w} | {norm(w[i] + w[i + 1]) for i in range(len(w) - 1)}
    common = {t for t in set().union(*toks.values()) if sum(t in norm(k) for k in names) > max(3, len(names) // 3)}
    root = {k: k for k in names}

    def find(k):
        while root[k] != k:
            root[k] = root[root[k]]
            k = root[k]
        return k
    for a in names:
        for t in toks[a]:
            if len(t) < 2 or t in common or t in GENERIC or any(t in norm(g) for g in GENERIC if len(t) < len(norm(g))):
                continue
            for b in names:
                if b != a and t in norm(b):
                    root[find(b)] = find(a)
    out = {}
    for k in names:
        out.setdefault(find(k), []).append(k)
    return list(out.values())


def tree(names, rank):
    """[(키워드, 깊이)] — 부모 바로 아래에 자식. rank 는 정렬 기준 함수"""
    par = {k: parent_of(k, names) for k in names}
    kids = {}
    for k, p in par.items():
        kids.setdefault(p, []).append(k)
    out = []

    def walk(k, d):
        out.append((k, d))
        for c in sorted(kids.get(k, []), key=rank):
            walk(c, d + 1)
    for k in sorted(kids.get(None, []), key=rank):
        walk(k, 0)
    return out
