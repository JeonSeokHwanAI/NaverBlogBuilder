"""키워드 검색에 붙이는 지식iN 데이터 (공식 API) — 질문 제목만 쓴다. 답변은 광고가 많아 쓰지 않는다.

API 는 날짜를 주지 않는다. 질문 번호(docId)가 시간순으로 커지므로 대략의 시기를 추정한다.
  기준: 2026-11-29 가장 새 번호 약 496,147,000 · 2025-04 무렵(지브리 그림 유행) 약 483,834,000 → 한 달 약 62만
  추정이라 몇 주씩 어긋날 수 있다. 정확도순(sim)만 쓴다: 최신순은 「답변이 새로 달린 순」이고 답변 글까지 맞춰 상관없는 질문이 많다.
"""
import re
import sys
import time
from datetime import date

import cafe_data as C
import keyword_cli as K

BASE_ID, BASE_DAY, PER_MONTH = 496_147_000, date(2026, 11, 29), 620_000
RECENT_M, OLD_M = 6, 24  # 6개월 안 = 최근, 2년 넘음 = 오래됨 (보여 주지 않음)
AD = re.compile(r"업체|대행|학원|과외|강의\s?추천|자격증|견적|판매|구매\s?대행|홍보|부업|알바|수익\s?인증"
                r"|(수정|편집|생성|합성|변경|제작|투명화)\S*\s?(좀\s?)?해\s?주|없이\s?해\s?주|해\s?주실\s?분|공유\s?주|생성좀")  # 뒤쪽은 질문이 아니라 작업 부탁


def months_ago(doc):
    now = BASE_ID + (date.today() - BASE_DAY).days / 30.4 * PER_MONTH
    return max(0.0, (now - doc) / PER_MONTH)


def when(m):
    return "약 1개월 안" if m < 1 else f"약 {round(m)}개월 전" if m < 23 else f"약 {m / 12:.0f}년 전"


def pack(kw, pages=3):
    words = [C._n(w) for w in kw.split()]
    total, rows, read, old, seen = None, {}, 0, 0, set()
    for p in range(pages):
        d = K._search("kin", {"query": kw, "display": 100, "start": 1 + p * 100, "sort": "sim"}) or {}
        total = d.get("total") if total is None else total
        items = d.get("items", [])
        read += len(items)
        for it in items:
            m = re.search(r"docId=(\d+)", it.get("link") or "")
            if not m or m[1] in rows:
                continue
            t = C._c(it.get("title"))
            n = C._n(t)
            hit = sum(w in n for w in words)
            if hit < max(1, len(words) - 1) or AD.search(t) or n in seen:
                continue
            mo = months_ago(int(m[1]))
            if mo > OLD_M:
                old += 1
                continue
            seen.add(n)
            rows[m[1]] = {"title": t, "link": (it.get("link") or "").replace("&amp;", "&"), "months": round(mo, 1), "when": when(mo), "all": hit == len(words)}
        if len(items) < 100:
            break
        time.sleep(0.15)
    out = sorted(rows.values(), key=lambda r: (not r["all"], r["months"]))
    return {"total": total, "read": read, "old": old, "n": len(out), "n_recent": sum(r["months"] <= RECENT_M for r in out),
            "n_all": sum(r["all"] for r in out), "items": out[:15]}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for kw in (x.strip() for x in " ".join(sys.argv[1:]).split(",")):
        p = pack(kw)
        print(f"## {kw} 전체 {p['total']:,} · 읽은 답변 {p['read']} → 질문 {p['n']} (낱말 모두 {p['n_all']}, 6개월 안 {p['n_recent']}) · 2년 넘어 뺀 것 {p['old']}")
        for r in p["items"]:
            print(f"  {r['when']:<10} {'◎' if r['all'] else '○'} {r['title'][:70]}")
