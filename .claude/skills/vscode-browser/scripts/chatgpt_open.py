# -*- coding: utf-8 -*-
"""ChatGPT 를 프롬프트가 채워진 채로 작업창 탭에 연다 (입력칸에 포커스를 옮기지 않는 방법).

py -3 chatgpt_open.py "<프롬프트>" [--folder <작업 폴더>]
py -3 chatgpt_open.py --file prompt.md [--folder ...]

chatgpt.com/?q=<프롬프트> 는 입력칸에 채우기만 하고 보내지 않는다 → 다음에 wb_press.ps1 -Name Send -Type Button.
탭 열기는 vscode-tab 스킬의 open_tab.py 를 쓴다.
"""
import argparse
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

OPEN_TAB = Path(__file__).resolve().parents[2] / "vscode-tab" / "scripts" / "open_tab.py"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", nargs="?")
    ap.add_argument("--text", help="prompt 와 같음")
    ap.add_argument("--file")
    ap.add_argument("--folder", default=str(Path.cwd()))
    a = ap.parse_args()
    text = Path(a.file).read_text(encoding="utf-8").strip() if a.file else (a.text or a.prompt or "").strip()
    if not text:
        sys.exit("프롬프트가 비었음")
    if not OPEN_TAB.exists():
        sys.exit(f"vscode-tab 스킬이 없음: {OPEN_TAB}")
    url = "https://chatgpt.com/?q=" + urllib.parse.quote(text)
    r = subprocess.run([sys.executable, str(OPEN_TAB), url, "--name", f"chatgpt_{int(time.time())}",
                        "--folder", a.folder])
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
