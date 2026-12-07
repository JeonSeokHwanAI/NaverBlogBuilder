---
name: naversearch
description: 네이버 검색 화면(로컬 HTML)을 띄운다. 블로그·뉴스·카페·백과·웹·지역·이미지 검색, 블로거별 글 모아보기(RSS), 데이터랩 검색어트렌드(성별·연령), 쇼핑인사이트+분야별 인기검색어 TOP500, 주간 인기 트렌드, 구글 급상승 검색어를 한 화면에서 직접 조회한다. 구 NaverAPI 크롬 확장을 확장 없이 쓰도록 옮긴 것. '/naversearch', '네이버 검색 화면', '검색 화면 열어' 요청 시 사용.
model: haiku
allowed-tools:
  - Bash(py -3 -X utf8 .claude/skills/naversearch/scripts/server.py:*)
  - Bash(py -3 -X utf8 .claude/skills/naversearch/scripts/show.py:*)
---

# 네이버 검색 화면

인자: $ARGUMENTS

사용자가 **직접 눈으로** 검색 결과·트렌드를 훑어보는 화면이다. 분석·판정·누적은 `/keyword`가 맡고, 이 화면은 그 전에 아이디어를 찾거나 확인하는 용도.

## 저장 위치 (필수 준수)

이 스킬은 프로젝트에 파일을 만들지 않는다.
- 화면 파일: `.claude/skills/naversearch/scripts/web/` (search.html·options.html·shim.js 등)
- 최근 검색어·북마크·내 쇼핑 분야·기본 개수: **브라우저 localStorage** (이 브라우저에만)
- CSV 저장·캡처는 사용자가 브라우저에서 직접 받는다(다운로드 폴더/클립보드)
- 키: `config/keyword_config.local.json`의 `NAVER_APIHUB_CLIENT_ID/SECRET` (서버가 읽음, 브라우저에 두지 않음)

## 실행

```bash
py -3 -X utf8 .claude/skills/naversearch/scripts/server.py            # 서버 시작 + VS Code Simple Browser로 열기
py -3 -X utf8 .claude/skills/naversearch/scripts/server.py --open     # 외부 브라우저로 열기
py -3 -X utf8 .claude/skills/naversearch/scripts/server.py --no-show  # 서버만
```
- 서버가 안 떠 있으면 **백그라운드로 실행**한다(계속 떠 있어야 함).
- 이미 떠 있으면 같은 명령이 **화면만 열고 바로 끝난다**(포트 중복 실행 방지). → `/naversearch`는 항상 위 첫 명령을 백그라운드로 실행하면 된다.
- 화면 주소: `http://127.0.0.1:8765/search.html` (VS Code 탭 안 Simple Browser)
- 끝낼 때: 서버 프로세스 종료.

### 다른 결과 화면도 VS Code 안에서 (공용)

서버는 `/out/...` 주소로 `docs/30.output/` 아래 HTML을 읽기 전용으로 보여준다(그 밖의 경로는 막음).
`py -3 -X utf8 .claude/skills/naversearch/scripts/show.py <docs/30.output/... .html | search>` → 서버가 없으면 띄우고 Simple Browser로 연다. `/keyword`·`/blogstat`이 이걸 쓴다.

### VS Code 안에서 여는 원리 (1회 설치)

VS Code에는 Simple Browser를 명령줄에서 여는 공식 방법이 없다. 그래서 작은 로컬 확장 `nbb.simple-opener`가
`vscode://nbb.simple-opener/open?url=...` 링크를 받아 `simpleBrowser.show`를 실행한다(내 PC 주소만 허용).
- 원본: `scripts/vscode-opener/` (package.json · extension.js · build_vsix.py)
- 다시 설치: `python scripts/vscode-opener/build_vsix.py` → `code --install-extension scripts/vscode-opener/nbb-simple-opener.vsix --force` (설치 후 필요 시 `Developer: Reload Window`)
- 확장이 없거나 안 열리면: `Ctrl+Shift+P` → `Simple Browser: Show` → 주소 붙여넣기

## 구조 (확장 → 로컬 HTML)

| 확장에서 | 여기서 |
|---------|--------|
| `host_permissions`로 CORS 우회 | `server.py`의 `/proxy`가 중계 |
| 옵션 화면에 Client ID/Secret 입력 | 서버가 API HUB 키를 붙임 (입력란 없음) |
| `chrome.storage.local` | `shim.js`가 localStorage로 대체 |
| `rules.json`(DNR)으로 데이터랩 Referer 주입 | 서버가 Referer를 붙임 |
| openapi.naver.com 직접 호출 | API HUB로 바꿔 호출 (`/search/v1/*`, `/search-trend/v1/search`, `/shopping/v1/*`) |

- 화면 코드(search.js)는 원본을 거의 그대로 둔다. 바꾼 것: shim.js 로드, 책·지식iN 종류 제거, 옵션의 키 입력란 → 키 상태 표시, 이미지 Referer 끔(`no-referrer`).
- 블로그 썸네일: PC 글 주소는 og:image가 없어 서버가 `m.blog.naver.com`으로 바꿔 읽는다.

## 검색 종류

블로그 · 뉴스 · 백과사전 · 카페글 · 웹문서 · 지역 · 이미지 · 작성자(블로그 RSS) · 검색어트렌드(데이터랩) · 쇼핑인사이트(데이터랩) · 최신 트렌드(구글) · 주간 인기 트렌드(쇼핑)
- `+`로 여러 단어 = 모두 포함(AND, 화면에서 거름)
- 데이터랩 모드: 기기·성별·연령 필터, CSV, 연관검색어(자동완성)
- 쇼핑인사이트 분야 1개 → 분야별 인기검색어 TOP500

## 한계

- **책**: API HUB에 없음(404) → 제외. **지식iN**: 광고가 많아 제외(HUB 앱에도 비활성).
- 분야별 인기검색어·주간 트렌드·카테고리 목록·자동완성·구글 트렌드는 **비공식 주소**라 바뀌면 깨질 수 있다.
- 서버는 `127.0.0.1`에서만 받고, 내 PC의 다른 로컬 서버(Live Preview 등)에서 연 화면만 허용(CORS)하며, 다른 웹사이트가 이 서버를 쓰지 못하게 Host를 확인하고 내부망 주소로의 중계를 막는다.
- 쇼핑 분야 목록(`web/categories.json`, 2,425개)은 2026-06 기준.
