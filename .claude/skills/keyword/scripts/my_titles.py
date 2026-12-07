"""내 블로그에 발행한 글 제목 모두 모으기 (공개 글 목록, 비공식 주소). 제목 유사도 비교의 기준 자료.

사용: py -3.12 -X utf8 .claude/skills/keyword/scripts/my_titles.py myblog
저장: docs/20.working/21.scraped/{blog_id}/my_titles.json  [{logNo, title, date}]
목록 주소가 막히면 RSS(최근 50개)로 대신하고 그 사실을 알린다.
"""
import json
import os
import re
import sys
import time
import urllib.parse
from datetime import datetime
from html import unescape

import keyword_cli as K

LIST = "https://blog.naver.com/PostTitleListAsync.naver"


def _date(s):
    m = re.match(r"(\d{4})\.\s*(\d{1,2})\.\s*(\d{1,2})", s or "")
    return f"{m[1]}-{int(m[2]):02d}-{int(m[3]):02d}" if m else datetime.now().strftime("%Y-%m-%d")


def fetch(blog_id):
    out, total = {}, None
    for page in range(1, 61):
        r = K._requests().get(LIST, params={"blogId": blog_id, "viewdate": "", "currentPage": page, "categoryNo": 0, "parentCategoryNo": 0, "countPerPage": 30},
                              headers={"User-Agent": "Mozilla/5.0", "Referer": f"https://blog.naver.com/{blog_id}"}, timeout=15)
        r.raise_for_status()
        total = int((re.search(r'"totalCount"\s*:\s*"?(\d+)', r.text) or [0, 0])[1]) or total
        rows = re.findall(r'"logNo"\s*:\s*"?(\d+)"?\s*,\s*"title"\s*:\s*"([^"]*)".*?"addDate"\s*:\s*"([^"]*)"', r.text)
        new = [x for x in rows if x[0] not in out]
        for no, t, d in rows:
            out[no] = {"logNo": no, "title": unescape(urllib.parse.unquote_plus(t)), "date": _date(d)}
        if not new or (total and len(out) >= total):
            break
        time.sleep(0.4)
    return list(out.values()), total


def rss(blog_id):
    import xml.etree.ElementTree as ET
    from email.utils import parsedate_to_datetime
    r = K._requests().get(f"https://rss.blog.naver.com/{blog_id}.xml", timeout=15)
    r.raise_for_status()
    return [{"logNo": re.search(r"/(\d{6,})", i.findtext("link"))[1], "title": i.findtext("title"),
             "date": parsedate_to_datetime(i.findtext("pubDate")).strftime("%Y-%m-%d")} for i in ET.fromstring(r.content).findall(".//item")]


def path(blog_id):
    return os.path.join(K.ROOT, "docs", "20.working", "21.scraped", blog_id, "my_titles.json")


def update(blog_id):
    try:
        rows, total = fetch(blog_id)
        src = "목록"
        if not rows:
            raise RuntimeError("목록이 비어 있음")
    except Exception as ex:
        print(f"[경고] 글 목록을 읽지 못해 RSS 최근 50개만 씁니다: {ex}", file=sys.stderr)
        rows, total, src = rss(blog_id), None, "RSS"
    with open(path(blog_id), "w", encoding="utf-8") as f:
        json.dump({"at": f"{datetime.now():%Y-%m-%d %H:%M}", "src": src, "total": total, "posts": rows}, f, ensure_ascii=False, indent=1)
    return rows, total, src


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    rows, total, src = update(sys.argv[1])
    print(f"{src}: 제목 {len(rows)}개 (블로그가 알려 준 전체 {total}) · {min(r['date'] for r in rows)} ~ {max(r['date'] for r in rows)}")
