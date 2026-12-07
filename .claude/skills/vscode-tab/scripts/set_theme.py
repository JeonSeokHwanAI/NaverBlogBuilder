"""작업창 내장 브라우저를 밝게 · 어둡게 — VS Code 사용자 설정 window.systemColorTheme 을 바꾼다.

쓰는 법: python set_theme.py light|dark|auto|default
  light = 웹페이지를 밝게 · dark = 어둡게 · auto = VS Code 테마(밝은/어두운)를 따라감 · default = Windows 를 따라감
바로 적용된다(다시 열 필요 없음). 바꾸기 전 설정은 settings.json.vscode-tab-backup 에 남긴다.
"""
import json, pathlib, re, shutil, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _vscode import USER_SETTINGS, _read, _insert_top

mode = sys.argv[1] if len(sys.argv) > 1 else "light"
if mode not in ("light", "dark", "auto", "default"):
    sys.exit("light / dark / auto / default 중 하나")
text = _read()
if USER_SETTINGS.exists():
    shutil.copy2(USER_SETTINGS, USER_SETTINGS.with_suffix(".json.vscode-tab-backup"))
pat = re.compile(r'"window\.systemColorTheme"\s*:\s*"[^"]*"')
line = f'"window.systemColorTheme": {json.dumps(mode)}'
text = pat.sub(line, text) if pat.search(text) else _insert_top(text, line)
USER_SETTINGS.write_text(text, encoding="utf-8")
print("THEME", mode)
