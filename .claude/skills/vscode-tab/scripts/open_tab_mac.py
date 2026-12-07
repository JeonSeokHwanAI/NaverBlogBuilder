"""주소(http/https)를 VS Code 작업창 안 탭으로 연다.

사용:
    py -3 open_tab.py "<주소>" --name <탭이름> [--folder <프로젝트 루트>] [--restore-focus]
    py -3 open_tab.py --install        # 확장만 설치/갱신

동작:
1. 스킬의 extension/ 폴더를 ~/.vscode/extensions/local.vscode-tab-<버전>/ 에 복사(처음 또는 바뀌었을 때).
   새로 설치했으면 VS Code 창을 한 번 다시 불러와야(Reload Window) 확장이 켜진다.
2. --folder 가 있으면 `code <폴더>` 로 그 폴더가 열린 창을 앞으로 가져온다(없으면 새 창).
3. `code --open-url vscode://local.vscode-tab/open?url=..&name=..` 로 그 창에 탭을 연다.
"""
import argparse
import filecmp
import json
import shutil
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
EXT_SRC = SKILL_DIR / "extension"
EXT_ROOT = Path.home() / ".vscode" / "extensions"


def ext_dest() -> Path:
    pkg = json.loads((EXT_SRC / "package.json").read_text(encoding="utf-8"))
    return EXT_ROOT / f"{pkg['publisher']}.{pkg['name']}-{pkg['version']}"


def install() -> bool:
    """확장을 설치/갱신한다. 새로 복사했으면 True."""
    dest = ext_dest()
    if dest.exists():
        cmp = filecmp.dircmp(EXT_SRC, dest)
        if not (cmp.left_only or cmp.diff_files):
            return False
        shutil.rmtree(dest)
    shutil.copytree(EXT_SRC, dest)
    return True


def code_cmd() -> str:
    exe = shutil.which("code") or shutil.which("code.cmd")
    if not exe:
        sys.exit("VS Code 'code' 명령을 찾을 수 없습니다 (PATH 확인)")
    return exe


class KeepFocus:
    """탭을 열기 전 키보드 포커스를 기억했다가, 탭이 가져가면 돌려준다 (Windows 전용, 실패해도 탭 열기는 계속)."""

    def __init__(self, folder_name="", wait_ms=2500, watch_ms=1000, defer=False):
        self.p = None
        if sys.platform != "win32":
            return
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
               str(Path(__file__).resolve().parent / "keep_focus.ps1"),
               "-WaitMs", str(wait_ms), "-WatchMs", str(watch_ms)]
        if folder_name:
            cmd += ["-Folder", folder_name]
        try:
            self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                      text=True, encoding="utf-8", errors="ignore",
                                      creationflags=subprocess.CREATE_NO_WINDOW)
        except OSError:
            self.p = None
        if not defer:
            self.ready()

    def ready(self):
        """포커스를 기억할 때까지 기다린다 (defer=True 로 만들었을 때 직접 부른다)."""
        if self.p:
            self.p.stdout.readline()  # READY

    def restore_in_background(self):
        """되돌리기를 맡기고 바로 돌아온다 (감시는 뒤에서 하다가 스스로 끝난다)."""
        if not self.p:
            return "포커스: 건너뜀"
        try:
            self.p.stdin.write("go\n")
            self.p.stdin.close()
        except OSError:
            return "포커스: 실패"
        return "포커스: 뒤에서 되돌리는 중"

    def restore(self):
        if not self.p:
            return "포커스: 건너뜀"
        try:
            out = self.p.communicate("go\n", timeout=40)[0].strip()
        except (OSError, subprocess.TimeoutExpired):
            self.p.kill()
            out = "실패"
        return f"포커스: {out or '실패'}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("url", nargs="?")
    ap.add_argument("--name", help="탭 이름 (같은 이름이면 그 탭을 재사용)")
    ap.add_argument("--folder", help="이 폴더가 열린 VS Code 창에 연다")
    ap.add_argument("--install", action="store_true", help="확장만 설치/갱신")
    ap.add_argument("--webview", action="store_true", help="내장 브라우저 대신 예전 iframe 웹뷰 탭으로 연다")
    ap.add_argument("--restore-focus", action="store_true", help="탭이 뜬 뒤 포커스를 원래 자리로 돌린다 (보기용 탭)")
    a = ap.parse_args()

    fresh = install()
    if fresh:
        print(f"확장 설치/갱신: {ext_dest()}")
        print("※ VS Code 에서 'Developer: Reload Window' 를 한 번 실행해야 확장이 켜집니다.")
    if a.install:
        return
    if not a.url or not a.url.startswith(("http://", "https://")):
        sys.exit("주소는 http:// 또는 https:// 로 시작해야 합니다 (파일은 로컬 서버로 띄운 뒤 주소로)")

    # 느린 페이지(네이버 글쓰기 등)는 늦게 포커스를 다시 가져가므로 넉넉히 지켜본다
    keep = KeepFocus(Path(a.folder).resolve().name if a.folder else "", 6000, 4000) if a.restore_focus else None
    mac = sys.platform == "darwin"
    if a.folder:
        folder = str(Path(a.folder).resolve())
        code = shutil.which("code") or shutil.which("code.cmd")
        if code:
            subprocess.run([code, folder], check=False)
        elif mac:  # Mac 은 'code' 셸 명령을 따로 깔아야 해서 없을 수 있다 → 앱으로 연다
            subprocess.run(["open", "-a", "Visual Studio Code", folder], check=False)
        else:
            code_cmd()  # 안내 후 종료
        time.sleep(1.5)  # 창이 앞으로 올 시간

    q = {"url": a.url}
    if a.name:
        q["name"] = a.name
    if a.webview:
        q["mode"] = "webview"
    uri = "vscode://local.vscode-tab/open?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote)
    if sys.platform == "win32":
        # code.cmd 는 cmd.exe 를 거쳐 '&' 가 명령 구분자로 잘린다 → 프로토콜 핸들러로 직접 연다
        import os
        os.startfile(uri)
    elif mac:
        subprocess.run(["open", uri], check=False)   # vscode:// 프로토콜 핸들러
    else:
        subprocess.run([code_cmd(), "--open-url", uri], check=False)
    print(f"탭 열기 요청: {a.name or a.url} → {a.url}")
    if keep:
        print(keep.restore())


if __name__ == "__main__":
    main()
