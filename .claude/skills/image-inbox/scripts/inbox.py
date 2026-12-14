# -*- coding: utf-8 -*-
"""준 이미지 → docs/10.input/images/{날짜}_{주제}/ : 모두 복사 → 모두 확인 → 그다음 받은 폴더 것을 한꺼번에 삭제 (2026-12-14)

  inbox.py "주제" 그림1 그림2 … [--names 이름1,이름2] [--keep]

같은 주제 폴더가 있으면 거기에 넣는다. 하나라도 실패하면 아무것도 지우지 않는다.
지우는 것은 받은 폴더(~/.claude/uploads · 다운로드)의 파일뿐. USB · 폰 · 다른 폴더의 원본은 남긴다.
"""
import argparse, datetime, filecmp, pathlib, re, shutil, sys

IMAGES = pathlib.Path(__file__).resolve().parents[4] / "docs/10.input/images"
INBOX = [pathlib.Path.home() / ".claude/uploads", pathlib.Path.home() / "Downloads"]
clean = lambda s: re.sub(r'[\\/:*?"<>|]+', "", s).strip()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--names", help="쉼표로, 파일 순서대로 (확장자 없이)")
    ap.add_argument("--keep", action="store_true", help="받은 폴더 것을 지우지 않음")
    a = ap.parse_args()
    src = list(dict.fromkeys(pathlib.Path(f).resolve() for f in a.files))
    miss = [str(f) for f in src if not f.is_file()]
    if miss:
        sys.exit("없는 파일, 아무것도 하지 않음: " + ", ".join(miss))
    names = [clean(n) for n in a.names.split(",")] if a.names else [f.stem for f in src]
    if len(names) != len(src) or not all(names):
        sys.exit(f"이름 {len(names)}개 · 그림 {len(src)}개, 수가 다름")
    topic = clean(a.topic) or sys.exit("주제가 비었음")
    old = sorted(p for p in IMAGES.glob("*") if p.is_dir() and (p.name == topic or re.fullmatch(r"\d{8}_" + re.escape(topic), p.name)))
    out = old[-1] if old else IMAGES / f"{datetime.date.today():%Y%m%d}_{topic}"
    out.mkdir(parents=True, exist_ok=True)

    done = []
    for f, n in zip(src, names):                     # 1. 모두 복사 (있는 그림은 덮어쓰지 않음)
        t, k = out / (n + f.suffix.lower()), 2
        while t.exists() and not filecmp.cmp(f, t, shallow=False):
            t, k = out / f"{n}_{k}{f.suffix.lower()}", k + 1
        if t != f and not t.exists():
            shutil.copy2(f, t)
        done.append((f, t))
    filecmp.clear_cache()
    bad = [f.name for f, t in done if not t.is_file() or not filecmp.cmp(f, t, shallow=False)]   # 2. 모두 확인
    if bad:
        sys.exit("복사 확인 실패, 아무것도 지우지 않음: " + ", ".join(bad))
    print(f"저장 {len(done)}개 → {out}")
    for _, t in done:
        print("  ", t.name)
    if a.keep:
        return
    gone = 0
    for f, t in done:                                # 3. 그다음 받은 폴더 것만 삭제
        if f != t and any(d.resolve() in f.parents for d in INBOX):
            f.unlink()
            gone += 1
    print(f"받은 폴더에서 삭제 {gone}개" + (f" · 받은 폴더가 아니라 남긴 원본 {len(done) - gone}개" if gone < len(done) else ""))


if __name__ == "__main__":
    main()
