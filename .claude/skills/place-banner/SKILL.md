---
name: place-banner
description: 가게(네이버 플레이스) 링크 하나만 받아 예약 홍보 그림을 글 맨 끝에 넣고 그 그림에 네이버 예약 링크를 건다. 가게 정보 읽기 → 홍보 그림(포토크래프트로 직접 만들기 권함, 아니면 Claude 가 만듦) → 작업창 글쓰기 탭 글 끝에 넣기 → 그림 링크 걸기. 「홍보링크 넣자」「홍보 링크 넣어」「예약 배너」「예약 링크 걸어」「가게 링크 걸어」「플레이스 배너」 요청 시 사용.
model: sonnet
allowed-tools:
  - Bash
  - Read
  - Write
---

# 가게 예약 배너 (place-banner)

2026-12-07 사용자 「영상을 확인하고 스킬로 넣어보자. 받는것은 주소링크만 받고 니가 알아서 하는거다」 · 「홍보 그림도 포토크래프트로 만들수 있도록 유도를 하고 아니면 니가 직접 만들어 준다고 하자」
본보기 영상: 글 끝 「감사합니다.」 아래 홍보 그림 → 그림 누르고 링크 단추 → 네이버 예약 주소 → 발행 후 그림을 누르면 가게 예약 화면.

## 저장 위치 (필수 준수)
- 가게 정보: **프로젝트에 저장하지 않음** — 이 PC 임시 폴더 `<temp>/place-banner/{ID}.json` (배포용: 남의 가게 자료를 쌓지 않고, 가격·별점은 바뀌니 쓸 때마다 다시 읽음)
- 홍보 그림(최종): `docs/30.output/31.posts/images/{YYYYMMDD}_예약배너_{가게}/예약배너.png`
- 그림 글(copy.json)·임시 HTML 은 스크래치패드 (남기지 않음)

## 받는 것
가게 링크 하나 — `naver.me/…` · `map.naver.com/…/place/{ID}…` · `pcmap.place.naver.com/…/{ID}…` · `m.place.naver.com/…`
(예약 상품 링크 `m.booking.naver.com` 은 플레이스 ID 가 없어 안 됨 → 가게 플레이스 링크를 달라고 함)

## 순서 (묻는 것은 3번 하나뿐)
1. **가게 정보 읽기**
   `py -3 -X utf8 .claude/skills/place-banner/scripts/place_info.py "<링크>"`
   → 이름·업종·별점·리뷰·주소·전화·편의·예약 상품(이름·가격)·`booking_link`. 마지막 줄이 저장 경로.
2. **글쓰기 탭 확인** — 작업창 `naver-write` 탭에 쓰던 글이 있어야 한다. 없으면 `naver.py write`(「글쓰자」).
   「작성 중인 글이 있습니다 … 이어서 작성하시겠습니까?」 창이 뜨면 **누르지 말고 사용자에게 묻는다** (확인 = 이어 쓰기 · 취소 = 새 글).
3. **홍보 그림 — 사용자에게 한 번 묻는다**
   > 「홍보 그림을 **포토크래프트로 직접 만들어 보시겠어요?** (`/photocraft`, 크기 860×1060 권장) 아니면 **제가 바로 만들어 드릴까요?**」
   - 사용자가 만든 그림 경로를 주면 그것을 쓴다 (프로젝트 안으로 복사 후).
   - 포토크래프트를 고르면 `/photocraft` 로 넘기고, 가게 정보(제목 후보·서비스·카드 글)를 정리해 같이 준다. 다 되면 4번.
   - 「만들어 줘」면 Claude 가 가게 정보·활성 페르소나를 보고 copy.json 을 쓴 뒤:
     `py -3 -X utf8 .claude/skills/place-banner/scripts/make_banner.py --info <1번이 알려 준 json> --copy <스크래치패드/copy.json> --out docs/30.output/31.posts/images/{날짜}_예약배너_{가게}/예약배너.png`
     copy.json 칸: `eyebrow`(영문·업종 작은 글) · `headline`(3줄, `accent` 번째 줄 강조색) · `tags`(서비스 5개 이하) · `intro_bold`+`intro` · `cards`(3개, `title`·`sub` 줄바꿈 `\n`) · `cta_small`·`cta` · `color`
     - 제목은 가게가 내세우는 한 마디(소개·리뷰에서)로. 「최고·완벽」 같은 과장·AI 티 말(`config/ai_words.json`) 금지. 가격·별점은 읽은 그대로만.
     - 만든 그림은 작업창 탭으로 띄워 보여 주고(`open_page.py`) 고칠 데를 받은 뒤 넣는다.
4. **글 끝에 넣고 링크 걸기**
   `py -3 -X utf8 .claude/skills/naver-browser/scripts/naver.py banner "<그림.png>" "<booking_link>"`
   → 마지막 문단 끝에 그림 올리기 → 그 그림 선택 → 그림 단추줄 링크(`se-link-toolbar-button`) → 주소 → 링크 입력 → 글 데이터의 그림 `link` 가 같은지 확인 (`넣음 … | 링크 …`).
5. **보고** — 탭 화면을 찍어 보여 준다. **발행은 누르지 않는다** (사용자가 직접).

## 주의
- 로그인·발행 금지. 「작성 중인 글」 창은 사용자가 고른다.
- 글 데이터를 통째로 다시 넣지 않는다(움짤 깨짐) — 링크는 화면 단추로만 건다.
- 크롬 그리기는 낮은 우선순위(PC 멈춤 방지).
- 배포용 스킬 — 특정 가게 이름·ID 를 스킬 안에 적지 않는다.

## Mac
`place_info.py`·`naver.py banner` 는 조용한 브라우저라 그대로 됨. `make_banner.py` 는 `/Applications/Google Chrome.app` 크롬을 쓴다.
