"""깊이 분석하기 전에 API 로 먼저 거른다 (2026-11-29 사용자: 「레드오션인데 바로 버려야지」). 웹을 띄우지 않는다.

  남기는 것: 월 검색 LO~HI · 공급(최근 30일 새 글 ÷ 월 검색) MIN~MAX
  - 공급이 MAX 이상 = 레드오션 → 버림.  MIN 미만이면서 검색이 적은 것 = 아무도 안 쓰는 말(초보에게 위험) → 버림
사용: py -3.12 -X utf8 keyword_sift.py "씨앗1,씨앗2,..." [--has "AI|엑셀"] [--limit 150]
"""
import argparse
import re
import sys
import time
from datetime import date, datetime

import keyword_cli as K

LO, HI, MAX = 500, 60000, 1.0
MIN = 0.05


def supply(kw, vol):
    """최신순 100개의 기간으로 30일 새 글을 어림 (API 1번)"""
    d = K._search("blog", {"query": kw, "display": 100, "sort": "date"}) or {}
    it = [i for i in d.get("items", []) if i.get("postdate")]
    if not it:
        return 0, 0.0
    days = [(date.today() - datetime.strptime(i["postdate"], "%Y%m%d").date()).days for i in it]
    if len(it) >= 100 and days[-1] <= 1:
        return 9999, 99.0  # 이틀 안에 100개가 넘어 셀 수 없음 → 버림
    n = round(len(it) * 30 / max(1, days[-1] + 1)) if len(it) >= 100 else sum(x <= 30 for x in days)
    return n, n / vol


def pool(seeds):
    out = {}
    for s in seeds:
        try:
            for r in K.searchad([s]):
                out[r["keyword"]] = r
        except SystemExit:
            print("씨앗 조회 안 됨:", s, file=sys.stderr)
        time.sleep(0.25)
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("seeds")
    ap.add_argument("--has", default=".")
    ap.add_argument("--not", dest="no", default="$^")
    ap.add_argument("--limit", type=int, default=200)
    a = ap.parse_args()
    P = pool([s.strip() for s in a.seeds.split(",") if s.strip()])
    C = sorted((r for r in P.values() if LO <= r["total"] <= HI and re.search(a.has, r["keyword"], re.I) and not re.search(a.no, r["keyword"], re.I)), key=lambda r: -r["total"])
    keep = []
    for r in C[:a.limit]:
        n, s = supply(r["keyword"], r["total"])
        if MIN <= s < MAX:
            keep.append((s, r["total"], r["keyword"], n, r["clk_pc"] + r["clk_mo"], r["comp"]))
        time.sleep(0.12)
    print(f"모은 말 {len(P)} → 검색량·분야 맞는 말 {len(C)} → 잰 것 {min(len(C), a.limit)} → 남은 것 {len(keep)}")
    for s, v, k, n, c, comp in sorted(keep, key=lambda x: -x[1]):
        print(f"{k}\t월 {v:,}\t30일 새 글 {n:,}\t공급 {s:.2f}\t광고 {comp}\t광고클릭 {c / v:.1%}")
