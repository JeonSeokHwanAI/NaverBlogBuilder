"""고친 문장 장부 — write 첫 초안과 사용자가 고친 최종본을 견줘 「고치기 전 → 고친 뒤」 쌍을 모은다 (2026-12-02).

  snap <글.md> [--force]               5단계: 본문 첫 초안을 docs/20.working/23.drafts/{글}_초안.md 로 따로 저장
  diff <글.md> [--final <파일>]         고친 곳을 문장 쌍으로 뽑아 장부에 더함 (최종본 = 글.md 본문, 또는 read_editor.ps1 결과)
  list [--post 낱말] [--open]          쌍 보기 (--open = 아직 안 나눈 것만)
  tag <번호,번호> --class 문체|내용|못잡음 [--to 낱말|avoid|이번만] [--rule "규칙 한 줄"]
                                       나누기. 같은 규칙이 전에 있었으면 「두 번째 지적」으로 알림
  stats [--post 낱말]                  문체/내용/못잡음 개수 (①비교 시험 숫자)

장부: docs/20.working/21.scraped/fix_pairs.json. 규칙을 ai_words.json·페르소나 avoid 에 넣는 것은
사용자가 고른 뒤 Claude 가 직접 한다(날짜 붙여서). 이 스크립트는 장부만 바꾼다.
"""
import argparse
import difflib
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DRAFTS = ROOT / "docs/20.working/23.drafts"
DB = ROOT / "docs/20.working/21.scraped/fix_pairs.json"
CLASSES = ("문체", "내용", "못잡음")
TARGETS = ("낱말", "avoid", "이번만")


def body_of(path):
    """글.md 면 ## 본문 섹션, read_editor 결과면 # 본문 아래, 그 밖은 전체."""
    text = Path(path).read_text(encoding="utf-8")
    m = re.search(r"^## 본문\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        m = re.search(r"^# 본문\s*\n(.*)", text, re.S | re.M)
    return m.group(1) if m else text


def sentences(body):
    out = []
    for ln in body.splitlines():
        s = ln.strip()
        if not s or s == "---" or s.startswith(("[[IMG", "[이미지", "![", "#")):
            continue
        for part in re.split(r"(?<=[.!?])\s+", s):
            part = part.strip()
            if part:
                out.append(part)
    return out


def norm(s):
    return re.sub(r"\s+", "", s)


def load():
    return json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else {"pairs": []}


def save(d):
    DB.parent.mkdir(parents=True, exist_ok=True)
    DB.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def draft_path(md):
    return DRAFTS / f"{Path(md).stem}_초안.md"


def cmd_snap(a):
    dst = draft_path(a.md)
    if dst.exists() and not a.force:
        print(f"이미 있음(첫 초안은 한 번만): {dst}")
        return
    if not sentences(body_of(a.md)):
        sys.exit("본문이 비어 있음 — 초안을 쓴 뒤에 저장")
    DRAFTS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(a.md, dst)
    print(f"SNAP {dst}")


def cmd_diff(a):
    src = draft_path(a.md)
    if not src.exists():
        sys.exit(f"첫 초안이 없음: {src} (5단계에서 snap 을 안 함)")
    old = sentences(body_of(src))
    new = sentences(body_of(a.final or a.md))
    d = load()
    post = Path(a.md).stem
    seen = {(p["post"], p["before"], p["after"]) for p in d["pairs"]}
    nid = max([p["id"] for p in d["pairs"]], default=0)
    added = []
    sm = difflib.SequenceMatcher(None, [norm(s) for s in old], [norm(s) for s in new], autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        b, f = old[i1:i2], new[j1:j2]
        rows = pair_up(b, f)
        for kind, x, y in rows:
            if (post, x, y) in seen:
                continue
            nid += 1
            p = {"id": nid, "post": post, "date": datetime.now().strftime("%Y-%m-%d"), "kind": kind,
                 "before": x, "after": y, "class": None, "to": None, "rule": None}
            d["pairs"].append(p); added.append(p); seen.add((post, x, y))
    save(d)
    print(f"초안 {len(old)}문장 → 최종 {len(new)}문장, 새로 모은 쌍 {len(added)}개 (장부 {DB})")
    for p in added:
        show(p)


def pair_up(b, f):
    """비슷한 것끼리 먼저 짝(0.35 이상), 남은 것이 같은 수면 자리대로 짝, 그래도 남으면 지움/더함."""
    cand = sorted(((difflib.SequenceMatcher(None, x, y).ratio(), i, k) for i, x in enumerate(b) for k, y in enumerate(f)), reverse=True)
    mi, mk, rows = {}, set(), []
    for r, i, k in cand:
        if r >= 0.35 and i not in mi and k not in mk:
            mi[i] = k; mk.add(k)
    lb = [i for i in range(len(b)) if i not in mi]
    lf = [k for k in range(len(f)) if k not in mk]
    if len(lb) == len(lf):
        mi.update(zip(lb, lf)); lb, lf = [], []
    for i in sorted(mi):
        rows.append(("바뀜", b[i], f[mi[i]]))
    rows += [("지움", b[i], "") for i in lb] + [("더함", "", f[k]) for k in lf]
    return rows


def show(p):
    tag = f"[{p['class']}→{p['to']}] {p['rule'] or ''}" if p["class"] else "[아직]"
    print(f"\n#{p['id']} {p['kind']} {tag}")
    if p["before"]:
        print(f"  전: {p['before']}")
    if p["after"]:
        print(f"  후: {p['after']}")


def pick(d, post):
    return [p for p in d["pairs"] if not post or post in p["post"]]


def cmd_list(a):
    rows = [p for p in pick(load(), a.post) if not a.open or not p["class"]]
    for p in rows:
        show(p)
    print(f"\n{len(rows)}개")


def cmd_tag(a):
    d = load()
    ids = {int(x) for x in a.ids.split(",") if x.strip()}
    if a.rule:
        old = [p for p in d["pairs"] if p["rule"] and p["id"] not in ids]
        hits = sorted({p["rule"] for p in old if difflib.SequenceMatcher(None, norm(p["rule"]), norm(a.rule)).ratio() >= 0.5})
        for r in hits:
            n = sum(1 for p in old if p["rule"] == r)
            print(f"⚠ 두 번째 지적: 「{a.rule}」 ≈ 전에 정한 「{r}」 ({n}번) — 규칙으로 넣을지 먼저 알린다")
    done = 0
    for p in d["pairs"]:
        if p["id"] in ids:
            p["class"], p["to"] = a.cls, a.to or p["to"]
            if a.rule:
                p["rule"] = a.rule
            done += 1
    save(d)
    print(f"나눔 {done}개")


def cmd_stats(a):
    rows = pick(load(), a.post)
    total = len(rows)
    print(f"쌍 {total}개" + (f" (글: {a.post})" if a.post else ""))
    for c in CLASSES + (None,):
        n = sum(1 for p in rows if p["class"] == c)
        label = {"문체": "문체 (I'm not AI 낱말·꼴로 잡을 것)", "내용": "내용 (페르소나 avoid 로 잡을 것)",
                 "못잡음": "둘 다 못 잡음", None: "아직 안 나눔"}[c]
        print(f"  {label}: {n}" + (f" ({n * 100 // total}%)" if total else ""))
    for t in TARGETS:
        n = sum(1 for p in rows if p["to"] == t)
        if n:
            print(f"  → {t}: {n}")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("snap"); s.add_argument("md"); s.add_argument("--force", action="store_true"); s.set_defaults(f=cmd_snap)
    s = sp.add_parser("diff"); s.add_argument("md"); s.add_argument("--final"); s.set_defaults(f=cmd_diff)
    s = sp.add_parser("list"); s.add_argument("--post"); s.add_argument("--open", action="store_true"); s.set_defaults(f=cmd_list)
    s = sp.add_parser("tag"); s.add_argument("ids"); s.add_argument("--class", dest="cls", choices=CLASSES, required=True)
    s.add_argument("--to", choices=TARGETS); s.add_argument("--rule"); s.set_defaults(f=cmd_tag)
    s = sp.add_parser("stats"); s.add_argument("--post"); s.set_defaults(f=cmd_stats)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
