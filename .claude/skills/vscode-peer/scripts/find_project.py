# -*- coding: utf-8 -*-
"""프로젝트 이름으로 폴더를 찾는다: ~/.claude.json 에 기록된 프로젝트 + 지금 프로젝트의 형제 폴더.
py -3 find_project.py <이름> [--folder <지금 프로젝트>]   끝 코드 0 = 하나, 2 = 여럿, 1 = 없음"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def norm(s: str) -> str:
    return re.sub(r"[\s_\-.]", "", s).lower()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--folder", default=os.getcwd())
    a = ap.parse_args()
    cand = []
    try:
        cand += list(json.loads((Path.home() / ".claude.json").read_text(encoding="utf-8")).get("projects", {}))
    except (OSError, ValueError):
        pass
    try:
        cand += [e.path for e in os.scandir(Path(a.folder).resolve().parent) if e.is_dir()]
    except OSError:
        pass
    seen = {}
    for c in cand:
        p = os.path.normpath(c)
        if os.path.isdir(p):
            seen.setdefault(os.path.normcase(p), p)
    want = norm(a.name)
    hit = [p for p in seen.values() if want and norm(os.path.basename(p)) == want]
    if not hit:
        hit = [p for p in seen.values() if want and want in norm(os.path.basename(p))]
    print("\n".join(hit) if hit else f"없음: {a.name}")
    return 1 if not hit else 0 if len(hit) == 1 else 2


if __name__ == "__main__":
    sys.exit(main())
