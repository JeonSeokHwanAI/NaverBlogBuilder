"""VS Code 작업창에서 파일 하나만 남기고 나머지 탭을 닫는다 — 키 입력 없이.

쓰는 법: python keep_only.py <남길 파일> [--folder 작업폴더]
원리: 사용자 설정에 잠깐 「탭 최대 1개」를 넣고 그 파일을 연다 → 나머지 탭이 닫힘 → 설정을 원래 글자 그대로.
저장 안 된 탭은 닫히지 않는다.
"""
import argparse, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _vscode import TempSettings, open_in_window

ap = argparse.ArgumentParser()
ap.add_argument("file")
ap.add_argument("--folder", default=".")
a = ap.parse_args()
folder = pathlib.Path(a.folder).resolve()
file = pathlib.Path(a.file).resolve()
with TempSettings(['"workbench.editor.limit.enabled": true',
                   '"workbench.editor.limit.value": 1',
                   '"workbench.editor.limit.perEditorGroup": false']):
    open_in_window(folder, file)
    time.sleep(2.5)
print("KEPT", file.name, "— 설정은 원래대로 되돌림")
