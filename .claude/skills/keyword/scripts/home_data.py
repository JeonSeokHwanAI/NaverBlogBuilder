"""키워드 검색에 붙이는 홈판 데이터 — home_look.py 가 모은 기록(99.private/홈판/*.json, 개인 용도)에서 키워드와 이어지는 것을 찾는다.

홈판 검색 API 는 없다(NAVER API HUB 목록 2026-11-24 확인). 그래서 작업창 탭에서 읽어 쌓은 기록 안에서만 찾는다.
기록은 로그인한 사람에게 맞춘 화면의 일부라 「0개 = 홈판에 없다」가 아니다.
"""
import glob
import json
import os
import re
import sys
from datetime import date, datetime

import keyword_cli as K

HOME = os.path.join(K.ROOT, "docs", "90.reference", "99.private", "홈판")
ALIAS = {"클로드": "claude", "제미나이": "gemini", "챗gpt": "chatgpt", "스킬": "skill", "포토샵": "photoshop", "코덱스": "codex", "커서": "cursor"}
# 혼자서는 뜻이 넓어 관련 글로 보지 않는 낱말
WIDE = set("코드 블로그 무료 사용법 방법 만들기 추천 후기 정리 비교 가격 ai 활용 프로그램 앱 이미지 사진 글쓰기 자동화 초보 설치 하는법 종류 사이트 파일 사용 기능 작업 설정 정보 최신 이용 업무 다운로드".split())
TOPIC = re.compile(r"클로드|claude|챗\s?gpt|chatgpt|gpt|제미나이|gemini|코덱스|codex|퍼플렉시티|미드저니|노트북\s?lm|생성형|인공지능|\bAI\b|AI ?(글|이미지|영상|도구|앱|글래스|브리핑|에이전트)|바이브\s?코딩|포토샵|썸네일|캡컷|프롬프트|업무 ?자동화", re.I)
STOP = re.compile(r"^(후기|솔직|가격|사용|추천|리뷰|정리|비교|방법|기능|강력한|쉬운|시점|종료|전환|제작|수동|얘기가|조금|좀|다르지|신기하긴|한데|만|원이면|이유|무료|with|the|and)$", re.I)


def norm(s):
    s = re.sub(r"\s+", "", s or "").lower()
    for a, b in ALIAS.items():
        s = s.replace(a, b)
    return s


def snapshots(days=30):
    out = []
    for f in sorted(glob.glob(os.path.join(HOME, "*.json"))):
        try:
            with open(f, encoding="utf-8") as h:
                d = json.load(h)
            at = datetime.strptime(d["at"], "%Y-%m-%d %H:%M")
        except Exception as ex:
            print(f"[경고] 홈판 기록을 읽지 못함 {os.path.basename(f)}: {ex}", file=sys.stderr)
            continue
        if (datetime.now() - at).days <= days:
            out.append((at, d))
    return out


def latest():
    s = snapshots(3650)
    return s[-1][0] if s else None


def items(days=30):
    """기간 안의 홈판 항목 (같은 글은 한 번, 본 횟수 포함)"""
    got = {}
    for at, d in snapshots(days):
        for it in d.get("items", []):
            x = got.setdefault(it["url"], dict(it, seen=0))
            x.update({k: v for k, v in it.items() if v is not None})
            x["seen"] += 1
            x["last"] = at.strftime("%Y-%m-%d")
    return list(got.values())


def match(kw, rec=None):
    """키워드와 이어지는 홈판 항목. 단계: 3 그대로 · 2 낱말 모두 · 1 이어지는 말"""
    words = [norm(w) for w in kw.split()]
    key = [w for w in words if w not in WIDE and len(w) >= 2]
    ta = (rec or {}).get("top_analysis") or {}
    more = {norm(c["word"]) for c in ta.get("co_keywords", [])} | {norm(w) for w in ta.get("title_words", [])}
    more |= {norm(k["word"]) for k in ((rec or {}).get("expansion") or {}).get("keywords", [])}
    more = {w for w in more if len(w) >= 3 and w not in WIDE}
    out = []
    for it in items():
        t = norm(it["title"])
        if norm(kw) in t:
            lv, why = 3, "키워드 그대로"
        elif words and all(w in t for w in words):
            lv, why = 2, "낱말 모두"
        else:
            hit = [w for w in key if w in t]
            rel = [w for w in more if w in t]
            if hit or len(rel) >= 2:
                lv, why = 1, "이어지는 말: " + ", ".join((hit + rel)[:3])
            else:
                continue
        out.append(dict(it, level=lv, why=why))
    return sorted(out, key=lambda x: (-x["level"], -(x.get("likes") or 0)))


def topic_items():
    """우리 분야(AI·이미지 도구) 글 중 홈판에 뜬 것 — 키워드와 상관없이 글감 확인용"""
    return [i for i in items() if i["type"] in ("블로그", "카페", "클립") and TOPIC.search(i["title"])]


def topic_words(limit=15):
    """위 글 제목의 주제어 + 바로 옆 낱말을 붙여 네이버 월 검색량을 잰다"""
    cand = {}
    for it in topic_items():
        tk = [w for w in re.findall(r"[0-9A-Za-z가-힣]{2,}", it["title"])]
        for i, w in enumerate(tk):
            if not TOPIC.search(w):
                continue
            for c in [w] + ([w + tk[i + 1]] if i + 1 < len(tk) and not STOP.match(tk[i + 1]) else []) + ([tk[i - 1] + w] if i and not STOP.match(tk[i - 1]) else []):
                c = re.sub(r"(의|를|을|은|는|이|가|로|으로|에서)$", "", c)
                if 3 <= len(c) <= 16:
                    cand.setdefault(c.upper(), it["title"])
    names, vol = list(cand)[:30], {}
    for i in range(0, len(names), 5):
        try:
            vol.update({r["keyword"].upper(): r["total"] for r in K.searchad(names[i:i + 5])})
        except SystemExit:
            break
    return sorted(({"word": n, "volume": int(vol[n]), "from": cand[n]} for n in names if vol.get(n, 0) >= 30), key=lambda x: -x["volume"])[:limit]


def pack(kw, rec=None):
    """키워드 기록에 저장할 묶음"""
    at = latest()
    if not at:
        return None
    al, m = items(), match(kw, rec)
    return {"at": at.strftime("%Y-%m-%d %H:%M"), "old_days": (date.today() - at.date()).days, "total": len(al),
            "kinds": {k: sum(i["type"] == k for i in al) for k in ("블로그", "카페", "클립", "숏텐츠")},
            "levels": [sum(i["level"] == n for i in m) for n in (3, 2, 1)], "match": m[:12],
            "topic": sorted(topic_items(), key=lambda x: x.get("age") if x.get("age") is not None else 99)[:12], "words": topic_words()}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for kw in (x.strip() for x in " ".join(sys.argv[1:]).split(",")):
        p = pack(kw)
        if not p:
            sys.exit("홈판 기록 없음 — blogstat/scripts/home_look.py 를 먼저 실행")
        print(f"## {kw} — 홈판 기록 {p['at']} · 항목 {p['total']}개 {p['kinds']}")
        print("그대로 {} · 낱말 모두 {} · 이어지는 말 {}".format(*p["levels"]))
        for i in p["match"]:
            print(f"  [{i['src']} {i['type']}] {i['why']} | 공감 {i.get('likes')} | {i['title'][:70]}")
        print("우리 분야:", *(f"\n  [{i['src']} {i['type']}] {i['title'][:70]}" for i in p["topic"]))
        print("낱말 검색량:", [(w["word"], w["volume"]) for w in p["words"]])
