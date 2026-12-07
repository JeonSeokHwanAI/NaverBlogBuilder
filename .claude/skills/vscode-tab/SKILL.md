---
name: vscode-tab
description: VS Code 작업창 안 내장 브라우저 탭에 웹 주소(claude.ai 아티팩트 · localhost 미리보기 · 문서 등)를 키 입력 · 확장 설치 없이 띄우고, 「○○만 남기고 탭 닫기」도 한다. 요청에 「웹」이 들어가면 바깥 크롬으로 연다. 어느 프로젝트에서나 쓴다. 사용자가 「이 창에서 열어 · 띄워 · 보여 줘」 「아티팩트 열어」 「웹으로 열어」 「○○만 남기고 닫아」라고 할 때 사용한다.
---

## 0. 어디로 열까 — 먼저 가른다 (2026-11-27 사용자 「내가 웹이라는 단어를 넣으면 크롬으로 여는거다」)
| 사용자 말 | 여는 곳 | 스크립트 |
|---|---|---|
| **「웹」이 들어 있음** (예: 「웹으로 열어」 「분석판 웹」 「웹에서 봐」) | **바깥 크롬 새 탭** | `open_web.py` (아래 4) |
| 「웹」이 없음 (「열어」 「띄워」 「보여 줘」) | **이 VS Code 작업창 안 탭** | `open_tab.py` (아래 1) |
html 파일도 같은 규칙: 「웹」이면 크롬, 아니면 작업창.

# VS Code 작업창 탭 (범용, 2026-11-27)

어느 프로젝트에서나 쓴다. **프로젝트 파일은 건드리지 않는다** — 필요한 설정은 VS Code 사용자 설정에 한 줄(처음 한 번, 백업 남김).
스크립트 = 이 SKILL.md 가 있는 폴더(Base directory)의 `scripts/` (아래 `$S`, 실행할 땐 절대 경로로). 파이썬 3.8+ (Windows 는 `py -3`).

## 1. 주소를 이 창에 열기
```
py -3 $S/open_tab.py <주소> --name <탭이름> --folder <작업 폴더>
```
- `--folder` = 지금 VS Code 로 연 프로젝트 폴더 (기본값 = 지금 폴더). **그 폴더를 연 창에서** 열린다 — 다른 VS Code 창으로 가지 않는다.
- claude.ai 같은 로그인 사이트도 로그인된 채 열린다(내장 브라우저가 로그인을 기억).
- 탭은 하나만 남는다.
- `--restore-focus` = 탭이 가져간 키보드 포커스를 원래 자리로 되돌린다 (2026-11-30 NaverBlogBuilder 판에서 가져옴, `keep_focus.ps1`). **이 PC 시험 전.**
- `--install` 은 할 일이 없다고 알리고 정상 종료, `--webview` 는 이 판에 없어 오류로 끝난다. 파이썬에서 `from open_tab import KeepFocus` 로도 쓴다.
- **다른 VS Code 창에 같은 주소 탭이 이미 있으면 새 탭이 그 창으로 간다** (11-27 네이버: NaverBlogBuilder 창에 `www.naver.com` 탭이 있어서 우리 창에 안 뜸). 열고 나서 탭이 안 보이면 주소 끝에 `?hq=1` 같은 걸 붙여 다른 주소로 연다 → 우리 창에 뜸.

**원리:** 그 주소로 넘어가는 한 줄 html 을 `<작업 폴더>/.vscode-tab/` 에 잠깐 만들고 `code -r <폴더> <파일>` 로 연다. 5초 뒤 그 폴더를 지워 프로젝트에 아무것도 남기지 않는다. (내장 브라우저는 **연 작업 폴더 안 파일만** 연다 — 바깥 폴더 파일은 「Forbidden. File does not reside within a trusted folder.」) 사용자 설정 `workbench.editorAssociations` 의 `"**/.vscode-tab/*.html": "workbench.editor.browser"` 가 이 폴더의 html 만 내장 브라우저로 열게 한다(다른 html 은 그대로). 내장 브라우저는 내 파일 → 바깥 주소로 갈 때 새 탭을 열기 때문에, 넘겨 주는 페이지가 0.8초 뒤 `window.close()` 로 스스로 닫힌다. 같은 파일을 다시 열면 옛 탭만 보이므로 매번 새 파일 이름을 쓴다.

## 2. 파일 하나만 남기고 탭 모두 닫기
```
py -3 $S/keep_only.py <남길 파일> --folder <작업 폴더>
```
사용자 설정에 잠깐 「탭 최대 1개」(`workbench.editor.limit.*`)를 넣고 그 파일을 연 뒤, 설정을 원래 글자 그대로 되돌린다. 저장 안 된 탭은 닫히지 않는다.

## 3. 확인 — 반드시
```
powershell -File $S/snap_window.ps1 -Folder <폴더 이름> -Out <png>
```
`-Full` = 실제 픽셀 크기(좌표를 쓸 때), 없으면 절반 크기. 그 폴더를 연 VS Code 창만 찍는다(모니터가 여럿이어도). 그림을 보고 탭이 떴는지 확인한 뒤 「열었습니다」. 못 보면 「확인 못 함」.

## 4. 「웹」 = 크롬으로 열기
```
py -3 $S/open_web.py <주소 또는 html 파일 경로>
```
크롬 새 탭에 연다(크롬을 못 찾으면 Windows 기본 브라우저). html 파일은 경로를 주면 된다. 열고 나서 크롬 화면을 찍어 확인한다.

## 5. 밝게 · 어둡게 (11-27 사용자 「다크모드 말고 밝은 버전으로」)
```
py -3 $S/set_theme.py light      # dark · auto(VS Code 테마 따라감) · default(Windows 따라감)
```
작업창 내장 브라우저의 웹페이지 밝기는 VS Code 사용자 설정 `window.systemColorTheme` 을 따른다(VS Code 코드에서 확인: 이 값 → Electron `nativeTheme.themeSource` → 페이지의 prefers-color-scheme). 바로 적용, 다시 열 필요 없음. 이 PC 기본 = **light** (11-27).

## 로컬 서버 · 화면 안 꺼지게 (2026-11-30 NaverBlogBuilder 판에서 가져옴)
- `py -3 $S/serve.py [포트=8765]` : 실행한 폴더를 127.0.0.1 로 띄운다(html 은 저장 안 함, `/__open?url=` 은 크롬으로 열기). 끝날 때까지 떠 있으므로 뒤에서 켠다.
- `keep_awake.ps1 [-Minutes 180] | -Stop | -Status` : 켜진 동안 화면이 안 꺼지게. 전원 설정은 안 바꾼다.

## 6. 묻기 전 입력칸으로 포커스 (2026-11-30, 시험 중)
```
powershell -NoProfile -STA -ExecutionPolicy Bypass -File $S/focus_terminal.ps1 -Folder <폴더 이름> [-WaitSec 초]
```
`FOCUS_TERMINAL_OK`(0) · `FAIL`(1) · `SKIPPED`(2 = 사용자가 다른 창에 있음 → 창을 끌어오지 않음). OK 는 포커스 위치만 본다. 한글 첫 글자 두 번 입력이 풀렸는지는 재지 않는다.

## 쓰지 않는 것 (해 봤는데 안 됨)
- **키 입력(SendKeys):** 창을 맞게 골라도 창 안 커서 위치(터미널 · 채팅 · 편집 칸)를 몰라 글자가 엉뚱한 곳에 들어간다. 한글 입력 상태면 자모로 깨진다.
- **명령 칸 「Simple Browser: Show」:** VS Code 1.148 데스크톱판에선 명령 칸에 안 나온다.
- **확장 직접 만들기:** 설치에 사람 손이 간다.
- 「웹」이 없는데 바깥 크롬으로 여는 것 — 작업창 방법이 안 될 때만, 원인을 말하고.

## 필요한 것
- VS Code 1.148 이상(내장 브라우저 `workbench.editor.browser`), `code` 명령, Windows(창 찍기는 PowerShell).
- 사용자 설정 백업 = `%APPDATA%/Code/User/settings.json.vscode-tab-backup` (처음 한 줄 넣을 때).

## 근거
- VS Code 문서 「Integrated browser」 — 로컬 html 은 내장 브라우저로 열린다: https://code.visualstudio.com/docs/debugtest/integrated-browser
- 명령줄에서 Simple Browser 를 여는 공식 방법은 없다는 사례: https://discussion.fedoraproject.org/t/how-to-open-vscode-links-when-vs-code-is-installed-in-a-toolbox-container-e-g-for-plugin-login-authentication/148179

## 5. 작업창 웹페이지 다크 모드 (2026-11-27 확인)
사용자 설정 `"window.systemColorTheme": "dark"` 한 줄 → Electron `nativeTheme.themeSource=dark` → 내장 브라우저 페이지에 `prefers-color-scheme: dark`. VS Code 테마(`workbench.colorTheme`)는 그대로. 저장 즉시 적용(재시작 불필요). 제미나이처럼 「기기 테마」를 따르는 사이트만 바뀐다. 되돌리기 = 그 줄 삭제(백업 `settings.json.bak-20261127-dark`).


## NaverBlogBuilder 전용 (2026-11-30 toolkit판과 합침)
위쪽은 claude-code-toolkit의 설명 그대로다. 아래는 이 프로젝트에만 있는 것.
- **프로젝트 HTML 열기 (명령 하나)**: `py -3 .claude/skills/vscode-tab/scripts/open_page.py <별명 또는 루트 기준 경로> --out <스크래치패드 png>` — 서버(8765) 확인·켜기 → 탭 → 캡처. 별명은 `--list`. 캡처를 **본 뒤에** 「열었습니다」. 서버는 사용자가 끄라고 할 때만 끈다.
- **네이버 글쓰기 탭**: `write/scripts/open_write_tab.py` (있으면 그 탭, 없으면 새로).
- 스크립트: `serve.py`(로컬 서버) · `keep_awake.ps1`(화면 꺼짐 막기) · `open_tab_mac.py` + `extension/`(**Mac만** 쓰는 확장 방식).
- `snap_window.ps1`은 기본이 절반 크기다. 좌표를 쓸 때는 `-Full`.
- **포커스·한글 풀기 스크립트는 정본(claude-code-toolkit)과 같게 둔다** — 고치지 않는다. 이 프로젝트 것은 `open_page.py` 하나이고, 정본 `open_tab.py` 를 그대로 부른다(포커스를 겹쳐 되돌리지 않음). **탭 열기를 떼어 돌리지 않는다** — 떼면 `IME_RESET_FAIL` (2026-12-01 시험). **탭 열기가 중간에 끊기면 다음에 가장 먼저 `ime_reset.ps1` 을 돌린다.**
- 아직 시험하지 않은 것: 같은 주소 탭 재사용(`keyword/scripts/serp_look.py`는 탭이 쌓일 수 있음), Mac.

## 포커스 · 한글 두 번 입력 (2026-12-01 정본에서 옮김)
- 탭을 열면 포커스를 바로 터미널로 되돌린다(기본). 탭에 둘 때만 `--take-focus`. md·pdf·엑셀 파일은 `code -r` 대신 `open_file.py <파일> --folder <폴더>`.
- 되돌린 뒤 한글이 두 번 들어가는 현상은 `ime_reset.ps1` 이 자동으로 푼다. 저절로 생겼을 때: `powershell -NoProfile -STA -ExecutionPolicy Bypass -File <이 스킬>/scripts/ime_reset.ps1 -Folder NaverBlogBuilder`.
