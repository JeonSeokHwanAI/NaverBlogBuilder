---
name: blogstat
description: 내 네이버 블로그 통계(조회수·유입 경로·검색 유입어·글별 조회수 순위·독자 성별·연령)를 로그인 세션으로 수집하고, 최근 글을 상위 노출 글과 비교해 '내 글 성적표'(보완할 점·다양성)를 만든다. '/blogstat', '블로그 통계', '성적표', '내 글 실적' 요청 시 사용.
model: sonnet
allowed-tools:
  - Read
  - Bash(py -3.12 -X utf8 .claude/skills/blogstat/scripts/stat_collect.py:*)
  - Bash(py -3.12 -X utf8 .claude/skills/blogstat/scripts/stat_login.py:*)
  - Bash(py -3 -X utf8 .claude/skills/blogstat/scripts/report_card.py:*)
  - Bash(py -3 -X utf8 .claude/skills/naversearch/scripts/show.py:*)
---

# 블로그 통계 · 내 글 성적표

인자: $ARGUMENTS

블로그 초보가 "내 글이 어느 정도이고, 무엇을 보완하면 좋은지"를 한 화면으로 보게 한다.
실제 통계(조회수·유입 검색어)를 기준으로 진단하고, 키워드 쪽(`/keyword`)과 이어 쓸 글감을 제안한다.

## 저장 위치 (필수 준수)

생성·갱신 파일은 아래 경로에만 저장한다. 그 외 경로(특히 프로젝트 루트)에 파일을 만들지 않는다. 전체 규칙은 `CLAUDE.md`의 '파일 저장 위치 가이드' 참조.

- 월간 통계(중간 데이터): `docs/20.working/21.scraped/{blog_id}/stat_{YYYYMM}.json`
- 성적표 데이터: `docs/20.working/21.scraped/{blog_id}/{blog_id}_성적표_{YYYYMMDD}.json`
- 성적표 화면(로컬 HTML, 아티팩트로 게시하지 않음): `docs/90.reference/99.private/블로그통계/{blog_id}_성적표_{YYYYMMDD}.html`
- 로그인 세션: `~/.config/naverblog/session.json` + 자동화 크롬 프로필 (/autopost와 공유, 프로젝트 밖)

## 사용법 분기

- 인자 없음 → `config/autopost_config.json`의 `blog_id`, 없으면 블로그 ID를 묻는다
- `<blog_id>` → 지난달 통계 수집 + 최근 글 10개 성적표
- `<blog_id> --month 2026-10` → 특정 달 통계
- `<blog_id> --limit 20` → 최근 글 20개 분석 (글당 상위 10개 본문을 읽어 시간이 늘어남)
- `login <blog_id>` → 로그인만 다시

## 실행 흐름

1. **CPU 확인**: 헤드리스 크롬을 띄우므로 실행 전 CPU를 확인하고(70% 이상이면 잠시 대기), 낮은 우선순위로 실행한다.
2. **통계 수집** (Python 3.12 — Selenium이 설치된 버전):
   ```bash
   py -3.12 -X utf8 .claude/skills/blogstat/scripts/stat_collect.py <blog_id> [--month YYYY-MM]
   ```
   - "로그인 세션 만료"가 나오면 3번으로.
3. **(세션 만료 시) 로그인** — 비밀번호는 절대 입력·저장하지 않는다. 자동화 크롬 창을 띄우고 **사용자가 직접** 로그인한다:
   ```bash
   py -3.12 -X utf8 .claude/skills/blogstat/scripts/stat_login.py <blog_id>
   ```
   - 로그인 후 통계 화면에 도착하면 세션을 저장하고 창이 닫힌다(최대 5분). 네이버가 다른 페이지로 보내면 그 창 주소창에 `admin.blog.naver.com/<blog_id>/stat/today`를 입력하라고 안내한다.
   - 이 프로필은 /autopost와 공유되므로 임시저장 자동화도 함께 갱신된다.
4. **성적표 생성**:
   ```bash
   py -3 -X utf8 .claude/skills/blogstat/scripts/report_card.py <blog_id> --limit 10
   ```
   - 생성된 HTML을 VS Code 안 Simple Browser로 연다: `py -3 -X utf8 .claude/skills/naversearch/scripts/show.py "docs/90.reference/99.private/블로그통계/{blog_id}_성적표_{YYYYMMDD}.html"`
   - 성적표와 함께 **점검표**도 만든다 (로그인 필요 없음): `py -3 -X utf8 .claude/skills/blogstat/scripts/blog_check.py <blog_id>` → 주제 방향·검색 질문형 제목·경험·소제목·표·사진·대표사진·발행 간격·오래된 효자 글 9가지. 약함 3개 이상이면 운영 방향부터 말한다.
5. **진단 요약 (LLM)** — 대화로 짧게:
   - 한 줄 진단 (예: "조회수를 받치는 건 2022년 엑셀 글, 최근 AI 글은 검색 유입이 거의 없음")
   - 보완할 점 TOP 3 (점검표의 약함 + 성적표 주황 항목 중 효과 큰 순). 상위 글 글자·사진·키워드 수는 참고일 뿐 '더 늘리라'고 권하지 않는다.
   - 효자 글마다 **왜 올랐는지**(계절 / 질문에 답해서 / 반짝)를 다시 검색해 적고, 노출 글과 신뢰 글을 나눠 본다.
   - **이어 쓸 글감**: 효자 글 주제 × 최근 관심 주제를 잇는 키워드 2~3개 → `/keyword`의 `track`으로 바로 분석할 수 있게 제안
   - 숫자는 성적표 데이터에서만 인용한다.

## 성적표 구성

| 칸 | 내용 | 출처 |
|----|------|------|
| 요약 | 지난달 조회수·전년 동월 대비·순방문자·평균 사용 시간(전체 블로그 평균 대비)·구글:네이버 유입 | 블로그 통계 |
| 월별 조회수 | 최근 13개월 막대 | 블로그 통계 |
| 유입 경로 · 독자 | 경로 비율 / 성별·연령(조회수 기준, 실제 비율) | 블로그 통계 |
| 효자 글 TOP 10 | 지난달 조회수 순위·작성일 | 블로그 통계 |
| 검색 유입어 TOP 15 | 유입 수 · 네이버 월 검색량 · 지금 내 글의 블로그 검색 순위 | 통계 + 검색광고·검색 API |
| 최근 글 성적 | 목표 키워드(실제 유입어 우선, 없으면 제목 추정) · 순위 · 글자/사진/키워드 vs 상위 10개 평균 · 지난달 조회 · 공감 · **보완할 점** | 검색 API + 공개 화면 |
| 다양성 | 카테고리 · 제목 유형 · 목표 키워드 분포 + 진단 문장 | RSS·제목 |

## 수집하는 통계 (blog.stat.naver.com 데이터 주소)

`visit/cv`(조회수, 13개월) · `visit/uv` · `visit/revisit` · `visit/averageDuration` · `user/referer/total` · `user/referer/search`(검색 유입어) · `user/demoCv` · `user/device/mobile` · `rank/cvContentPc` · `rank/likePc` · `rank/commentPc` · `average/upperGroup`
— 모두 `?timeDimension=MONTH&startDate=YYYY-MM-01`. 일/주 단위는 `DATE`/`WEEK`.

## 주의

- **비공식 방식**: 네이버 블로그 통계는 공식 API가 없어 통계 화면이 쓰는 데이터 주소를 로그인 세션으로 읽는다. 화면 개편 시 깨질 수 있다. **읽기만** 하며 설정 변경·글 수정 동작은 넣지 않는다.
- 공감 수는 공개 화면 주소(비공식)로 읽는다. 댓글 수는 로그인 화면으로 넘어가 가져오지 않는다.
- 구글 유입은 검색어가 제공되지 않는다.
- 최근 글 목표 키워드의 '제목 추정'은 넓은 단어(예: AI)가 될 수 있다 — 실제 유입어가 없다는 신호이기도 하다.
- Claude in Chrome 확장은 블로그 관리자 화면을 안전 정책으로 막으므로 쓰지 않는다.
- 다른 사용자의 블로그 통계는 수집할 수 없다(본인 로그인 블로그만).

## 글별 순위 추적 (로그인 없이, 공식 API)

`py -3.12 -X utf8 .claude/skills/blogstat/scripts/post_track.py myblog [--kw 글번호="키워드"]`

- 발행 시각(RSS)과 블로그 검색 순위(공식 검색 API, 100위까지)를 날짜별로 `post_track.json`에 쌓는다. 발행 뒤 1·3·7일에 한 번씩 돌린다.
- 글별 **조회수·유입 경로(홈판 비율)는 공식 API가 없다** → 통계 로그인(`stat_collect.py`)으로만 본다.
- 순위는 통합검색이 아니라 블로그 검색 정확도순이다.

## 지금 홈판 재기 (최신성)

1. `py -3 .claude/skills/vscode-tab/scripts/open_tab.py "https://m.naver.com/#HOME" --name 홈판 --folder <루트> --restore-focus`
2. `py -3.12 -X utf8 .claude/skills/blogstat/scripts/home_look.py` → `99.private/홈판/{날짜}.json`에 쌓고 지난번과 나란히 출력 (주제판이면 저장하지 않고 멈춤)
- 월 1회, 새 영상을 분석할 때. 달라진 값은 `네이버 노출 기준.md`와 영상 분석 모음에 날짜와 함께 고친다.
- 로그인한 사람의 취향이 섞인 화면이다. 원인으로 단정하지 않는다.
