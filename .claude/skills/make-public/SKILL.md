---
name: make-public
description: 공개판 만들기 — 이 프로젝트에서 작성자 정보(페르소나·블로그 ID·계정·키·모은 자료·쓴 글·대화창·플래너·개인 폴더·git 기록)를 모두 빼고 기능만 남긴 복사본을 옆 폴더(<폴더>_public)에 만든다. 남는 글·코드 속 작성자 식별 정보는 바꾸고, 끝에 남은 것이 0인지 다시 훑는다. 「공개판 만들어」 「넘겨줄 판 만들어」 「public 복사본」 요청 시 사용.
allowed-tools:
  - Bash(py -3 .claude/skills/make-public/scripts/make_public.py:*)
---

# make-public — 공개판 만들기 (2026-12-07)

> 사용자 「나는 이 프로젝트를 다른 사람에게 넘겨줄거야. 그런데 그 사람은 내 G드라이브를 접속할수가 없어」 · 「나의 정보를 모두 빼고 기능만 남겨놔야지」 · 「setup-env 한번으로 모든게 동일하게 셋팅되어야함」

## 저장 위치 (필수 준수)
- 이 프로젝트 안에는 아무것도 만들지 않는다. 결과 = 이 폴더 **옆** `<폴더이름>_public` (예: `NaverBlogBuilder_public`).
- 더 뺄 말(이름·이메일 등)은 `docs/90.reference/99.private/public_scrub.json` `{"terms": {"찾을 말": "바꿀 말"}}` — 99.private 라 공개판에 안 간다.

## 실행
```
py -3 .claude/skills/make-public/scripts/make_public.py            # 처음 판 / 업데이트 판 (자동으로 고름)
py -3 .claude/skills/make-public/scripts/make_public.py --force    # git 저장소가 아닌 폴더가 있을 때 지우고 처음부터
```
- **처음 판** (공개판 폴더에 `.git` 없음): 아래 「넣는 것」 전체 → 공개판 폴더에서 `git init` · 커밋 · 공개 GitHub 저장소에 올림.
- **업데이트 판** (공개판 폴더가 git 저장소): **`.claude/skills/` 만** 원본으로 바꾼다 (2026-12-07 사용자 「github는 공개로 한다. 다만 수정할것은 오로지 skill 외에선 업데이트 해주지 않는다」). CLAUDE.md·settings·훅·config·docs 는 손대지 않는다. 그다음 공개판 폴더에서 커밋 · 태그 · push → 받는 사람은 `/setup-env`(0단계가 스킬 업데이트).
- 업데이트 기록 = 공개판 `.claude/skills/setup-env/references/업데이트_기록.md` 맨 위에 지난 판 이후 원본 커밋 제목(작성자 말 바꿈). 그래서 **원본을 먼저 커밋**하고 만든다 (커밋 전이면 「커밋 전 고친 스킬 포함」으로만 적힘).
- 끝에 「남은 작성자 말: 0」이어야 한다. 남으면 그 파일을 보고 `public_scrub.json` 에 더하거나 원본 쪽을 일반 예시로 고친 뒤 다시 만든다.
- 받는 사람은 처음에 `git clone` → `/setup-env` 한 번 → 로그인·키 등록(결과 표 MANUAL) → `/persona` 로 자기 페르소나.
- **push 는 사용자 확인 뒤에만** (공개 저장소 = 누구나 봄).

## 「올려」 = GitHub + 공유자료 zip (견본 포함) — 둘 다 (2026-12-07 사용자 「압축파일은 이게 제일 중요한데 … 포토샵하고 모션, 인스타 모은거 하나도 없단 말이가?」)
1. 원본 커밋 → `make_public.py` → 공개판 폴더 커밋 · `git push`
2. `py -3 .claude/skills/make-public/scripts/make_zip.py` → `공유자료/<폴더>_<날짜>.zip` = 공개판(.git 포함) **+ 견본 모음**
   - 견본 4가지가 zip 에 다 있어야 한다: 포토샵(포토크래프트 견본) · 모션 견본 · **인스타 릴스 모음(`92.clips/reels`)** · **썸네일 견본(`92.clips/thumbnails`)**. 끝 표에 ❌ 가 있으면 올리지 않은 것.
   - 릴스·썸네일은 남의 이미지라 **공개 GitHub 에는 안 올리고 zip 으로만** 나눈다.
   - 드라이브 폴더에 바로 쓰면 오류 → 임시 폴더에서 만들어 복사(같은 파일 덮어쓰기라 공유 링크 유지). 그림이 많아 몇 분 걸린다 — 백그라운드로.

## 넣는 것 / 빼는 것 / 바꾸는 것
| | 내용 |
|---|---|
| 넣음 (기능) | `CLAUDE.md` · `.claude/` (스킬·훅·에이전트·settings.json) · `.gitignore` · `config` 템플릿(키는 `YOUR_…` 자리표시) · `ai_words.json` · `naver_topics.json` · 샘플 페르소나 · `blogs.json` 은 `sample_` 만 · 93.context 공통 가이드 3개 · 97.guides · 98.setup · docs 빈 폴더 틀 · 새 대화창(머리 표만) |
| 뺌 (작성자 것) | `99.private` · `config/*.local.json`(API 키) · 실제 페르소나·연재 계획 · `10.input`·`20.working`·`30.output`(글·리뷰·리포트·대화창·플래너)·`40.buildlog`·`91.archive`·`92.clips` 내용 · 93.context 의 페르소나별 파일 · `.git` · 캐시 · `settings.local.json` |
| 바꿈 | 실제 페르소나 이름(첫째 → `샘플페르소나`, 나머지 → `페르소나2`…) · 블로그 ID(→ `myblog`…) · 블로그 이름·닉네임 · 로그인 기억 폴더의 계정 이름(→ `account1`…) · PC 사용자 이름(→ `user`) · git 사용자 이름(→ `author`) · `public_scrub.json` 의 말 |

이 목록은 스크립트에 적어 두지 않고 **실행할 때 이 PC·이 프로젝트에서 읽는다** — 그래서 스크립트 자체에도 작성자 정보가 없다.
