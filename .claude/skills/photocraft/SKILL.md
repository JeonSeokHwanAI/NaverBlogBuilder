---
name: photocraft
description: PhotoCraft(포토샵 대체 오픈소스 편집기)를 창을 띄워 직접 조작해 블로그 썸네일·이미지를 합성한다. 배경 제거·배치·그림자·도형(카드/알약)·글자·색감·PSD/PNG 저장, 앱 화면 캡처로 확인. 제미나이 소재 프롬프트 작성 원칙과 네이버 썸네일 규격 포함. '/photocraft', '포토크래프트', '썸네일 만들어', '이미지 합성', '포토샵으로' 요청 시 사용.
model: opus
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash(py -3 -X utf8 .claude/skills/photocraft/scripts/pcraft.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/scripts/gen_index.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/scripts/fill.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/scripts/cleanup.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/scripts/make_burlap.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/scripts/make_memphis.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/scripts/naver_post.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/scripts/naver_search.py:*)
  - Bash(py -3.12 -X utf8 .claude/skills/photocraft/scripts/gemini_gen.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/scripts/techniques_catalog.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/references/examples/*.py:*)
  - Bash(py -3 -X utf8 .claude/skills/photocraft/references/templates/*/build.py:*)
---

# PhotoCraft 이미지 작업

인자: $ARGUMENTS

PhotoCraft 0.23.1(`C:\Program Files\ArtCraft\PhotoCraft\`)을 **제어 모드로 띄워** 사용자가 보는 창에서 작업한다.
소재 사진은 **Claude가 제미나이(웹)에서 직접 생성하고 원본 크기로 다운로드**한다(`gemini_gen.py`). 아이콘·도형·글자·합성도 Claude가 한다.

## 저장 위치 (필수 준수)

- 소재(받은 원본 복사본): `docs/10.input/images/{YYYYMMDD}_{주제}/` — 원본은 다운로드 폴더에 그대로 둔다
- 결과(PSD·PNG·JPG, 업로드용 JPG): `docs/30.output/31.posts/images/{YYYYMMDD}_{주제}/`
- **일회성 원칙**: 시안·PSD·PNG·예상도 캔버스는 작업 중에만 쓴다. 끝나면 8단계 정리로 결과 폴더엔 **최종 PNG(원본 해상도)만** 남긴다 (PSD 47MB급 × 시안 수 → 용량 감당 불가). **받은 소재(입력 폴더)는 남긴다.**
- 작업 스크립트(일회성): 세션 스크래치 폴더. 재사용할 만하면 `references/examples/`에
- 제어 토큰: `~/.config/photocraft/control.token` (프로젝트 밖, 출력·커밋 금지)

## 견본 번호 · 기법 라이브러리 (가장 먼저)

사용자는 **견본 번호**로 말한다("7번으로 썸네일", "3번 느낌에 12번 글자"). 견본 = 학습한 기법.
- 목록: `references/techniques/index.json` (no·id·name·looks_like) → 번호/생김새로 찾아 `references/techniques/<id>.json`을 읽고 `photocraft.steps`대로 적용(px는 base_canvas 대비 비율로).
- **참고 이미지만 받았을 때**: 결과만 보고 기법을 추측하지 않는다. index.json의 `looks_like`로 맞는 견본을 찾고, 없으면 **직접 튜토리얼을 찾아 학습**해 JSON을 추가한 뒤 만든다(사용자는 링크가 없다).
  - 찾기: `scripts/naver_search.py "포토샵 ○○ 만들기"` (WebSearch는 네이버 블로그 거부). 네이버 블로그(WebFetch 막힘): `scripts/naver_post.py <URL> <스크래치폴더>` → text.txt + 설정 화면 PNG(수치는 대개 스크린샷에만 있음 → Read)
  - 스키마는 `techniques/fabric_label.json`을 따른다. 학습 자체엔 PhotoCraft 실행이 필요 없다(`verified: null`).
- **견본(카탈로그 샘플) 이미지 속 제목·이름·라벨 글자는 "NaverBlog"** — 강좌 작성자 이름("김c의 3d그래픽")·"블로그 썸네일" 쓰지 않음. 단 효과의 분위기를 만드는 **감성 문구는 그대로**(예: 김 서린 유리의 "사랑해"). 출처는 카탈로그 목록(source)에만 적는다. (실제 블로그 글 썸네일은 글 내용대로)
- 미검증 견본을 처음 쓰면 결과가 나온 뒤 `verified`({date,result,match})를 채우고 카탈로그를 다시 만든다 → 미리보기가 우리 결과물로 바뀐다.
- 카탈로그(사용자용): `py -3 -X utf8 .claude/skills/photocraft/scripts/techniques_catalog.py` → `docs/90.reference/97.guides/포토크래프트_견본.html`. **번호는 한 번 붙으면 바꾸지 않는다.** 기법 JSON을 추가·수정하면 항상 다시 실행.

## 먼저 읽을 것

| 파일 | 언제 |
|------|------|
| `references/techniques/index.json` | **항상** — 견본 번호·생김새로 기법 찾기 |
| `references/recipes.md` | **항상** — 검증된 코드 조각(넣기·배경 제거·반전·마스크·그림자·도형·글자·폴라로이드)과 실패 모음 |
| `references/thumbnail-guide.md` | 썸네일이면 — 규격(1080², 6:5 가운데 잘림, 안전 영역)·제미나이 프롬프트 원칙·흐름 |
| `references/examples/*.py` | 비슷한 레이아웃이면 복사해서 수정 |
| `references/protocol-notes.md` | 막히면 — 제어 채널 규칙, 거부되는 명령, 헤드리스 방식 |
| `references/commands_index.md` | 명령 찾을 때 grep (1,009개) 또는 `pcraft.py find <키워드>` |

## 흐름

1. **구도 정하기**: 참고 이미지·스케치가 있으면 요소 위치를 비율로 적는다. 규격은 thumbnail-guide 기준(기본 1:1 1080).
   구도가 아직 없으면 **`/sketch`(포토샵 예상도)** 로 Excalidraw 캔버스를 열어 사용자가 그리게 한다 → 위치표(px)·꺼낸 소재를 받아 이어서 진행.
2. **소재 만들기**: 사진이 필요한 것만 **영문** 프롬프트로 쓴다. 실물은 구조·문구까지 **디테일하게**, 오릴 소재는 순백 배경·그림자 없음, 빛 방향 통일, 글자 자리 비우기. 프롬프트를 md(`## N. 제목` 다음 줄 `> 영문 프롬프트`)로 저장하고 직접 생성:
   ```bash
   & ".claude/skills/autopost/scripts/launch_debug_chrome.ps1"   # ALREADY_OPEN/LAUNCHED_OK (전용 프로필이 제미나이 로그인 기억)
   py -3.12 -X utf8 .claude/skills/photocraft/scripts/gemini_gen.py <프롬프트.md> --out docs/10.input/images/<날짜>_<주제> [--only 1,3]
   ```
   - 프롬프트마다 새 대화 → '원본 크기 이미지 다운로드'로 `소재_NN.png`(≈2528×1696). 실패하면 화면 이미지(≈1024)로 저장.
   - Python 3.12 필수(3.7엔 selenium·pyperclip 없음). 여러 장이면 백그라운드로(장당 ≈1분).
3-0. **흐리거나 흔들린 사진은 쓰지 않는다** (2026-12-03 사용자). 영상에서 뽑을 때는 4K 원본으로 뽑고, 움직임 번짐·초점 흐림이 있으면 앞뒤 프레임에서 또렷한 것을 고른다. 배경이 잘 안 잘릴 사진(머리카락·안개·비슷한 색 배경)은 오리지 말고 경계를 넓게 흐려 합친다.
3. **소재 확인**: 받은 소재를 Read로 보고 문제(깨진 글자·지폐·손가락·별 표시 위치)를 먼저 말한다. 쓸 것만 입력 폴더로 복사.
4. **조립**: 스크래치에 스크립트를 쓰고 실행.
   ```bash
   py -3 -X utf8 .claude/skills/photocraft/scripts/pcraft.py status      # 앱 상태
   py -3 -X utf8 <스크래치>/build.py                                    # App.launch(IN, OUT) … save_all()
   ```
   - `App.launch`는 열린 문서가 있으면 **멈춘다**(사용자 작업 보호). 사용자 확인 후에만 `force=True`.
   - **띄운 직후 창 배치 (필수)**: **사용자가 작업하는 VS Code 창 바로 위**(편집 영역)에 올리고 항상 위로 둔다. **오른쪽 Claude 대화 글자와 겹치면 안 된다** (2026-11-30 사용자: "이건 수업시간에 보여줘야 하는데 내가 작업하는 창위에 바로 올려라 텍스트가 겹치지 않게 하고 … 꼭 스킬에 기록해라").
     `powershell -NoProfile -STA -ExecutionPolicy Bypass -File .claude/skills/photocraft/scripts/place_on_work.ps1` → 편집 영역·터미널 자리를 재서 맞추고 `PLACED … overlap=False`가 나와야 한다(`True`면 다시). 어느 모니터에 있든 따라간다. PhotoCraft가 여러 개면 가장 최근 것, 아니면 `-ProcId`. 해제는 `-NoTop`.
     놓은 뒤 화면을 찍어(`ddagrab` 또는 캡처) 겹치지 않는 것을 **눈으로 확인**한다. 예전 `place_window.ps1`(주 모니터 왼쪽)은 사용자가 주 모니터에 두라고 할 때만 쓴다.
   - **화면은 항상 100%로** (2026-12-03 사용자: 「항상 100% 보이게 해라. 내가 할때 마다 확대해야한다」): 만들거나 고친 뒤마다 `app.ex("view.actualPixels")` (= Ctrl+Alt+0, 보이는 그림을 100%). **창 크기는 건드리지 않는다** — 처음 한 번 놓은 뒤에는 `place_on_work.ps1` 을 다시 돌리지 않는다.
   - 단계마다 `app.preview()` → Read로 확인. 앱 창은 `app.screenshot(path)`.
5. **수정 요청 반영**: 열린 문서에서 `app.layers()`로 이름→id를 찾아 그 레이어만 고친다(전체 재실행보다 빠름). 구조가 바뀌면 스크립트 수정 후 재실행(몇 초).
5-1. **대표사진 점검 (썸네일이면 필수)**: `scripts/thumb_check.py <jpg> --keyword "키워드" --out <png>` → 시트를 Read로 보고 작은 크기·잘림·상위 글과의 차이를 말한다. 기준은 thumbnail-guide「눌리는 대표사진」.
6. **저장**: `app.save_all(이름)` → PSD(레이어 유지)·PNG·JPG. **해상도를 낮추지 않는다** (2026-12-03 사용자: 「이미지 넣을때 해상도 낮추지 말고 넣어라」·「최상의 이미지로」) — 캔버스는 소재 원본 크기 그대로(4K 영상이면 2160×2160), 소재를 줄여서 붙이지 않는다. **최종은 원본 해상도 PNG** (「원본은 최상의 해상도로 만들고 어차피 png로 저장」) — 블로그에도 그 PNG 를 올린다.
6-1. **글에 넣었으면 PhotoCraft 를 바로 닫는다** (2026-12-03 사용자: 「넣었으면 이제 포토크래프트는 닫아야지. 순서를 잘 지키자」): 저장 → 글쓰기 탭에 넣기 → `pcraft.py quit --force`(저장한 뒤라 잃는 것 없음) → 다음 일.
7. **보고**: 결과 경로, 바꾼 점, 확인한 것/못 한 것. 글자는 텍스트 레이어라 PSD에서 고칠 수 있음을 알린다.
8. **정리** (사용자가 "됐어/완료"라고 하면): 미리보기 → 목록·용량 보여주고 **확인받은 뒤** 삭제.
   - **블로그 글 그림이면** 글을 임시저장할 때 write 의 `post_cleanup.py <글.md> --apply` 가 정리한다 (2026-12-06 작성자, 「완료」를 기다리지 않음). 아래 cleanup.py 는 글에 안 쓴 작업 폴더용.
   ```bash
   py -3 -X utf8 .claude/skills/photocraft/scripts/cleanup.py <날짜>_<주제>            # 미리보기
   py -3 -X utf8 .claude/skills/photocraft/scripts/cleanup.py <날짜>_<주제> --apply    # 삭제
   py -3 -X utf8 .claude/skills/photocraft/scripts/cleanup.py --list                  # 작업별 용량
   ```
   - 남김: 최종본 PNG(원본 해상도)·`_블로그용.jpg`, **소재 폴더 전부(받은 이미지)**. 지움: 이전 시안, 최종본 JPG·PSD, 예상도 캔버스(`*.excalidraw`).
   - 사용자가 나중에 글자를 고칠 것 같다고 하면 `--keep-psd`(최종 PSD만 유지).
   - 빌드 로그의 예상도 PNG는 지우지 않는다.

## 템플릿 방식 (같은 레이아웃 여러 장 — 가장 빠름)

레이아웃이 정해진 썸네일은 **템플릿 PSD + 목록(CSV)** 으로 만든다. 헤드리스(창 없음), 3장에 약 2초.

| 템플릿 | 크기 | 바뀌는 칸 | 쓰임 |
|--------|------|----------|------|
| `references/templates/card_3x2/` | 1500×1000 | 제목·부제·카드1~4(글자), 인물·아이콘1~4(이미지) | 정보형(네 가지·체크리스트) |

```bash
# CSV: 파일명,제목,부제,카드1..4,인물,아이콘1..4  (빈 칸 = 기본값, 아이콘은 references/icons 이름)
py -3 -X utf8 .claude/skills/photocraft/scripts/fill.py .claude/skills/photocraft/references/templates/card_3x2/template.json <rows.csv> --out docs/30.output/31.posts/images/<날짜>_<주제> [--psd]
```
- 목록(CSV)은 `docs/10.input/images/<날짜>_<주제>/rows.csv`에 둔다. 예시: `templates/card_3x2/rows_example.csv`
- 글자가 칸(max_width)보다 길면 크기를 자동으로 줄인다. 너무 줄면 문구를 줄이자고 제안.
- 사진 칸은 크기가 달라도 템플릿 사진 크기로 가운데 맞춰 자른다(cover). 구도(인물 위치)는 프롬프트로 맞춘다.
- 아이콘 라이브러리 `references/icons/`: 달력·비용지갑·생활패턴·서류·성적분석·카드결제·학사모·학원건물 (SVG 원본, 같은 스타일로 추가 가능)
- **새 템플릿 만들기**: 한 장을 만들어 확정되면 `templates/<이름>/build.py` + `template.json`(칸 정의)으로 옮긴다. 바뀌는 레이어는 이름을 칸 이름과 같게, 이미지는 `place`(스마트 오브젝트)로.

## 규칙

- **창은 사용자의 것**: 사용자가 연 문서는 닫지 않는다. 앱이 제어 모드 없이 떠 있으면 사용자에게 닫아 달라고 한다(강제 종료 금지).
- 파일은 실행 시 지정한 읽기/쓰기 폴더 안에서만 열고 저장된다(앱이 강제).
- 원본 소재는 수정하지 않는다(입력 폴더엔 복사본).
- 레이어 이름을 한국어로 붙여 사용자가 PSD에서 찾기 쉽게.
- 같은 주제 재작업은 `_v2`처럼 새 이름으로, 덮어쓰기는 사용자가 원할 때만.

## 한계

- 데스크톱 제어 채널은 경로로 파일 넣기(`place`)가 막혀 있다 → 따로 열고 레이어 복사(`bring`).
- 배경 제거는 흰 배경에선 깨끗하지만 머리카락 끝은 마스크 줄이기로 다듬어야 한다.
- 설치 안 된 글꼴은 대체 글꼴로 그려진다(경고 확인). 붓글씨 계열이 적다.
- PhotoCraft는 초기 알파 — 업데이트 후 `gen_index.py`로 명령 목록 갱신, recipes 재확인.
