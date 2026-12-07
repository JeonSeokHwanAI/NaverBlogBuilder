---
name: start-tabs
description: 프로젝트 시작 탭 — VS Code 작업창의 기존 탭을 모두 닫고 ① 탐색기 ② 대화창 ③ 플래너(오늘 기준) 순서로 연다. Claude 를 이 프로젝트에서 새로 실행하면 SessionStart 훅이 자동으로 한다. 「시작 탭 다시 열어」 「탐색기·대화창·플래너 띄워」 요청 시 사용.
allowed-tools:
  - Bash(py -3 .claude/skills/start-tabs/scripts/start_tabs.py:*)
---

# start-tabs — 프로젝트 시작 탭 (2026-12-07, 본부 방식 그대로)

> 사용자(본부에서) 「1. 탐색기 2. 대화창 3. 플래너. 이 세가지는 무조건 실행하면 자동으로 연다. 조건, 기존에 떠 있는 tab을 모두닫고 위 순서대로 연다」 · 「플래너는 당연히 오늘날짜로」 · 「탐색기,대화창,플래너 여는 방식을 네이버블로그 빌더에게도 넘기고 동일하게 적용」

## 하는 일 (순서 고정 — 바꾸지 않는다)
1. 서버 확인·켜기 — 탐색기 `vscode-explorer/scripts/explorer_server.py` **8810부터** (8800 = 본부, start_name 이 NaverBlogBuilder 인 것만 씀) · 루트 서버 `vscode-tab/scripts/serve.py` **8765** (플래너·키워드 상세가 같은 서버)
2. **세 탭을 고정(Pin)으로** (2026-12-07 사용자 「시작탭을 탭 고정 방식으로 바꿔라」, 본부 방식) — ① 탐색기 ② 대화창 `docs/30.output/대화창.md` ③ 플래너 `http://127.0.0.1:8765/docs/30.output/플래너/보기.html`(열기 전에 `planner.py new --p 모두`). 고정 탭은 맨 왼쪽에 고정 순서대로 서고, 「Close Others」나 다른 창의 「탭 최대 1개」에도 닫히지 않는다. **「탭 최대 1개」 설정은 쓰지 않는다** — 사용자 설정은 모든 VS Code 창이 같이 써서 다른 창 탭까지 닫힘(본부 12-07).
   - **Windows** (`scripts/tabs_win.py`): 없는 탭만 순서대로 열고 바로 고정 → 순서가 어긋났으면 맞춤 → 고정 안 된 나머지 탭은 닫음(저장 안 된 탭은 남김). 고정 = 그 탭이 앞 탭이 된 것을 확인한 뒤 단축키 Ctrl+K Shift+Enter(이 창이 맨 앞일 때만, 웹 화면이 키를 먹지 않게 탭 제목에 포커스). 풀기·닫기 = 탭 안 「Unpin Editor」·「Close」 단추를 UI Automation 으로 누름(키·마우스·서브메뉴 없음). 고정 여부도 이 단추로 판단(이름의 「, pinned」·class sticky 는 늦게 바뀌어 틀림 — 12-07 시험).
   - **Mac**: 확장 링크(1.3.0) `vscode://local.vscode-tab/reset`(탭 모두 닫기, 저장 안 된 것 남김) → 탭 하나 열 때마다 `/pin`. 키 입력 없음.
   - **지킴이** (Windows, `scripts/tab_guard.py`, 시작 탭 끝에 띄움, 하나만 돎): 10초마다 탭을 읽어 없어졌거나 고정 순서가 어긋나면 — 이 창이 맨 앞이고 2초 넘게 입력이 없을 때만 — 다시 열고 고정. 시작 탭이 도는 동안 쉼, 창이 10분 넘게 없으면 끝. 기록 임시 폴더 `tab_guard_<폴더>.log`.
   - 12-07 시험(Windows): 이미 있던 세 탭 고정 + 다른 탭(CLAUDE.md) 닫기 5.1초 · 플래너를 닫고 다시 돌리면 다시 열어 3번째로 고정 7.2초 · 지킴이는 다른 창이 앞이면 기다림(설계대로).
   - 확인 못 함: Mac 실제 동작 · VS Code 를 다시 켰을 때 고정이 되살아나는지(안 되면 시작 탭이 다시 고정) · 다른 창이 실제로 「탭 최대 1개」를 걸 때 고정 탭이 남는지(본부는 소스로만 확인).
6. 끝에 한 번만 `focus_terminal.ps1` — 포커스를 Claude 터미널로 + 한글 두 번 입력 풀기 (방법 2). 여는 동안(약 5초) 친 글은 문서로 들어갈 수 있다.
7. **작업창 점검** (2026-12-07 사용자 「작업창도 확인해보자. 시작하면 이것부터 처리를 해라. 이 공정도 넣어라」) — 6번 결과가 `IME_RESET_OK` 가 아니면 `ime_reset.ps1` 을 3번 더 돌리고, 결과를 `docs/20.working/22.state/.start_tabs_status.json` 에 남긴다.
8. **첫 메시지 때 한 번 더** — UserPromptSubmit 훅 `.claude/hooks/start_check.py` 가 그 파일을 읽어, 실패였으면 그 자리에서 다시 풀고 Claude 에게 「작업창 점검 먼저」를 알린다. Claude 는 답하기 전에 이것부터 처리한다(글자가 두 번씩 쳐져 있으면 OK 가 나올 때까지 `ime_reset.ps1`). 한 번 보면 `checked=true` → 다음 메시지부터 조용.
   - 원인(12-07 10:20): `IME_RESET_FAIL took=False` — 뒤에서 돈 프로세스는 Windows 가 포커스 가져오기를 막음 → `ime_reset.ps1` 이 앞 창의 입력 스레드를 빌려(AttachThreadInput) 가져오고 3번까지 다시 해 본다.

## 실행 (Windows · Mac 같은 방법 — 2026-12-07 사용자 「지금 이방법이 window,mac 모두 작동이 되어야돼」)
- 자동: `.claude/settings.json` SessionStart(`startup`) 훅 → `sh "$CLAUDE_PROJECT_DIR/.claude/hooks/py.sh" ".../start_tabs.py" --bg`
  - `hooks/py.sh` = 두 OS 같은 한 줄: Windows(Git Bash) `py -3` · Mac `python3`. 다른 훅(start_check · chat_log_reminder)도 이것으로 돈다.
- 손으로: Windows `py -3 .claude/skills/start-tabs/scripts/start_tabs.py` · Mac `python3 .claude/skills/start-tabs/scripts/start_tabs.py`
- 기록: 임시 폴더(Windows `%TEMP%` · Mac `$TMPDIR`)의 `start_tabs_naverblogbuilder.log` (본부 `start_tabs.log` 와 따로)

## OS 별로 다른 것
| | Windows | Mac |
|---|---|---|
| VS Code 설정 파일 | `%APPDATA%/Code/User/settings.json` | `~/Library/Application Support/Code/User/settings.json` |
| 뒤에서 돌기 | 창 없는 따로 프로세스 | 새 세션(`start_new_session`) |
| 2번 탭 고정·닫기 | 단축키 고정 + UI Automation 단추(`tabs_win.py`, `pywinauto`) · 지킴이 | 확장 링크 `/reset` · `/pin` (1.3.0) · 지킴이 없음 |
| 6번 포커스 되돌리기 | `focus_terminal.ps1` | `open vscode://local.vscode-tab/focus-terminal` (확장 1.2.0 → 터미널 포커스, 키 입력 없음) |
| 7·8번 한글 두 번 입력 풀기 | 함 | 안 함 (Windows 한글 입력기 문제) |
| 탐색기 맨 위 | 드라이브(C·D·G …) | 홈 + `/Volumes` 디스크 · 삭제는 `~/.Trash` · 「열기」는 `open` |
- Mac 은 처음 실행 때 확장 1.2.0 이 깔린다 → VS Code 「Developer: Reload Window」 한 번 뒤부터 포커스 되돌리기가 된다.

## 다른 PC 에서 필요한 것
Python 3 (Windows `py -3` · Mac `python3`) · Windows 는 Git Bash(훅이 `sh` 로 돎) · VS Code `code` 명령(Mac 은 없으면 `/Applications/Visual Studio Code.app` 안 것을 씀) · 프로젝트 안 `.claude/skills/vscode-tab` · `vscode-explorer` (git 에 같이 있음, 전역 폴더 없어도 됨) · VS Code 확장 1.1.0 이상(내장 브라우저로 열기 — `docs/90.reference/98.setup/setup-prompt.md`)

## 빠르게 (2026-12-07 사용자 「본부에서는 뜨는 시간 최적화를 시켰다. 그것도 확인해봐라」) — 13.5초 → 10.0초 (탐색기 서버가 꺼진 상태 기준)
> 아래는 「탭 최대 1개」 시절 기록(12-07 오전). 지금은 고정 방식이라 그 설정 관련 항목은 쓰지 않는다.
- 본부 것 그대로: 플래너 쪽 만들기를 탭 여는 동안 같이(1.1초) · open_tab.py 를 거치지 않고 바로 열기 · 포커스는 끝에 한 번만(방법 2).
- 여기서 더 줄인 것: 「탭 최대 1개」 설정을 서버 켜기 **전에** 써 둠 → VS Code 가 설정을 읽는 1.5초를 탐색기 서버 켜는 2.7초와 겹침 (-1.5초).
- 대화창·플래너를 `code -r` 한 번에 (-1.7초: code 한 번 1.2초 + 사이 0.5초). 넘겨 주는 탭 기다림 1.5 → 1.2초.
- 남은 시간: 탐색기 서버 켜기 2.7초(이미 켜져 있으면 0) · 탐색기 탭 3초 · 대화창·플래너 1.2초 · 포커스·한글 풀기 1.9초.
