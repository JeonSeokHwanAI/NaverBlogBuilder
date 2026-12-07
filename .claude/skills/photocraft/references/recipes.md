# PhotoCraft 레시피 (검증된 것만, 0.23.1 · 2026-11-23)

모든 코드는 `scripts/pcraft.py`의 `App` 기준. 좌표는 px, 각도는 도(양수 = 시계 방향).

## 0. 시작·끝

```python
import sys; sys.path.insert(0, r".claude/skills/photocraft/scripts")
from pcraft import App
app = App.launch(IN_DIR, OUT_DIR)          # 읽기/쓰기 폴더 지정해 앱 실행 (≈1~2초)
bg = app.open("1_배경.png")                # 메인 문서(0번). 반환 = 활성 레이어 id
app.ex("image.imageSize", {"width": 1080, "height": 1080})
...
app.save_all("썸네일_이름")                # png·jpg·psd → OUT_DIR
print(app.preview())                       # _preview.png → Read 도구로 확인
app.screenshot(OUT_DIR + "/_shot.png")     # 앱 창 전체 캡처(레이어 패널까지)
```

새 빈 캔버스: `app.ex("file.new", {"width": 1080, "height": 1080, "background": "white"})`

## 1. 다른 이미지 넣기 (+ 배경 제거)

```python
p = app.bring("2_사람.png", "사람", cutout=True)               # 마스크로 오림
p = app.bring("파인애플.png", "파인애플", cutout=True, apply_mask=True)  # 오린 모양을 픽셀로 확정(복제·흐림·그림자용)
```
- 데스크톱에선 `file.placeEmbedded`/`doc.place`가 **막힘** → 따로 열어 `layer.copyToDocument` 하는 이 방식만 됨.
- 복사하면 **대상 문서가 활성화**됨. 그 상태에서 `file.close`를 부르면 메인 문서가 닫힌다 → `file.closeOthers {document: 0}` 사용.
- 흰 배경 사진의 `removeBackground`는 깨끗함. 머리카락엔 흰 테두리가 남을 수 있음 → 2-3번.

## 2. 위치·크기·반전·회전

```python
app.ex("edit.transform", {"layer": p, "dx": 760, "dy": 0})
app.ex("edit.transform", {"layer": p, "rect": [x0, y0, x1, y1], "scaleX": 78, "scaleY": 78, "rotate": -14, "dx": -260, "dy": 390})
app.ex("edit.transform", {"layers": [a, b], "rect": [...], "rotate": -9})    # 여러 레이어를 한 상자로 함께
app.select(p); app.ex("edit.transform.flipHorizontal")                       # 좌우 반전
```
- **기준 상자 주의**: 레이어 bounds가 캔버스 전체면(복사해 온 사진) 반전·확대가 **캔버스 중심** 기준. 물체 기준으로 하려면 `rect`에 물체 상자를 준다.
- 사진을 옮기며 한쪽을 잘라내기: `image.canvasSize {width: W+40, anchor: "right", extensionColor: "#hex"}` → `image.crop {x:0,y:0,width:W,height:H}` (오른쪽 40 잘리고 내용이 40 오른쪽으로).
- `quad: [[x,y]×4]`(왼위·오위·오아래·왼아래) = 네 모서리 자유 변형(원근·그림자 눕히기).

## 3. 마스크 다듬기

```python
# 머리카락 흰 테두리 제거: 기존 마스크를 줄여서 다시 씌움 (투명도 X — 마스크로 오린 레이어는 'mask' 채널!)
app.ex("select.loadSelection", {"channel": "mask", "layer": p})
app.ex("select.modify.contract", {"radius": 12})
app.ex("select.modify.feather", {"radius": 3})
app.ex("layer.layerMask.delete", {"layer": p})
app.ex("layer.layerMask.revealSelection", {"layer": p})
```
- ❌ `channel: "transparency"`로 하면 사각형 전체가 선택돼 흰 배경이 되살아남(실수 경험). 되돌리기: `edit.undo` 반복.
- 사각형만 보이게: `select.rect {...}` → `layer.layerMask.revealSelection`.

## 4. 그림자

```python
# (a) 레이어 효과 그림자 — 카드·글자
app.select(card); app.ex("layer.layerStyle.dropShadow", {"color": "#1E2A4A", "opacity": 22, "angle": 120, "distance": 4, "size": 10})

# (b) 드리운 그림자(바닥에 눕힘) — 물체. 빛이 왼쪽 위면 그림자는 오른쪽 위로 눕힌다
app.select(P); SH = app.ex("layer.duplicate", {"name": "그림자"})["layer"]
app.ex("layer.moveTo", {"layer": SH, "target": P, "position": "below"})
app.ex("edit.fill", {"contents": "color", "color": "#000000", "preserveTransparency": True})
L, T, R, B = 물체상자
app.ex("edit.transform", {"layer": SH, "rect": [L, T, R, B], "quad": [[L+430, B-330], [R+430, B-330], [R, B], [L, B]]})
app.ex("filter.blur.gaussianBlur", {"radius": 9})
app.props(SH, blend="Multiply", opacity=0.38)

# (c) 접지 그림자 — 바닥 닿는 곳 타원
CS = app.ex("layer.new.layer", {"name": "접지 그림자"})["layer"]
app.ex("select.rect", {"x": L+20, "y": B-24, "width": R-L-40, "height": 44, "ellipse": True, "feather": 14})
app.ex("edit.fill", {"contents": "color", "color": "#000000"}); app.props(CS, blend="Multiply", opacity=0.55)
```

## 5. 도형 (벡터, 크기·위치 나중에 수정 가능)

```python
app.shape("roundedRect", [x, y, w, h], fill="#BFDFD2", radius=28, stroke={"width": 1, "color": "#FFFFFF", "align": "inside"}, name="카드")
app.shape("roundedRect", [150, 268, 700, 92], fill="#F2B33D", radius=46, name="알약")
app.shape("ellipse", [-200, -230, 320, 320], fill="#1E2A4A", name="모서리")
app.shape("line", [0, 0, 1, 1], fill="#F2B33D", **{"from": [x1, y1], "to": [x2, y2], "weight": 8})   # 불꽃선·밑줄 (rect는 형식상)
# 곡선 도형(물결): 노드마다 anchor/in/out 핸들
app.shape("path", [0, 0, W, H], fill="#F2B33D", name="물결", path={"subpaths": [{"closed": True, "knots": [
    {"anchor": [1320, 1000], "in": [1320, 1000], "out": [1385, 962]},
    {"anchor": [1500, 898], "in": [1435, 925], "out": [1500, 898]}, [1500, 1000]]}]})
# 왼쪽 페이드(사진 위 벽색 → 투명)
app.shape("rect", [0, 0, W, H], name="페이드", fill={"gradient": {"stops": [[0, "#EBE6DA"], [1, "#EBE6DA"]],
          "opacityStops": [[0, 1], [0.4, 1], [0.49, 0]], "angle": 0}})
```
- 레이어 효과는 도형에도 그대로: `layer.layerStyle.dropShadow`, `layer.layerStyle.stroke`(효과 테두리).
- 카드와 아이콘을 **한 레이어에 두면 그림자가 아이콘에도 생김** → 따로.
- 아이콘은 SVG로 그려 `photocraft-cli convert a.svg a.png` → `bring("a.png", "아이콘")`.

## 6. 글자

```python
t = app.text(160, 183, "2027 재수 결정", 150, "#1E2A4A", weight=900)              # x,y = 첫 줄 기준선(baseline)
t = app.text(500, 332, "부제", 50, "#1E2A4A", weight=800, align="center")          # align=center면 x가 가운데
t = app.text(590, 430, "포 토 샵\n그 림 자\n만 들 기", 150, "#fff", font="NanumBarunpen", leading=180, align="center")
app.ex("type.setStyle", {"layer": t, "color": "#FFC93C"})                          # 색·글꼴·weight 변경
app.select(t)
app.ex("layer.layerStyle.dropShadow", {"color": "#3a1d00", "opacity": 70, "distance": 10, "size": 18, "spread": 10})
app.ex("layer.layerStyle.stroke", {"size": 4, "color": "#7a4a00", "position": "outside"})   # 금색 글자 = 노랑+갈색 테두리+그림자
app.ex("layer.layerStyle.outerGlow", {"color": "#fff6e0", "opacity": 55, "size": 18, "spread": 10})  # 사진 위 가독성
```
- 글꼴은 **가족 이름 + weight**로(`"Malgun Gothic Bold"` ✗ → `font:"Pretendard", weight:800` ✓). 설치 확인: `type.fonts {family:"…"}`.
- 쓸 만한 설치 글꼴: Pretendard(굵은 제목), NanumSquare Neo, NanumBarunpen(손글씨), Noto Sans KR, Malgun Gothic.
- 텍스트 레이어는 PSD에서 그대로 수정 가능(제목만 바꿔 재사용).

## 7. 색·분위기

```python
app.select(P)   # 이 레이어에만 적용(바로 아래 레이어에 클리핑)
app.ex("layer.newAdjustmentLayer.photoFilter", {"filter": "warming85", "density": 28, "clipToPrevious": True, "name": "노을빛"})
ov = app.ex("layer.newFillLayer.solidColor", {"color": "#E3A04F"})["layer"]; app.props(ov, opacity=0.38)  # 반투명 덮개(글씨 가독성)
```
- 단색 채우기 레이어 + 선택영역 = 그 모양만 칠해진 레이어(마스크). 형광펜: `select.rect` → solidColor `#ffe04f` → `blend="Multiply", opacity=0.85` → 살짝 회전.

## 7-1. 천·직물 질감 (레이어 스타일만) — 예제 `examples/fabric_label.py`

출처: 김c 포토샵 강좌 예제6 레이어스타일 활용 1·2편(blog.naver.com/jhk8967/221260377795, 221261036825).
**교훈: 질감은 필터(노이즈·엠보스)보다 '패턴 오버레이 + 그 위 색상 오버레이(불투명도 낮춰 패턴이 비치게)'** — 처음엔 노이즈로 했다가 모래알처럼 돼서 "많이 다르다"는 평.

```python
# 패턴 만들기·등록: 기본 라이브러리엔 삼베가 없음(Checkerboard·Weave 16px·Paper Noise 등 7개)
#   py -3 -X utf8 scripts/make_burlap.py references/patterns/burlap.png --thread 8 --relief 0.55
app.open("burlap.png"); app.ex("edit.definePattern", {"name": "삼베"})      # 이후 pattern: "삼베"
# 지우개로 깎은 가장자리: 래스터+지우개 대신 '불규칙하게 깎인 윤곽 점'을 path 도형으로 (examples의 rough_outline)
lab = app.shape("path", [0, 0, W, H], fill="#C8862A", path={"subpaths": [{"closed": True, "knots": pts}]})
app.ex("layer.layerStyle.stroke", {"size": 8, "position": "outside", "color": "#D4862A"})
app.ex("layer.layerStyle.patternOverlay", {"pattern": "삼베", "opacity": 100, "blend": "normal", "scale": 100, "add": True})
app.ex("layer.layerStyle.colorOverlay", {"color": "#C8862A", "opacity": 72, "add": True})          # 28%만큼 패턴이 비침
app.ex("layer.layerStyle.dropShadow", {"opacity": 32, "angle": 56, "distance": 40, "size": 36, "noise": 30, "add": True})  # 노이즈 그림자
# 바느질: 채우기 없음(fill None 명시 — app.shape는 None을 빼므로 shape.create 직접) + 점선(dashes = 선 굵기의 배수)
app.ex("shape.create", {"kind": "roundedRect", "rect": [...], "radii": 40, "fill": None,
       "stroke": {"width": 8, "color": "#F3E4C6", "cap": "round", "dashes": [4.4, 3.2]}})
app.ex("layer.layerStyle.bevelEmboss", {"style": "inner", "technique": "chiselHard", "depth": 60, "size": 3, "soften": 3, "angle": 76, "altitude": 30})
# 천에 찍힌 글자: 검정 글자 + 같은 패턴을 Difference로
app.ex("layer.layerStyle.patternOverlay", {"pattern": "삼베", "opacity": 28, "blend": "difference", "scale": 35})
# 하트: shape.presets.place {preset:"Heart"} + outerGlow Screen #F7C9C9 68% softer spread 7 / 광택은 베벨 + 흰 타원 클리핑
```
- 효과 여러 개는 두 번째부터 `"add": True`.
- 튜토리얼 값은 900px 캔버스 기준 → 큰 캔버스면 px(거리·크기)만 비율대로 키운다. %·각도는 그대로.
- 패턴이 밝을수록 Difference 글자가 회색으로 뜬다 → 불투명도를 낮춘다(61% → 28%).
- 프리셋 도형 그룹: Symbols(Heart·Star·Burst·Check Mark…), Arrows, Speech Bubbles, Nature, Animals.

## 8. 폴라로이드(사진을 흰 테두리 카드로)

```python
app.call("app.open", {"path": "2_손.png"})                       # 별도 문서
app.ex("image.crop", {"x": 441, "y": 563, "width": 1100, "height": 1100})
app.ex("image.imageSize", {"width": 360, "height": 360})
app.ex("image.canvasSize", {"width": 400, "height": 400, "anchor": "center", "extensionColor": "transparent"})
app.ex("image.canvasSize", {"width": 400, "height": 450, "anchor": "top", "extensionColor": "transparent"})
w = app.ex("layer.newFillLayer.solidColor", {"color": "#fbfaf6"})["layer"]; app.ex("layer.arrange.sendToBack", {"layer": w})
app.ex("layer.flattenImage")
lay = app.inspect()["activeLayer"]
POL = app.ex("layer.copyToDocument", {"document": 0, "source": 1, "layers": [lay], "name": "폴라로이드", "at": [800, 790]})["layers"][0]
app.ex("file.closeOthers", {"document": 0})
app.ex("edit.transform", {"layer": POL, "rotate": 6}); app.select(POL)
app.ex("layer.layerStyle.dropShadow", {"opacity": 40, "distance": 10, "size": 22})
```

## 9. 제미나이 표시(오른쪽 아래 별) 처리

- 사진을 106% 키워 캔버스 밖으로: `edit.transform {layer, rect:[0,0,W,H], scaleX:106, scaleY:106, reference:"topLeft"}`
- 또는 모서리 도형·폴라로이드·물결로 덮기. 사진을 옮기면 다시 보일 수 있으니 저장 전 확인.

## 10. 실패·주의 모음

| 증상 | 원인 → 해결 |
|------|-------------|
| `uses ambient filesystem paths and is disabled` | 데스크톱 제어 채널은 `file.*` 경로 명령 거부 → `app.open`/`app.save`, 넣기는 `bring()` |
| `unknown method batch` / `doc.*` | 헤드리스 `serve` 전용 메서드 → 데스크톱은 `engine.execute` 한 줄씩 |
| 메인 문서가 닫힘 | copyToDocument 뒤 활성 문서가 바뀜 → `file.closeOthers {document:0}` |
| 흰 배경이 되살아남 | 마스크 레이어에 transparency 선택 → `channel:"mask"` |
| 사람이 엉뚱한 위치 | 캔버스 크기 레이어의 반전·확대는 캔버스 중심 기준 → `rect` 지정 |
| 글꼴 경고 `not installed` | 스타일 포함 이름 사용 → 가족명 + `weight` |
| `select.deselect` 실패 | 앞 명령(채우기·마스크)이 선택을 이미 소비 → `soft=True` |
| 같은 포트 서버 2개 | 앱 실행 전 `status`로 확인. launch는 열린 문서가 있으면 멈춤(force로만 닫음) |
| 저장 경고 `layers flattened` | PNG/JPG는 원래 평면 — 정상. 레이어는 PSD로 |
| 같은 효과 여러 개(테두리 3겹·그림자 3개) | `add:true`로 쌓임 ✅. 그리는 순서 = 넣은 순서(첫 번째가 맨 위) → 테두리는 작은 것부터 |
| 굵은 테두리 글자에 그림자가 안 보임 | 그림자는 효과 테두리를 포함 안 함 → dropShadow `size`=테두리 총폭 + `spread:100` |
| 불투명도 0 테두리로 '틈' 안 생김 | 뚫지 않고 그냥 안 보임(0.23.1) — 틈 있는 스티커 글자는 다른 방법 필요 |
| gradientOverlay 투명 스톱으로 페이드 안 됨 | 투명 부분에 원래 픽셀이 비침 → `layer.layerMask.revealAll` + `paint.gradient {target:"mask"}` |
| 긴 그림자 복제 수백 장 무거움 | 2배씩: 사본을 L+1 이동 → 아래로 → `layer.mergeDown` → L=2L+1. 8번이면 255px |
| 음각 베벨이 튀어나와 보임 | `bevelEmboss {direction:"down"}` |
| 그라데이션 방향 | angle 90에서 stop 0 = 아래, stop 1 = 위 |
| 사진 아래만 어둡게(글자 바닥) — 띠 여러 장 겹치면 **줄무늬** (2026-12-06 작성자 「그냥 그라데이션으로 해라」) | 그라데이션 칠 레이어 하나: `app.ex("gradient.fill.create", {"from":[W/2,H], "to":[W/2,760], "stops":[[0,"#000000"],[1,"#000000"]], "transparency":[[0,92],[0.45,80],[1,0]], "dither":True})` — from 쪽이 stop 0. 400px 시험에서 한 줄마다 밝기 1씩, 꺾임 없음 확인 |
| `layer.duplicate` 후 효과가 엉뚱한 레이어에 | 사본이 위에 생기고 활성화됨 → `app.select(원하는 레이어)` 후 효과 |
| 긴 문구 사본을 가로 축소(92%) → 글자 어긋남 | 두께·옆면은 축소 대신 `edit.transform {dy}`로 몇 px 내리기 |
| 강조 단어 위치 계산이 어긋남 | 앞 문구만 임시 글자로 만들어 bounds(`[x,y,w,h]`) 측정 → `layer.delete` |
| 그림자·광선 `angle`을 바꿔도 방향이 그대로 | `useGlobalLight` 기본 true라 전역광 120°가 우선 → `useGlobalLight:false`를 함께 (그 뒤엔 Photoshop과 같은 규칙: 45 = 빛 오른쪽 위 → 그림자 왼쪽 아래) |
| 흰 배경 위 **흰 물체**(머그) 누끼가 반쪽 | `removeBackground`·`select.subject` 둘 다 밝은 면을 배경으로 봄 → subject 선택에 `select.rect`(타원·사각형) `mode:"add"`로 몸통을 직접 더한 뒤 `layerMask.revealSelection` → `apply` |
| `select.subject`가 대상 옆 물체까지 잡음 | '눈에 띄는 것 전부'를 잡음(장미+잎) → 한 색 대상은 `select.colorRange {select:"reds"…}` 프리셋이 정확 |
| 여러 도형 창에 사진 클리핑이 하나만 됨 | 클리핑은 바로 아래 한 레이어 모양만 → 도형들을 `layer.moveTo`로 붙인 뒤 `layer.mergeLayers {layers:[…]}`로 한 레이어 |
| 반짝이·흩뿌림 점을 하나씩 찍기 느림 | `paint.stroke {brush:{spacing:1.38, shapeDynamics:{enabled:true,size:{jitter:0.46}}, scattering:{enabled:true,scatter:{jitter:4.38}}}, seed}` — Photoshop 브러시 동역학이 그대로(% → 비율). 필드는 `brush.get` |
| 영문 `orientation:"vertical"`이 한 글자씩 쌓임 | 세로쓰기는 글자를 세워 쌓음(회전 아님) → 영문 세로 글자는 가로로 쓰고 `edit.transform {rect: 글자 bounds, rotate:-90}` |
| `newFillLayer.*`의 `name`이 무시됨('Color Fill 1') | 만든 뒤 `layer.setProps {name}` (조정 레이어 `newAdjustmentLayer.*`의 name은 적용됨) |
| 원형 그라데이션 채우기(투명 스톱·offset) 가장자리에 호 경계 | 조명·뒷광은 큰 소프트 브러시 한 번: `paint.stroke {points:[[x,y]], size:1400, hardness:0, opacity:0.9}` |
| `replaceColor`가 피부·손까지 바꿈 | fuzziness를 낮추기보다 올가미에서 피부(목·손)를 다각형으로 빼는 게 확실. 채도 높은 옷은 fuzziness 60 + 샘플 6~7점, 놓친 좁은 띠는 좁은 올가미 + `hueSaturation` 같은 hue |
| 사진에 구멍(매듭 자리)을 뚫었더니 안쪽에 테두리 | 효과가 살아 있음 → `layer.rasterize.layerStyle` 먼저, 그다음 원형 선택 + `edit.clear {layer}` |
| 아주 긴 한 줄짜리 파이썬 파일이 `Non-UTF-8 code` 오류 | Python 3.7 토크나이저가 긴 줄에서 한글 바이트를 끊음 → 줄을 나누거나 `exec(open(f, encoding="utf-8").read())` |
| 구름 효과(`filter.render.clouds`/`differenceClouds`)에 초록 등 색 얼룩 | 현재 전경색을 씀 → `foreground:"#000000", background:"#FFFFFF"`를 직접 지정 |
| 새로 만든 글자·레이어가 안 보임(클리핑 묶음 속) | 새 레이어는 **활성 레이어 바로 위**에 생김 → 클리핑 밑판(카드)이 활성이면 묶음 안에 끼어 가려짐. 맨 위 레이어를 `app.select` 후 만들기 |
| `patternOverlay` 무늬가 회전한 레이어를 안 따라감 | 패턴은 캔버스 기준 고정(0.23.1) — 기운 테이프에 맞추려면 `angle`을 회전각과 같게 |
| `paint.stroke` 점의 pressure(3번째 값)가 굵기에 반영 안 됨 | `brush:{pressureSize:true}`를 함께 줘야 함(없으면 균일 굵기) |
| 작은 패턴 타일 PNG를 만들 수 없음(입력 폴더 제한) | `file.new {width:40,height:40,background:"transparent"}` → `select.rect` + `edit.fill` → `select.deselect` → `edit.definePattern {name}` — 파일 없이 등록 |
| 여러 물건이 있는 소재에서 하나만 누끼 | `removeBackground` 전에 `image.crop`으로 그 물건만 잘라두면 깨끗(옆 물건이 안 섞임) |
| 사진 속 화면(폰·모니터)에 quad로 넣었더니 가장자리 검은 띠 | 꼭짓점 눈대중은 10~15px 틀림 → PIL로 사진에 50px 격자를 그려 Read로 읽고 좌표 재기 |
| `image.imageSize`로 비율 유지 축소 | `width`만 주면 높이는 비율대로(✅) |
| 필터 갤러리(`filter.gallery.tornEdges`·`stamp` 등) 결과가 통째로 흰색 | 전경/배경색으로 다시 그리는 필터 → `foreground:"#000000", background:"#FFFFFF"`를 직접 지정 |
| Torn Edges·Stamp를 걸어도 글자가 거의 깨끗함(도장 느낌 약함) | 가장자리: `spatter` + 노이즈 70 + 흐림 2 + `image.adjustments.threshold`. 잉크 빠짐: 새 레이어 구름+노이즈 100+흐림 → threshold 200 → `Lighten` |
| 경사(bevelEmboss) 그림자가 가장자리를 탁하게(젤리·파스텔 글자) | 경사 그림자 색·모드는 지정 불가, 레이어 혼합(Screen)·칠 0%로도 안 없어짐(효과는 자기 모드로 합성) → 경사는 칠 0% 사본에 depth↓(120)·altitude↑(60) + 레이어 불투명도로 약하게 |
| 큰 소재(2500px) 복사가 무거움 | 소재 문서에서 `image.imageSize`로 먼저 줄인 뒤 `layer.copyToDocument` (bring 대신 직접) |
| RGB 어긋남(글리치) 색 테두리 | `layer.setProps {channels:[false,true,true]}`(시안)·`[true,false,true]`(마젠타) — 텍스트 레이어에서도 되고 `mergeGroup` 뒤에도 유지 |
| '그 글꼴 없음'으로 단정 | 409개 설치 — 도장 HYPMokGak-Bold·HYGungSo-Bold·전주 완판본 각B, 둥근 NanumSquareRound·Cooper Black·Arial Rounded MT Bold. `pcraft.py ex type.fonts`는 3000자에서 잘리니 스크립트로 `families` 전체 확인 |
| path 도형에 구멍(창)이 안 뚫림 | 두 subpath를 주거나 감는 방향을 반대로 해도 합쳐짐 → 구멍 subpath에 `"op":"subtract"` (`path:{subpaths:[{knots:바깥}, {op:"subtract", knots:구멍}]}`) |
| `filter.render.differenceClouds` 결과가 비어 있음(bounds 0) | 빈 투명 레이어엔 차이 구름이 안 생김 → `edit.fill` 검정으로 먼저 채움 |
| 방사형 흐림(줌) 뒤 빛줄기가 회색으로 약함 | 흐림이 흰 픽셀을 평균내서 → `image.adjustments.levels {inWhite:120}`으로 다시 밝힌 뒤 약한 줌 흐림 한 번 더 |
| 자른 뒤 레이어를 옮겼더니 단면이 잘려 있음 | `image.crop`은 캔버스 밖 레이어 픽셀을 지움 → 위치를 다 잡은 뒤 마지막에 크롭 |
| 스크립트로 만든 타일·이미지를 앱이 못 엶 | 앱은 읽기 폴더 안만 엶(쓰기 폴더 X) → 소재 폴더에 `_tmp_*.png`로 쓰고 `edit.definePattern` 뒤 삭제 |
| 검은 바탕 소재(구름·불꽃·빛) 누끼 | 오리지 않는다 — 구름 하나씩 `image.crop`해 복사 → `blend:"Screen"`이면 검정이 사라지고 가장자리 솜털·그늘이 그대로 |
| `paint.burn`/`paint.dodge`가 너무 세거나 약함 | 세기는 `opacity`가 아니라 `exposure`(1~100) + `range` |
| `filter.render.lightingEffects` 결과가 거의 검정 / `texture:"alpha"`인데 요철이 없음 | 세기 스케일이 달라 원본 intensity 10은 너무 어두움 → 30~50. `texture`는 none·red·green·blue·alpha·luminance뿐이고 **alpha = 레이어 투명도**(알파 채널 'Alpha 1' 지정 불가) → 높이 맵은 맵 레이어에 `filter.stylize.emboss` + Overlay로 대신. 빛 여러 개는 `lights:[{kind:"spot|point",x,y,z,targetX,targetY,intensity,radius,color:[1,1,1]}]` |
| `filter.gallery.halftonePattern`이 흰 바탕에서 아무것도 안 생김 | 흰색은 점 0 → 먼저 `edit.fill #808080`(50% 회색) 후 필터 |
| `filter.gallery.stainedGlass`를 두 번 걸어도 셀이 똑같음 | seed 없음 → 두 번째 레이어를 `edit.transform {rotate:90}`(정사각) 해서 겹침 |
| `filter.distort.displace` 휨 크기 | 캔버스 크기에 비례(1241px 높이에서 세로 15 ≈ 80px) — 작은 원본 튜토리얼 값을 그대로 쓰면 같은 비율. 키우지 말 것 |
| 어두운 사진에 흰 빛(원뿔·광선)을 Soft Light로 올렸더니 거의 안 보임 | Soft Light는 어두운 곳을 못 밝힘 → Screen 30~45% + 같은 레이어 사본 Overlay 70% |
| 클리핑 묶음 `layer.mergeLayers`(Merge Down) 뒤 위 레이어 id가 사라짐 | 합친 레이어는 **아래 레이어의 id·이름**을 이어받음 → 그 id로 이어서 작업 |
| 긴 전선을 한 번에 내용 인식 채우기 → 하늘에 차양색 띠 | 여러 배경을 지나는 선택은 엉뚱한 곳을 샘플 → 띠 선택 ∩ `select.rect {mode:"intersect"}`로 영역마다, `edit.contentAwareFill {sampling:"custom", area:[그 영역], output:"current"}` (features/retouch_healing_clone.json) |
| 스팟 복구로 가는 선 지웠더니 블록 얼룩 | `type:"contentAware"` 짧은 획 여러 번이 원인 → `type:"proximityMatch"` + 촘촘한 점 한 획(size 16, spacing 25) |
| 힐링 브러시로 밝은 물체(별 표시) 지웠더니 유령 모양 | 힐링은 주변 밝기에 맞춰 섞기만 함 → 밝은/대비 큰 물체는 내용 인식 채우기, 구조선(차선·연석)은 복제 도장 같은 방향 offset |
| `layer.duplicate` 결과로 setProps가 실패 | 반환값이 숫자가 아니라 `{"layer": id}` → `["layer"]`로 꺼냄 (features 실습 2026-11-25) |
| `edit.transform`에 x,y를 줬는데 제자리에서 크기만 바뀜 | x,y 인자 없음 → `quad`(네 모서리 목표) 또는 `dx/dy`. `rect`는 레이어의 '현재' 경계 |
| 벡터 마스크 씌운 사진을 옮기니 사진이 사라짐 | 벡터 마스크는 연결(linked)돼 함께 변형됨 → 사진 위치·크기를 먼저, 마스크는 나중 |
| 칠 레이어 마스크에 `image.applyImage` 거부 | 'needs a pixel layer' → `layer.new.layer`+검정 채우기+`layerMask.hideAll`→`channel.target {channel:"mask"}`→소재 영역 선택→applyImage |
| `layer.moveTo` invalid parameters | `target` 필수: `{layer, target:기준 id, position:"below"}` |
| `app.save` 'alternate separators are not allowed' | 경로 구분자는 `/`만 |
| `file.automate.batch` 데스크톱 거부 | 경로 명령 → 파이썬 루프: `app.open` → `actions.play {action}` → `app.save` (6장 1초) |
| 내용 인식 비율 후 한쪽에 빈칸 | `image.canvasSize {anchor:"center"}`면 레이어가 가운데라 한쪽으로만 늘어남 → `anchor:"left"` |
| 퍼펫으로 팔을 드니 다리·몸까지 끌려감/막처럼 늘어남 | 메시는 불투명 영역 한 장 → 큰 동작은 팔을 별도 레이어로 분리 후 변형, 원래 자리는 리터칭 |
| HDR 토닝 후 레이어가 다 합쳐짐 | 병합 명령 → 같은 사진을 새 문서로 열어 적용 → `layer.copyToDocument`로 가져와 불투명도 30~40% |
| 보도블록·타일 얼룩을 패치/내용 인식으로 지웠더니 줄눈이 계단처럼 어긋남 | 원근 격자(줄눈이 한 점으로 모임)는 가로 이동으로 못 맞춤 → `filter.vanishingPoint` 평면(줄눈에 맞춘 네 모서리) + clone 한 획, 원본은 평면 안·블록 정수 칸 거리 (견본 96) |
| `filter.vanishingPoint` clone이 dabs 0 | 복제 원본이 평면 밖 → 평면을 넓힘. 점은 5~7px 간격으로 촘촘히 |
| 소실점 복제 뒤 옅은 가로줄 / 세로 줄눈 어긋남 | 줄눈은 수평이 아님(밝기 단면으로 재면 오른쪽 +4px) → 평면 윗변·아랫변도 기울여 잡기. `source`는 `points` **첫 점**과 짝 → 첫 점을 "정수 칸 거리"가 맞는 높이에 (견본 96, 11-26) |
| `image.applyImage`를 마스크에 했는데 효과가 약하거나 레이어에 사진이 찍힘 | 이 빌드는 `channel.target {channel:"mask"}`·선택 영역을 무시하고 **레이어 픽셀**에 씀 → 그림자 살리기는 흰 레이어에 applyImage(원본) → desaturate → levels(inBlack 90·inWhite 200) → Multiply (견본 90, 11-26) |
| `actions.conditional`을 기록했더니 조건이 사라짐 | 기록 중 실행하면 그 순간 결과(`actions.play "가로형"`)만 기록 → 빈 액션에 `actions.insert {id:"actions.conditional", params:{if:"portrait", then, else}}` (견본 79, 11-26) |
| 재실행 때 `actions.record` 'already exists' | 액션은 앱을 다시 켜도 남음 → 먼저 `actions.delete {action}` |
| 워터마크가 사진 크기마다 다른 자리에 | 좌표 대신 `layer.align.rightEdges`/`bottomEdges {to:"canvas"}` + `layer.translate {dx:-20, dy:-20}` (견본 79) |
| 힐링 브러시가 샘플 자리의 물건까지 복제 | aligned offset 자리의 꽁초가 그대로 옮겨짐 → 샘플 자리를 먼저 스팟 복구(아래 레이어), 힐링은 `sampleLayer:"currentAndBelow"` (견본 70) |
| 복제 도장으로 얼룩 위 물건 지웠더니 밝은 사각형 | 깨끗한 곳 → 젖은 얼룩 위로 옮김 = 톤 불일치 → 작은 스팟 복구(size 14, proximityMatch, 6px 짧은 획 여러 번) (견본 69) |
| 색상 일치로 컵이 회색·어둡게 | `neutralize` 켜면 장면 색까지 뺌 → 끄고 luminance 160·intensity 130·fade 30 (견본 89) |
| 흰 바닥 소재를 `removeBackground` → 바닥 조각이 따라옴 | 그림자를 피사체로 봄 → 소재 모양(타원 등) 선택 반전 + 마스크에 검정 채우기 후 `layerMask.apply` (견본 90) |
| 흰 배경 사람의 남색·검정 옷이 `removeBackground`로 사라짐 (머리·손만 남음) | 흰 배경이면 PIL로 **가장자리에서 흰색 flood fill** → 알파 PNG(`*_누끼.png`)를 만들어 `bring(cutout=False)` (2026-11-27 무료포토샵 썸네일) |
| 초록 화면(크로마) 폰에 사진 끼울 때 테두리에 초록 줄 | 초록 픽셀 행·열 끝을 numpy로 재서 네 모서리 직선 교점을 구하고, `quad`를 바깥으로 3~5px 넓힘 |

## 11. 헤드리스(창 없음)·템플릿

```python
from pcraft import Headless
with Headless([IN, ICONS], OUT) as h:            # 읽기 루트 여러 개(절대경로), 쓰기 1개
    h.new(1500, 1000, background="white")
    ph = h.place(IN + "/사진.png", scale=59.34, center=[790, 503], name="인물")   # 스마트 오브젝트로 넣기 ✅(데스크톱은 ⛔)
    h.text(...); h.shape(...)                     # App과 같은 메서드
    h.save("template.psd")
# 채우기
h.open(TPL_DIR + "/template.psd"); ids = h.layers()
h.ex("type.edit", {"layer": ids["제목"], "text": "새 제목"})   # 스타일 유지하고 글자만
h.replace("인물", "/abs/새사진.png")                          # 스마트 오브젝트 교체(위치·효과 유지)
h.save("out.png"); h.close()
```
- 스마트 오브젝트 교체는 **원래 픽셀 크기 유지** → 크기가 다른 사진은 칸을 못 채움. 같은 크기로 미리 맞춘다(fill.py가 자동).
- layer bounds 형식: `document.inspect`는 `[x, y, w, h]`, `type.create`/`setStyle` 결과는 `[x0, y0, x1, y1]`.
- 헤드리스 `doc.save` JPG `quality`는 1~100, 데스크톱 `app.save`는 0~12.

## 작은·카톡 압축 사진 업스케일 (Real-ESRGAN)

받은 사진이 결과 크기보다 작거나 압축 자국이 보이면 **넣기 전에** 업스케일한다 (RTX 3060, 1장 약 13초).
```bash
# 설치: ~/.cache/realesrgan/ (xinntao/Real-ESRGAN v0.2.5.0 ncnn-vulkan windows zip). 한글 경로는 피해서 스크래치에 복사 후 실행
~/.cache/realesrgan/realesrgan-ncnn-vulkan.exe -i in.jpg -o out.png -n realesrgan-x4plus     # 4배
# → PIL로 2배 크기로 줄여(Lanczos) 소재 폴더에 `소재_XXX_업스케일.jpg`(quality 97, subsampling 0)
```
- 반복 무늬·경계(LED 점, 격자, 테두리)가 또렷해짐. 나뭇결 같은 미세 질감은 약간 매끈해짐. 작은 글씨·얼굴은 결과를 꼭 확인.
- 블로그용 결과는 **PNG**(글자 테두리 깨끗) + JPG(GUI quality 12 = 최고)로 저장.
