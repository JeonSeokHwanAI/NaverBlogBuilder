---
name: setup-env
description: 새 PC(Windows·Mac)를 NaverBlogBuilder 작업 환경으로 한 번에 맞춘다. Git·Python 3.12·패키지·Playwright·터미널 claude 명령(새 터미널에서 반드시 동작)·vscode-tab/vscode-browser 스킬·조용한 브라우저·VS Code 확장·Reload Window·네이버 탭 확인까지 검사→없는 것만 설치→재검사 후 결과 표. 다운로드 폴더의 naver_api_keys.json(미리 받은 API 키)을 불러와 config에 등록·호출 확인도 한다. '/setup-env', '새 PC 세팅', '환경 세팅', '환경 맞춰', '키 등록해', '키 입력해', '키 확인해' 요청 시 사용.
model: sonnet
allowed-tools:
  - Bash
  - PowerShell
  - Read
---

# /setup-env — 새 PC 환경 세팅 (Windows · Mac)

## 저장 위치 (필수 준수)
- 이 스킬은 프로젝트 파일을 만들지 않는다. 바꾸는 곳은 **PC 쪽**뿐: 프로그램 설치, `~/.claude/skills/`, `~/.vscode/extensions/`, 사용자 PATH, PowerShell 프로필 / `~/.zshrc`·`~/.bash_profile`, (Mac) `~/.venvs/naverblog`, `~/.local/bin/py`
- `CLAUDE.md`, `config/`, `docs/`는 **건드리지 않는다**. 예외: 아래 「API 키 등록」은 `config/keyword_config.local.json`(git 제외)만 고친다.

## 원칙 — 한 번으로 끝 (2026-12-07 사용자 「setup-env 한번으로 모든게 동일하게 셋팅되어야함. 두번세번 하는것은 안돼」)
- 넘겨받는 사람은 작성자의 G드라이브·toolkit 이 없다. 설치할 것은 모두 **이 프로젝트 안**에서 가져오고, 이 스킬을 **한 번** 돌리면 끝나야 한다.
- 프로젝트에 새 프로그램·확장·훅이 생기면 여기 단계로 같이 넣는다. 사람에게 남기는 건 로그인·승인 창(MANUAL)뿐.

## 실행
**0. 스킬 업데이트 먼저** (2026-12-07 작성자 「별도로 하는게 아니고 setup-env를 하면 업데이트 할수 있도록」 · 「수정할것은 오로지 skill 외에선 업데이트 해주지 않는다」):
`py -3 .claude/skills/setup-env/scripts/update_skills.py --check` → 받을 것이 있고 「내가 고친 파일 중 새 판과 겹침」이 있으면 「백업하고 새 판으로 바꾼다」고 한 줄 알린 뒤 `py -3 .claude/skills/setup-env/scripts/update_skills.py`
- 공개 GitHub 저장소를 `git clone` 한 폴더일 때만 받는다. 아니면(작성자 원본·zip) `UPDATE_SKIP` → 그냥 1번으로.
- 받는 것은 `.claude/skills/` 뿐 — 내 CLAUDE.md·설정·페르소나·글·대화창·플래너는 그대로. 겹친 내 파일은 `docs/20.working/22.state/update_backup/<시각>/` 에 백업 → 끝나고 내가 고쳤던 내용을 다시 넣을지 묻는다.
- `UPDATE_OK` 면 「바뀐 것」(`references/업데이트_기록.md` 새 줄)을 결과 보고 맨 위에 그대로 보여 준다. `UPDATE_FAIL` 은 오류 글 그대로 알리고 사용자와 정한다.
- 그다음 1번이 **새로 받은** setup 스크립트를 돌리므로 새 패키지·확장도 이번 한 번에 깔린다.

**1. 설치** — OS를 보고 하나만 실행한다 (프로젝트 루트에서):

| OS | 명령 |
|----|------|
| Windows | `powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/setup-env/scripts/setup_windows.ps1` |
| Mac | `bash .claude/skills/setup-env/scripts/setup_mac.sh` |

- 검사만: Windows `-CheckOnly` / Mac `--check-only` (아무것도 안 바꿈)
- 오래 걸린다(설치 포함 10~30분). 시간 제한을 넉넉히(최대) 주거나 백그라운드로 돌리고 끝나면 결과를 읽는다.
- 끝에 `RESULT | 항목 | 상태 | 버전` 표와 `MANUAL | ...`(사람이 할 일)가 나온다 → 그대로 표로 정리해 보고.
- `FAILED`가 있으면 **원인을 찾아 고친 뒤 다시 실행**한다 (CLAUDE.md 해결 원칙). 사용자에게 넘기는 건 `MANUAL` 항목뿐.

## 하는 일 (순서)
1. **Git** — Win: `winget Git.Git` / Mac: Xcode Command Line Tools (애플 설치 창에서 "설치" 클릭)
1-1. **VS Code + `code` 명령** — Win: `winget Microsoft.VisualStudioCode` / Mac: 마이크로소프트에서 받아 `/Applications` + `~/.local/bin/code` 링크
2. **Python 3.12** — Win: `winget Python.Python.3.12` (`py` 런처 포함) / Mac: `uv`로 3.12 + 가상환경 `~/.venvs/naverblog` + **`py` 대체 명령**(`~/.local/bin/py`: `py -3.12 ...`를 그대로 쓸 수 있게)
3. **패키지** — `.claude/skills/setup-env/requirements.txt`
4. **Playwright Chromium**
5. **터미널 `claude` 명령 — 새 터미널 어디서든 반드시 동작**
   - 공식 설치본 `~/.local/bin/claude(.exe)`
   - 사용자 PATH 등록 (Win: 레지스트리 User Path / Mac: `~/.zshrc`, `~/.bash_profile`)
   - Win: **실행 정책 CurrentUser RemoteSigned** (기본값 Restricted면 프로필이 안 켜짐) + **PowerShell 프로필(5.1·7 둘 다)에 `claude` 대체 함수** — VS Code를 PATH 바뀌기 전에 켜 둬서 터미널 PATH가 옛날 그대로여도 동작
   - **마지막 증명**: 새 PowerShell(Win: 레지스트리 PATH / claude가 하나도 없는 PATH 두 경우) · 새 zsh·bash 로그인 셸(Mac)에서 `claude --version`이 나와야 OK
6. **스킬 복사** — 프로젝트 `.claude/skills/vscode-tab`, `vscode-browser`, `vscode-explorer` → `~/.claude/skills/` (다른 프로젝트에서도 쓰라고, 내용이 다를 때만. `.installed.json`이 있으면 claude-code-toolkit이 설치한 것이라 건드리지 않음). **이 프로젝트는 사용자 폴더 것을 쓰지 않는다** — 프로젝트 안 스킬(chat-log 포함)로 돈다. toolkit 은 필요 없다
6-1. **Claude 플러그인 I'm not AI** (`humanize-korean@im-not-ai`) — **이 프로젝트에만**(`--scope project`, 2026-12-02). `.claude/settings.json`에 이름은 있지만 새 PC에는 설치본이 없으므로 `claude plugin list`(프로젝트 폴더에서)로 보고 없으면 설치한다. 사용자 설정(`~/.claude/settings.json`)에는 넣지 않는다. 블로그 글 다듬기 전용(write 9단계와 함께 씀)
7. **VS Code 확장** `local.vscode-tab` — **Mac만** (`open_tab.py --install`, package.json 버전대로 = 1.3.0 이상: 시작 탭 `/reset`·`/pin`·`/focus-terminal`, 옛 버전 지움). Windows는 확장 없이 연다(탭 고정은 `pywinauto`, 3단계 패키지)
7-1. **조용한 브라우저** (Windows · Mac) — 확장 `local.vscode-quiet-browser` 설치 + `~/.vscode-quiet-browser/core.js` + 네이버 글 고치기 파일(`plugins/naver.js`). 프로젝트 것과 다르면 다시 넣는다. 스킬 폴더는 사용자 폴더로 복사하지 않는다(확장은 폴더에 이 스킬이 있는 창에서만 켜짐). Mac 도 같은 파일로 설치한다(`setup_mac.sh` 7-2, 2026-12-07) — 확장·localhost·CDP 만 쓰고 UI Automation 을 안 써서 OS 차이가 없다. Mac 에서 실제로 돌려 본 것은 아직 없음 → 처음 쓸 때 `qb.py ping` 으로 확인
7-3. **VS Code 확장(스킬이 쓰는 것)** — `cweijan.vscode-office`(탐색기 엑셀·워드 보기) · `pomdtr.excalidraw-editor`(`/sketch`) · `ms-vscode.live-server`(Live Preview — HTML 을 VS Code 안에서 바로 보기, 2026-12-07 사용자 「setup-env에 liveview가 설치되게 했지?」) · `nbb.simple-opener`(`/naversearch`, 프로젝트 안 vsix). 새로 깔면 8단계 Reload
7-2. **시작 탭 점검** (2026-12-07 「지금 이방법이 window,mac 모두 작동이 되어야돼」 · 「setup-env에 넣어놓지?」) — 훅과 **똑같은 줄** `sh .claude/hooks/py.sh .claude/skills/start-tabs/scripts/start_tabs.py --check` 를 돌려 탭은 열지 않고 본다: 파이썬(Win `py -3` · Mac `~/.venvs/naverblog` → `python3`) · `code` 명령 · VS Code 설정 폴더 · 탐색기·루트 서버·플래너 파일 · settings.json SessionStart 훅 · Win = Git Bash `sh.exe`·PowerShell·`focus_terminal.ps1`·`ime_reset.ps1` / Mac = 확장 1.2.0 `focus-terminal`. 결과 `start tabs (hook) | OK/FAILED | 까닭`
8. **Reload Window** — 확장을 새로 깔았을 때만, 키 입력으로 직접 (Mac은 손쉬운 사용 권한 필요 → 없으면 MANUAL)
9. **확인** — `https://www.naver.com`을 VS Code 탭으로 연다 → `snap_window.ps1`(Win)로 찍어 네이버 첫 화면 확인

## API 키 넣기 — 「키 입력해」 (2026-12-07)
> 「릴스분석」(`/reels-teardown`)을 쓸 사람만: `py -3 .claude/skills/reels-teardown/scripts/teardown.py key` 가 `config/apify.local.json` 을 만들고 넣는 법을 알려 준다 (Apify 무료 가입). 안 써도 설치는 끝난 것이다.

> 사용자 「사용자는 naver_api_keys.json을 가지고 있지 않아. 그냥 api 키만 들고 있지」 · 「키를 입력해 하면 너가 json 파일을 열어주고 하나씩 넣는게 좋을것 같은데」 · 「하나씩 넣는것은 사용자가 하고」

1. `py -3 .claude/skills/setup-env/scripts/keys.py open` — `config/keyword_config.local.json`(git 제외)을 없으면 빈칸으로 만들고(있으면 빠진 항목만 더함, 있는 값은 그대로) **작업창 탭으로 연다**. 칸 이름·어디서 받는 키인지 표를 보여 준다.
2. 사용자에게 한 줄: 「열린 파일의 `""` 안에 키를 붙여 넣고 저장(Ctrl+S / ⌘S)한 뒤 "확인해"라고 하세요. 없는 키는 빈칸으로 두면 그 기능만 빠집니다.」 — **키를 넣는 것은 사용자.** Claude 는 칸을 채우지 않는다.
3. 「확인해」 → `py -3 .claude/skills/setup-env/scripts/keys.py check` — 블로그 검색·데이터랩(API HUB) · 월간 검색량(검색광고) · 유튜브를 한 번씩 불러 **표(되는 것/안 되는 것/까닭)** 로 보여 준다. 앞뒤 공백은 알아서 지움, JSON 이 깨졌으면 몇 번째 줄인지 알려 줌, CUSTOMER_ID 에 숫자 아닌 것(주소 등)이 들어가면 알려 줌.
4. 안 되는 줄은 까닭대로 안내하고, 사용자가 고쳐 저장하면 3번을 다시.

- 🔒 **키 값을 보지도 옮기지도 않는다** — 그 파일을 Read 하지 않고(키가 대화로 들어옴), 대화창·답에 값을 적지 않는다. 사용자가 채팅에 키를 붙이면 「대화 기록에 남으니 파일에 넣어 주세요」라고 하고 그 값은 쓰지 않는다.
- 발급이 처음이면: `docs/90.reference/97.guides/키워드API_발급가이드_20261123.pdf` · `키워드API_발급프롬프트_20261202.md`
- `/setup-env` 결과 보고 끝에 `keys.py check` 를 한 번 돌려, 키가 없으면 「키 입력해」라고 하면 된다고 알린다.
- (작성자처럼) 다운로드 폴더에 `naver_api_keys.json` 이 있으면 「다운로드 키 파일 등록해」 → 그 파일의 같은 이름 항목을 위 파일에 합쳐 넣고(있는 값은 덮어쓰기 전에 물음) 3번 check.

## 사람이 한 번 해야 하는 것 (MANUAL로 출력됨)
- 설치 승인 창(UAC) "예" / Mac 애플 설치 창 "설치", 손쉬운 사용 권한 켜기
- VS Code 내장 브라우저에서 네이버·ChatGPT·제미나이 로그인 (조용한 브라우저도 이 로그인을 쓴다), 디버그 크롬에서 Gemini 로그인 (비밀번호는 Claude가 입력 안 함)
- PhotoCraft 0.23.1 (Windows, `/photocraft` 쓸 때만)

## Mac 참고
> **Mac 사용자 안내서**: `docs/90.reference/98.setup/Mac에서 쓸 때.md` — 기능마다 ✅ 그대로 / 🔶 이렇게 대신 / ❌ 손으로. Mac 결과 표 MANUAL 끝에도 이 경로가 나온다. Mac에서 돌려 본 결과는 그 문서 「확인 기록」에 더한다.
- `vscode-browser`의 `wb_*.ps1`, `/write`의 네이버 탭 타자 입력, `snap_window.ps1`, PhotoCraft는 Windows(UI Automation·PowerShell) 기반이다. 결과 표의 MANUAL 줄에 표시된다.
