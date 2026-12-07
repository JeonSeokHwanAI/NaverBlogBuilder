"""대화창.md — 작업·제안이 담긴 답변을 원문 그대로 기록한다. 최근 대화가 맨 위, 번호는 계속 이어진다.

  add --q-file <질문 요약.txt> --a-file <답변.md> [--at "YYYY-MM-DD HH:MM"]   맨 위에 추가
  status                                                                    번호·줄 수·갱신 필요 여부
  renew                                                                     날짜로 백업하고 가장 최근 대화 1개만 남김 (승인받은 뒤에만)
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DIR = ROOT / "docs" / "30.output" / "34.dialog"
FILE = DIR / "대화창.md"
LIMIT = 1000
HEAD = "# 대화창\n\n> 작업하거나 제안한 답변을 그대로 남기는 곳. **최근 대화가 맨 위.** 질문은 요약, 답변은 전문.\n> 「열어봐」「글쓰자」「계속」 같은 단순한 말만 오간 대화는 적지 않는다. 1,000줄이 넘으면 물어보고 갱신한다.\n\n"
MARK = re.compile(r"^<!-- 대화 (\d+) 시작 -->$", re.M)


def read():
    return FILE.read_text(encoding="utf-8") if FILE.exists() else HEAD


def entries(t):
    ms = list(MARK.finditer(t))
    return [(int(m[1]), t[m.start():(ms[i + 1].start() if i + 1 < len(ms) else len(t))].rstrip("\n") + "\n\n") for i, m in enumerate(ms)]


def last_no():
    nos = [n for n, _ in entries(read())]
    for f in DIR.glob("대화창_*.md"):
        nos += [n for n, _ in entries(f.read_text(encoding="utf-8"))]
    return max(nos, default=0)


def lines():
    return len(read().splitlines())


def add(q, a, at):
    no = last_no() + 1
    q, a = re.sub(r"\s*\n\s*", " ", q.strip()), a.strip("\n")
    e = f"<!-- 대화 {no} 시작 -->\n## {no}. {at}\n\n**질문 (요약):** {q}\n\n**답변:**\n\n{a}\n\n---\n\n"
    t = read()
    m = MARK.search(t)
    i = m.start() if m else len(t)
    DIR.mkdir(parents=True, exist_ok=True)
    FILE.write_text(t[:i] + e + t[i:], encoding="utf-8")
    n = lines()
    print(f"기록 {no}번 · 전체 {n}줄" + (f" · RENEW_ASK: {LIMIT}줄이 넘었습니다. 갱신할지 작성자에게 묻기" if n >= LIMIT else ""))


def renew():
    es = entries(read())
    if not es:
        sys.exit("기록이 없습니다")
    day = f"{datetime.now():%Y%m%d}"
    b, k = DIR / f"대화창_{day}.md", 2
    while b.exists():
        b, k = DIR / f"대화창_{day}_{k}.md", k + 1
    old = read()
    b.write_text(old, encoding="utf-8")
    if b.read_text(encoding="utf-8") != old:
        sys.exit("백업이 원본과 달라 정리하지 않았습니다")
    top = max(es, key=lambda x: x[0])
    FILE.write_text(HEAD + top[1], encoding="utf-8")
    print(f"백업: {b.relative_to(ROOT)} ({len(es)}개) · 남긴 대화: {top[0]}번 · {lines()}줄")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["add", "status", "renew"])
    ap.add_argument("--q-file")
    ap.add_argument("--a-file")
    ap.add_argument("--at", default=f"{datetime.now():%Y-%m-%d %H:%M}")
    a = ap.parse_args()
    if a.cmd == "add":
        add(Path(a.q_file).read_text(encoding="utf-8-sig"), Path(a.a_file).read_text(encoding="utf-8-sig"), a.at)
    elif a.cmd == "renew":
        renew()
    else:
        es = entries(read())
        print(f"{FILE.relative_to(ROOT)} · 대화 {len(es)}개 ({', '.join(str(n) for n, _ in es)}) · {lines()}줄" + (" · RENEW_ASK" if lines() >= LIMIT else ""))


if __name__ == "__main__":
    main()
