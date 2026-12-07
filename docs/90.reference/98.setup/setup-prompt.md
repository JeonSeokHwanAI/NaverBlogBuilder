# 환경 세팅

## 🆕 새 PC 세팅 프롬프트 (이 프로젝트만 있는 PC에서 맨 먼저)

> 구글 드라이브로 이 프로젝트 폴더만 받아 둔 PC(**Windows·Mac 공통**)에서, VS Code로 프로젝트 루트를 열고
> **Claude Code 확장 대화창**에 아래 프롬프트 **하나만** 붙여 넣는다. (터미널 `claude` 명령이 아직 없어도 확장 대화창은 된다)
> 실제 작업은 `/setup-env` 스킬의 스크립트(`setup_windows.ps1` / `setup_mac.sh`)가 한다:
> 항목마다 **검사 → 없는 것만 설치 → 재검사**, 끝에 결과 표. 이미 있는 PC에서 다시 돌려도 안전하다.
> Claude 플러그인 **I'm not AI**(`humanize-korean`, 블로그 글 AI 티 다듬기)도 함께 설치한다 — **이 프로젝트에만**(`--scope project`, 2026-12-02). 손으로 할 때: 프로젝트 폴더에서 `claude plugin marketplace add epoko77-ai/im-not-ai --scope project` → `claude plugin install humanize-korean@im-not-ai --scope project`

```
/setup-env
이 PC를 NaverBlogBuilder 작업 환경으로 맞춰줘. OS를 확인해서 Windows면 setup_windows.ps1, Mac이면 setup_mac.sh 를
시간 제한 최대로 실행해. FAILED 가 나오면 원인을 찾아 고치고 다시 실행해서 전부 OK 로 만들어.
특히 "claude in new terminal" 항목은 반드시 OK 여야 한다.
CLAUDE.md, config/, docs/ 의 기존 파일은 건드리지 마.
끝나면 항목 | 결과 | 버전 표와, 내가 직접 해야 할 일(MANUAL)만 짧게 알려줘.
```

### 자동으로 안 되는 것 (사람이 한 번 해야 함)

| 항목                                                                    | 이유                                                                                          |
| ----------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| 설치 승인 창(UAC)에서 "예" / Mac 애플 설치 창 "설치"                    | winget·Xcode 도구 설치가 승인을 물을 수 있음                                                 |
| (Mac) 손쉬운 사용 권한에서 Visual Studio Code 켜기                      | Reload Window 키 입력용                                                                       |
| VS Code 내장 브라우저에서 **네이버·ChatGPT 로그인**              | 비밀번호는 Claude가 입력하지 않음. 한 번 하면 기억함                                          |
| 디버그 크롬(`launch_debug_chrome.ps1`)에서 **Gemini 로그인**    | 전용 프로필이 이후 기억 (/autopost 이미지·/photocraft 제미나이)                              |
| **PhotoCraft 0.23.1** (`C:\Program Files\ArtCraft\PhotoCraft\`) | 별도 프로그램. 없으면 Claude가 알려주고, 설치 파일은 사용자가 받아야 함 (/photocraft 쓸 때만) |
| `config/trend_config.json`·`keyword_config.json`의 API 키          | 구글 드라이브로 같이 넘어오면 그대로 됨. 없으면 아래 「🔑 API 키」로 미리 받아 등록           |

## 🔑 API 키 — 미리 발급해 다운로드 폴더에 저장 → 나중에 이 프로젝트에서 등록 (2026-12-02)

> 키는 **프로젝트 없이** 크롬(Claude in Chrome)으로 미리 받아 다운로드 폴더 `naver_api_keys.json`에 모아 둔다.
> 다운로드 폴더: Windows `C:\Users\<사용자>\Downloads` · Mac `~/Downloads`. 세 프롬프트가 같은 파일에 항목을 더한다.
> 화면 근거: `docs/90.reference/97.guides/키워드API_발급가이드_20261123.pdf` (PART A·B·C)

### 공통 앞부분 (①②③ 맨 앞에 붙인다)

```
[준비] 프로젝트는 없다고 생각하고 진행해라.
- OS를 확인하고, 크롬이 없으면 설치해라 (Windows: winget install Google.Chrome / Mac: brew install --cask google-chrome).
- Claude in Chrome 확장이 연결됐는지 확인해라. 안 돼 있으면 크롬 웹 스토어 확장 페이지를 열어 줘라.
  「Chrome에 추가」·claude.ai 로그인·/chrome 켜기는 내가 하고 "했다"고 말하겠다.
- 로그인·비밀번호·휴대폰/실명 인증·카드 등록은 내가 한다. 그 화면이 나오면 멈추고 넘겨라.
- 약관 동의나 비용이 드는 버튼은 누르기 전에 물어봐라.
- [저장] 받은 키는 다운로드 폴더(Windows: C:\Users\<사용자>\Downloads, Mac: ~/Downloads)의
  naver_api_keys.json 에 저장해라. 파일이 있으면 덮어쓰지 말고 해당 항목만 추가·갱신해라.
  키 값은 대화창에 적지 말고, 저장한 항목 이름만 알려 줘라.
```

### ① NAVER API HUB (블로그 문서수·검색어 트렌드)

```
(공통 앞부분)
NAVER API HUB에서 블로그 검색·검색어트렌드 키를 받아라.
1. developers.naver.com 말고 console.ncloud.com 으로 가라 (개발자센터는 신규 발급 종료).
2. 계정이 없으면 가입 화면만 열어 줘라. 네이버 간편 로그인은 안 된다.
   거주 국가(가입 후 변경 불가)는 '한국·개인'인지 확인받아라.
3. 「서비스 이용이 불가능한 계정」이 나오면 결제수단이 없는 것이다 → 결제 정보 관리 화면만 열고 넘겨라.
4. Menu > Application Services > NAVER API HUB > Subscription > [+ 서비스 이용 신청]. 약관은 동의 전에 물어봐라.
5. Application 등록에서 「블로그」「검색어트렌드」 체크, 이름 NaverBlogBuilder.
6. [인증 정보]의 Client ID → NAVER_APIHUB_CLIENT_ID, Client Secret → NAVER_APIHUB_CLIENT_SECRET 로 저장해라.
7. 블로그 검색·데이터랩을 한 번씩 짧게 호출해서 되는지 확인해라.
```

### ② 검색광고 API (월간 검색량·연관 키워드)

```
(공통 앞부분)
네이버 검색광고 API 키를 받아라.
1. ads.naver.com 을 열어라 (로그인은 내가). 비즈머니 배너는 무시하고 충전하지 마라.
2. 도구 > SA API 사용 관리. 처음이면 [서비스 신청] 전에 물어봐라.
3. 엑세스라이선스 → NAVER_AD_API_KEY, 비밀키 → NAVER_AD_SECRET_KEY,
   CUSTOMER_ID → NAVER_AD_CUSTOMER_ID 로 저장해라.
   CUSTOMER_ID는 주소창 번호가 아니라 화면의 'CUSTOMER_ID =' 뒤 숫자다.
4. 키워드 하나로 월간 검색량을 호출해서 되는지 확인해라.
```

### ③ YouTube Data API (유튜브 상위 영상·조회수·쇼츠)

```
(공통 앞부분)
YouTube Data API 키를 받아라.
1. console.cloud.google.com (로그인은 내가). 프로젝트가 없으면 만들지 물어봐라.
2. 'YouTube Data API v3' 검색 → [사용].
3. 사용자 인증 정보 > 만들기 > API 키: 이름 NaverBlogBuilder, API 제한 YouTube Data API v3만,
   애플리케이션 제한 없음 → 만들기. 노란 OAuth 경고는 무시해라.
4. API 키 → YOUTUBE_API_KEY 로 저장해라.
5. 검색어 하나로 호출해서 되는지 확인해라 (무료 하루 10,000 units).
```

### ④ 이 프로젝트에서 등록 (`/setup-env` 「API 키 등록」)

```
/setup-env 키 등록해
다운로드 폴더의 naver_api_keys.json 을 불러와 config/keyword_config.local.json 에 합쳐 넣어라.
이미 값이 있는 항목은 덮어쓰기 전에 묻고, 키 값은 대화창에 적지 마라.
블로그 검색·데이터랩·월간 검색량·유튜브 검색을 한 번씩 호출해서 되는 것/안 되는 것을 표로 보여 줘라.
```

---

# 새 폴더 Claude Code 초기 구성 프롬프트

> ⚠️ **이 프로젝트용이 아니다.** 빈 새 폴더를 만들 때 쓰는 프롬프트다 (이 프로젝트에서 쓰면 CLAUDE.md를 빈 틀로 덮어쓸 수 있음).
> 새 폴더를 만들 때마다 Claude Code에 그대로 붙여넣어 사용하세요.
> 더 편하게 쓰려면 `/init-workspace` Skill로 등록되어 있습니다 (`~/.claude/skills/init-workspace/`).

---

## 📋 복사용 프롬프트

```
이 폴더를 Claude Code 작업 공간으로 초기 구성해줘. 다음 두 가지를 만들어줘.

1. 루트에 `CLAUDE.md` 파일 생성
   - `# {폴더명}` 제목과 "TODO: 프로젝트 설명" 한 줄
   - 아래 섹션을 비어 있는 상태로 미리 만들어줘:
     - ## 프로젝트 개요
     - ## 폴더 구조
     - ## 작업 규칙 (Claude가 따라야 할 규칙)
     - ## 자주 쓰는 명령
   - 마지막에 "이 문서는 Claude가 매 대화 시작 시 자동으로 읽는다"는 안내 한 줄 추가

2. `.claude/skills/` 폴더 생성
   - `.claude/skills/.gitkeep` 빈 파일 함께 생성 (빈 폴더는 git에 안 올라감)
   - `.claude/skills/README.md`에 "이 폴더에 Skill을 추가하면 Claude Code가 자동으로 인식한다"는 한 줄 안내

완료되면 생성된 파일 트리를 보여줘.
```

---

## 💡 사용 방법

1. 새 폴더 만들기 → VS Code로 열기
2. Claude Code 열고 위 프롬프트 붙여넣기 (또는 `/init-workspace` 실행)
3. 끝

---

## 🛠️ `/init-workspace` Skill 내 PC에 설치하기

위 프롬프트를 매번 복사·붙여넣기 하지 않고 `/init-workspace` 한 줄로 실행하려면, 강의 repo에 들어있는 Skill을 본인 PC의 사용자 Skill 폴더로 복사하면 됩니다.

### 📍 사용자 Skill 폴더 위치

| OS          | 경로                              |
| ----------- | --------------------------------- |
| Windows     | `%USERPROFILE%\.claude\skills\` |
| Mac / Linux | `~/.claude/skills/`             |

### 📥 설치 명령

**Windows (PowerShell)**

```powershell
# 1) 사용자 Skill 폴더가 없으면 만든다
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null

# 2) 강의 repo의 Skill을 복사한다 (강의 repo 폴더에서 실행)
Copy-Item -Recurse -Force .claude\skills\init-workspace "$env:USERPROFILE\.claude\skills\"
```

**Mac / Linux**

```bash
mkdir -p ~/.claude/skills
cp -r .claude/skills/init-workspace ~/.claude/skills/
```

### ✅ 설치 확인

1. Claude Code를 **재시작** (Skill은 시작 시 한 번만 로드됨)
2. 아무 새 폴더를 열고 Claude Code에서 입력:
   ```
   /init-workspace
   ```
3. `CLAUDE.md`와 `.claude/skills/` 가 자동 생성되면 성공

### 🔄 Skill 업데이트

강사가 Skill을 수정해서 강의 repo에 새 버전을 올리면, `git pull` 후 위 복사 명령을 한 번 더 실행하면 최신 버전으로 갱신됩니다.

---

## ⌨️ 터미널에서 `claude` 명령이 안 될 때 (Windows) — 다른 PC에서 꼭 확인

### 증상

VS Code 터미널(PowerShell)에 `claude`를 치면:

```
claude : 'claude' 용어가 cmdlet, 함수, 스크립트 파일 또는 실행할 수 있는 프로그램 이름으로 인식되지 않습니다.
+ CategoryInfo : ObjectNotFound: (claude:String) [], CommandNotFoundException
```

### 원인

VS Code **확장(Claude Code)만 깔면** `claude.exe`는 확장 폴더
(`%USERPROFILE%\.vscode\extensions\anthropic.claude-code-<버전>-win32-x64\resources\native-binary\claude.exe`) 안에만 있고
**PATH에 등록되지 않는다.** 그래서 대화창(확장 패널)은 되는데 터미널에서는 `claude`를 못 찾는다.
폴더 이름에 버전이 붙어 있어서 확장이 업데이트될 때마다 경로도 바뀐다.

### 해결 (영구 — 권장)

CLI를 따로 설치하면 `%USERPROFILE%\.local\bin\claude.exe`가 생기고 PATH에 들어간다 (이 PC가 이 상태).

```powershell
irm https://claude.ai/install.ps1 | iex
```

→ **터미널을 새로 열고**(VS Code는 창 전체를 닫았다 다시 여는 게 확실) `claude --version`으로 확인.
그래도 못 찾으면 사용자 PATH에 직접 추가:

```powershell
[Environment]::SetEnvironmentVariable('Path', [Environment]::GetEnvironmentVariable('Path','User') + ";$env:USERPROFILE\.local\bin", 'User')
```

### 바로 쓰기 (임시 — 설치 없이)

확장에 들어 있는 `claude.exe`를 직접 실행한다. 버전이 바뀌어도 되도록 **가장 최근 확장 폴더를 찾아서** 실행:

```powershell
& (Get-ChildItem "$env:USERPROFILE\.vscode\extensions\anthropic.claude-code-*-win32-x64\resources\native-binary\claude.exe" | Sort-Object LastWriteTime | Select-Object -Last 1).FullName
```

(버전을 박아 넣은 `& "...\anthropic.claude-code-2.1.327-win32-x64\...\claude.exe"`는 확장 업데이트 후 깨진다)

### 확인

```powershell
(Get-Command claude).Source    # → C:\Users\<사용자>\.local\bin\claude.exe 가 나오면 정상
```

---

## 🖥️ VS Code 탭 화면(`/vscode-tab`) 환경 세팅 — 다른 PC에서 꼭 확인

"열어줘"라고 하면 화면을 **VS Code 작업창 안 탭**으로 여는데, 이건 스킬 `vscode-tab`과 그 안의 작은 VS Code 확장(`local.vscode-tab`)이 담당합니다.

- **조용한 브라우저**(`.claude/skills/vscode-quiet-browser/`, 네이버 일은 `naver-browser/`)는 `/setup-env` 가 함께 설치한다. 손으로 할 때: `py -3 .claude/skills/vscode-quiet-browser/scripts/install.py` 다음 `py -3 .claude/skills/naver-browser/scripts/install_page.py`, 확인은 `qb.py ping`
- **원본은 프로젝트 안** `.claude/skills/vscode-tab/`(탭 열기) · `.claude/skills/vscode-browser/`(탭 안 버튼 누르기·ChatGPT 열기) · `.claude/skills/vscode-explorer/`(작업창 파일 탐색기) — git 추적, 고칠 때는 여기를 고친다
- `/write`는 프로젝트 안 경로를 쓴다. 다른 프로젝트에서도 쓰도록 **사용자 폴더에도 복사**해 둔다
- ⚠️ 2026-11-27: 이 두 스킬이 사용자 폴더에만 있고 프로젝트에 안 들어 있어서, PC를 옮기자 통째로 빠져 네이버 탭·ChatGPT 소재 생성이 안 됐다 → **프로젝트가 쓰는 스킬은 반드시 프로젝트 `.claude/skills/` 안에 둔다**
- VS Code 확장은 PC마다 `--install`로 깔아야 한다 (PC마다 버전이 달라질 수 있음)

### 필요 조건

| 항목    | 기준                                                                                                                  |
| ------- | --------------------------------------------------------------------------------------------------------------------- |
| VS Code | **내장 브라우저(Integrated Browser)가 있는 버전** — 1.146에서 확인. 명령 ID `workbench.action.browser.open`  |
| 스킬    | `~/.claude/skills/vscode-tab/` (`SKILL.md`, `scripts/open_tab.py`, `scripts/snap_window.ps1`, `extension/`) |
| 확장    | **1.1.0 이상** (`~/.vscode/extensions/local.vscode-tab-1.1.0/`) — 1.0.0은 네이버가 빈 화면                   |

### 설치·갱신 (프로젝트 루트에서)

```powershell
# 1) 프로젝트 안 원본을 사용자 스킬 폴더로 복사 (덮어쓰기)
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse -Force .claude\skills\vscode-tab "$env:USERPROFILE\.claude\skills\"
Copy-Item -Recurse -Force .claude\skills\vscode-browser "$env:USERPROFILE\.claude\skills\"
Copy-Item -Recurse -Force .claude\skills\vscode-explorer "$env:USERPROFILE\.claude\skills\"
# 2) VS Code 확장 설치/갱신
py -3 "$env:USERPROFILE\.claude\skills\vscode-tab\scripts\open_tab.py" --install
```

→ 확장을 복사한 뒤 VS Code에서 **Developer: Reload Window** 한 번 (Claude가 키 입력으로 직접 실행 가능 — 사용자에게 떠넘기지 않는다).
예전 버전 폴더(`local.vscode-tab-1.0.0`)가 남아 있으면 지운다.

### 증상별 원인·해결 (2026-11-27 이 PC에서 실제로 겪음)

| 증상                                                                                    | 원인                                                                                       | 해결                                                                                                                                       |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| 로컬 HTML(갤러리 등)은 뜨는데 **네이버 탭이 하얀 빈 화면**                        | 확장 1.0.0은 iframe 웹뷰로 연다. 네이버는 `X-Frame-Options: DENY`라 iframe 표시를 막음   | 확장 1.1.0: 기본으로 **VS Code 내장 브라우저**(`workbench.action.browser.open`)로 연다. 로그인도 기억함. 예전 방식은 `--webview` |
| `'name' is not recognized as an internal or external command` + 탭 이름이 주소로 붙음 | Windows에서 `code.cmd`(cmd.exe)를 거치며 URI의 `&`가 명령 구분자로 잘림                | `open_tab.py`가 Windows에선 `os.startfile("vscode://...")`로 직접 연다                                                                 |
| `~/.claude/skills/vscode-tab/` 폴더 자체가 없음                                       | 사용자 스킬은 PC별. 동기화로 안 넘어올 수 있음                                             | 프로젝트의 `.claude/skills/vscode-tab/`을 복사 → `--install` → Reload Window (위 설치 명령)                                          |
| `--install` 때 `Unexpected UTF-8 BOM`                                               | `package.json`이 BOM 붙은 UTF-8로 저장됨 (PowerShell 5.1 `Set-Content -Encoding utf8`) | BOM 없이 다시 저장                                                                                                                         |
| PowerShell 스크립트(.ps1) 안 한글 경로가 깨짐                                           | Windows PowerShell 5.1은 BOM 없는 UTF-8 .ps1을 ANSI로 읽음                                 | .ps1에 한글을 직접 쓰지 말고 인자로 넘기거나 BOM 붙여 저장                                                                                 |

### 확인 방법

```powershell
py -3 "$env:USERPROFILE\.claude\skills\vscode-tab\scripts\open_tab.py" "https://www.naver.com" --name naver --folder "<프로젝트 루트>"
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\vscode-tab\scripts\snap_window.ps1" -Folder NaverBlogBuilder -Out <png>
```

캡처에서 **NAVER 탭에 네이버 첫 화면(검색창·메일·카페·블로그 아이콘)** 이 보이면 정상.
