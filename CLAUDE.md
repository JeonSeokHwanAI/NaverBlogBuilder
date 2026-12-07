# NaverBlogBuilder

> AI는 펜이고, 당신이 작가입니다. 그리고 그 펜을 만드는 과정도 당신의 이야기입니다.

블로그 작가가 만든 네이버 블로그 스크래핑·분석·글쓰기 플랫폼입니다.
블로그 분석부터 페르소나 기반 글쓰기까지, AI를 파트너로 활용해 나만의 블로그 작가가 되는 도구입니다.

**NaverBlogWriter_public의 구조를 그대로 가져와(2026-11-23) "만드는 과정"을 기록·콘텐츠화하는 기능을 더한 프로젝트입니다.**
글을 쓰는 것만큼 **빌드하는 과정**을 중요하게 보며, 변경 이력은 폴더 복사가 아니라 **git 커밋·태그**와 **빌드 로그**(`docs/40.buildlog/`)로 남깁니다.

(원래는 기존 `Naver Scraping` 프로젝트를 이관한 것입니다. 자세한 이관 내역은 `docs/90.reference/97.guides/마이그레이션_기록_2026-05-20.md` 참조)

## 프로젝트 개요

- 네이버 블로그를 스크래핑하여 `docs/20.working/scraped/{blog_id}/`에 JSON으로 저장 (중간 데이터)
- 수집 데이터를 기반으로 블로그를 분석/리뷰하고, 페르소나를 적용해 글을 작성
- 모든 기능은 `.claude/skills/` 의 Skill(구 슬래시 명령어)로 제공
- 프로젝트를 바꾼 내용(무엇을·왜·막힌 점·배운 것)을 `/buildlog`로 기록하고, `/buildpost`로 블로그 글(제작기)로 변환

## 폴더 구조

```
├── config/                      # 설정 파일 (영속, 사용자 관리)
│   ├── blogs.json               # 블로그 목록
│   ├── me.json                  # 나의 블로그 프로필 (레거시)
│   ├── personas/                # 페르소나별 JSON 파일
│   ├── naver_topics.json        # 네이버 주제 카테고리
│   ├── keyword_config.json      # 키워드 API 설정
│   └── trend_config.json        # 트렌드 API 설정 (API 키)
├── docs/                        # 문서 (작업 단계별 구조)
│   ├── 10.input/                # 외부에서 받은 원본 자료 (수정하지 않음)
│   ├── 20.working/              # 작업 중 중간 데이터 (사용자가 직접 볼 일 없음)
│   │   ├── 21.scraped/          # 스크래핑 원본 JSON (블로그 ID별 폴더 + monthly 등)
│   │   ├── 22.state/            # 런타임 상태 (.last_search, .favorites, .active_persona 등 숨김)
│   │   └── 23.drafts/           # write 첫 초안 (사용자가 고친 것과 비교용)
│   ├── 30.output/               # 최종 결과물 (사용자가 보는 산출물)
│   │   ├── 31.posts/            # writer 스킬로 작성한 블로그 글
│   │   ├── 32.reviews/          # 블로그 리뷰·전체분석
│   │   └── 33.reports/          # 고객용 HTML 리포트 (+ images/)
│   ├── 40.buildlog/             # 빌드 로그: 프로젝트를 만든 과정 기록 (git 추적, /buildpost 글감)
│   └── 90.reference/            # 참고 문서·링크·캡처
│       ├── 91.archive/          # 보관용 문서 (PRD, 강의자료, 미사용 코드 등)
│       ├── 92.clips/            # 클리핑한 블로그 글
│       ├── 93.context/          # 글쓰기 참조 (페르소나, Naver Blog Writer 가이드)
│       ├── 97.guides/           # 프로젝트 가이드·작업 기록 (getting-started, 마이그레이션 기록)
│       ├── 98.setup/            # 프로젝트 설정 (setup-prompt.md, Mac 안내 · 패키지 목록은 setup-env 스킬 안)
│       └── 99.private/          # 🔒 개인 용도 (배포 때 무조건 뺌, git 제외)
└── .claude/skills/              # 기능별 Skill (search, review, write, ...)
    ├── search/scripts/          # 공유 스크래핑 엔진 (main.py + scraper/ + utils/)
    ├── monthly/scripts/         # monthly_blog.py (이달의 블로그 수집)
    └── bloggers/scripts/        # bloggers_cli.py (블로거 목록 빠른 조회)
```

> Python 스크립트는 skill 규칙(`{스킬명}/scripts/`)에 따라 각 skill 폴더로 이동했습니다.
> 공유 엔진은 주 사용 skill인 `search`가 소유하며, `analyze`는 `search/scripts/main.py`를 참조합니다.
> `config/`에는 **영속 설정**(blogs.json, personas, API 설정)만 두어 루트에 유지합니다.
> 사용자가 직접 볼 일 없는 데이터는 `docs/20.working/`에: 스크래핑 원본은 `21.scraped/`, 런타임 상태(숨김 .json)는 `22.state/`.

## 작업 규칙 (Claude가 따라야 할 규칙)

### 해결 원칙 — "안 된다"는 사용자가 포기했을 때만
- 사용자가 요구하는 기능은 **해결할 방법을 끝까지 찾는다.** 사용자는 안 되는 것을 억지로 시키지 않는다 (다른 PC에서 되던 기능 등).
- "이대로는 볼 수 없다", "이 방식으론 안 된다"처럼 **포기·불가로 끝맺지 않는다.** 막히면 원인을 파고 GitHub·웹 검색·설치 파일 분석·스크립트 수정 등 가능한 방법을 직접 시도해 해결한다.
- "안 된다"로 결론 내는 것은 **사용자가 포기했을 때만**이다. 사용자에게 묻는 것은 사용자만 줄 수 있는 것(로그인, 다른 PC의 파일, 선택)이 정말 필요할 때로 한정한다.

### Skill 구성 규칙
- 사용자가 생성한 Skill은 반드시 `.claude/skills/{스킬명}/SKILL.md` 형태로 만든다.
  (스킬명 폴더를 만들고 그 아래에 `SKILL.md`를 둔다 — `.claude/skills/SKILL.md` 처럼 평탄하게 두지 않는다)
- Skill에서 사용하는 스크립트는 `.claude/skills/{스킬명}/scripts/` 아래에 둔다.
- Skill이 참고하는 문서·예시·데이터 파일은 `.claude/skills/{스킬명}/references/` 아래에 둔다.
- **이 프로젝트가 쓰는 스킬은 사용자 폴더(`~/.claude/skills/`)에만 두지 않고 반드시 프로젝트 `.claude/skills/` 안에 넣는다** (git 추적). 사용자 폴더에만 두면 다른 PC로 옮길 때 빠진다 (2026-11-27 `vscode-tab`·`vscode-browser` 누락 사고). 다른 프로젝트에서도 쓸 스킬은 프로젝트 쪽을 원본으로 두고 사용자 폴더에 복사한다.

### 넘겨주기 — 이 폴더 + setup-env 한 번 (2026-12-07 사용자 지시)
- 사용자 원문: 「나는 이 프로젝트를 다른 사람에게 넘겨줄거야. 그런데 그 사람은 내 G드라이브를 접속할수가 없어. 그러면 최대한 설치해야하는 항목이 이 프로젝트내에 있어야함.」 · 「setup-env 한번으로 모든게 동일하게 셋팅되어야함. 두번세번 하는것은 안돼」
- 쓰는 스킬·스크립트·확장(vsix·extension 폴더)은 **모두 이 프로젝트 안에** 둔다. 다른 프로젝트(toolkit·본부 등)·사용자 폴더·`G:\` 같은 절대 경로에 기대지 않는다 (경로는 `__file__` 기준).
- 새 PC 에 필요한 것(프로그램·패키지·VS Code·확장·훅 점검)은 `/setup-env` **한 번**에 들어가게 한다. 새로 필요한 것이 생기면 setup-env 에 같이 넣는다. 사람이 할 일은 로그인·승인 창뿐(MANUAL).
- **공개판은 `/make-public`** (2026-12-07 사용자 「나의 정보를 모두 빼고 기능만 남겨놔야지」 — 묻지 않고 알아서 판단): 옆 폴더 `<폴더>_public` 에 기능만 복사, 페르소나·블로그 ID·계정·키·모은 자료·글·대화창·플래너·99.private·git 기록은 빼고 남는 식별 정보는 바꾼 뒤 「남은 작성자 말: 0」 확인. 더 뺄 말은 `99.private/public_scrub.json`.
- **업데이트 = 공개 GitHub + setup-env** (2026-12-07 사용자 「github는 공개로 한다. 다만 수정할것은 오로지 skill 외에선 업데이트 해주지 않는다」 · 「setup-env를 하면 업데이트 할수 있도록」): 작성자는 원본 커밋 → `/make-public`(공개판이 git 저장소면 `.claude/skills/` 만 바꿈) → 공개판 커밋·push. 받는 사람은 `/setup-env` 한 번 = 0단계 스킬 업데이트(`update_skills.py`, 겹친 내 파일 백업) + 새 패키지·확장 설치. **스킬 밖(CLAUDE.md·settings·훅·docs)은 업데이트로 보내지 않는다** — 받는 사람에게 필요한 기능은 스킬 안에 둔다.
- **Mac 사용자 안내** = `docs/90.reference/98.setup/Mac에서 쓸 때.md` (기능별 ✅/🔶/❌ 와 대신할 방법). Windows 전용 기능을 새로 만들면 이 표에 Mac 방법을 같이 적는다.

### 대화창 — 본부와 같은 형식, 절대 바꾸지 않음 (2026-12-07 사용자 지시)
- 사용자 원문: 「대화창 기록하는 방법도 네이버블로그에게 수정하라고 해라.」(본부 통해) · 이 창 「진행해라」. 본부 원문(2026-12-03): 「대화창은 그냥 내가 질문하면 요약해서 쓰고 답변은 무조건 니가 답한거 그대로 기록을 해놓으라고. 어차피 플래너 사용하고 있는데 멀 그렇게 이중으로 했니 안했니 기록을 하니」
- 한 턴 = `### 💬 날짜 시각` + `> 사용자:` 질문 요약 + **Claude 답 그대로**. 새 것이 맨 위(아이콘 표 바로 아래). **손으로 적지 않는다** — Stop 훅(`.claude/settings.json` → `sh .claude/hooks/py.sh .claude/skills/chat-log/scripts/full_reply_hook.py`, 프로젝트 안 = 넘겨받는 PC·Mac 에서도 돎)이 자동으로 적는다.
- **번호 항목(#·[N-M])·✅완료/안 함 표시를 따로 만들지 않는다** — 할 일·완료는 플래너(`/planner`)가 맡는다(이중 기록 금지). `chat_log.py add/done` 을 쓰지 않는다.
- 순서 재배치·답 번호·고정 칸 같은 변형 금지. 기록이 빠지면 훅만 고치고, 형식은 그대로.
- 지금까지 쌓인 번호식 기록(#1~#188)은 지우거나 다시 쓰지 않는다.
- 🔴 **답은 일하는 중간 글까지 모두 한국어로 쓴다** — 훅이 중간 글도 그대로 대화창에 옮긴다 (2026-12-07 중간 글이 영어로 적혀 사용자 「수정하고 요구사항을 다시 기록해라」).

### 최신성 원칙 (네이버 로직은 계속 바뀐다)
- 영상·노하우는 **올린 날짜를 먼저** 본다. 부딪히면 오늘 우리가 잰 것 > 최근 3개월 > 3~6개월 > 6개월 넘은 것(참고만) 순서로 따른다.
- 기준에는 날짜를 붙이고, 새 영상을 분석할 때와 월 1회 홈판(`home_look.py`)·검색(`serp_check.py`)을 다시 재서 달라진 기준을 고친다.
- 그림 비율·제목 틀처럼 사용자가 고를 일을 근거 없이 강제하지 않는다.

### 파일 저장 위치 가이드

> ⚠️ **모든 생성·갱신 파일은 아래 표의 위치에만 저장한다.** 표에 없는 임의 경로나 프로젝트 루트에 파일을 만들지 않는다.
> 각 Skill은 자신의 출력 경로를 `SKILL.md` 상단의 "저장 위치 (필수 준수)" 섹션에 명시한다.
> 저장 위치가 불분명하면 새 파일을 만들기 전에 이 표를 따르고, 그래도 애매하면 사용자에게 확인한다.

| 파일 유형 | 저장 위치 | 예시 |
|-----------|-----------|------|
| 설정 파일 (영속) | `config/` | `blogs.json`, `personas/`, `trend_config.json` |
| 런타임 상태 (숨김 JSON) | `docs/20.working/22.state/` | `.last_search.json`, `.favorites.json` |
| 스크래핑 결과 (중간 데이터) | `docs/20.working/21.scraped/{blog_id}/` | `myblog_posts_*.json` |
| 블로그 글 (writer 산출물) | `docs/30.output/31.posts/` | `{제목}_{YYYYMMDD}.md` |
| 블로그 리뷰·전체분석 | `docs/30.output/32.reviews/` | `{blog_id}_전체분석_{날짜}.md` |
| 고객 리포트 | `docs/30.output/33.reports/` | `{blog_id}_report_{날짜}.html` |
| 빌드 로그 (만드는 과정 기록) | `docs/40.buildlog/` | `{YYYYMMDD}_{주제}.md` |
| 글쓰기 참조 (페르소나 등) | `docs/90.reference/93.context/` | 페르소나, 톤앤매너 가이드 |
| 클리핑 글 | `docs/90.reference/92.clips/` | `{제목}.md` |
| 보관용 문서 | `docs/90.reference/91.archive/` | 사용하지 않는 문서 |
| 🔒 개인 용도 (개인 분석·메모, 내 블로그 통계·홈판 기록·영상분석, **배포 때 무조건 뺌**) | `docs/90.reference/99.private/` (git 제외) | `20261202_쇼핑커넥트_부업영상_분석.md` · `홈판/` · `영상분석/` · `블로그통계/` |
| 외부 원본 자료 (수정 X) | `docs/10.input/` | 받은 원본 데이터 |
| Skill 전용 스크립트 | `.claude/skills/{스킬명}/scripts/` | `main.py`, `monthly_blog.py`, `bloggers_cli.py` |
| 키워드 기록·화면 (페르소나별) | `docs/20.working/21.scraped/keywords/{페르소나}/` · `docs/30.output/33.reports/keywords/{페르소나}/` | `키워드목록.html`, `상세/{날짜}_{키워드}.html` |
| 썸네일·이미지 (소재 / 결과) | `docs/10.input/images/{날짜}_{주제}/` · `docs/30.output/31.posts/images/{날짜}_{주제}/` | `썸네일_재수결정.psd/png/jpg` |
| 키워드 후보함 (조사 전) | `docs/20.working/22.state/.keyword_candidates.json` | `keyword_cli.py cand` 로만 바꿈 |
| 블로그 플래너 (페르소나마다 주간 한 쪽 · 글 파이프라인 · 발행 목표) | `docs/30.output/플래너/{페르소나}/YYYY-Www.md` · 보기 `docs/30.output/플래너/보기.html` (git 제외) | `planner/scripts/planner.py` 로만 바꿈 |
| 대화창 (질문 요약 + 답 그대로, 최근이 맨 위) | `docs/30.output/대화창.md` · 기록 `docs/30.output/대화창_기록/` (옛 것 `34.dialog/` 는 보관) | Stop 훅 `chat-log/scripts/full_reply_hook.py` 가 자동으로 씀 |
| AI 티 나는 말 목록 (제목·본문 금지) | `config/ai_words.json` | 사용자가 더하고 뺌 |
| 연재 계획 (페르소나별 기둥·시리즈·화 목록) | `config/series/{페르소나}.json` · 이전 판 `docs/20.working/22.state/series_bak/` | `series/scripts/series_cli.py` 로만 바꿈 |
| 이미지 장부 (무엇을 보여 주나·글감 점수) | `docs/20.working/21.scraped/images/index.json` | `write/scripts/image_index.py` 로만 바꿈 |
| 제목 근거 (글마다 최종 제목이 나온 과정, 제목_마케팅 0~9단계 · 비슷한 키워드 때 참고) | `docs/20.working/21.scraped/titles/{페르소나}/{YYYYMMDD}_{키워드}.md` | `write/scripts/title_log.py` 로 만들고 `find` 로 찾음 (키워드 기록 json 에는 넣지 않음) |
| 작성자의 말 장부 (대화에서 직접 친 말) | `docs/20.working/21.scraped/author_words.json` | `write/scripts/author_words.py` 로만 바꿈 |
| write 첫 초안 (사용자가 고치기 전, 비교용) | `docs/20.working/23.drafts/{글}_초안.md` | `write/scripts/fix_pairs.py snap` 으로만 만듦 |
| 고친 문장 장부 (전→후 쌍·규칙 고르기) | `docs/20.working/21.scraped/fix_pairs.json` | `write/scripts/fix_pairs.py` 로만 바꿈 |
| 블로그 통계·성적표·점검표·글별 순위 추적·홈판 기록 | `docs/20.working/21.scraped/{blog_id}/stat_*.json`, `post_track.json` · 🔒 홈판 기록 `docs/90.reference/99.private/홈판/*.json` · 🔒 성적표·점검표 화면 `docs/90.reference/99.private/블로그통계/` | `{blog_id}_성적표_{날짜}.html`, `{blog_id}_점검표_{날짜}.html` |
| 영상·노하우 분석 (**한 파일에 모음**, 새로 분석해도 파일을 나누지 않고 여기에 합침) | 🔒 `docs/90.reference/99.private/영상분석/{blog_id}_영상분석_모음.html` (+ `images/영상분석/`) | `myblog_영상분석_모음.html` |
| 네이버 노출 기준 (제목·대표사진·첫 문장·구조, 글쓰기 때 자동 로딩) | `docs/90.reference/93.context/네이버 노출 기준.md` | 우선순위: 페르소나 > 이 문서 > Naver Blog Writer |
| Excalidraw 그림 (구조도·흐름도) | `docs/40.buildlog/images/{YYYYMMDD}_{주제}/` | `스킬흐름도.excalidraw` (사진 넣지 않은 가벼운 그림만) |
| 포토크래프트 견본 카탈로그 (번호로 지시) | `docs/90.reference/97.guides/포토크래프트_견본.html` (기법 원본: `.claude/skills/photocraft/references/techniques/*.json`) | `techniques_catalog.py`로 생성 |
| 썸네일 수집 (블로그 참고 이미지 모음, 네이버 주제별) | `docs/90.reference/92.clips/thumbnails/{YYYYMMDD}_{주제}/` (`img/` + `data.json` + `index.html`) | `20261124_토픽별/` — photocraft `collect_thumbs.py --topics`로 생성 |
| 릴스 참고 수집 (`/reels-ref`) | `docs/90.reference/92.clips/reels/{YYYYMMDD}_{주제}/` (`covers/` + `img/{NN}_{초}s.jpg` + `reels.jsonl` + `기준표.md`) · 갤러리 1개: `docs/90.reference/92.clips/reels/index.html` (전체 수집 카드·검색) | `20261127_장면샘플/` |
| 포토샵 예상도 (`/sketch`) | 캔버스: `docs/10.input/images/{날짜}_{주제}/예상도.excalidraw` (일회성) · 읽은 PNG: `docs/40.buildlog/images/{날짜}_{주제}/` | `예상도_1_1x1.png` |

> **이미지 작업은 일회성**: 시안·PSD·PNG·예상도 캔버스는 작업 중에만 쓰고, 끝나면 `/photocraft` 정리(`cleanup.py`, 확인 후 삭제)로 결과 폴더엔 **최종 JPG만** 남긴다. **받은 소재(`docs/10.input/images/`)는 지우지 않는다.**

### 시작 탭 — 순서 고정, 바꾸지 않음 (2026-12-07 사용자 지시, 본부와 같은 방식)
- Claude 를 이 프로젝트에서 새로 실행하면 `.claude/settings.json` SessionStart(`startup`) 훅이 `start-tabs/scripts/start_tabs.py --bg` 를 돌려 **① 탐색기 ② 대화창 ③ 플래너(오늘 기준)를 고정(Pin)으로 맨 왼쪽에 순서대로 두고 나머지 탭은 닫는다.**
- **탭 고정 방식** (2026-12-07 사용자 「시작탭을 탭 고정 방식으로 바꿔라」, 본부와 같은 방식): 「탭 최대 1개」 설정은 쓰지 않는다(모든 VS Code 창이 같이 써서 다른 창 탭까지 닫힘). Windows = 단축키 고정 + UI Automation 단추(`tabs_win.py`) + 지킴이(`tab_guard.py`) / Mac = 확장 링크 `/reset`·`/pin`. 서브메뉴는 띄우지 않는다. 손으로 다시: `py -3 .claude/skills/start-tabs/scripts/start_tabs.py` (Mac `python3 …`)
- 사용자 원문: 「이 세가지는 무조건 실행하면 자동으로 연다. 조건, 기존에 떠 있는 tab을 모두닫고 위 순서대로 연다」 · 「플래너는 당연히 오늘날짜로」 · 「빠르게」
- **작업창 점검이 먼저** (2026-12-07 「작업창도 확인해보자. 시작하면 이것부터 처리를 해라. 이 공정도 넣어라」): 시작 탭 끝에 한글 두 번 입력 풀기가 실패하면 3번 더 하고, 첫 메시지 때 `start_check.py` 훅이 다시 점검한다. 「[작업창 점검 먼저]」가 오면 답하기 전에 그것부터 처리한다.
- 탐색기 8810(8800 = 본부) · 플래너 8765 루트 서버 · 기록 임시 폴더 `start_tabs_naverblogbuilder.log` · 약 10초. 저장 안 된 탭과 터미널(Claude)은 닫지 않는다.
- **Windows · Mac 둘 다** (2026-12-07 「지금 이방법이 window,mac 모두 작동이 되어야돼」): 훅은 `sh .claude/hooks/py.sh <스크립트>`(Windows `py -3` · Mac `python3`). Mac 은 포커스를 확장 링크 `vscode://local.vscode-tab/focus-terminal`(1.2.0, 처음 한 번 Reload Window)로 되돌리고 한글 풀기는 안 함. 자세한 차이는 start-tabs SKILL.md 「OS 별로 다른 것」.
- 다른 PC 에서 필요한 것: Python 3(Windows `py -3` · Mac `python3`) · Windows 는 Git Bash · VS Code `code` 명령 · 프로젝트 안 `.claude/skills/vscode-tab` · `vscode-explorer`(git 에 있음) · VS Code 확장 1.1.0 이상

### 화면 열기 규칙 — VS Code 탭 vs 크롬

**모든 화면**에 적용한다: 프로젝트 HTML(포토크래프트 견본, 키워드목록, 리포트 등)뿐 아니라
Remotion 스튜디오·개발 서버 미리보기(`localhost:<포트>`)·claude.ai 아티팩트·웹 문서 주소까지.
"열어줘"라고 하면 **어디서 여는지는 말에 따라 정한다.**

| 사용자 말 | 여는 곳 | 방법 |
|-----------|---------|------|
| "포토크래프트 견본 열어줘" 처럼 **그냥 "열어줘"** | **VS Code 작업창 안 탭** | `/vscode-tab` 스킬 (`.claude/skills/vscode-tab/`) |
| "**네이버·유튜브 열어봐**" 처럼 웹사이트 이름 | **작업창 조용한 브라우저** | `/vscode-quiet-browser` (안 켜져 있으면 `/vscode-tab`) |
| "**글쓰자·서이추·좋아요**" | **작업창 조용한 브라우저** (네이버 블로그 전용) | `/naver-browser` |
| "**웹으로** 열어줘" | **크롬** (바깥 브라우저) | `start chrome <파일 또는 주소>` |

> 새 PC·다른 PC에서 탭이 빈 화면이거나 `'name' is not recognized` 오류가 나면: `docs/90.reference/98.setup/setup-prompt.md`의 「VS Code 탭 화면 환경 세팅」을 따른다 (확장 1.1.0 이상 = 내장 브라우저로 열기).

**이미 주소가 있는 화면** (Remotion 스튜디오 `http://localhost:3000`, 다른 개발 서버, 아티팩트·웹 주소):
그 주소를 그대로 `open_tab.py "<주소>" --name <탭이름> --folder <프로젝트 루트> --restore-focus`로 연다 (포커스를 원래 자리로 돌려 줌). 서버가 아직 안 떠 있으면 먼저 띄운다(예: Remotion은 `npx remotion studio`).

**프로젝트 HTML 파일 열기 — 명령 하나로** (스킬 읽기·폴더 검색 없이 바로 실행):
`py -3 .claude/skills/vscode-tab/scripts/open_page.py <별명 또는 루트 기준 경로> --out <스크래치패드 png>`
- 서버 확인 → 없으면 켜기(8765, 루트 기준, 「🌐 웹으로 열기」용 `/__open` 포함) → 탭 열기 → 창 캡처까지 한 번에 한다.
- 별명: **"인스타샘플"·"릴스 샘플" = 릴스 갤러리**(`docs/90.reference/92.clips/reels/index.html`), `포토크래프트견본`, `키워드목록`, `모션견본`
- 캡처를 보고 탭이 떴는지 **확인한 뒤** "열었습니다"라고 말한다.
- 서버는 **사용자가 끄라고 할 때만** 끈다 (끄면 탭의 그림이 안 나옴). 다른 화면(Remotion 등)과 포트가 겹치지 않게 8765를 쓴다.

**화면 꺼짐 막기**: 자동 작업은 마우스·키보드를 쓰지 않아 윈도우가 화면을 끈다. 탭·홈판·PhotoCraft처럼 **몇 분 넘게 걸리는 작업을 시작할 때** 백그라운드로 `powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/vscode-tab/scripts/keep_awake.ps1 -Minutes 180` (이미 켜져 있으면 알아서 끝남, 전원 설정은 안 바꿈). 끄기 `-Stop`, 확인 `-Status`.

**주의사항:**
- **`docs/90.reference/99.private/` 는 개인 용도** (2026-12-02 사용자 지시): 사용자가 「개인 용도」라고 한 자료만 둔다. 공개판·다른 사람에게 줄 복사본을 만들 때 **이 폴더는 무조건 뺀다.** git 에도 올리지 않는다(.gitignore).
- root 폴더에는 `CLAUDE.md`만 유지 (그 외 코드/데이터/문서는 `config/`, `docs/`, `.claude/`로 분류)
- 의존성 설치: `pip install -r .claude/skills/setup-env/requirements.txt`
- 새로운 **설정**은 `config/`에, 자동 생성되는 **런타임 상태**는 `docs/20.working/22.state/`에 저장
- `config/`, `docs/20.working/21.scraped/`, `docs/20.working/22.state/` 경로는 Python 코드와 Skill이 직접 참조하므로 위치를 바꾸지 않는다
- skill 전용 스크립트는 해당 skill의 `scripts/`에 두고, 프로젝트 루트 기준 경로는 `__file__` 기준 상위 경로로 계산한다

## 자주 쓰는 명령

기능은 `.claude/skills/` 의 Skill로 제공됩니다. `/스킬명 인자` 형태로 실행합니다.

### 수집 및 분석
| 명령 | 설명 | 예시 |
|------|------|------|
| `/search` | 블로그 스크래핑 | `/search myblog 5`, `/search 리리 --댓글` |
| `/review` | 블로그 분석 리뷰 | `/review 비움 00`, `/review 리리 댓글` |
| `/analyze` | 블로그 성장 분석 (이전 비교) | `/analyze 셀슈머` |
| `/keyword` | 키워드 가이드: 시점·골든·타겟 판정, 상위 10개 글·유튜브·확장 키워드, 추천 제목 → 키워드목록 누적 | `/keyword 재수학원, 독학재수학원` |
| `/blogstat` | 내 블로그 통계 수집 + 내 글 성적표(효자 글·검색 유입어·보완할 점·다양성) + 점검표(주제 방향·소제목·대표사진 등 9가지) | `/blogstat myblog` |
| `/naversearch` | 네이버 검색 화면(로컬 HTML): 블로그·뉴스·카페 등 검색, 데이터랩 트렌드·쇼핑 인기검색어, 구글 급상승 | `/naversearch` |
| `/trend` | 트렌드 키워드 검색 | `/trend IT` |
| `/monthly` | 이달의 블로그 수집 | `/monthly add` |
| `/reels-ref` | 인스타 릴스 참고 수집 (만드는 게 아님): 수집용 계정으로 해시태그 검색 → 우리가 만들 수 있는 카드뉴스형 릴스만 골라 화면 바뀌는 순간만 캡처 → 기준표·갤러리 | `/reels-ref 카드뉴스`, `/reels-ref 내 글` |

### 블로거/페르소나 관리
| 명령 | 설명 | 예시 |
|------|------|------|
| `/bloggers` | 블로거 목록 관리 | `/bloggers *`, `/bloggers add myblog` |
| `/persona` | 페르소나 생성/전환/수정 | `/persona list`, `/persona use 샘플페르소나` |

### 콘텐츠 생성 및 저장
| 명령 | 설명 | 예시 |
|------|------|------|
| `/write` | 블로그 글 작성 → VS Code 작업창 네이버 글쓰기 탭에 제목·본문·태그 입력 + 임시저장까지 (발행은 직접) | `/write` 또는 `/write 제목` |
| `/write-photo` | 실제 사진을 비전으로 보고 페르소나 말투로 작업후기 글 작성 + 사진 배치 | `/write-photo`, `/write-photo 20260602` |
| `/autopost upload` | 작성된 마크다운을 네이버 임시저장에 업로드 (발행은 사용자가 직접) | `/autopost upload <md파일>`, `/autopost status` |
| `/sketch` | 포토샵 예상도: Excalidraw 캔버스(썸네일/본문 규격 틀)를 열고, 그린 구도를 읽어 위치표·소재 추출 → `/photocraft`로 | `/sketch 썸네일 놀란사람`, `/sketch 본문 공부법` |
| `/photocraft` | PhotoCraft 창을 띄워 썸네일·이미지 합성 (배경 제거·그림자·도형·글자, 제미나이 소재 프롬프트) | `/photocraft 썸네일 만들어` |
| `/bridge` | 브릿지 콘텐츠 아이디어 | `/bridge 다이어트` |
| `/series` | 블로그 방향·연재 계획: 기둥·시리즈·핵심 한 줄·화 목록(각도·나의 한 조각·재료·검색어)을 질문 라운드로 정하고, 「다음 화 쓰자」면 그 화 카드를 /write 로 | `/series`, `다음 화 쓰자` |
| `/save` | 블로그 리뷰 저장 | `/save` |
| `/clip` | 블로그 글 클리핑 | `/clip list` |
| `/report` | 고객용 HTML 리포트 생성 | `/report 셀슈머` |
| `/vscode-quiet-browser` | 조용한 브라우저: 사이트 이름만 말하면 작업창 새 탭으로 열고 다룸(마우스·키보드 안 씀), 제미나이·챗GPT 이미지 만들어 받기 | `네이버`, `유튜브 열어봐`, `제미나이로 이미지 만들어` |
| `/naver-browser` | 네이버 블로그 전용: 글쓰자·서이추·좋아요, 쓴 글 바로 고치기(0.4초)·사진·글자 모양 | `글쓰자`, `○○를 ○○로 바꿔`, `24로` |
| `/planner` | 블로그 주간 플래너(페르소나마다 따로): 발행 목표·글 파이프라인(글감→발행)·할 일·일정, 연재 다음 화·글감 은행·자동 점검(홈판 빠짐·대화창 남은 일) | `플래너 열어`, `7화 초안 들어갔어` |
| `/start-tabs` | 시작 탭: 기존 탭 닫고 탐색기 → 대화창 → 플래너(오늘) 순서로 열기 (Claude 새로 켜면 자동) | `시작 탭 다시 열어` |
| `/chat-log` | 다시 볼 것만 대화창.md에 기록 (옛 `/dialog` 대신) | `대화창 열어`, `남은 거 뭐야` |

### 빌드 과정 기록 (NaverBlogBuilder 추가)
| 명령 | 설명 | 예시 |
|------|------|------|
| `/buildlog` | 바꾼 것·이유·막힌 점·배운 것을 빌드 로그로 기록 (git 기록 + 대화 맥락 기반) | `/buildlog`, `/buildlog list` |
| `/buildpost` | 빌드 로그를 페르소나 말투의 블로그 글(제작기·삽질기·회고)로 변환 | `/buildpost`, `/buildpost 최근 3` |

**빌드 루틴**: 기능을 바꿀 때마다 `/buildlog` → (선택) 커밋 → 글감이 쌓이면 `/buildpost` → `/autopost upload`.
버전은 폴더 복사(`_v1.x`) 대신 `git tag v2.x.x`로 표시한다.

각 Skill의 상세 사용법은 해당 `.claude/skills/{스킬명}/SKILL.md`를 참조하세요.

### 에이전트 (글쓰기 end-to-end)

여러 Skill(리서치 → 글 작성 → 임시저장)을 한 번에 묶어 **백그라운드**로 수행하는 에이전트가 있다.
정의 파일: `.claude/agents/blog-writer.md`.

트리거: 사용자가 "블로그 글쓰기 에이전트", "글쓰기 에이전트 실행", "write agent" 등으로 요청하면
아래 **디스패처 절차**를 메인 대화에서 수행한다. (백그라운드 subagent는 실행 중 질문할 수 없으므로,
모든 선택을 **먼저** 모은 뒤 기동한다)

1. **사전 질문** (`AskUserQuestion`으로 한 번에):
   - Q1. 작성 방식: `write`(텍스트 기반) vs `write-photo`(찍은 사진 기반)
   - Q2. (write 선택 시만) 리서치: `없음` / `keyword` / `trend` / `둘 다`
   - Q3. (write 선택 시만) 브릿지 아이디어 사용 여부
   - Q4. 주제·제목(write) 또는 날짜·폴더(write-photo, 비우면 오늘)
   - Q5. 끝나고 네이버 임시저장(autopost)까지 진행 여부
   - Q6. (write 선택 & Q5=예 일 때만) 임시저장 시 **Gemini 이미지 생성** 여부
     (write 모드는 본문 `## Image Prompt`로 Gemini 이미지를 만들어 함께 올릴 수 있음. write-photo는 실사진을 쓰므로 Q6 없음)
   - Q7. (write 선택 시만) 이미지 프롬프트의 **그림 비율** (대표용·본문용). 임의로 강제하지 않고 고른 값을 `image_ratio`로 넘긴다.
   - write-photo는 이미 찍은 사진으로 쓰므로 **Q2·Q3·Q6·Q7을 건너뛴다**.
2. **사전 검증** (기동 전에):
   - 활성 페르소나 존재(`docs/20.working/22.state/.active_persona.json`). 없으면 중단하고
     "`/persona use <이름>`으로 먼저 활성화하세요" 안내.
   - (write-photo) 사진 폴더·이미지 존재 확인.
   - (autopost=예) 먼저 쿠키 세션(`~/.config/naverblog/session.json`) 존재를 확인. 있으면 계정을 묻지 않고 진행. 없을 때만 `NAVER_ID`/`NAVER_PW` 환경변수를 확인하고, 그래도 없으면 글 작성까지만 가능함을 안내.
   - **(write & autopost=예 & Gemini 이미지=예) 이미지용 디버그 Chrome을 기동 전에 먼저 띄운다.**
     백그라운드 에이전트는 Gemini 로그인을 할 수 없으므로 **디스패처가 처리**한다(= "이미지 사용 → 디버그 모드 먼저 → 글쓰기 시작" 순서):
     - `& ".claude/skills/autopost/scripts/launch_debug_chrome.ps1"` 실행 → 마지막 줄이 `ALREADY_OPEN`/`LAUNCHED_OK`면 포트 9222 준비 완료.
       (전용 프로필 `DebugProfile9222`로 띄우므로 기존 일반 Chrome을 종료할 필요 없음. Chrome 136+는 기본 프로필 디버깅을 막아 전용 프로필이 필수.)
     - **처음 한 번**은 열린 창에서 **Gemini 로그인**이 필요하다(이후 전용 프로필이 로그인 기억). 첫 사용이면 사용자에게 로그인 확인을 받는다.
     - `LAUNCH_TIMEOUT`/`CHROME_NOT_FOUND`이거나 로그인 미완료면, **이미지 없이(텍스트만) 임시저장으로 진행할지** 사용자에게 확인한 뒤 기동한다.
3. **기동**: `Agent` 툴로 `subagent_type: blog-writer`, `run_in_background: true`로 실행하고,
   1번에서 모은 답을 `blog-writer.md`의 "작업 지시서 형식"에 맞춰 prompt로 넘긴다.
4. **결과**: 백그라운드 완료 알림이 오면 에이전트의 최종 보고(파일 경로 + 검토 필요 포인트)를 사용자에게 요약 전달한다.

### Skill별 모델 배정

각 Skill은 목적에 맞는 모델을 `SKILL.md` 프론트매터의 `model` 필드로 지정한다 (해당 실행 턴에만 적용, 이후 세션 모델 복귀). 별칭(`opus`/`sonnet`/`haiku`) 사용 — `opus`는 현재 Opus 4.7로 해석됨.

| 모델 | Skill | 기준 |
|------|-------|------|
| `opus` | write, write-photo, persona, series, review, analyze, bridge, report, buildpost, photocraft, sketch, reels-ref | 창작·심층 분석·고객 산출물 (품질 중요) |
| `sonnet` | keyword, blogstat, trend, save, buildlog, planner | 리서치·기존 분석 구조화 (균형) |
| `haiku` | search, naversearch, bloggers, monthly, clip | 스크립트 실행·목록·표 출력 (기계적) |

### Skill별 사용 툴 (allowed-tools)

각 Skill은 사용하는 툴을 `SKILL.md` 프론트매터의 `allowed-tools`(YAML 리스트)로 명시한다 — 나열된 툴은 자동 승인되며, 미기재 툴도 동작은 하되 권한을 물어본다. (SKILL.md의 정식 필드는 `allowed-tools`이며, subagent의 `tools`와 다름)

---
이 문서는 Claude가 매 대화 시작 시 자동으로 읽는다.
