"""공통: VS Code 명령 위치 · 사용자 설정 파일 고치기 (백업 · 되돌리기)."""
import os, re, shutil, pathlib, subprocess, sys, time

try:  # Windows 콘솔(cp949)에서도 한글 · 기호 출력이 깨지지 않게
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def _user_settings() -> pathlib.Path:
    """VS Code 사용자 설정 파일 — Windows %APPDATA% · Mac ~/Library/Application Support · Linux ~/.config"""
    if sys.platform == "win32":
        base = pathlib.Path(os.environ.get("APPDATA", pathlib.Path.home() / "AppData/Roaming"))
    elif sys.platform == "darwin":
        base = pathlib.Path.home() / "Library/Application Support"
    else:
        base = pathlib.Path(os.environ.get("XDG_CONFIG_HOME", pathlib.Path.home() / ".config"))
    return base / "Code/User/settings.json"


USER_SETTINGS = _user_settings()
PAGE_DIR = ".vscode-tab"            # 넘겨 주는 html 을 잠깐 두는 곳 = <작업 폴더>/.vscode-tab/
                                    # (내장 브라우저는 「믿는 폴더」 = 연 작업 폴더 안 파일만 연다. 바깥 폴더는 Forbidden)
ASSOC_KEY = "**/.vscode-tab/*.html"  # 이 폴더 html 만 내장 브라우저로
ASSOC_VAL = "workbench.editor.browser"
OLD_KEYS = ["**/vscode-tab/tab-open/*.html"]  # 예전 판 키 → 새 키로 바꿈


def code_cmd() -> str:
    for c in ("code.cmd", "code"):
        p = shutil.which(c)
        if p:
            return p
    for p in (pathlib.Path.home() / "AppData/Local/Programs/Microsoft VS Code/bin/code.cmd",       # Windows
              pathlib.Path("/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"),  # Mac
              pathlib.Path.home() / "Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"):
        if p.exists():
            return str(p)
    raise SystemExit("VS Code 명령(code)을 못 찾음")


class KeepFocus:
    """탭을 열기 전 키보드 포커스를 기억했다가, 탭이 가져가면 돌려준다 (Windows 전용, 실패해도 탭 열기는 계속)."""

    def __init__(self, folder_name="", wait_ms=2500, watch_ms=1000, defer=False):
        self.p = None
        if sys.platform != "win32":
            return
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
               str(pathlib.Path(__file__).resolve().parent / "keep_focus.ps1"),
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

    def wait(self):
        """restore_in_background() 로 맡긴 것이 끝날 때까지 기다린다."""
        if not self.p:
            return "포커스: 건너뜀"
        try:
            out = self.p.stdout.read().strip()
            self.p.wait(timeout=20)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            self.p.kill()
            out = "실패"
        return f"포커스: {out or '실패'}"

    def restore(self):
        if not self.p:
            return "포커스: 건너뜀"
        try:
            out = self.p.communicate("go\n", timeout=40)[0].strip()
        except (OSError, subprocess.TimeoutExpired):
            self.p.kill()
            out = "실패"
        return f"포커스: {out or '실패'}"


def open_in_window(folder: pathlib.Path, file: pathlib.Path, keep_focus: bool = True, watch_ms: int = 2500) -> str:
    """folder 를 연 VS Code 창에서 file 을 연다 (-r = 창 재사용). 키 입력 없음.
    탭이 가져간 포커스는 바로 원래 자리(터미널)로 되돌린다 — 안 하면 사용자가 치는 글이 문서에 들어간다 (2026-12-01)."""
    keep = KeepFocus(folder.name, 7000, watch_ms) if keep_focus else None
    if keep:
        keep.restore_in_background()   # 열기 전에 감시를 시작해야 빨리 되돌린다
    subprocess.run([code_cmd(), "-r", str(folder), str(file)], check=True)
    return keep.wait() if keep else "포커스: 탭에 둠"


def _read() -> str:
    return USER_SETTINGS.read_text(encoding="utf-8") if USER_SETTINGS.exists() else "{}"


def _insert_top(text: str, line: str) -> str:
    i = text.index("{") + 1
    return text[:i] + "\n    " + line + "," + text[i:]


def ensure_association() -> bool:
    """사용자 설정에 연결 한 줄이 없으면 넣는다 (처음 한 번만, 백업 남김). 넣었으면 True."""
    text = _read()
    for old in OLD_KEYS:
        if old in text:
            USER_SETTINGS.write_text(text.replace(old, ASSOC_KEY), encoding="utf-8")
            time.sleep(1.5)
            return True
    if ASSOC_KEY in text:
        return False
    USER_SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    if USER_SETTINGS.exists():
        shutil.copy2(USER_SETTINGS, USER_SETTINGS.with_suffix(".json.vscode-tab-backup"))
    m = re.search(r'"workbench\.editorAssociations"\s*:\s*\{', text)
    if m:
        text = text[:m.end()] + f'\n        "{ASSOC_KEY}": "{ASSOC_VAL}",' + text[m.end():]
    else:
        text = _insert_top(text, f'"workbench.editorAssociations": {{ "{ASSOC_KEY}": "{ASSOC_VAL}" }}')
    USER_SETTINGS.write_text(text, encoding="utf-8")
    time.sleep(1.5)  # VS Code 가 설정을 다시 읽을 시간
    return True


class TempSettings:
    """with 블록 동안만 사용자 설정에 줄을 더하고, 끝나면 원래 글자 그대로 되돌린다."""

    def __init__(self, lines):
        self.lines = lines

    def __enter__(self):
        self.orig = _read()
        text = self.orig
        for ln in self.lines:
            text = _insert_top(text, ln)
        USER_SETTINGS.write_text(text, encoding="utf-8")
        time.sleep(1.5)

    def __exit__(self, *a):
        USER_SETTINGS.write_text(self.orig, encoding="utf-8")
