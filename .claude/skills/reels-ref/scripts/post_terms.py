"""내 블로그 글(또는 페르소나)에서 인스타 검색어 후보를 뽑고, 고른 검색어로 VS Code 탭에 인스타 검색 화면을 연다.

사용:
  py -3 -X utf8 post_terms.py                 # 가장 최근 글의 제목·키워드·태그 + 활성 페르소나 주제 출력
  py -3 -X utf8 post_terms.py --post <md>     # 특정 글
  py -3 -X utf8 post_terms.py --open 무료포토샵  # 그 검색어로 인스타 검색 화면을 탭에 연다 (# 는 붙여 줌)
- 후보를 보고 실제 검색어는 Claude가 정한다 (인스타에서 릴스가 많이 나올 만한 짧은 한국어 해시태그 2~4개)
- 정렬(조회수순)은 인스타가 제공하지 않으므로 하지 않는다. 앞쪽 인기 결과를 사용자가 보고 「이거 만들 수 있어?」로 묻는다
"""
import argparse
import json
import re
import subprocess
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
POSTS = ROOT / "docs/30.output/31.posts"
WB = HERE.parent.parent / "vscode-browser" / "scripts"


def latest_post() -> Path:
    # 블로그 글만 (frontmatter 에 source: write / write-photo). 영상 대본 등은 제외
    mds = [p for p in POSTS.glob("*.md") if re.search(r'^source:\s*"?write', p.read_text(encoding="utf-8")[:800], re.M)]
    return max(mds, key=lambda p: p.stat().st_mtime)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--post", default="")
    ap.add_argument("--open", default="")
    a = ap.parse_args()
    if a.open:
        q = a.open if a.open.startswith("#") else "#" + a.open
        url = "https://www.instagram.com/explore/search/keyword/?q=" + urllib.parse.quote(q)
        r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File",
                            str(WB / "wb_goto.ps1"), "-Url", url, "-WaitSec", "6"], capture_output=True)
        print(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1:])
        return
    p = Path(a.post) if a.post else latest_post()
    s = p.read_text(encoding="utf-8")
    title = re.search(r'^title:\s*"?(.*?)"?\s*$', s, re.M)
    kw = re.search(r'^keyword:\s*"?(.*?)"?\s*$', s, re.M)
    tags = re.search(r"^## Tags\s*\n+(?:```\w*\n)?(#.+)$", s, re.M)
    print("글:", p.name)
    print("제목:", title.group(1) if title else "")
    print("키워드:", kw.group(1) if kw else "")
    print("태그:", tags.group(1).strip() if tags else "")
    st = ROOT / "docs/20.working/22.state/.active_persona.json"
    if st.exists():
        name = json.loads(st.read_text(encoding="utf-8")).get("active", "")
        pf = ROOT / "config/personas" / f"{name}.json"
        if pf.exists():
            topics = json.loads(pf.read_text(encoding="utf-8")).get("profile", {}).get("topics", [])
            print("페르소나:", name, "| 주제:", ", ".join(topics))


if __name__ == "__main__":
    main()
