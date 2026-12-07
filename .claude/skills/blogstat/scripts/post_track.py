"""글별 추적 — 로그인 없이 되는 것만: 발행 시각(RSS) + 블로그 검색 순위(공식 검색 API)를 날짜별로 쌓는다.

⚠️ 글별 조회수·유입 경로(홈판 등)는 공식 API가 없다 (NAVER API HUB 목록 2026-11-24 확인) → 그건 통계 로그인(stat_collect.py)으로만.
사용:
    py -3.12 -X utf8 .claude/skills/blogstat/scripts/post_track.py myblog                      # 오늘 값 재기 (최근 10개 글)
    py -3.12 -X utf8 .claude/skills/blogstat/scripts/post_track.py myblog --kw 224496509362="무료 포토샵"   # 글의 키워드 지정(기억함)
키워드: --kw 로 지정한 것 → 31.posts 의 같은 제목 md 의 keyword. 둘 다 없으면 순위를 재지 않고 「키워드 없음」.
저장: docs/20.working/21.scraped/{blog_id}/post_track.json (같은 날 다시 재면 그날 값만 바꿈)
"""
import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "keyword" / "scripts"))
import serp_check as C  # noqa: E402

ROOT = HERE.parents[3]
norm = lambda s: re.sub(r"\W+", "", s or "").lower()


def posts(blog_id, limit):
    r = C.K._requests().get(f"https://rss.blog.naver.com/{blog_id}.xml", timeout=15)
    r.raise_for_status()
    out = []
    for it in ET.fromstring(r.content).findall(".//item")[:limit]:
        m = re.search(r"/(\d{6,})", it.findtext("link") or "")
        if m and it.findtext("pubDate"):
            out.append({"logNo": m.group(1), "title": it.findtext("title") or "",
                        "published": parsedate_to_datetime(it.findtext("pubDate")).strftime("%Y-%m-%d %H:%M")})
    return out


def md_keywords():
    out = {}
    for f in (ROOT / "docs/30.output/31.posts").glob("*.md"):
        t = f.read_text(encoding="utf-8", errors="replace")[:1500]
        g = lambda k: (re.search(rf'^{k}:\s*"?(.*?)"?\s*$', t, re.M) or [None, ""])[1]
        if g("title") and g("keyword"):
            out[norm(g("title"))] = g("keyword")
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("blog_id")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--kw", action="append", default=[], help="글번호=키워드")
    a = ap.parse_args()
    path = ROOT / "docs/20.working/21.scraped" / a.blog_id / "post_track.json"
    db = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    set_kw = dict(x.split("=", 1) for x in a.kw)
    mds, now = md_keywords(), datetime.now()
    for p in posts(a.blog_id, a.limit):
        rec = db.setdefault(p["logNo"], {"days": {}})
        rec.update(title=p["title"], published=p["published"])
        kw = (set_kw.get(p["logNo"]) or rec.get("keyword") or mds.get(norm(p["title"])) or "").strip()
        rec["keyword"] = kw
        day = (now.date() - datetime.strptime(p["published"][:10], "%Y-%m-%d").date()).days
        if not kw:
            print(f"D+{day:<3} {p['published']}  키워드 없음  {p['title'][:34]}")
            continue
        try:
            r = C.api_check(kw, a.blog_id)
        except Exception as ex:
            print(f"D+{day:<3} 순위 재기 실패({kw}): {ex}")
            continue
        # 그 글 자체의 순위 (블로그의 다른 글이 아니라)
        rank = next((i for i, l in enumerate(r["links"], 1) if p["logNo"] in l), None)
        rec["days"][f"{now:%Y-%m-%d}"] = {"d": day, "at": f"{now:%H:%M}", "keyword": kw, "rank": rank, "front": r["front"]}
        hist = " → ".join(f"D+{v['d']} {v['rank'] or '100위 밖'}" for _, v in sorted(rec["days"].items()) if v["keyword"] == kw)
        print(f"D+{day:<3} {p['published']}  [{kw}] {hist}  {p['title'][:34]}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(db, ensure_ascii=False, indent=1), encoding="utf-8")
    print("저장:", os.path.relpath(path, ROOT))
    try:  # 키워드 목록·상세의 「내 글 순위」 갱신
        import keyword_store as S
        S.rebuild_all()
        print("키워드 목록 갱신")
    except Exception as ex:
        print(f"[경고] 키워드 목록 갱신 실패: {ex}", file=sys.stderr)


if __name__ == "__main__":
    main()
