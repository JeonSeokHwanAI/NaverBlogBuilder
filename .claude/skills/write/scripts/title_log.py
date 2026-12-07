"""제목 근거 장부 — 글마다 「최종 제목이 어떻게 나왔나」를 파일 하나로 남기고, 비슷한 키워드가 오면 찾아 본다 (2026-12-03 사용자).

  new  "키워드" --persona 페르소나2 --post <글.md>   빈 근거 파일을 만든다 (틀: references/title-marketing.md 의 1~9단계)
  find "키워드 낱말"  [--persona 이름]               지난 근거 파일 중 낱말이 겹치는 것을 많이 겹친 순으로
  list [--persona 이름]

저장: docs/20.working/21.scraped/titles/{페르소나}/{YYYYMMDD}_{키워드}.md  (키워드 기록 json 에는 넣지 않는다)
파일 맨 위 머리말(keyword · persona · date · post · final · rejected · words)로 찾는다.
"""
import argparse, datetime, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
BASE = os.path.join(ROOT, "docs", "20.working", "21.scraped", "titles")
TEMPLATE = """---
keyword: {kw}
persona: {persona}
date: {date}
post: {post}
final:
rejected:
words: {words}
---

# 제목 근거 — {kw} ({date})

## 0. 글 중심 (이 글이 무엇에 관한 글인가 — 짧게 넣는 부분은 제목 주어가 아님)

## 1. 키워드 추천 제목 (keyword advise 통과한 것, 문맥이 서로 다른 5개)

## 2. 독자 말 (원문 그대로 · 어디서 · 몇 곳)

## 3. 노릴 독자 (문제를 모름 / 문제를 앎 / 해결책을 앎 / 우리 것을 앎 중 하나)

## 4. 후보 10개 이상 (심리 하나씩: 기준점·대비 · 손해 회피 · 열린 고리 · 결과 먼저 · 문턱 낮추기 · 검색 먼저)

## 5. 거르기 (1초 · 숨 · 덩어리 3개 이하 · 명료함 먼저)

## 6. 세 질문 (그림 · 참/거짓 · 남이 못 씀)

## 7. 채점 → 상위 3안 (독자 말 0~3 + 세 질문 0~3 + 정보 이득 ○2·△1 + 대표사진과 안 겹침 1)

## 8. 작성자가 고른 것 · 버린 것과 까닭

## 9. 다음에 비슷한 키워드면
"""


def slug(s):
    return re.sub(r"\s+", "_", s.strip())


def head(path):
    t = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---", t, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def files(persona=None):
    if not os.path.isdir(BASE):
        return []
    out = []
    for p in sorted(os.listdir(BASE)):
        d = os.path.join(BASE, p)
        if os.path.isdir(d) and (not persona or p == persona):
            out += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(".md")]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["new", "find", "list"])
    ap.add_argument("arg", nargs="?", default="")
    ap.add_argument("--persona", default="")
    ap.add_argument("--post", default="")
    a = ap.parse_args()
    if a.cmd == "new":
        if not a.arg or not a.persona:
            sys.exit("키워드와 --persona 가 필요합니다")
        date = datetime.date.today().strftime("%Y%m%d")
        d = os.path.join(BASE, a.persona)
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, f"{date}_{slug(a.arg)}.md")
        if os.path.exists(p):
            print("EXISTS", os.path.relpath(p, ROOT))
            return
        open(p, "w", encoding="utf-8").write(TEMPLATE.format(kw=a.arg, persona=a.persona, date=date, post=a.post, words=" ".join(a.arg.split())))
        print("NEW", os.path.relpath(p, ROOT))
    elif a.cmd == "find":
        q = set(a.arg.split())
        hits = []
        for p in files(a.persona or None):
            h = head(p)
            w = set((h.get("keyword", "") + " " + h.get("words", "")).split())
            n = len(q & w)
            if n:
                hits.append((n, p, h))
        if not hits:
            print("지난 제목 근거 없음")
        for n, p, h in sorted(hits, key=lambda z: (-z[0], z[1]), reverse=False):
            print(f"[겹침 {n}] {os.path.relpath(p, ROOT)}\n   키워드 {h.get('keyword')} · 최종 「{h.get('final')}」 · 버림 「{h.get('rejected')}」")
    else:
        for p in files(a.persona or None):
            h = head(p)
            print(f"{os.path.relpath(p, ROOT)} · 최종 「{h.get('final')}」")


if __name__ == "__main__":
    main()
