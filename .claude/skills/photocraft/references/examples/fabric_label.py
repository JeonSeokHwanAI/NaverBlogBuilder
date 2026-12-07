"""예시: 바느질 천 이름표 + 하트 (2:1, 1400x700)
원본 튜토리얼: 김c 「포토샵 기초 배우기 강좌 _ 예제6) 레이어스타일 활용 1편·2편」
  https://blog.naver.com/jhk8967/221260377795 · https://blog.naver.com/jhk8967/221261036825
튜토리얼 설정값(900px 캔버스 기준)을 기준으로 px은 약 2배. 참고 결과물과 맞추려고 조정한 값: 라벨 획 8px 주황(지우개 가장자리 느낌),
바느질 베벨 깊이 60·그림자 35%(튜토리얼의 광택 등고선 대신), 글자 Difference 28%(패턴이 밝아서). 하트는 '구글 이미지' 대신 도형+효과.

1편 라벨: 둥근 사각형 + [획 1px 바깥 / 색상 오버레이 #C8862A 72% / 패턴 오버레이 삼베 100% / 그림자 Multiply 32% 56° 거리20 크기18 노이즈30]
         → 래스터화 후 지우개로 가장자리 깎기  (여기선 '깎인 윤곽선'을 path로 생성)
2편 바느질: 채우기 없는 둥근 사각형, 5px 점선 + [베벨 Inner/Chisel Hard 깊이1 크기3 부드럽게3 76° 고도5 / 그림자 Normal 4% 거리4 스프레드36 노이즈14]
   글자: 검정 + [패턴 오버레이 같은 삼베 Difference 61% 크기35%]  → 천에 찍힌 느낌
   하트: 커스텀 셰이프 하트 + [외부 광채 Screen #F7C9C9 68% Softer 스프레드7 크기18 범위52] (+ 광택 하트 이미지)

실행: python -X utf8 .claude/skills/photocraft/references/examples/fabric_label.py ["문구"] [--force]
  삼베 패턴: references/patterns/burlap.png (없으면 scripts/make_burlap.py로 생성) → 앱 패턴 라이브러리에 '삼베'로 등록
"""
import math, os, random, sys, time
ROOT = os.getcwd()
SK = os.path.join(ROOT, ".claude/skills/photocraft/scripts")
sys.path.insert(0, SK)
from pcraft import App

args = [x for x in sys.argv[1:] if not x.startswith("--")]
FORCE = "--force" in sys.argv
TEXT = args[0] if args else "NaverBlog"
PAT = os.path.join(ROOT, ".claude/skills/photocraft/references/patterns")
OUT = os.path.abspath("docs/30.output/31.posts/images/20261124_천이름표")
STEM = os.environ.get("STEM", "천이름표_하트")
W, H = 1400, 700
LX, LY, LW, LH, LR = 133, 186, 1102, 334, 36      # 라벨 상자 (참고 이미지 비율)
K = 2                                             # 튜토리얼 px → 이 캔버스 px
t0 = time.time()


def rough_outline(x, y, w, h, r, step=9, seed=11):
    """지우개로 깎은 듯한 둥근 사각형 윤곽: 둘레를 따라 점을 찍고 안쪽으로 불규칙하게 깎는다."""
    rnd = random.Random(seed)
    pts = []
    # 둥근 사각형 둘레를 (점, 바깥 방향 법선)으로 샘플링
    segs = [((x + r, y), (x + w - r, y), (0, -1)), ((x + w, y + r), (x + w, y + h - r), (1, 0)),
            ((x + w - r, y + h), (x + r, y + h), (0, 1)), ((x, y + h - r), (x, y + r), (-1, 0))]
    corners = [(x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)]
    for i, ((ax, ay), (bx, by), n) in enumerate(segs):
        L = math.hypot(bx - ax, by - ay); k = max(1, int(L / step))
        for j in range(k):
            t = j / k; pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, n))
        cx, cy, a0 = corners[i]
        k = max(2, int(r * math.pi / 2 / step))
        for j in range(k):
            a = math.radians(a0 + 90 * j / k)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), (math.cos(a), math.sin(a))))
    out, chip = [], 0
    drift = 0.0
    for px, py, (nx, ny) in pts:
        drift = max(0.0, min(8.0, drift + rnd.uniform(-1.3, 1.3)))   # 완만한 깎임
        if chip <= 0 and rnd.random() < 0.05:
            chip = rnd.randint(2, 4); depth = rnd.uniform(4, 10)          # 군데군데 크게 깎임
        d = drift + (depth if chip > 0 else 0) + rnd.uniform(0, 1.5)
        chip -= 1
        out.append([round(px - nx * d, 1), round(py - ny * d, 1)])
    return out


app = App.launch(PAT, OUT, force=FORCE)   # 열린 문서가 있으면 멈춤 — 사용자 확인 후에만 --force

# 0) 삼베 패턴 등록 (burlap.png를 다시 만들었을 수 있으니 매번 새로)
for p in app.ex("pattern.list"):
    if p["name"] == "삼베":
        app.ex("pattern.delete", {"pattern": p["id"]})
app.open("burlap.png")
app.ex("edit.definePattern", {"name": "삼베"})
app.ex("file.new", {"width": W, "height": H, "background": "white"})
app.ex("file.closeOthers", {"document": 1})
if False:
    app.ex("edit.definePattern", {"name": "삼베"})
    app.ex("file.new", {"width": W, "height": H, "background": "white"})
    app.ex("file.closeOthers", {"document": 1})

# 1) 배경: 가운데서 퍼지는 원형 그라데이션
bg = app.ex("layer.newFillLayer.gradient", {"style": "radial", "stops": [[0, "#F2FFF2"], [0.45, "#AFF8AE"], [1, "#5DF05F"]],
                                            "angle": 90, "scale": 125})["layer"]
app.props(bg, name="배경")

# 2) 라벨 (1편): 깎인 윤곽 도형 + 레이어 스타일 4종
lab = app.shape("path", [0, 0, W, H], fill="#C8862A", name="천 라벨",
                path={"subpaths": [{"closed": True, "knots": rough_outline(LX, LY, LW, LH, LR)}]})
app.select(lab)
app.ex("layer.layerStyle.stroke", {"size": 8, "position": "outside", "color": "#D4862A"})
app.ex("layer.layerStyle.patternOverlay", {"pattern": "삼베", "opacity": 100, "blend": "normal", "scale": 100, "add": True})
app.ex("layer.layerStyle.colorOverlay", {"color": "#C8862A", "opacity": 72, "blend": "normal", "add": True})
app.ex("layer.layerStyle.dropShadow", {"color": "#000000", "blend": "multiply", "opacity": 32, "angle": 56,
                                       "distance": 20 * K, "spread": 0, "size": 18 * K, "noise": 30, "add": True})

# 3) 바느질 (2편): 채우기 없는 둥근 사각형, 5px 점선 + 베벨 + 옅은 그림자
IN_ = 24 * K
st = app.ex("shape.create", {"kind": "roundedRect", "rect": [LX + IN_, LY + IN_, LW - 2 * IN_, LH - 2 * IN_],
                             "radii": 20 * K, "fill": None, "name": "바느질",
                             "stroke": {"width": 8, "color": "#F3E4C6", "align": "center", "cap": "round",
                                        "dashes": [4.4, 3.2]}})
st = st.get("layer") if isinstance(st, dict) else st
app.select(st)
app.ex("layer.layerStyle.bevelEmboss", {"style": "inner", "technique": "chiselHard", "depth": 60, "direction": "up",
                                        "size": 3, "soften": 3, "angle": 76, "altitude": 30})
app.ex("layer.layerStyle.dropShadow", {"color": "#000000", "blend": "normal", "opacity": 35, "angle": 76,
                                       "distance": 3, "spread": 36, "size": 2, "noise": 14, "add": True})

# 4) 글자 (2편): 검정 + 같은 삼베 패턴 Difference 61% 35%
tx = app.text(W // 2 - 10, LY + LH // 2 + 44, TEXT, 96, "#000000", font="NanumSquare Neo", weight=800,
              align="center", name="글자", tracking=230)
app.select(tx)
app.ex("layer.layerStyle.patternOverlay", {"pattern": "삼베", "opacity": 28, "blend": "difference", "scale": 35})

# 5) 하트 (2편): 커스텀 셰이프 하트 + 분홍 외부 광채  (+ 튜토리얼의 '광택 하트 이미지' 대신 그라데이션·베벨·광택)
HX, HY, HW, HH = 917, 92, 248, 236
ht = app.ex("shape.presets.place", {"preset": "Heart", "rect": [HX, HY, HW, HH], "keepAspect": False, "name": "하트",
                                    "fill": {"gradient": {"stops": [[0, "#FF5B5B"], [0.55, "#F21212"], [1, "#B80000"]],
                                                          "style": "radial", "angle": 90, "scale": 115}}})
ht = ht.get("layer") if isinstance(ht, dict) else ht
app.ex("edit.transform", {"layer": ht, "rotate": 10})
app.select(ht)
app.ex("layer.layerStyle.outerGlow", {"color": "#F7C9C9", "opacity": 68, "blend": "screen", "technique": "softer",
                                      "spread": 7, "size": 18 * K, "range": 52})
app.ex("layer.layerStyle.bevelEmboss", {"style": "inner", "technique": "smooth", "size": 26, "soften": 14, "depth": 90,
                                        "angle": 120, "altitude": 45, "add": True})
# 광택: 오른쪽 볼록한 부분 위의 흰 띠(위→아래 투명), 하트에 클리핑
hl = app.shape("ellipse", [HX + 118, HY + 22, 120, 70], name="하트 광택",
               fill={"gradient": {"stops": [[0, "#FFFFFF"], [1, "#FFFFFF"]], "opacityStops": [[0, 0.85], [1, 0]], "angle": -90}})
app.ex("edit.transform", {"layer": hl, "rotate": 28})
app.props(hl, clipped=True)

app.save_all(STEM)
print(app.preview())
print(f"{time.time() - t0:.1f}s")
