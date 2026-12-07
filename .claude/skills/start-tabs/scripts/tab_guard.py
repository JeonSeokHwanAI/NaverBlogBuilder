# -*- coding: utf-8 -*-
"""시작 탭 지킴이 (Windows) — 이 창의 ① 탐색기 ② 대화창 ③ 플래너 탭을 지켜보고, 없어지면 다시 열어 고정한다.

본부 tab_guard.py 를 옮김 (2026-12-07 사용자 「시작탭을 탭 고정 방식으로 바꿔라」, 본부 원문 「항시 감시를 해서 닫히면 열어라」).
- 10초마다 탭 이름을 읽는다(UI Automation, 키·마우스 안 씀).
- 없는 탭이 있거나 고정 순서가 어긋나면 — 이 창이 맨 앞이고 2초 넘게 입력이 없을 때만 — 다시 열고 고정한다.
- 시작 탭(start_tabs.py)이 도는 동안은 쉰다. 창이 10분 넘게 없으면 끝난다. 하나만 돈다.
쓰는 법: py -3 tab_guard.py   기록: 임시 폴더 tab_guard_<폴더>.log
"""
import pathlib, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tabs_win as tw  # noqa: E402

PROJ = tw.PROJ
LOG = pathlib.Path(tempfile.gettempdir()) / f"tab_guard_{PROJ.name}.log"
RUNNING = pathlib.Path(tempfile.gettempdir()) / f"start_tabs_{PROJ.name}.running"


def log(msg):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%m-%d %H:%M:%S')} {msg}\n")


def start_tabs_running():
    return RUNNING.exists() and time.time() - RUNNING.stat().st_mtime < 90


def can_act(h):
    return tw.u32.GetForegroundWindow() == h and tw.idle_sec() >= 2


def main():
    tw.k32.CreateMutexW(None, False, "Local\\tab_guard_" + PROJ.name.replace(" ", "_"))
    if tw.k32.GetLastError() == 183:                       # 이미 돌고 있음
        return
    import start_tabs as st                                # 여는 함수·서버 찾기를 같이 씀
    st.LOG = LOG
    log("=== 지킴이 시작 ===")
    gone_since, miss_count, waiting = None, 0, False
    while True:
        time.sleep(10)
        h = tw.find_window()
        if not h:
            gone_since = gone_since or time.time()
            if time.time() - gone_since > 600:
                log("창이 10분 넘게 없음 — 끝")
                return
            continue
        gone_since = None
        if start_tabs_running():
            miss_count = 0
            continue
        try:
            have, pinned = tw.state(h)
        except Exception as e:
            log(f"탭 읽기 실패: {e!r}")
            continue
        missing = [k for k in tw.ORDER if k not in have]
        if not missing and [k for k in pinned if k][:3] == tw.ORDER:
            miss_count, waiting = 0, False
            continue
        miss_count += 1
        if miss_count < 2:                                 # 한 번 더 보고 판단 (여는 중일 수 있음)
            continue
        if not can_act(h):
            if not waiting:
                log(f"없음 {missing} 또는 고정 어긋남 — 이 창이 맨 앞이고 입력이 멈출 때까지 기다림")
                waiting = True
            continue
        try:
            for k in missing:
                st.open_kind(k)
                tw.pin(k, log)
            log(f"다시 엶 {missing} · {tw.arrange(log)} · {st.focus_terminal(lambda: '')[0]}")
        except BaseException as e:                         # 서버 못 켬 등 — 다음 차례에 다시
            log(f"다시 열기 실패: {e!r}")
        miss_count, waiting = 0, False


if __name__ == "__main__":
    main()
