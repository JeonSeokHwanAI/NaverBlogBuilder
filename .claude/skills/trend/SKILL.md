---
name: trend
description: 네이버 데이터랩/구글 트렌드/웹검색으로 핫키워드와 트렌드를 찾고, 그래프·급상승 목록을 VS Code 안 화면(/naversearch)으로 보여준 뒤 고른 후보를 /keyword로 넘겨 판정한다. '/trend', '트렌드 검색', '요즘 뜨는 글감' 요청 시 사용.
model: sonnet
allowed-tools:
  - Read
  - Write
  - WebSearch
  - WebFetch
  - AskUserQuestion
  - Bash
---

# 트렌드 키워드 검색

인자: $ARGUMENTS

## 저장 위치 (필수 준수)

생성·갱신 파일은 아래 경로에만 저장한다. 그 외 경로(특히 프로젝트 루트)에 파일을 만들지 않는다. 전체 규칙은 `CLAUDE.md`의 '파일 저장 위치 가이드' 참조.

- (선택) 트렌드 수집 결과: `docs/20.working/21.scraped/trend_{분야}_{YYYYMMDD}.json`
- 설정(읽기): `config/trend_config.json`(템플릿, git 추적), `config/trend_config.local.json`(실제 키, gitignore), `config/me.json`
- **API 키는 `config/trend_config.local.json`에만 저장한다.** 비어 있으면 `config/keyword_config.local.json`의 `NAVER_BLOG_CLIENT_ID/SECRET`을 공용으로 쓴다(developers.naver.com 앱 하나에서 검색·데이터랩을 함께 켜면 같은 키). 환경변수 `NAVER_DATALAB_CLIENT_ID/SECRET`이 최우선.

네이버 데이터랩, 구글 트렌드, 웹검색을 활용하여 핫키워드를 분석합니다.

## 역할 (`/keyword`와 나눔)

- `/trend` = **키워드를 모를 때** 무엇이 뜨는지 찾는다 (급상승·분야 인기·비교 그래프)
- `/keyword` = 고른 키워드를 **판정**한다 (언제·누구에게·골든·상위 글·추천 제목)
- 흐름: `/trend`로 후보 → 사용자가 고름 → 같은 대화에서 `/keyword` track 실행

## 화면 (VS Code 안, `/naversearch` 화면 재사용)

결과를 대화로 요약하는 것과 함께, 그래프·목록은 아래 화면으로 연다 (서버 없으면 자동 시작):

| 상황 | 명령 |
|------|------|
| 인자 없음 (오늘 뜨는 것) | `py -3 -X utf8 .claude/skills/naversearch/scripts/show.py "search?type=gtrend"` |
| 키워드 비교 (`/trend 재수, 정시`) | `py -3 -X utf8 .claude/skills/naversearch/scripts/show.py "search?type=trend&q=재수+정시&period=1y"` |
| 쇼핑·생활 분야 | `py -3 -X utf8 .claude/skills/naversearch/scripts/show.py "search?type=weekly"` |

- `q`의 `+`는 비교 그룹 구분(최대 5개). `period`: `3m` `6m` `1y` `3y`.
- 화면에서 성별·연령 필터·CSV·연관검색어를 사용자가 직접 바꿔 볼 수 있다.

## 사용법

- `/trend` → 오늘의 트렌드 키워드 (대화형)
- `/trend IT` → IT 분야 트렌드
- `/trend 다이어트` → 특정 키워드 트렌드 분석
- `/trend setup` → 네이버 데이터랩 API 설정

---

## 실행 흐름

### 0단계: API 설정 확인 (필수 - 항상 먼저 실행)

**모든 `/trend` 실행 시 가장 먼저:**

**`trend_cli.py config` 실행** → API 설정 여부·source·기본 분야·기간 확인. (API 있으면 source대로 API+WebSearch, 없으면 WebSearch만)

```bash
# 프로젝트 루트(이 폴더)에서 실행
py -3 -X utf8 ".claude/skills/trend/scripts/trend_cli.py" config                     # 설정 상태
py -3 -X utf8 ".claude/skills/trend/scripts/trend_cli.py" datalab "키워드1,키워드2"    # 데이터랩 트렌드 지수
py -3 -X utf8 ".claude/skills/trend/scripts/trend_cli.py" setup --client-id X --client-secret Y --source both  # API 설정 저장
```

데이터랩 API 호출·설정 저장(IO)은 스크립트가, 트렌드 종합·골든키워드 판정·콘텐츠 아이디어(창작)는 LLM이 담당한다.

---

### 0-1단계: me.json 확인 (인자 없을 때만)

**인자가 없는 `/trend` 실행 시:**

1. `config/me.json` 파일 존재 여부 확인
2. 존재하면 AskUserQuestion으로 질문:

```
내 블로그 프로필을 적용할까요?

📝 {nickname}
📌 주제: {topics 목록}
```

**옵션:**
- 예 → me.json 기반 빠른 트렌드 검색 (1단계-B로 이동)
- 아니오 → 분야 선택 (1단계-A로 이동)

3. me.json 없으면 → 바로 1단계-A로 이동

---

### 1단계: 키워드 인자 확인

**인자가 있는 경우 (예: `/trend 라이브 커머스`):**
- 분야 선택 단계 생략
- 바로 2단계 트렌드 수집으로 이동

**인자가 없는 경우:**
- 1단계-A (분야 선택) 진행

---

### 1단계-A: 분야 선택 (일반 모드)

**대분류 표 출력** (AskUserQuestion 사용 안 함):

```markdown
## 트렌드 검색 분야를 선택하세요

| # | 분야 |
|---|------|
| 1 | 엔터테인먼트·예술 |
| 2 | 생활·노하우·쇼핑 |
| 3 | 취미·여가·여행 |
| 4 | 지식·동향 |

번호를 입력하세요:
```

사용자가 번호 입력 → 해당 분야의 **세부 카테고리 표** 출력:

```markdown
## 지식·동향 세부 분야

| # | 세부 분야 |
|---|-----------|
| 1 | IT·컴퓨터 |
| 2 | 사회·정치 |
| 3 | 건강·의학 |
| 4 | 비즈니스·경제 |
| 5 | 어학·외국어 |
| 6 | 교육·학문 |

번호를 입력하세요 (여러 개: 1,2,3):
```

→ 선택한 세부 분야로 트렌드 검색

---

### 1단계-B: 빠른 트렌드 검색 (me 적용 모드)

me.json의 `profile.topics` 기반으로 바로 트렌드 검색:

```
me.json topics: ["AI", "바이브 코딩", "자동화"]
→ 각 토픽에 대해 트렌드 검색 실행
```

**분야 선택 단계 생략** → 바로 2단계로 이동

---

### 2단계: 트렌드 수집

**`config/trend_config.json`의 `source` 설정에 따라 검색 소스 결정:**

| source 값 | 동작 |
|-----------|------|
| `"api"` | 네이버 데이터랩 API만 사용 |
| `"web"` | WebSearch만 사용 |
| `"both"` | API + WebSearch 모두 사용 (기본값) |

---

#### 2-1. 네이버 데이터랩 API (`source: "api"` 또는 `"both"`)

```
config/trend_config.json 확인:
- client_id, client_secret 있으면 API 호출
- 없으면 WebSearch로 대체
```

**API 호출:**
- 검색어 트렌드 API: https://openapi.naver.com/v1/datalab/search
- 쇼핑인사이트 API: https://openapi.naver.com/v1/datalab/shopping/categories

#### 2-2. 구글 트렌드 (`source: "web"` 또는 `"both"`)

WebSearch로 `Google Trends 오늘의 트렌드 한국` 검색

#### 2-3. 실시간 웹검색 (`source: "web"` 또는 `"both"`)

WebSearch로 `{분야} 트렌드 2026` 또는 `{키워드} 인기` 검색

### 3단계: 트렌드 분석

각 키워드에 대해:

| 분석 항목 | 방법 |
|-----------|------|
| 경쟁도 | `site:blog.naver.com {키워드}` 검색 → 문서 수 추정 |
| 검색 의도 | 검색 결과 제목 패턴 분석 |
| 연관 키워드 | 자동완성, 관련 검색어 수집 |
| 골든키워드 | 문서 수 < 10,000 → 골든 |

### 4단계: 결과 출력

**me 적용 모드일 경우 헤더 추가:**
```markdown
## 🔥 트렌드 키워드 분석 (내 블로그 기준)

📝 **{nickname}** | 주제: {topics}
```

```markdown
## 🔥 트렌드 키워드 분석

### 📊 오늘의 핫키워드 TOP 10

| # | 키워드 | 트렌드 | 경쟁도 | 골든 |
|---|--------|--------|--------|------|
| 1 | {키워드} | 📈 급상승 | 🟢 낮음 | ⭐ |
| 2 | {키워드} | 📈 상승 | 🟡 보통 | - |

### 🎯 골든키워드 추천

| 키워드 | 검색 의도 | 추천 콘텐츠 |
|--------|-----------|-------------|
| {키워드} | 방법 | "{키워드} 완벽 가이드" |

### 💡 연관 키워드

- {키워드} + 하는법
- {키워드} + 추천
- {키워드} + 후기

### 📝 콘텐츠 아이디어

1. "{키워드} 초보자 가이드 - 2026년 최신판"
2. "{키워드} 실제 사용 후기 솔직 리뷰"
3. "{키워드} vs {경쟁키워드} 비교 분석"
```

### 5단계: API 상태 알림 (결과 마지막에 표시)

**API가 설정되지 않은 경우:**

```markdown
---

⚠️ **현재 WebSearch만 사용 중입니다.**

네이버 데이터랩 API를 등록하면 더 정확한 트렌드 데이터를 얻을 수 있습니다.

📌 API 등록 방법:
1. 네이버 개발자 센터 접속: https://developers.naver.com/apps
2. 애플리케이션 등록 → "데이터랩 (검색어 트렌드)" 선택
3. `/trend setup` 실행하여 Client ID/Secret 입력
```

**API가 설정된 경우:**

```markdown
---

✅ **네이버 데이터랩 API 연결됨** | 소스: {source 설정값}
```

---

## API 설정 (`setup`)

`/trend setup` 실행 시:

1. 네이버 개발자 센터 안내: https://developers.naver.com/apps
2. Client ID / Client Secret 입력 요청
3. 검색 소스 선택 (api / web / both)
4. `config/trend_config.local.json` 저장 (gitignore — `trend_config.json` 템플릿에는 키를 넣지 않는다):

```json
{
  "naver_datalab": {
    "client_id": "YOUR_CLIENT_ID",
    "client_secret": "YOUR_CLIENT_SECRET"
  },
  "source": "both",
  "default_category": "IT",
  "period": "week"
}
```

### source 옵션

| 값 | 설명 | 장점 |
|----|------|------|
| `"api"` | 네이버 데이터랩 API만 | 정확한 트렌드 데이터, 빠름 |
| `"web"` | WebSearch만 | API 없이 사용 가능, 다양한 소스 |
| `"both"` | 둘 다 사용 (기본) | 가장 풍부한 데이터 |

---

## 분야별 키워드

| 분야 | 키워드 예시 |
|------|-------------|
| IT | AI, 클로드, ChatGPT, 코딩, 앱개발 |
| 경제 | 주식, 부동산, 재테크, 투자, ETF |
| 라이프 | 다이어트, 헬스, 요리, 인테리어 |
| 엔터 | 드라마, 영화, 아이돌, 예능 |
| 여행 | 국내여행, 해외여행, 맛집, 호텔 |

---

## 골든키워드 기준

### 핵심 공식: 경쟁강도

```
경쟁강도 = 문서수 / 월간검색량

- 경쟁강도 < 1 → 검색하는 사람 > 글 수 (골든)
- 경쟁강도 > 1 → 글 수 > 검색하는 사람 (레드오션)
```

### 경쟁강도 판정 기준

| 경쟁강도 | 평가 | 표시 | 의미 |
|----------|------|------|------|
| < 0.5 | 골든 | ⭐⭐⭐ | 검색량이 문서수의 2배 이상 |
| < 1.0 | 좋음 | ⭐⭐ | 검색량 > 문서수 |
| 1.0~3.0 | 진입가능 | ⭐ | 경쟁 보통 |
| > 3.0 | 레드오션 | 🔴 | 경쟁 치열 |

### 최소 검색량 기준

| 월간 검색량 | 판정 |
|-------------|------|
| < 500 | ❌ 수요없음 (경쟁강도 무관) |
| 500~2,000 | 롱테일 키워드 |
| 2,000~10,000 | 세부 키워드 |
| > 10,000 | 대표 키워드 |

### 결과 표시 예시

```markdown
| # | 키워드 | 검색량 | 문서수 | 경쟁강도 | 판정 |
|---|--------|--------|--------|----------|------|
| 1 | AI 에이전트 | 5,000 | 1,200 | 0.24 | ⭐⭐⭐ 골든 |
| 2 | ChatGPT | 100,000 | 500,000 | 5.0 | 🔴 레드오션 |
| 3 | 바이브코딩 | 2,000 | 300 | 0.15 | ⭐⭐⭐ 골든 |
| 4 | 퀀텀컴퓨팅 | 100 | 800 | - | ❌ 수요없음 |
```

### 검색량 데이터 소스

| 소스 | 데이터 |
|------|--------|
| 네이버 데이터랩 API | 상대 트렌드 지수 (0~100) |
| 네이버 키워드 도구 | 월간 검색량 (정확한 수치) |
| WebSearch 추정 | 간접 추정 (정확도 낮음) |

### API 없을 때

네이버 데이터랩 API가 없으면:
- 검색량 정확한 수치 확인 불가
- WebSearch로 트렌드만 간접 추정
- 경쟁강도 계산 불가 → 문서수 기준만 참고

---

## 트렌드 표시

| 상태 | 표시 |
|------|------|
| 급상승 (24시간 내) | 📈 급상승 |
| 상승 | 📈 상승 |
| 유지 | ➡️ 유지 |
| 하락 | 📉 하락 |

---

## `/keyword`로 이어서 (6단계)

결과 마지막에 **후보 3~5개를 번호로** 보여주고 묻는다 (텍스트로, AskUserQuestion 사용 안 함):

```
판정해 볼 키워드 번호를 고르세요 (여러 개: 1,3 / 건너뛰기: 엔터)
```

- 번호를 받으면 같은 대화에서 바로 `/keyword` 기본 흐름을 실행한다:
  `py -3 -X utf8 .claude/skills/keyword/scripts/keyword_cli.py track "키워드1,키워드2"` → 추천 작성(advise) → 상세 화면 열기
- 활성 페르소나 폴더에 쌓인다 (`/keyword` SKILL.md 참조).

---

## 저장 위치

분석 결과 저장 (선택):
`docs/20.working/21.scraped/trend_{분야}_{YYYYMMDD}.json`

---

## 참조 파일

- `config/me.json`: 내 블로그 프로필 (topics 활용)
- `config/trend_config.json`: API 설정
- `config/naver_topics.json`: 네이버 주제 카테고리