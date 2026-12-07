"""통합검색 화면을 VS Code 작업창 탭에 열어(사람이 보는 화면 그대로) 읽고 판정한다.

스크립트로 검색 서버에 요청하지 않는다. 탭 하나를 다시 쓰고, 키워드마다 쉬며, 한 번에 최대 10개.
확인 화면(캡차)·접근 제한이 보이면 바로 멈춘다 — 풀려고 하지 않는다.

사용:
    py -3 -X utf8 .claude/skills/keyword/scripts/serp_look.py "키워드1,키워드2" [--me myblog] [--cited] [--json out.json]
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path

SK = Path(__file__).resolve().parents[2]
ROOT = SK.parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import serp_check as C  # noqa: E402

BLOCKED = re.compile(r"자동입력 방지|보안 ?문자|비정상적인 (접근|검색|트래픽)|접근이 (제한|차단)|로봇이 아닙니다|일시적으로 제한")
AGE = re.compile(r"(\d+)(분|시간|일|주|개월|년) 전|어제|\d{4}\.\s?\d{1,2}\.\s?\d{1,2}\.")
MAX = 10


def load(tsv):
    rows = []
    for line in Path(tsv).read_text(encoding="utf-8").splitlines():
        p = line.split("\t", 3)
        if len(p) == 4:
            rows.append((p[0], int(p[1]), p[2], p[3].replace("새 창 열림", "").strip()))
    return rows


def parse(kw, rows, me=None):
    texts = [r[3] for r in rows]
    if len(rows) < 80 or any(BLOCKED.search(t) for t in texts):
        raise RuntimeError("BLOCKED: 검색 결과가 아니라 확인·제한 화면으로 보입니다")
    post = lambda h: C.BLOG.match(h) or C.CAFE.match(h)
    slots, seen, first = [], set(), None
    for i, (k, y, h, t) in enumerate(rows):
        m = post(h)
        if k != "L" or not m or not AGE.search(t) or "조회" in t or m.group(0) in seen:
            continue
        seen.add(m.group(0))
        first = i if first is None else first
        title = next((r[3] for r in rows[i + 1:i + 8] if r[0] == "L" and r[2] == h and len(r[3]) > 6 and not AGE.fullmatch(r[3])), "")
        b = C.BLOG.match(h)
        s = {"type": "blog" if b else "cafe", "url": m.group(0), "title": title[:80], "age": C._age_days(t)}
        if b:
            s["blog_id"], s["log_no"] = b.group(1), b.group(2)
        slots.append(s)
    brief = None
    start = next((i for i, t in enumerate(texts) if t == "AI 브리핑"), None)
    if start is not None:
        brief, end = [], first if first is not None and first > start else len(rows)
        for k, y, h, t in rows[start:end]:
            m = post(h)
            if k != "L" or not m or m.group(0) in [x["url"] for x in brief]:
                continue
            b = C.BLOG.match(h)
            brief.append({"no": len(brief) + 1, "name": t[:40], "url": m.group(0).replace("http://", "https://"), "blog_id": b.group(1) if b else None})
    blogs = [s for s in slots if s["type"] == "blog"]
    ages = sorted(s["age"] for s in blogs if s["age"] is not None)
    low = (me or "").lower()
    has = lambda *w: any(t in w for t in texts)
    res = {"keyword": kw, "at": time.strftime("%Y-%m-%d %H:%M"), "blog_slots": len(blogs), "cafe_slots": len(slots) - len(blogs),
           "web": 0, "kin": None, "clip": has("네이버 클립"), "video": False, "news": has("뉴스"),
           "place": None, "ad": any("관련 광고" in t for t in texts),
           "before_blog": [n for n, ok in (("광고", any("관련 광고" in t for t in texts)), ("AI 브리핑", brief is not None)) if ok],
           "recent_30d": sum(a <= 30 for a in ages), "old_1y": sum(a > 365 for a in ages), "dated": len(ages),
           "median_age": ages[len(ages) // 2] if ages else None,
           "briefing": None if brief is None else {"sources": brief, "blogs": sum(1 for s in brief if s["blog_id"]),
                                                   "mine": any(low and (s["blog_id"] or "").lower() == low for s in brief)},
           "my_positions": [i for i, s in enumerate(blogs, 1) if low and s["blog_id"].lower() == low], "slots": slots}
    res["verdict"], res["advice"] = C.judge(res)
    return res


def look(kw, tmp):
    url = "https://search.naver.com/search.naver?query=" + urllib.parse.quote(kw)
    subprocess.run([sys.executable, str(SK / "vscode-tab" / "scripts" / "open_tab.py"), url, "--name", "naversearch", "--folder", str(ROOT)],
                   check=True, stdout=subprocess.DEVNULL)
    time.sleep(5)
    tsv = Path(tmp) / "page.tsv"
    if tsv.exists():
        tsv.unlink()
    want = re.escape("query=" + urllib.parse.quote(kw))
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File",
                        str(SK / "vscode-browser" / "scripts" / "wb_page.ps1"), "-Url", want, "-Out", str(tsv), "-Folder", ROOT.name],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not tsv.exists():
        raise RuntimeError("화면을 읽지 못했습니다: " + r.stdout.strip()[:120])
    return load(tsv)


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("keywords")
    ap.add_argument("--me")
    ap.add_argument("--cited", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    kws = [k.strip() for k in a.keywords.split(",") if k.strip()]
    if len(kws) > MAX:
        sys.exit(f"한 번에 {MAX}개까지입니다 ({len(kws)}개)")
    me, out = a.me or C.default_me(), []
    with tempfile.TemporaryDirectory() as tmp:
        for i, kw in enumerate(kws):
            if i:
                time.sleep(6)
            try:
                r = parse(kw, look(kw, tmp), me)
            except RuntimeError as ex:
                print(f"## {kw} — {ex}")
                if "BLOCKED" in str(ex):
                    print("→ 여기서 멈춥니다.")
                    break
                continue
            if a.cited and r["briefing"]:
                r["cited"] = C.cited_structure(r)
            out.append(r)
            print(C.text(r) + "\n")
    if a.json:
        Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
