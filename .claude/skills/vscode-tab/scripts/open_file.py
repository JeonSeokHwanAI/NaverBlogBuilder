# -*- coding: utf-8 -*-
"""파일(md · pdf · xlsx …)을 VS Code 작업창 탭으로 열고 키보드 포커스를 터미널로 되돌린다.

쓰는 법: py -3 open_file.py <파일> [--folder 작업폴더] [--take-focus]
"""
import argparse, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _vscode import open_in_window

ap = argparse.ArgumentParser()
ap.add_argument("file")
ap.add_argument("--folder", default=".")
ap.add_argument("--take-focus", action="store_true")
a = ap.parse_args()
f = pathlib.Path(a.file).resolve()
if not f.exists():
    sys.exit(f"파일이 없음: {f}")
print(open_in_window(pathlib.Path(a.folder).resolve(), f, keep_focus=not a.take_focus))
print("OPENED", f.name)
