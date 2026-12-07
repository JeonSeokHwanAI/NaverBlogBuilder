# -*- coding: utf-8 -*-
"""프로젝트 시작 탭 — 기존 탭을 모두 닫고 ① 탐색기 ② 대화창 ③ 플래너 순서로 연다. (순서 고정, 바꾸지 않음)

본부(Automation_hub) start-tabs 를 이 프로젝트용으로 옮김 (2026-12-07 사용자 「탐색기,대화창,플래너 여는 방식을
네이버블로그 빌더에게도 넘기고 동일하게 적용」). 본부 원문: 「이 세가지는 무조건 실행하면 자동으로 연다. 조건, 기존에 떠 있는
tab을 모두닫고 위 순서대로 연다」 · 「플래너는 당연히 오늘날짜로」 · 「빠르게」 → 방법 2(끝에 한 번만 포커스).

이 프로젝트에 맞춘 것
- 탐색기 서버 8810 부터 (본부가 8800) — start_name 이 이 프로젝트인 것만 씀
- 대화창 docs/30.output/대화창.md
- 플래너 = 블로그 주간 플래너 (8765 프로젝트 루트 서버 · docs/30.output/플래너/보기.html) — 열기 전에 planner.py new --p 모두
- 스크립트는 프로젝트 안 .claude/skills/vscode-tab · vscode-explorer (다른 PC 로 옮겨도 같이 감)
- 기록 %TEMP%/start_tabs_naverblogbuilder.log (Mac = $TMPDIR)
- 탭 고정 방식 (2026-12-07 사용자 「시작탭을 탭 고정 방식으로 바꿔라」, 본부 방식) — 「탭 최대 1개」 설정은 쓰지 않는다
  (사용자 설정은 모든 VS Code 창이 같이 써서 다른 창 탭까지 닫혔음, 본부 12-07).
  · Windows: 없는 탭만 순서대로 열고 → 단축키 Ctrl+K Shift+Enter 로 하나씩 고정(tabs_win.py, 이 창이 맨 앞일 때만)
    → 고정 순서 맞춤 → 나머지 탭은 「Close」 단추(UI Automation)로 닫음(저장 안 된 탭은 남김) → 지킴이 tab_guard.py
  · Mac: 확장 링크 vscode://local.vscode-tab/reset(탭 모두 닫기, 저장 안 된 것 남김) → 탭 하나 열 때마다 /pin (확장 1.3.0)
  · 고정 탭은 맨 왼쪽에 고정한 순서대로 서고, 「Close Others」·다른 창의 「탭 최대 1개」에도 닫히지 않는다
- Windows · Mac 둘 다 (2026-12-07 사용자 「지금 이방법이 window,mac 모두 작동이 되어야돼」)
  · 포커스 되돌리기: Windows = focus_terminal.ps1 + 한글 두 번 입력 풀기 / Mac = vscode://local.vscode-tab/focus-terminal
    (확장 1.2.0, 키 입력 없음 · Mac 은 한글 두 번 입력 문제가 없어 풀기 안 함)

쓰는 법
  py -3 .claude/skills/start-tabs/scripts/start_tabs.py        # 바로 (Mac: python3 …)
  sh .claude/hooks/py.sh .claude/skills/start-tabs/scripts/start_tabs.py --bg   # 뒤에서 (SessionStart 훅, 두 OS 같은 줄)
  sh .claude/hooks/py.sh .claude/skills/start-tabs/scripts/start_tabs.py --check  # 점검만, 탭 안 엶 (setup-env 가 부름)
"""
import html, json, os, pathlib, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from urllib.parse import urlsplit, urlunsplit

HERE = pathlib.Path(__file__).resolve().parent
PROJ = HERE.parents[3]                                    # NaverBlogBuilder
SKILLS = PROJ / ".claude/skills"
TAB = SKILLS / "vscode-tab/scripts"
EXPLORER = SKILLS / "vscode-explorer/scripts/explorer_server.py"
CHAT = PROJ / "docs/30.output/대화창.md"
PLANNER_PY = SKILLS / "planner/scripts/planner.py"
PLANNER_URL_PATH = "/" + urllib.parse.quote("docs/30.output/플래너/보기.html")
ROOT_PORT = 8765                                          # 프로젝트 루트 서버 (open_page.py 와 같은 것)
LOG = pathlib.Path(tempfile.gettempdir()) / "start_tabs_naverblogbuilder.log"
RUNNING = pathlib.Path(tempfile.gettempdir()) / f"start_tabs_{PROJ.name}.running"   # 지킴이가 이 동안 쉼
STATUS = PROJ / "docs/20.working/22.state/.start_tabs_status.json"   # 첫 메시지 때 start_check.py 훅이 읽음
WIN = sys.platform == "win32"
MAC = sys.platform == "darwin"
# 창 없이 · 따로 떨어져 돈다 — Windows: CREATE_NO_WINDOW | DETACHED_PROCESS | NEW_PROCESS_GROUP / Mac·Linux: 새 세션
NOWIN = {"creationflags": 0x08000000 | 0x00000008 | 0x00000200} if WIN else {"start_new_session": True}
QUIET = {"creationflags": 0x08000000} if WIN else {}     # 기다리는 하위 명령: 콘솔 창만 안 뜨게

sys.path.insert(0, str(TAB))
from _vscode import PAGE_DIR, code_cmd, ensure_association, open_in_window, USER_SETTINGS  # noqa: E402


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def http(url, data=None, headers=None, timeout=2):
    try:
        req = urllib.request.Request(url, data=data, headers=headers or {})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception:
        return None, b""


def spawn(args, cwd):
    subprocess.Popen(args, cwd=str(cwd), **NOWIN, stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)


def wait_until(check, sec=15):
    end = time.time() + sec
    while time.time() < end:
        if check():
            return True
        time.sleep(0.5)
    return False


def tag_url(url):
    """주소에 매번 다른 꼬리 vt=<시각> — 다른 VS Code 창의 같은 주소 탭으로 가지 않게 (open_tab.py 와 같음)"""
    u = urlsplit(url)
    tag = f"vt={int(time.time() * 1000)}"
    return urlunsplit((u.scheme, u.netloc, u.path or "/", f"{u.query}&{tag}" if u.query else tag, u.fragment))


def explorer_port():
    """이 프로젝트 것인 탐색기 서버 포트 (없으면 빈 포트에 켬). 남의 프로젝트 서버는 쓰지 않는다. 8800 = 본부."""
    def name(p):
        st, body = http(f"http://127.0.0.1:{p}/api/config", b"{}", {"X-Explorer": "1"})
        if st is None:
            return None
        try:
            return json.loads(body).get("start_name", "?")
        except Exception:
            return "?"
    for p in (8810, 8820, 8830, 8840, 8850):
        n = name(p)
        if n == PROJ.name:
            log(f"탐색기 서버 {p} 이미 켜짐")
            return p
        if n is None:
            spawn([sys.executable, str(EXPLORER), "--port", str(p), "--folder", str(PROJ)], PROJ)
            if wait_until(lambda: name(p) == PROJ.name):
                log(f"탐색기 서버 {p} 켬")
                return p
        else:
            log(f"포트 {p} = 다른 창({n}) 것 — 건너뜀")
    raise SystemExit("탐색기 서버를 못 켬")


def root_server():
    """8765 프로젝트 루트 서버 (플래너 보기.html · 키워드 상세 링크가 같은 서버에서 열림)"""
    # 다른 폴더(예: 원본과 시험 폴더)가 8765 를 잡고 있으면 그 플래너가 뜨므로 이 폴더 서버로 바꾼다 (2026-12-07)
    sys.path.insert(0, str(TAB))
    import serve
    r = serve.ensure(PROJ, ROOT_PORT, log, start=lambda: spawn([sys.executable, str(TAB / "serve.py"), str(ROOT_PORT)], PROJ))
    if r not in ("이미", "켬", "바꿈"):
        raise SystemExit("루트 서버: " + r)
    log(f"루트 서버 {ROOT_PORT} {r}")


def redirect_page(url, name):
    """넘겨 주는 html (내장 브라우저로 열림, 0.8초 뒤 스스로 닫힘). 지우기는 끝에 한 번."""
    pages = PROJ / PAGE_DIR
    pages.mkdir(exist_ok=True)
    page = pages / f"{name}-{time.strftime('%H%M%S')}.html"
    page.write_text(
        f'<!doctype html><meta charset="utf-8"><title>{html.escape(name)}</title>\n'
        f'<script>location.replace({json.dumps(tag_url(url))});setTimeout(function(){{window.close();}},800);</script>\n',
        encoding="utf-8")
    return page


_ports = {}


def open_kind(k):
    """세 탭 중 하나(탐색기·대화창·플래너)를 이 창에 연다 (지킴이도 씀)."""
    if k == "탐색기":
        _ports.setdefault("ex", explorer_port())
        page = redirect_page(f"http://127.0.0.1:{_ports['ex']}/", "explorer_start")
    elif k == "대화창":
        page = CHAT
    else:
        if "root" not in _ports:
            root_server()
            _ports["root"] = ROOT_PORT
        page = redirect_page(f"http://127.0.0.1:{ROOT_PORT}{PLANNER_URL_PATH}", "planner_start")
    open_in_window(PROJ, page, keep_focus=False)


def mac_uri(path):
    """Mac: 확장 링크 vscode://local.vscode-tab/<path> (키 입력 없음)"""
    uri = f"vscode://local.vscode-tab/{path}"
    return subprocess.run(["open", uri] if MAC else [code_cmd(), "--open-url", uri], capture_output=True).returncode == 0


def ps(script):
    """Windows 전용 .ps1 을 돌려 마지막 줄을 돌려준다"""
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File",
                        str(TAB / script), "-Folder", PROJ.name],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", **QUIET)
    return (r.stdout.strip().splitlines() or [""])[-1]


def focus_terminal(lap):
    """포커스를 터미널로. 돌려줌 (결과 한 줄, 한글 풀기 OK 여부)"""
    if not WIN:
        # Mac: 확장의 focus-terminal 링크 → workbench.action.terminal.focus (키 입력 없음). 한글 두 번 입력은 Windows 문제라 풀기 없음.
        uri = "vscode://local.vscode-tab/focus-terminal"
        r = subprocess.run(["open", uri] if MAC else [code_cmd(), "--open-url", uri], capture_output=True)
        focus = "FOCUS_TERMINAL_OK (mac)" if r.returncode == 0 else f"FOCUS_TERMINAL_FAIL rc={r.returncode}"
        log(f"{lap()} focus: {focus}")
        return focus, True
    focus = ps("focus_terminal.ps1")
    log(f"{lap()} focus: {focus}")
    # 작업창 점검 (2026-12-07 사용자 「작업창도 확인해보자. 시작하면 이것부터 처리를 해라. 이 공정도 넣어라」 —
    # 한글 풀기가 IME_RESET_FAIL 이면 글자가 두 번씩 쳐짐) → 풀릴 때까지 3번 더
    ime_ok = "IME_RESET_OK" in focus
    for i in range(3):
        if ime_ok:
            break
        time.sleep(1.0)
        res = ps("ime_reset.ps1")
        ime_ok = res.startswith("IME_RESET_OK")
        log(f"{lap()} 한글 풀기 다시 {i + 1}: {res}")
    return focus, ime_ok


def check():
    """새 PC 점검 (setup-env 가 부름) — 탭은 열지 않는다. 마지막 줄 START_TABS_OK … / START_TABS_FAIL …
    (setup_windows.ps1 은 ASCII 만 읽으므로 영어로 찍음)"""
    bad = []
    if sys.version_info < (3, 8):
        bad.append(f"python {sys.version.split()[0]} < 3.8")
    try:
        code = code_cmd()
    except SystemExit:
        code = None
        bad.append("VS Code 'code' command not found")
    for f in (EXPLORER, TAB / "serve.py", PLANNER_PY, CHAT):
        if not f.exists():
            bad.append(f"missing {f.relative_to(PROJ).as_posix()}")
    if not USER_SETTINGS.parent.is_dir():
        bad.append(f"VS Code user settings folder missing ({USER_SETTINGS.parent})")
    hooks = (PROJ / ".claude/settings.json").read_text(encoding="utf-8") if (PROJ / ".claude/settings.json").exists() else ""
    if "hooks/py.sh" not in hooks or "start_tabs.py" not in hooks:
        bad.append("SessionStart hook (.claude/settings.json -> hooks/py.sh start_tabs.py --bg) missing")
    if WIN:
        if not shutil.which("powershell"):
            bad.append("powershell not found")
        for f in ("focus_terminal.ps1", "ime_reset.ps1"):
            if not (TAB / f).exists():
                bad.append(f"missing vscode-tab/scripts/{f}")
        try:
            import pywinauto  # noqa: F401  (탭 고정·닫기 = UI Automation)
        except Exception:
            bad.append("python package pywinauto missing (pip install -r .claude/skills/setup-env/requirements.txt)")
        extra = "pin=Ctrl+K Shift+Enter + UIA close · focus=focus_terminal.ps1 + ime reset"
    else:
        # Mac·Linux: 포커스 되돌리기는 확장 local.vscode-tab 1.2.0 이상의 focus-terminal 링크
        exts = sorted(pathlib.Path.home().glob(".vscode/extensions/local.vscode-tab-*/extension.js"))
        vers = [tuple(int(x) for x in p.parent.name.rsplit("-", 1)[-1].split(".") if x.isdigit()) for p in exts]
        good = [v for v, p in zip(vers, exts) if v >= (1, 3, 0) and "/reset" in p.read_text(encoding="utf-8")]
        if not good:
            bad.append("VS Code extension local.vscode-tab >= 1.3.0 (pin / reset / focus-terminal) not installed "
                       "-> python3 .claude/skills/vscode-tab/scripts/open_tab_mac.py --install, then Reload Window")
        extra = "pin/reset/focus=vscode://local.vscode-tab/..." + (f" ext {'.'.join(map(str, max(good)))}" if good else "")
    head = f"python {sys.version.split()[0]} ({sys.executable}) | {sys.platform} | {extra}"
    if bad:
        print(f"START_TABS_FAIL {head} | " + " ; ".join(bad))
        return 1
    print(f"START_TABS_OK {head}")
    return 0


def main():
    if "--check" in sys.argv:
        sys.exit(check())
    if "--bg" in sys.argv:
        spawn([sys.executable, str(pathlib.Path(__file__).resolve())], PROJ)
        print("start-tabs: 뒤에서 탭을 여는 중 (탐색기 → 대화창 → 플래너, 고정)")
        return
    t0 = time.time()
    lap = lambda: f"[{time.time() - t0:4.1f}s]"
    log(f"=== 시작 탭 ({PROJ.name}) ===")
    RUNNING.write_text(str(os.getpid()), encoding="utf-8")
    try:
        run(lap)
    finally:
        RUNNING.unlink(missing_ok=True)
    if WIN:   # 지킴이 — 세 탭이 닫히거나 고정이 풀리면 다시 (이미 돌면 그냥 끝남)
        spawn([sys.executable, str(HERE / "tab_guard.py")], PROJ)
    log("=== 끝 ===")


def run(lap):
    # 플래너 이번 주 쪽 만들기(페르소나 모두)는 탭을 여는 동안 함께 — 보기.html 도 오늘 기준으로 다시 만듦
    plan = subprocess.Popen([sys.executable, str(PLANNER_PY), "new", "--p", "모두"], cwd=str(PROJ),
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            encoding="utf-8", errors="replace", **QUIET)
    if MAC:   # 확장(1.3.0: pin · reset · focus-terminal)을 깔아 둠 — 새로 깔렸으면 Reload Window 뒤부터 동작
        subprocess.run([sys.executable, str(TAB / "open_tab_mac.py"), "--install"], capture_output=True)
    ensure_association()                                  # 처음 한 번만 연결 줄을 넣음
    _ports["ex"] = explorer_port()
    root_server()
    _ports["root"] = ROOT_PORT
    log(f"{lap()} 서버 준비")
    out = plan.communicate(timeout=120)[0]                # 플래너 보기를 오늘 기준으로 만든 뒤 연다
    log(f"{lap()} planner new: {' / '.join(out.strip().splitlines())}")
    order = ["탐색기", "대화창", "플래너"]
    if WIN:
        import tabs_win as tw
        h = tw.find_window()
        have = tw.state(h)[0] if h else {}
        for k in order:                                   # 없는 것만 순서대로 열고 바로 고정
            if k not in have:
                open_kind(k)
                ok = tw.pin(k, log)
                log(f"{lap()} {k} 열고 고정 {'됨' if ok else '못 함'}")
            else:
                log(f"{lap()} {k} 이미 있음")
        log(f"{lap()} 고정 맞춤: {tw.arrange(log)}")      # 있던 탭도 고정 · 순서 탐색기 → 대화창 → 플래너
        log(f"{lap()} 나머지 탭 닫음: {tw.close_others(log)}")
    else:
        mac_uri("reset")                                  # 기존 탭 모두 닫기 (저장 안 된 탭은 남김)
        time.sleep(0.8)
        for k in order:
            open_kind(k)
            time.sleep(1.3 if k != "대화창" else 0.6)     # 넘겨 주는 탭이 그 화면으로 바뀔 때까지
            mac_uri("pin")
            time.sleep(0.4)
            log(f"{lap()} {k} 열고 고정")
    shutil.rmtree(PROJ / PAGE_DIR, ignore_errors=True)
    # 끝에 한 번만: 포커스를 Claude 터미널 입력칸으로 (+ Windows 는 한글 두 번 입력 풀기, 방법 2)
    focus, ime_ok = focus_terminal(lap)
    STATUS.parent.mkdir(parents=True, exist_ok=True)
    STATUS.write_text(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "focus": focus,
                                  "ime_ok": ime_ok, "checked": False}, ensure_ascii=False), encoding="utf-8")
    log(f"작업창 점검: 한글 풀기 {'OK' if ime_ok else '실패 — 첫 메시지 때 다시'}")


if __name__ == "__main__":
    main()
