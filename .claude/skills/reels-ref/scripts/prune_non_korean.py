"""한국어가 없는 릴스를 찾는다 — 선정성 검사 후보 목록.

삭제 규칙(사용자 확정 2026-11-28): **여자 혼자 + 한글 없음 + 옷을 50% 이상 벗고 있음** 이 모두 맞으면 삭제.
한글 없음만으로는 지우지 않는다 → 이 스크립트로 후보를 뽑고, 컷(img/{NN}_*)을 눈으로 보고 나머지 두 조건을 판정한다.
(한글이 있어도 노출 50% 이상 선정적 장면은 별도로 삭제)
판정: caption + hook 에 한글(가-힣)이 한 글자도 없으면 후보. hook 이 "(캡션)…"이면 우리가 쓴 요약이라 세지 않음.
사용: py -3 prune_non_korean.py --dry          # 후보 목록만 (기본으로 이것을 쓴다)
      py -3 prune_non_korean.py --only 맛집:19,음악:3   # 판정 끝난 것만 삭제 (줄·img·excluded.json)
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4] / "docs/90.reference/92.clips/reels"
HANGUL = re.compile(r"[가-힣]")


def has_korean(r: dict) -> bool:
    # hook 이 "(캡션)…" 이면 화면 글자가 아니라 우리가 쓴 한국어 요약이므로 세지 않는다
    hook = r.get("hook") or ""
    if hook.startswith("(캡션)"):
        hook = ""
    return bool(HANGUL.search((r.get("caption") or "") + " " + hook))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--only", default="", help="'분야:번호,분야:번호' — 눈으로 판정해 삭제하기로 한 것만 지움")
    a = ap.parse_args()
    if not a.only:
        a.dry = True  # 한글 없음만으로는 지우지 않는다
    targets = {tuple(x.split(":")) for x in a.only.split(",") if ":" in x}
    total = 0
    for f in sorted(ROOT.glob("*/reels.jsonl")):
        col = f.parent
        recs = [json.loads(l) for l in f.open(encoding="utf-8") if l.strip()]
        topic = col.name.split("_", 1)[-1]
        if targets:
            bad = [r for r in recs if (topic, str(r["no"])) in targets]
        else:
            bad = [r for r in recs if not has_korean(r) or r.get("non_korean")]
        if not bad:
            continue
        total += len(bad)
        for r in bad:
            print(f"{col.name}\t{r['no']}\t@{r.get('account', '')}\t{(r.get('caption') or '')[:40]!r}")
        if a.dry:
            continue
        for r in bad:
            for p in (col / "img").glob(f"{r['no']:02d}_*"):
                p.unlink()
        keep = [r for r in recs if r not in bad]
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
        ex_f = col / "excluded.json"
        ex = set(json.loads(ex_f.read_text(encoding="utf-8"))) if ex_f.exists() else set()
        ex |= {r["cover"] for r in bad if r.get("cover") is not None}
        if ex:
            ex_f.write_text(json.dumps(sorted(ex)), encoding="utf-8")
    print(("(미리보기) " if a.dry else "") + f"한국어 없는 릴스 {total}개" + ("" if a.dry else " 삭제"))


if __name__ == "__main__":
    main()
