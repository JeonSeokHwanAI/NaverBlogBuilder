# -*- coding: utf-8 -*-
"""대화창.md 에 항목을 더하고 끝냄 표시를 한다. 쓰는 법은 SKILL.md."""
import argparse
import os
import re
import sys
from datetime import date
from pathlib import Path

for _o in (sys.stdout, sys.stderr):
    _o.reconfigure(encoding="utf-8", errors="replace")

ICONS = {"🔐": "승인 필요", "💰": "돈 드는 일", "🙋": "답·선택 필요", "👀": "눈으로 확인 필요", "📎": "자료 필요", "🖐": "직접 하실 일",
         "🔴": "시스템·데이터 위험", "🔒": "보안·개인정보", "⏰": "기한", "⚠️": "문제 소지", "❓": "확인 못 함",
         "📌": "정한 것", "⏸": "보류", "✅": "끝남", "❌": "실패"}
MINE = ("🔐", "💰", "🙋", "👀", "📎", "🖐")   # 사용자가 하실 것
GREEN = '<span style="color:#1a7f37">완료했습니다.</span>'
RED = '<span style="color:#cf222e">이상현상으로 실패했습니다.</span>'
HEAD = """# 대화창

> 다시 볼 것만, 최신이 맨 위. 번호로 말한다: 「8-2번 그렇게 해라」 → 「8-2번 완료했습니다」.

| | |
|---|---|
| **하실 것** | 🔐승인 💰돈 🙋답·선택 👀눈으로 확인 📎자료 🖐직접 |
| **조심** | 🔴시스템·데이터 🔒보안 ⏰기한 ⚠️문제 소지 ❓확인 못 함 |
| **결과** | 📌정한 것 ⏸보류 ✅<span style="color:#1a7f37">끝남</span> ❌<span style="color:#cf222e">실패</span> |
"""


# 대화 머리: 「## #12 · …」, 옛 모양 「## 12 · 2026-…」 「## 12. 2026-…」
HEADS = re.compile(r"(?m)^## (?:#(\d+) ·|(\d+)(?: ·|\.) \d{4}-\d\d-\d\d)")


def numbers(s: str) -> list:
    return [int(m.group(1) or m.group(2)) for m in HEADS.finditer(s)]


def target(folder: str) -> Path:
    docs = Path(folder).resolve() / "docs"
    for n in ("30_output", "30.output"):
        if (docs / n).is_dir():
            return docs / n / "대화창.md"
    sys.exit(f"docs/30_output 또는 docs/30.output 폴더가 없음: {docs}")


def read(p: Path) -> str:
    if not p.exists():
        sys.exit(f"대화창이 없음 — 먼저 init: {p}")
    return p.read_text(encoding="utf-8")


def write(p: Path, s: str) -> None:
    crlf = p.exists() and b"\r\n" in p.read_bytes()
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(s, encoding="utf-8", newline="\r\n" if crlf else "\n")
    os.replace(tmp, p)


def item(text: str) -> str:
    text = " ".join(text.split())
    for k, v in ICONS.items():
        if text.startswith(k) or text.startswith(k.rstrip("️")):
            body = text[len(k) if text.startswith(k) else len(k.rstrip("️")):].lstrip("️ ")
            body = re.sub(r"^\(" + re.escape(v) + r"\)\s*", "", body)
            extra = {"✅": GREEN + " ", "❌": RED + " "}.get(k, "")
            return f"{k}({v}) {extra}{body}"
    sys.exit(f"아이콘으로 시작해야 함 ({' '.join(ICONS)}): {text}")


LIMIT = 1000   # 줄. 넘으면 사용자에게 먼저 묻고, 승인받으면 archive


def records(p: Path) -> list:
    """기록 파일들, 최신이 앞."""
    h = p.parent / "대화창_기록"
    def key(f):
        m = re.match(r"대화창_(\d{4}-\d\d-\d\d)(?:_(\d+))?$", f.stem)
        return (m.group(1), int(m.group(2) or 1)) if m else ("", 0)
    return sorted(h.glob("대화창_*.md"), key=key, reverse=True) if h.is_dir() else []


def note_long(s: str) -> None:
    n = len(s.splitlines())
    if n > LIMIT:
        print(f"⚠️ 대화창이 {n}줄 ({LIMIT}줄 넘음) — 기록으로 옮기고 마지막 대화만 남길지 사용자에게 먼저 물을 것. 승인받으면 archive")


def archive(p: Path, s: str) -> None:
    heads = [m.start() for m in HEADS.finditer(s)]
    if len(heads) < 2:
        sys.exit("옮길 대화가 없음")
    h = p.parent / "대화창_기록"
    h.mkdir(exist_ok=True)
    f, k = h / f"대화창_{date.today():%Y-%m-%d}.md", 2
    while f.exists():
        f = h / f"대화창_{date.today():%Y-%m-%d}_{k}.md"
        k += 1
    f.write_text(s, encoding="utf-8", newline="\n")
    if f.read_text(encoding="utf-8") != s:
        sys.exit(f"복사한 기록이 원본과 다름 — 대화창은 그대로 둠: {f}")
    write(p, s[:heads[1]].rstrip() + "\n")   # 최신이 맨 위 → 첫 대화만 남긴다
    print(f"기록: {f}\n대화창: 대화 {len(heads)}개 중 마지막 1개만 남김")


def pending(s: str) -> list:
    return [(m.group(1), m.group(0)[2:]) for m in re.finditer(r"(?m)^- \*\*\[(\d+-\d+)\]\*\* (.*)$", s)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", default=".")
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("init")
    a = sp.add_parser("add")
    a.add_argument("--topic")
    a.add_argument("--to", type=int)
    a.add_argument("--item", action="append", required=True)
    for n in ("done", "fail"):
        d = sp.add_parser(n)
        d.add_argument("no")
        d.add_argument("note")
    sp.add_parser("open")
    sp.add_parser("check")
    v = sp.add_parser("archive")
    v.add_argument("--yes", action="store_true", help="사용자가 승인했을 때만")
    g = ap.parse_args()
    p = target(g.folder)

    if g.cmd == "init":
        if p.exists():
            print("이미 있음 — 그대로 둠:", p)
        else:
            write(p, HEAD)
            print("만듦:", p)
        return
    s = read(p)
    if g.cmd == "add":
        items = [item(x) for x in g.item]
        if g.to:
            hs = list(HEADS.finditer(s))
            at = next((i for i, h in enumerate(hs) if int(h.group(1) or h.group(2)) == g.to), None)
            end = len(s) if at is None or at + 1 == len(hs) else hs[at + 1].start()
            m = None if at is None else re.compile(r"(?s).*").match(s, hs[at].start(), end)
            if not m:
                sys.exit(f"#{g.to} 대화가 없음")
            no, block = g.to, m.group(0).rstrip()
            k = max([int(x) for x in re.findall(rf"\[{no}-(\d+)\]", block)] or [0])
            lines = [f"- **[{no}-{k + i}]** {x}" for i, x in enumerate(items, 1)]
            s = s[:m.start()] + block + "\n" + "\n".join(lines) + "\n\n" + s[m.end():]
        else:
            if not g.topic:
                sys.exit("--topic 이나 --to 가 필요함")
            old = numbers(s)
            for f in records(p):
                old += numbers(f.read_text(encoding="utf-8"))
            no = max(old or [0]) + 1
            lines = [f"- **[{no}-{i}]** {x}" for i, x in enumerate(items, 1)]
            block = f"## #{no} · {date.today():%Y-%m-%d} · {g.topic}\n" + "\n".join(lines) + "\n\n"
            m = HEADS.search(s)
            s = s[:m.start()] + block + s[m.start():] if m else s.rstrip() + "\n\n" + block
        write(p, s.rstrip() + "\n")
        print("\n".join(lines))
        note_long(s)
    elif g.cmd in ("done", "fail"):
        if not re.fullmatch(r"\d+-\d+", g.no):
            sys.exit("번호는 8-2 처럼")
        m, pat = None, rf"(?m)^- \*\*\[{g.no}\]\*\* (.*)$"
        for f in [p] + records(p):   # 대화창에 없으면 기록에서 찾아 표시
            t = f.read_text(encoding="utf-8")
            m = re.search(pat, t)
            if m:
                p, s = f, t
                break
        if not m:
            sys.exit(f"[{g.no}] 항목이 없음")
        old = re.sub(r"^(\S+?)\([^)]*\)\s*(<span[^>]*>[^<]*</span>\s*)?", "", m.group(1))
        old = re.sub(r"^.* ← ", "", old)   # 다시 표시할 때 앞 결과는 바꾼다
        head = item(("✅ " if g.cmd == "done" else "❌ ") + g.note)
        s = s[:m.start(1)] + f"{head} ← {old}" + s[m.end(1):]
        write(p, s)
        print(f"[{g.no}] {head} ← {old}")
    elif g.cmd == "check":
        print(f"{len(s.splitlines())}줄")
        note_long(s)
    elif g.cmd == "archive":
        if not g.yes:
            sys.exit("사용자에게 먼저 묻고 승인받은 뒤 --yes 로 실행")
        archive(p, s)
    else:
        seen, rows = set(), []
        for f in [p] + records(p):   # 기록으로 옮긴 것 중 남은 것도 보여 준다
            for no, line in pending(f.read_text(encoding="utf-8")):
                if no not in seen:
                    seen.add(no)
                    if re.sub(r"^\*\*\[[^]]*\]\*\* ", "", line).startswith(MINE):
                        rows.append(line + ("" if f == p else f"  (기록 {f.stem})"))
        print("\n".join(rows) if rows else "남은 것 없음")


if __name__ == "__main__":
    main()
