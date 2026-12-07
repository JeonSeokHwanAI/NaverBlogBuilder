---
name: vscode-browser
description: VS Code 작업창 안 내장 브라우저 탭의 웹페이지를 Claude 가 조작한다 — 버튼 누르기, 메뉴(확대·축소·새 탭 등), 페이지 안 요소 찾기, 생성 끝날 때까지 기다리기, 다운로드 「다른 이름으로 저장」 창 처리, ChatGPT 에 프롬프트 넣어 이미지 만들고 받기. 키보드 포커스를 페이지로 옮기지 않아 한글 두 번 입력 문제를 피한다. 사용자가 「작업창에서 ~ 눌러/만들어/받아/확대·축소해」 「ChatGPT 로 이미지 만들어」 「작업창 브라우저 제어」라고 할 때 사용한다. 탭을 여는 것은 vscode-tab 스킬, 파일 탐색은 vscode-explorer 스킬.
---

# vscode-browser — 작업창 브라우저 제어 (2026-11-27)

같은 계열 스킬: **vscode-tab**(작업창에 탭 열기) · **vscode-browser**(이것, 탭 안 페이지 조작) · **vscode-explorer**(작업창 파일 탐색기).
Windows 전용. 방법 = Windows UI Automation(PowerShell). VS Code 창의 접근성 트리에 내장 브라우저 페이지 내용(버튼·입력칸·링크)이 함께 나온다.

스크립트 = 이 SKILL.md 가 있는 폴더(Base directory)의 `scripts/` (아래 `$S`, 실행할 땐 절대 경로로). 모두 `powershell -NoProfile -STA -ExecutionPolicy Bypass -File $S/<스크립트>` 로 실행.
창 찾기는 **지금 폴더 이름이 제목에 든 VS Code 창** (다르면 `-Folder <폴더 이름>`).

## 2026-11-30 합침 (NaverBlogBuilder 판과)
- `wb_press`: `-Index N`(0부터) · `-WaitSec`(기본 2) 추가. 기본은 정확히 같은 이름, 여러 개면 멈춤. **VS Code 창 제목줄의 Close·Minimize·Maximize·Restore 는 절대 누르지 않는다**(11-27 Close 로 VS Code 가 꺼진 사고). 페이지 안 Close 는 누를 수 있다.
- `wb_find`: `-Name`/`-NameFile`(포함) · `-Like`(앞부분) · `-Max` 추가.
- `wb_wait`: `-TimeoutSec`(전체 제한, `-Gone` 은 처음부터 없으면 바로 끝) · `-Type` 추가.
- `wb_save_dialog`: 폴더가 없으면 만든다. 제목이 「다른 이름으로 저장」이어도 VS Code 가 띄운 창이면 처리.
- `chatgpt_open`: `--text` 추가. `wb_common`: `Get-WbWindow` `Find-WbElements` `Invoke-WbElement` `Test-WbName`.
- 읽기 전용(포커스 안 옮김) `wb_page`(페이지 글·링크, `-Url` 정규식) · `wb_links`(링크 목록) · `wb_url`(지금 주소) · `wb_scroll`(링크를 화면에 넣어 내리며 모음) · `wb_capture_links`(링크 칸을 화면에서 찍음, 창이 가려지면 안 됨) 를 가져옴.
- 종료 코드: 못 찾음·시간 초과 1, 사용자가 다른 창에 있음 2.

## 🔴 지킬 것 — 포커스를 페이지로 옮기지 않는다

- **페이지 입력칸에 `SetFocus` · 클릭 · 키 입력(SendKeys) 금지.** 키보드 포커스가 내장 브라우저로 가면 그 뒤 Claude 입력칸에서 한글 첫 글자가 두 번 들어간다(「이제」→「이이제」). 창을 바꿨다 오기 전엔 안 풀리고, 프로그램으로 창을 바꿔도 안 풀린다.
- 대신 **누르기(Invoke · Expand · Toggle · Select 패턴)** 만 쓴다 — 포커스가 안 움직인다. `wb_press.ps1` 이 그렇게 한다.
- 글자 넣기는 **주소에 실어서**(예: ChatGPT `?q=`) 연다.
- 확대·축소 단축키(Ctrl +/-)도 쓰지 않는다(포커스가 페이지 밖이면 VS Code 창 전체가 바뀜) → `wb_menu.ps1`.
- 누르기 전에 무엇을 누를지 확인한다. 전송·결제·삭제·게시 같은 되돌릴 수 없는 버튼은 사용자 지시가 있을 때만.
- 한글 이름·경로는 명령줄로 넘기면 깨진다 → **UTF-8 파일에 써서 `-NameFile` / `-PathFile`**.

## 🔴 지킬 것 — 사용자가 다른 창에서 일할 때 포커스를 뺏지 않는다 (11-27 사용자 「A」)
사용자는 여러 프로젝트 창을 동시에 쓴다(예: NaverBlogBuilder 에서 타자 중). 포커스를 옮기는 동작은 그 VS Code 창을 맨 앞으로 끌어와 사용자 타자를 가로챈다.
- **포커스를 옮기는 동작은 이 VS Code 창이 이미 맨 앞일 때만** 한다: `wb_setvalue.ps1`(입력칸에 값 넣기), `wb_save_dialog.ps1`(저장 창). 두 스크립트가 알아서 확인하고, 뒤에 있으면 최대 120초(`-WaitSec`) 기다린 뒤 **아무것도 안 하고 exit 2**(「SKIPPED」). 그러면 사용자에게 「그 창으로 와 주시면 이어서 하겠다」고 말하고 기다린다. 창을 앞으로 끌어오는 우회는 하지 않는다.
- **「터미널로 포커스 되돌리기」(SetFocus) 는 하지 않는다** — 창을 다시 끌어올 뿐, 한글 두 번 입력도 못 고친다(11-27 확인).
- 포커스를 안 옮기는 것(찾기 · 누르기 · 메뉴 · 기다리기 · 화면 찍기)은 언제든 해도 된다.
- 참고: vscode-tab 으로 탭을 새로 열 때(`code -r`)도 창이 한 번 앞으로 나온다 → 탭 열기는 꼭 필요할 때만, 한 번에.

## 스크립트

| 스크립트 | 하는 일 |
|---|---|
| `wb_find.ps1 [-Match <정규식>] [-Type Button\|Edit\|TabItem\|MenuItem\|Hyperlink…]` | 창 안 요소 목록(이름·클래스·위치). 인자 없으면 입력칸·문서만 |
| `wb_press.ps1 -Name <이름> \| -NameFile <utf8파일> [-Type Button] [-Like] [-Last]` | 이름으로 찾아 누름(포커스 이동 없음). 여러 개면 멈춤 → `-Last` 나 정확한 이름 |
| `wb_menu.ps1 [-Item "Zoom Out"] [-Times 2]` | 지금 보이는 브라우저 탭의 「⋯ More Actions」 메뉴. 인자 없으면 목록만 보고 닫음 |
| `wb_wait.ps1 -Name <이름> [-Gone] [-MaxSec 240]` | 요소가 나타날 때까지 / `-Gone` 이면 나타났다 사라질 때까지 |
| `wb_save_dialog.ps1 -PathFile <utf8파일> [-WaitSec 120]` | 다운로드로 뜬 「다른 이름으로 저장」 창에 경로 넣고 저장. 같은 이름 있으면 저장 안 함. 사용자가 다른 창에 있으면 기다렸다 exit 2 |
| `chatgpt_open.py "<프롬프트>" \| --file <md>` | ChatGPT 를 프롬프트 채운 채로 작업창 탭에 염(vscode-tab 의 open_tab.py 사용) |
| `wb_setvalue.ps1 -NameFile <입력칸 이름> -TextFile <글 파일> [-Last] [-WaitSec 120]` | 키 입력 없이 입력칸에 글을 넣음(UI Automation 값 넣기). **포커스가 그 입력칸으로 옮겨진다** → 이 창이 맨 앞일 때만 실행, 아니면 기다렸다 exit 2. 주소로 글을 못 싣는 사이트에만 |

메뉴 항목(VS Code 1.148): New Tab · Zoom In · Zoom Out · Reset Zoom · Find in Page · Open in External Browser · History · Site Permissions · Clear Storage (Global) · Browser Settings.
배율 단계: …67·75·**80**·90·**100**·110·125…% — Zoom Out 한 번 = 한 단계. **사이트별로 기억**된다. 모든 사이트 기본값은 VS Code 설정 `"workbench.browser.pageZoom": "80%"`.

## 자주 하는 일

### 페이지 확대·축소 (예: 네이버 80%)
1. 그 사이트 탭이 앞에 보이게 한다(없으면 vscode-tab 으로 열기).
2. `wb_menu.ps1 -Item "Zoom Out" -Times 2` (100→90→80). 원래대로 `-Item "Reset Zoom"`.
3. vscode-tab 의 `snap_window.ps1` 로 찍어 확인.

### ChatGPT 이미지 만들기 → 받기
1. `py -3 $S/chatgpt_open.py --file <프롬프트.md>` — 입력칸에 채워지기만 하고 안 보내진다.
2. 몇 초 뒤 `wb_press.ps1 -Name Send -Type Button` (보내기).
3. `wb_wait.ps1 -Name "Creating image" -Gone` (생성 끝까지, 보통 1~2분).
4. 받기: `wb_press.ps1 -Name "Share generated image" -Like -Last` → `wb_press.ps1 -Name Download -Last`
   → 「다른 이름으로 저장」 창 → 저장 경로를 UTF-8 파일에 쓰고 `wb_save_dialog.ps1 -PathFile <그 파일>`.
   (Download 로 받은 PNG = 사용자가 직접 받은 것과 같은 파일. 「Copy image」 는 같은 그림이지만 RGBA 라 크기가 큼)
5. 로그인이 필요하면 사용자에게 부탁한다(비밀번호 입력 안 함).

### 제미나이로 음악 · 이미지 · 동영상 만들기 (11-27 사용자 「니가 할수 있어 해봐. 챗지피티와 제미나이 차이가 없는데」)
제미나이는 주소로 글을 못 싣는다(`?q=` · `?query=` 시험 → 빈칸). 그래서 값 넣기로:
1. vscode-tab 으로 `https://gemini.google.com/app` 열기.
2. **도구 켜기 먼저** — 안 켜면 「파일은 못 만든다」며 글만 준다. `업로드 및 도구` 버튼(-Last) 누름 → CheckBox `음악 만들기` / `이미지 만들기` / `동영상 만들기` 누름(Toggle).
3. 입력칸 이름 「Gemini 프롬프트 입력」 + 프롬프트를 UTF-8(BOM) 파일로 → `wb_setvalue.ps1 -NameFile … -TextFile … -Last`.
   exit 2(SKIPPED) 면 사용자가 다른 창에서 일하는 중 → 「Automation_hub 창으로 오시면 이어서 넣겠습니다」라고 말하고 멈춘다.
4. `메시지 보내기` 버튼 누름(포커스 이동 없음). **터미널로 포커스 되돌리기는 하지 않는다.** 한글이 두 번 찍히면 사용자가 다른 창에 한 번 다녀오면 풀린다 — 미리 말씀드린다.
5. 결과 버튼(재생 · 다운로드)이 새로 생길 때까지 until 루프로 기다린 뒤 받는다.

### 아무 페이지의 버튼 누르기
1. `wb_find.ps1 -Type Button -Match <대략 이름>` 로 정확한 이름 확인.
2. `wb_press.ps1 -NameFile <이름 파일> -Type Button`.
3. 찍어서 결과 확인.

## 안 되는 것 / 주의
- 페이지 안 입력칸에 글 넣기: ① 주소 `?q=` 가 되는 사이트(ChatGPT)는 주소로 ② 안 되면 `wb_setvalue.ps1`(포커스가 옮겨지므로 이 창이 맨 앞일 때만). 11-27 전엔 「방법 없음」이라 적었는데 틀렸음.
- 「⋯」 메뉴는 **지금 앞에 보이는 브라우저 탭** 것만 잡힌다. 탭 전환은 `wb_press.ps1 -Name "<탭 제목>" -Type TabItem -Like`.
- 처음 조회 때 페이지 내용이 비어 있을 수 있다 — 스크립트가 한두 번 다시 본다.
- 한글이 두 번 들어가기 시작했으면: 사용자가 다른 창에 다녀오면 풀린다(그것밖에 없음).
- PowerShell 5 스크립트에 한글 주석을 넣으면(BOM 없는 UTF-8) 파싱이 깨진다 → 스크립트 주석은 영어.


## NaverBlogBuilder 전용 (2026-11-30 toolkit판과 합침)
위쪽은 claude-code-toolkit의 설명 그대로다. 아래는 이 프로젝트에만 있는 것. 창 이름 기본값은 **지금 폴더**이므로, 루트가 아닌 곳에서 부를 수 있으면 `-Folder NaverBlogBuilder`를 붙인다.

| 스크립트 | 하는 일 |
|---|---|
| `wb_page.ps1 -Url <정규식> -Out <tsv>` | 페이지 글·링크 읽기 (포커스 안 옮김) |
| `wb_links.ps1` · `wb_url.ps1` | 링크 목록 · 지금 주소 (포커스 안 옮김) |
| `wb_scroll.ps1` | 링크를 따라 내려가며 모으기 (포커스 안 옮김, `-Press`를 주면 그 링크는 누른다) |
| `wb_capture_links.ps1` | 링크 자리를 화면에서 잘라 저장 (창이 가려지지 않아야 함) |
| `wb_goto.ps1` | 탭 주소 이동. **창을 앞으로 가져오고 Enter를 친다** (포커스 정리 전) |

- **`wb_press.ps1`은 이제 정확히 같은 이름만 누르고 여러 개면 멈춘다.** 앞부분만 알면 `-Like`, 순서를 정하려면 `-Index N`, 단추만 찾으려면 `-Type Button`.
- 종료 코드: 못 찾음·여러 개·창 없음은 1 (예전 2), `wb_wait` 시간 초과는 1 (예전 4).
