# Mac에서 쓸 때 — 무엇이 되고, 안 되는 건 이렇게 하세요 (2026-12-07)

> 이 프로젝트는 Windows PC에서 만들었습니다. Mac에서도 `/setup-env` 한 번으로 같은 환경을 맞추지만,
> **Windows 화면 조작(UI Automation·PowerShell)에 기대는 기능은 Mac에서 돌지 않습니다.**
> 아래 표를 보고 Mac 사용자가 스스로 판단해 진행하세요. Mac에서 실제로 돌려 본 결과는 아래 「확인 기록」에 더해 주세요.

## 0. 먼저 할 것 (Mac)
1. 터미널에서 이 폴더로 가서 `claude` → `/setup-env` 한 번. 결과 표의 **MANUAL**(로그인·승인 창)만 손으로 합니다.
2. 스킬 설명서의 명령은 `py -3 …` 로 적혀 있습니다. Mac은 setup-env 가 만든 **`py` 대체 명령**(`~/.local/bin/py` → 프로젝트 전용 Python 3.12)이 받아 줍니다.
   - `py: command not found` 가 나오면 새 터미널을 열거나 `source ~/.zshrc`. 그래도 안 되면 `py -3` 대신 `~/.venvs/naverblog/bin/python` 으로 바꿔 실행.
3. 명령 줄에 `powershell … .ps1` 이 들어 있으면 **Windows 전용**입니다. 그 단계는 아래 표의 「Mac에서는」대로 합니다.
4. VS Code 확장 `local.vscode-tab` 1.3.0 은 setup-env 가 깔고 **Reload Window** 까지 합니다(처음 한 번). 안 되면 명령 팔레트 → `Developer: Reload Window`.

## 1. 기능별 — 된다 / 바꿔서 / 안 된다
| 기능(스킬) | Mac | Mac에서는 이렇게 |
|---|---|---|
| 시작 탭 `/start-tabs` | ✅ (확장 링크 방식) | 세 탭 고정은 확장 링크 `/reset`·`/pin` 으로 함. Windows의 **지킴이(닫힌 탭 다시 열기)는 없음** → 탭이 닫히면 `시작 탭 다시 열어`. 한글 두 번 입력 풀기도 없음(Mac은 문제 없음) |
| 수집·분석 `/search` `/review` `/analyze` `/monthly` `/bloggers` `/clip` `/save` `/report` | ✅ | 그대로 |
| 키워드 `/keyword` | 🔶 | 조사·키워드목록 HTML 만들기는 됨. **목록 화면에서 고른 것을 읽기(`read_picks.ps1`)·화면 단추 누르기(`wb_*.ps1`)는 안 됨** → 고른 키워드를 대화창에 직접 쳐서 알려 주세요 |
| 트렌드·검색 화면 `/trend` `/naversearch` | ✅ | 화면은 `웹으로 열어줘`(바깥 브라우저)로 보면 확실함 |
| 페르소나·연재·플래너 `/persona` `/series` `/planner` | ✅ | 그대로 |
| 글쓰기 `/write` `/write-photo` | 🔶 | **글 쓰기(md 파일)까지는 됨.** 작업창 네이버 탭에 **글자 쳐 넣기(`keys_in_tab.ps1` 등)는 안 됨** → ① `/autopost upload <md파일>`(Selenium, 아래 줄) 또는 ② md 를 열어 네이버 글쓰기에 직접 붙여 넣기 |
| 네이버 임시저장 `/autopost` | 🔶 | 업로드 자체는 Selenium 이라 됨. **이미지용 디버그 크롬 띄우기(`launch_debug_chrome.ps1`)는 Windows 전용** → 터미널에서 직접: `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --remote-debugging-port=9222 --user-data-dir="$HOME/.config/naverblog/DebugProfile9222"` 띄우고 처음 한 번 Gemini 로그인 |
| 네이버 전용 브라우저 `/naver-browser` · 조용한 브라우저 `/vscode-quiet-browser` · `/vscode-browser` | ❌ | 작업창 안 브라우저를 Windows UI Automation 으로 다룸 → **크롬에서 직접** 하세요(서이추·좋아요·글쓰기). 사이트 열기만 필요하면 `웹으로 열어줘` |
| 내 블로그 통계 `/blogstat` | 🔶 | 통계 수집(로그인 세션)은 됨. 작업창 탭 스크롤·읽기(`wb_page.ps1` 등)를 쓰는 단계는 안 됨 → 그 단계는 건너뛰고 수집된 숫자로만 성적표 |
| 릴스 참고 `/reels-ref` | ❌ | 화면 캡처·캡션 읽기가 Windows 전용. Mac에선 인스타를 직접 보고 기준표만 손으로 채우세요 |
| 썸네일 `/photocraft` · 예상도 `/sketch` | ❌ / 🔶 | PhotoCraft 는 Windows 프로그램. Mac 은 **포토샵·Figma·Canva 등으로 직접**. `/sketch` 캔버스(Excalidraw)는 VS Code 확장이라 그리기·읽기는 됨 |
| 작업창 탐색기 `/vscode-explorer` | ✅ | 드라이브 대신 홈·`/Volumes` 를 보여 줌, 삭제는 휴지통(`~/.Trash`) |
| 탭으로 열기 `/vscode-tab` | ✅ | 확장 1.3.0 이 엶. 빈 화면이면 Reload Window |
| 대화창 자동 기록(Stop 훅) | ✅ | `.claude/hooks/py.sh` 가 Mac에선 `python3` 로 돌림 |
| 빌드 기록 `/buildlog` `/buildpost` | ✅ | 그대로 (git 필요 — setup-env 가 확인) |

✅ 그대로 됨 · 🔶 일부만 (위 방법으로 대신) · ❌ Mac에서 안 됨 (손으로)

## 2. 막히면
- 오류에 `powershell` · `.ps1` · `ctypes.windll` · `pywinauto` 가 보이면 → Windows 전용 단계입니다. 위 표에서 그 기능 줄을 보세요.
- `python: command not found` → 명령의 `python` 을 `py -3` 로.
- 탭이 빈 화면 → `Developer: Reload Window` 후 다시.
- 그래도 안 되면 Claude 에게 「Mac이야, ○○ 단계가 이 오류로 막혀」라고 오류 글을 그대로 붙여 주세요. Claude 가 Mac 방법을 찾아 고치고 이 문서에 더합니다.

## 3. 확인 기록 (Mac에서 돌려 본 것)
| 날짜 | 기능 | 결과 | 메모 |
|---|---|---|---|
| (아직 없음 — 첫 Mac 수업 때 채움) | | | |
