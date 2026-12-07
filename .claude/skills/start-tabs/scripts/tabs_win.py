# -*- coding: utf-8 -*-
"""Windows: 이 프로젝트 VS Code 창의 세 탭(탐색기 → 대화창 → 플래너)을 「고정(Pin)」으로 맨 왼쪽에 박고, 나머지 탭을 닫는다.

본부(Automation_hub) start-tabs 의 pin_tabs.py · tab_guard.py 방식을 옮김 (2026-12-07 사용자 「시작탭을 탭 고정 방식으로 바꿔라」).
- 고정한 탭은 맨 왼쪽에 고정한 순서대로 서고, 다른 창이 「탭 최대 1개」를 걸어도·「Close Others」를 눌러도 닫히지 않는다.
- 고정 = 그 탭을 앞 탭으로 고른 뒤(UI Automation) 단축키 Ctrl+K Shift+Enter. 이 창이 맨 앞일 때만 키를 보낸다(다른 앱으로 새지 않게).
  웹 화면 탭(탐색기·플래너, 대화창 Markdown 웹뷰)은 Ctrl+K 를 가로채므로 키 전에 포커스를 탭 제목으로 옮긴다(UIA SetFocus).
- 서브메뉴(오른쪽 클릭 메뉴)는 쓰지 않는다 — 본부 사용자 「서브메뉴 띄우지 말라고」.
- 나머지 탭 닫기 = 각 탭의 「Close」 단추를 UI Automation 으로 누름(메뉴·키 없음). 고정 탭·저장 안 된 탭은 닫지 않는다.
"""
import ctypes, ctypes.wintypes as wt, pathlib, time

PROJ = pathlib.Path(__file__).resolve().parents[4]          # NaverBlogBuilder (넘겨받은 폴더 이름이 달라도 그 이름)
NEED = [  # (이름, 탭 이름으로 알아보는 법) — 순서 고정: 탐색기 → 대화창 → 플래너
    ("탐색기", lambda n: n.startswith("작업창 탐색기")),
    ("대화창", lambda n: n.startswith("대화창.md")),
    ("플래너", lambda n: n.startswith("블로그 플래너")),
]
ORDER = [k for k, _ in NEED]
u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32


def find_window():
    """이 프로젝트를 연 VS Code 창 (제목 「… - <폴더> - Visual Studio Code」 또는 탭이 없을 때 「<폴더> - Visual Studio Code」)"""
    found, key = [], f" - {PROJ.name} - "

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
    def cb(h, _):
        n = u32.GetWindowTextLengthW(h)
        if n and u32.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1)
            u32.GetWindowTextW(h, b, n + 1)
            if "Visual Studio Code" in b.value and (key in b.value or b.value.startswith(f"{PROJ.name} - ")):
                found.append(h)
        return True
    u32.EnumWindows(cb, 0)
    return found[0] if found else None


def _win(h):
    from pywinauto import Desktop
    return Desktop(backend="uia").window(handle=h)


def kind(name):
    for k, ok in NEED:
        if ok(name):
            return k
    return None


def editor_tabs(w):
    """(요소, 이름, 고정?, 저장 안 됨?) — 편집기 탭만 (옆 막대·아래 패널 탭은 뺌)"""
    out = []
    for t in w.descendants(control_type="TabItem"):
        cls = (t.element_info.class_name or "").split()
        if cls and cls[0] == "tab":
            n = t.window_text()
            if n.endswith(", pinned"):
                n = n[: -len(", pinned")]
            # 고정 여부 = 탭 안 단추로 판단 (고정 탭 「Unpin Editor」 / 아닌 탭 「Close」). 12-07 시험: 이름의 「, pinned」 와
            #   class 의 sticky 는 다시 그려지는 때가 서로 달라 틀린 값을 줌.
            btns = [b.window_text() for b in t.descendants(control_type="Button")]
            pinned = any(b.startswith("Unpin") for b in btns) if btns else ("sticky" in cls)
            out.append((t, n, pinned, "dirty" in cls))
    return out


def settle(w, sec=2.5):
    """탭 줄이 다시 그려질 때까지 기다린다 (옛 요소가 다른 탭을 가리키지 않게 — 본부 12-07 사고)."""
    end, last = time.time() + sec, None
    while time.time() < end:
        cur = [(n, p) for _, n, p, _ in editor_tabs(w)]
        if cur == last:
            return
        last = cur
        time.sleep(0.3)


def state(h):
    """지금 탭: {종류: 고정?}, 고정 탭 종류 순서"""
    tabs = editor_tabs(_win(h))
    have = {}
    for _, n, p, _ in tabs:
        k = kind(n)
        if k:
            have[k] = have.get(k, False) or p
    return have, [kind(n) for _, n, p, _ in tabs if p]


def _toggle_pin(w, h, k, want, log, wait=6):
    """k 탭을 앞 탭으로 고르고 단축키로 고정(want=True)/풀기(False). 이 창이 맨 앞일 때만."""
    from pywinauto.keyboard import send_keys
    end = time.time() + wait
    hit = []
    while time.time() < end:
        hit = [(t, p) for t, n, p, _ in editor_tabs(w) if kind(n) == k]
        if hit:
            break
        time.sleep(0.2)
    if not hit:
        log(f"고정 못 함: {k} (탭 없음)")
        return False
    if hit[-1][1] == want:
        return True
    if not want:
        # 풀기 = 고정 탭에 있는 「Unpin Editor」 단추를 UI Automation 으로 누름 (키 없음 — 12-07 시험: 단축키 풀기는 안 먹음)
        btn = [b for b in hit[-1][0].descendants(control_type="Button") if b.window_text().startswith("Unpin")]
        if btn:
            btn[0].invoke()
            settle(w, 1.5)
            for _ in range(15):
                time.sleep(0.2)
                if not any(p for _, n, p, _ in editor_tabs(w) if kind(n) == k):
                    return True
        log(f"풀기 못 함: {k}")
        return False
    try:
        hit[-1][0].select()                                      # 그 탭을 앞 탭으로 (UIA, 마우스 안 씀)
    except Exception as e:
        log(f"탭 고르기 실패: {k} ({e})")
    # 12-07 시험: 고르기 직후 키를 보내면 전에 앞이던 탭이 고정됨 → 그 탭이 정말 앞 탭이 될 때까지 기다림
    for _ in range(15):
        cur = [t for t, n, p, _ in editor_tabs(w) if kind(n) == k]
        try:
            if cur and cur[-1].is_selected():
                hit[-1] = (cur[-1], hit[-1][1])
                break
        except Exception:
            pass
        time.sleep(0.15)
    else:
        log(f"고정 못 함: {k} (앞 탭이 안 됨)")
        return False
    time.sleep(0.2)
    for focus_title in (True, False):
        if u32.GetForegroundWindow() != h:
            log(f"고정 못 함: {k} (이 창이 맨 앞이 아님)")
            return False
        if focus_title:
            try:
                hit[-1][0].element_info.element.SetFocus()       # 웹 화면이 Ctrl+K 를 먹지 않게 포커스를 탭 제목으로
                time.sleep(0.15)
            except Exception:
                pass
        send_keys("^k+{ENTER}")
        for _ in range(10):
            time.sleep(0.2)
            if any(p == want for _, n, p, _ in editor_tabs(w) if kind(n) == k):
                return True
    log(f"단축키 {'고정' if want else '풀기'} 안 먹음: {k}")
    return False


def pin(k, log=print):
    h = find_window()
    return bool(h) and _toggle_pin(_win(h), h, k, True, log)


def arrange(log=print):
    """세 탭을 탐색기 → 대화창 → 플래너 순서로 고정한다. 이미 그 순서면 그대로."""
    h = find_window()
    if not h:
        return "창 없음"
    w = _win(h)
    settle(w)
    have, pinned = state(h)
    ours = [k for k in pinned if k]
    if ours[:3] == ORDER:
        return "이미 고정됨"
    for k in ORDER:                                              # 순서가 어긋났으면 우리 탭 고정을 풀고
        if have.get(k):
            _toggle_pin(w, h, k, False, log)
            settle(w)
    for k in ORDER:                                              # 탐색기 → 대화창 → 플래너 순서로 다시 고정
        if k in have:
            _toggle_pin(w, h, k, True, log)
            settle(w)
    got = [k for k in state(h)[1] if k]
    return ("고정 " if got[:3] == ORDER else "고정 순서 어긋남 ") + " → ".join(got)


def close_others(log=print):
    """세 탭이 다 고정된 뒤에만, 고정 안 된 나머지 탭을 「Close」 단추로 닫는다(저장 안 된 탭은 남김). 닫은 수."""
    h = find_window()
    if not h:
        return 0
    w = _win(h)
    if [k for k in state(h)[1] if k][:3] != ORDER:
        log("세 탭 고정이 덜 돼 나머지 탭을 닫지 않음")
        return 0
    closed = 0
    for _ in range(40):
        settle(w, 1.5)
        target = next(((t, n) for t, n, p, d in editor_tabs(w) if not p and not d and kind(n) is None), None)
        if not target:
            break
        t, n = target
        btn = [b for b in t.descendants(control_type="Button") if b.window_text().startswith("Close")]
        if not btn:
            log(f"닫기 단추 없음: {n}")
            break
        btn[0].invoke()
        closed += 1
    return closed


def idle_sec():
    class LII(ctypes.Structure):
        _fields_ = [("cbSize", wt.UINT), ("dwTime", wt.DWORD)]
    li = LII(ctypes.sizeof(LII), 0)
    u32.GetLastInputInfo(ctypes.byref(li))
    return (k32.GetTickCount() - li.dwTime) / 1000


if __name__ == "__main__":
    h = find_window()
    print("창:", h, "| 탭:", state(h) if h else "-")
