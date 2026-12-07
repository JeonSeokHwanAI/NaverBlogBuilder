"""홈판(네이버 모바일 홈피드) 보기 — 작업창 탭의 홈판을 읽어 지금 뜨는 블로그 글을 잰다. 로직이 바뀌므로 **날짜를 붙여 쌓고 비교**한다.

전제: 작업창에 https://m.naver.com/#HOME 탭이 열려 있고 「추천」이 보일 것 (open_tab.py "https://m.naver.com/#HOME" --name 홈판 --restore-focus)
사용: py -3.12 -X utf8 .claude/skills/blogstat/scripts/home_look.py [--rounds 25] [--limit 60]
저장: docs/90.reference/99.private/홈판/{YYYYMMDD_HHMM}.json (글 제목·주소 포함 → git 제외 폴더)
주의: 로그인한 사람의 취향으로 고른 화면이다(한 계정·한 시점). 배지·순서는 이유가 아니라 관찰이다.
      로그인·확인 화면이 뜨면 멈춘다. 글 본문은 공개 화면을 글당 1번만 읽는다.
"""
import argparse
import collections
import json
import re
import statistics as st
import subprocess
import sys
import tempfile
import time
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
for p in ("keyword", "photocraft"):
    sys.path.insert(0, str(HERE.parents[1] / p / "scripts"))
import serp_check as C  # noqa: E402
from thumb_check import og_image  # noqa: E402

WB = HERE.parents[1] / "vscode-browser" / "scripts"
LINK = r"blog\.naver\.com/\w+/(clip/)?\d|cafe\.naver\.com/\w+/\d|shorts/\?mediaId|ader\.naver"


def ps(name, *args):
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(WB / name), *map(str, args), "-Folder", ROOT.name],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout + r.stderr).strip()
    print(out.splitlines()[-1] if out else "(출력 없음)")
    if r.returncode:
        raise SystemExit("홈판 탭을 읽지 못했습니다 — 탭이 열려 있는지 확인하세요")


def read(path):
    return [l.split("\t") for l in Path(path).read_text(encoding="utf-8-sig").splitlines()]


def age(a):
    """카드에 적힌 「N시간 전·N일 전·1주 전·11.07.」 → 대략 며칠"""
    if m := re.search(r"(\d+)(분|시간) 전", a):
        return int(m[1]) // 24 if m[2] == "시간" else 0
    if m := re.search(r"(\d+)일 전", a):
        return int(m[1])
    if m := re.search(r"(\d+)주 전", a):
        return int(m[1]) * 7
    if m := re.search(r"(1[0-2]|[1-9])\.(\d{1,2})\.$", a.strip()):
        t = date.today()
        try:
            d = date(t.year, int(m[1]), int(m[2]))
        except ValueError:
            return None
        return (t - (d if d <= t else d.replace(year=t.year - 1))).days
    return None


def num(x):
    x = (x or "").replace(",", "")
    return int(x) if x.isdigit() else None


def has_tab():
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(WB / "wb_page.ps1"), "-Url", r"m\.naver\.com",
                        "-WaitSec", "1", "-Folder", ROOT.name, "-Out", str(Path(tempfile.gettempdir()) / "home_probe.tsv")], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode == 0


def clean(t):
    t = re.sub(r"^(\d+페이지\s*)+", "", t.replace("\xa0", " "))
    return re.sub(r"\s+", " ", re.sub(r"\s+new$", "", t)).strip()


def collect(F, src):
    """화면 덤프에서 검색 데이터로 쓸 항목: 블로그·카페·클립 제목, 숏텐츠 검색어"""
    out = {}
    for x in F:
        if len(x) < 4 or x[0] != "L" or not x[3]:
            continue
        h, t = x[2], clean(x[3])
        if "m.search.naver.com" in h and "mtp_clk" in h:
            k, url = "숏텐츠", h.split("&query=")[-1]
        elif m := re.match(r"https?://(?:m\.)?blog\.naver\.com/\w+/\d{8,}", h):
            k, url = "블로그", m[0].replace("m.blog", "blog")
        elif m := re.match(r"https?://in\.naver\.com/[\w.]+/contents/internal/\d+", h):
            k, url = "블로그", m[0]
        elif m := re.match(r"https?://(?:m\.)?cafe\.naver\.com/\w+/\d+", h):
            k, url = "카페", m[0]
        elif m := re.search(r"mediaId=([A-F0-9]+)", h):
            k, url = "클립", "clip:" + m[1]
        else:
            continue
        if t == "콘텐츠 더보기" or len(t) < (2 if k == "숏텐츠" else 6):
            continue
        if url not in out or len(t) > len(out[url]["title"]):
            out[url] = {"src": src, "type": k, "title": t[:140], "url": url}
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=25)
    ap.add_argument("--limit", type=int, default=60, help="본문 구조까지 잴 블로그 글 수")
    ap.add_argument("--quick", action="store_true", help="키워드 검색용: 본문은 재지 않고 제목·검색어만 (약 1분)")
    a = ap.parse_args()
    if a.quick:
        a.rounds, a.limit = min(a.rounds, 12), 0
    if has_tab():  # 열려 있던 탭은 예전 화면이 그대로라 닫고 새로 연다
        subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(HERE.parents[1] / "write/scripts/close_tabs.ps1"), "-Match", "NAVER (m.naver.com)"], capture_output=True)
        time.sleep(1)
    subprocess.run([sys.executable, str(HERE.parents[1] / "vscode-tab/scripts/open_tab.py"), "https://m.naver.com/#HOME", "--name", "홈판", "--folder", str(ROOT), "--restore-focus"])
    time.sleep(7)
    tmp = Path(tempfile.mkdtemp())
    ps("wb_scroll.ps1", "-Url", r"m\.naver\.com", "-Link", LINK, "-End", r"services\.html", "-Press", r"^https://m\.naver\.com/$", "-Out", tmp / "f.tsv", "-Rounds", a.rounds, "-PauseMs", 2200)
    ps("wb_page.ps1", "-Url", r"m\.naver\.com", "-Out", tmp / "p.tsv")
    feed, F = read(tmp / "f.tsv"), read(tmp / "p.tsv")
    kinds = collections.Counter("광고" if "ader.naver" in r[5] else "클립" if "/clip/" in r[5] or "shorts/" in r[5] else "블로그" if "blog.naver" in r[5] else "카페" for r in feed)
    why = collections.Counter(m[1] for r in feed if (m := re.search(r"retrieved_by%22%3A%22(.*?)%22", r[5])))
    posts, seen = [], set()
    for i, x in enumerate(F):
        m = re.match(r"https?://(?:m\.)?blog\.naver\.com/(\w+)/(\d{8,})", x[2])
        if not m or m[2] in seen:
            continue
        seen.add(m[2])
        end = next((j for j in range(i + 1, len(F)) if re.match(r"https://(clip|blog|cafe|m\.blog|m\.naver|ader)", F[j][2]) and m[2] not in F[j][2]), len(F))
        seg = F[i:end]
        tx = [s[3] for s in seg if s[0] in "TH"]
        k = tx.index("좋아요") + 1 if "좋아요" in tx else 0
        auth = F[i - 1][3] if i and m[1] in F[i - 1][2] else ""
        posts.append({"id": m[1], "no": m[2], "auth": auth, "age": age(auth), "likes": num(tx[k]) if 0 < k < len(tx) else None,
                      "title": next((s[3] for s in seg if s[3] and m[2] in s[2] and s[3] != "콘텐츠 더보기"), x[3])})
    if not why or sum(p["age"] is not None for p in posts) < 3:
        raise SystemExit("「추천」 홈판이 아닌 화면 같습니다 (주제판·다른 탭) — 홈판 탭을 새로 열고 다시 재세요. 저장하지 않았습니다")
    got = collect(F, "추천")
    for p in posts:
        u = f"https://blog.naver.com/{p['id']}/{p['no']}"
        if u in got:
            got[u].update(age=p["age"], likes=p["likes"], who=re.sub(r"\s*(\d+(분|시간|일|주) 전|\d+\.\d+\.)$", "", p["auth"]))
    try:  # 카·테크 판 (옆의 여행맛집·지식 판 일부도 함께 읽힘) → 다시 추천으로
        ps("wb_scroll.ps1", "-Url", r"m\.naver\.com", "-Link", LINK, "-Out", tmp / "c.tsv", "-Rounds", 1, "-Press", "#CARGAME$")
        ps("wb_page.ps1", "-Url", r"m\.naver\.com", "-Out", tmp / "cp.tsv")
        for u, v in collect(read(tmp / "cp.tsv"), "주제판").items():
            got.setdefault(u, v)
    finally:
        ps("wb_scroll.ps1", "-Url", r"m\.naver\.com", "-Link", LINK, "-Out", tmp / "b.tsv", "-Rounds", 1, "-Press", r"^https://m\.naver\.com/$")
    for p in posts[:a.limit]:
        url = f"https://blog.naver.com/{p['id']}/{p['no']}"
        try:
            p.update(C.post_structure(url) or {})
            o = og_image(url)
            p["ratio"] = round(o.size[0] / o.size[1], 2) if o else None
        except Exception as ex:
            p["err"] = str(ex)[:60]
        time.sleep(0.35)
    med = lambda k, rows=posts: st.median([r[k] for r in rows if r.get(k) is not None]) if any(r.get(k) is not None for r in rows) else None
    ag, rt, T = [p["age"] for p in posts if p["age"] is not None], [p["ratio"] for p in posts if p.get("ratio")], [p["title"] for p in posts]
    lk, ok = [p["likes"] for p in posts if p["likes"] is not None], [p for p in posts if p.get("chars")]
    cnt = lambda f, xs: sum(1 for x in xs if f(x))
    s = {"cards": dict(kinds), "why_clip": dict(why.most_common()), "posts": len(posts),
         "age": {"읽음": len(ag), "0-1일": cnt(lambda x: x <= 1, ag), "2-6일": cnt(lambda x: 2 <= x <= 6, ag), "7-30일": cnt(lambda x: 7 <= x <= 30, ag), "30일 넘음": cnt(lambda x: x > 30, ag)},
         "likes": {"읽음": len(lk), "가운데값": st.median(lk) if lk else None, "10 이하": cnt(lambda x: x <= 10, lk), "100 이상": cnt(lambda x: x >= 100, lk)},
         "ratio": {"읽음": len(rt), "1:1": cnt(lambda x: .95 <= x <= 1.05, rt), "세로": cnt(lambda x: x < .9, rt), "가로": cnt(lambda x: x > 1.2, rt)},
         "title": {"글자 가운데값": st.median(map(len, T)) if T else None, "숫자": cnt(lambda x: re.search(r"\d", x), T), "물음표": cnt(lambda x: "?" in x, T),
                   "따옴표 시작": cnt(lambda x: x[:1] in "\"'“‘", T), "후기·내돈내산": cnt(lambda x: re.search("후기|내돈내산|리뷰|사용|구매", x), T)},
         "body": {"잰 글": len(ok), **{k: med(k, ok) for k in ("chars", "photos", "heads", "questions", "para_avg")},
                  "소제목 3+": cnt(lambda p: p["heads"] >= 3, ok), "링크 카드": cnt(lambda p: p["cards"] > 0, ok), "끝 질문": cnt(lambda p: p["tail_q"], ok)},
         "badge": dict(collections.Counter(re.sub(r"[\d,.]+", "N", b) for x in F for b in re.findall(r"\d+만 인용 채널|팔로워 \d+만\+", x[3])).most_common())}
    out = ROOT / "docs/90.reference/99.private/홈판"
    out.mkdir(parents=True, exist_ok=True)
    prev = sorted(out.glob("*.json"))
    f = out / f"{datetime.now():%Y%m%d_%H%M}.json"
    f.write_text(json.dumps({"at": f"{datetime.now():%Y-%m-%d %H:%M}", "summary": s, "items": list(got.values()), "posts": posts}, ensure_ascii=False, indent=1), encoding="utf-8")
    old = json.loads(prev[-1].read_text(encoding="utf-8")) if prev else None
    for k, v in s.items():
        print(f"{k}: {v}" + (f"\n   지난번({old['at'][:10]}): {old['summary'].get(k)}" if old else ""))
    print("검색 데이터:", dict(collections.Counter(v["type"] for v in got.values())))
    print("저장:", f.relative_to(ROOT))


if __name__ == "__main__":
    main()
