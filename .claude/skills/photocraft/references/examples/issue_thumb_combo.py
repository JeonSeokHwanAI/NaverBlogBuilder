"""이슈형 정보 썸네일 조합(견본 #68) — 예: 휠베어링 고장 증상과 교체 비용 (1920x1080, 창 띄움).
usage: python -X utf8 issue_thumb_combo.py <소재 폴더> <결과 폴더>
#53 집중선 · #19 스포트라이트 · #37 원형 프레임 · #8 여러 겹 테두리 · #26 찢긴 띠 · #38 말풍선 · #23 형광펜
"""
import sys, time, math, random
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))))  # 프로젝트 루트 (어느 PC·OS 든)
PJ = lambda s: os.path.join(ROOT, *s.strip("\\").split("\\"))  # 루트 + 「\a\b」 → OS 에 맞는 경로
sys.path.insert(0, PJ(r"\.claude\skills\photocraft\scripts"))
sys.path.insert(0, PJ(r"\.claude\skills\photocraft\references\examples"))
from pcraft import App
from bubble_path import bubble_path

IN, OUT = sys.argv[1], sys.argv[2]          # 소재 폴더(소재_01 배경·02 주인공 흰배경·03 확대컷·아이콘_소음.png), 결과 폴더
BG_SCALE, HUB_SCALE, INSET_SCALE = 215, 43, 48   # 소재 크기(1024x572 / 2048² / 1024²)에 맞춘 배율 — 소재가 바뀌면 조정
INSET_PT = (650, 480)                            # 확대컷에서 원 가운데로 올 점(원본 px)
W, H = 1920, 1080
RED, YEL, INK, F = "#E3161B", "#FFE21A", "#111111", "Pretendard"
HX, HY = 1430, 610           # 휠베어링 가운데 = 집중선·뒷광 중심
P = lambda: time.sleep(0.5)
random.seed(2405)

app = App.launch(IN, OUT, force=True)
app.ex("file.new", {"width": W, "height": H, "background": "black"}); P()


def bd(i):
    for l in app.inspect()["layers"]:
        if l["id"] == i:
            return l["bounds"]


def fit(lid, scale, cx=None, cy=None, left=None, top=None):
    b = bd(lid)
    app.ex("edit.transform", {"layer": lid, "rect": [b[0], b[1], b[0] + b[2], b[1] + b[3]], "scaleX": scale, "scaleY": scale})
    b = bd(lid)
    dx = (cx - (b[0] + b[2] / 2)) if cx is not None else (left - b[0])
    dy = (cy - (b[1] + b[3] / 2)) if cy is not None else (top - b[1])
    app.ex("edit.transform", {"layer": lid, "dx": dx, "dy": dy}); P()


def multistroke(lid, strokes, shadow_d=14):
    """#8: 작은 테두리부터 add로 쌓고, 마지막 테두리 폭과 같은 size + spread 100 딱딱한 그림자."""
    app.select(lid)
    for i, (sz, col) in enumerate(strokes):
        app.ex("layer.layerStyle.stroke", dict({"size": sz, "position": "outside", "color": col}, **({"add": True} if i else {})))
    app.ex("layer.layerStyle.dropShadow", {"blend": "normal", "color": "#000000", "opacity": 100, "angle": 135,
                                           "distance": shadow_d, "spread": 100, "size": strokes[-1][0], "add": True}); P()


# ── 1) 배경: 정비소, 어둡게 (별 표시는 80%로 키워 밖으로)
bg = app.bring(IN + "/소재_01.jpg", "배경 정비소"); fit(bg, BG_SCALE, left=0, top=-60)
dk = app.shape("rect", [0, 0, W, H], fill="#000000", name="어둡게"); app.props(dk, opacity=0.45); P()

# ── 2) #53 집중선 (따로 만든 뒤 복사, 반전해서 흰 선 → Screen)
app.ex("file.new", {"width": 1000, "height": 1000, "background": "black", "name": "집중선"})
app.ex("filter.noise.addNoise", {"amount": 400, "distribution": "gaussian", "monochromatic": True, "seed": 7})
app.ex("image.crop", {"x": 0, "y": 480, "width": 1000, "height": 35})
app.ex("image.imageSize", {"width": 1000, "height": 1000})
app.ex("filter.distort.polarCoordinates", {"mode": "rectangularToPolar"})
app.ex("paint.gradient", {"from": [500, 500], "to": [500, 230], "style": "radial", "stops": [[0, "#FFFFFF"], [1, "#FFFFFF"]], "transparency": [[0, 100], [1, 0]]})
app.ex("filter.blur.radialBlur", {"amount": 100, "method": "zoom", "quality": "good", "centerX": 0.5, "centerY": 0.5})
app.ex("image.adjustments.threshold", {"level": 96})
app.ex("filter.blur.radialBlur", {"amount": 30, "method": "zoom", "quality": "good"})
app.ex("image.adjustments.invert"); P()
sl = app.inspect()["activeLayer"]
sl = app.ex("layer.copyToDocument", {"document": 0, "source": 1, "layers": [sl], "name": "집중선"})["layers"][0]
app.ex("file.closeOthers", {"document": 0}); app.ex("document.activate", {"document": 0}, soft=True)
fit(sl, 320, cx=HX, cy=HY)   # 3200px — 왼쪽 끝까지 덮게
app.props(sl, blend="Screen", opacity=0.18); P()

# ── 3) #19 스포트라이트: 뒷광(큰 소프트 점, 두 번) + 접지 그림자
glow = app.ex("layer.new.layer", {"name": "뒷광"})
glow = app.inspect()["activeLayer"]
for c, s, o in [("#FF5A1F", 1100, 0.55), ("#FFB347", 600, 0.6)]:
    app.ex("paint.stroke", {"points": [[HX, HY]], "size": s, "hardness": 0, "opacity": o, "color": c})
app.props(glow, blend="Screen"); P()
app.ex("layer.new.layer", {"name": "접지 그림자"}); sh = app.inspect()["activeLayer"]
app.ex("paint.stroke", {"points": [[HX - 200, 990], [HX + 200, 990]], "size": 120, "hardness": 0, "opacity": 0.85, "color": "#000000"}); P()

# ── 4) 휠베어링 (누끼)
hub = app.bring(IN + "/소재_02.jpg", "휠베어링", cutout=True)
fit(hub, HUB_SCALE, cx=HX, cy=HY)
app.select(hub); app.ex("layer.layerStyle.outerGlow", {"color": "#FF8A3D", "opacity": 45, "size": 40}, soft=True); P()

# ── 5) #37 원형 프레임: 정원 틀 + 사진 클리핑, 테두리는 틀에
CX, CY, R = 1690, 210, 170
fr = app.shape("ellipse", [CX - R, CY - R, 2 * R, 2 * R], fill="#333333", name="원형틀")
tire = app.bring(IN + "/소재_03.jpg", "타이어 확대")
b = bd(tire)
app.ex("edit.transform", {"layer": tire, "rect": [b[0], b[1], b[0] + b[2], b[1] + b[3]], "scaleX": INSET_SCALE, "scaleY": INSET_SCALE})
b = bd(tire)
app.ex("edit.transform", {"layer": tire, "dx": CX - (b[0] + INSET_PT[0] * INSET_SCALE / 100), "dy": CY - (b[1] + INSET_PT[1] * INSET_SCALE / 100)})
app.ex("layer.moveTo", {"layer": tire, "target": fr, "position": "above"})
app.ex("layer.createClippingMask", {"layer": tire})
app.select(fr)
app.ex("layer.layerStyle.stroke", {"size": 10, "position": "outside", "color": RED})
app.ex("layer.layerStyle.stroke", {"size": 20, "position": "outside", "color": "#FFFFFF", "add": True})
app.ex("layer.layerStyle.dropShadow", {"color": "#000000", "opacity": 60, "distance": 10, "size": 24, "add": True}); P()
app.select(tire)   # #37 주의: 클리핑 묶음의 맨 위(사진)를 선택해야 다음 레이어가 묶음 밖에 생김
noise = app.bring(IN + "/아이콘_소음.png", "소음 번개"); fit(noise, 72, cx=1440, cy=230)

# ── 6) 느낌표 (#8 두 겹)
ex = app.text(1170, 430, "!!", 180, RED, font=F, weight=900, name="느낌표")
multistroke(ex, [(8, "#FFFFFF"), (14, INK)], shadow_d=8)
b = bd(ex); app.ex("edit.transform", {"layer": ex, "rect": [b[0], b[1], b[0] + b[2], b[1] + b[3]], "rotate": 12}); P()


# ── 7) #26 찢긴 빨간 띠
def torn(x0, y0, x1, y1, end=40, edge=9, tilt=0, band=(5, 10)):
    pts, side, h, w = [], [], y1 - y0, x1 - x0
    ty = lambda x: -tilt * (x - x0) / w
    def wob(t, a, ph):
        return a * (0.55 * math.sin(5 * t + ph) + 0.3 * math.sin(13 * t + 2 * ph)) + random.uniform(-a * 0.45, a * 0.45)
    x = x0
    while x < x1:
        pts.append([x, y0 + ty(x) + wob((x - x0) / w, edge, 0.3)]); side.append((0, -1)); x += random.uniform(9, 20)
    y = y0
    while y < y1:
        pts.append([x1 + wob((y - y0) / h, end, 1.1), y + ty(x1)]); side.append((1, 0)); y += random.uniform(4, 10)
    x = x1
    while x > x0:
        pts.append([x, y1 + ty(x) + wob((x - x0) / w, edge, 2.0)]); side.append((0, 1)); x -= random.uniform(9, 20)
    y = y1
    while y > y0:
        pts.append([x0 - wob((y - y0) / h, end, 2.7), y]); side.append((-1, 0)); y -= random.uniform(4, 10)
    fib = [[p[0] + s[0] * random.uniform(*band), p[1] + s[1] * random.uniform(*band)] for p, s in zip(pts, side)]
    mk = lambda k: {"subpaths": [{"closed": True, "knots": k}]}
    return mk(pts), mk(fib)


X0 = 80
paper, fib = torn(X0, 86, X0 + 800, 206, end=34, edge=8, tilt=-14)
f = app.shape("path", [0, 0, W, H], fill="#F4EFE6", name="빨간 띠 섬유", path=fib)
app.select(f); app.ex("layer.layerStyle.dropShadow", {"color": "#000000", "opacity": 55, "angle": 120, "distance": 6, "size": 10})
app.shape("path", [0, 0, W, H], fill=RED, name="빨간 띠", path=paper); P()
t0 = app.text(X0 + 400, 176, "자동차 휠베어링", 100, "#FFFFFF", font=F, weight=900, align="center", tracking=-30, name="띠 글자")
app.ex("type.setStyle", {"layer": t0, "range": [4, 8], "color": YEL})
b = bd(t0); app.ex("edit.transform", {"layer": t0, "rect": [b[0], b[1], b[0] + b[2], b[1] + b[3]], "rotate": 1}); P()

# ── 8) #8 큰 제목 (여러 겹 테두리 + 딱딱한 그림자)
t1 = app.text(X0 - 6, 440, "고장 증상과", 205, "#FFFFFF", font=F, weight=900, tracking=-20, name="제목1")
app.ex("type.setStyle", {"layer": t1, "range": [5, 6], "size": 150})
multistroke(t1, [(12, INK), (24, RED), (30, INK)])
t2 = app.text(X0 - 6, 690, "교체 비용", 230, YEL, font=F, weight=900, tracking=0, name="제목2")
multistroke(t2, [(13, INK), (26, "#FFFFFF"), (33, INK)])

# ── 9) #38 말풍선 (꼬리 → 휠베어링) + #23 형광펜
BX, BY, RX, RY = 560, 885, 470, 145
bub = app.shape("path", [0, 0, W, H], fill="#FFFFFF", name="말풍선", path={"subpaths": [{"closed": True,
      "knots": bubble_path(BX, BY, RX, RY, tail=[[BX + RX - 20, BY - 60], [BX + RX + 150, BY - 130], [BX + RX - 60, BY - 105]])}]})
app.select(bub)
app.ex("layer.layerStyle.stroke", {"size": 6, "position": "outside", "color": INK})
app.ex("layer.layerStyle.dropShadow", {"blend": "normal", "color": "#000000", "opacity": 100, "angle": 135, "distance": 10, "spread": 100, "size": 6, "add": True}); P()
app.text(BX, BY - 18, "주행 중 웅웅거리는 소리,", 72, INK, font=F, weight=800, align="center", tracking=-30, name="말풍선 글자1"); P()
t4 = app.text(BX, BY + 88, "원인은?", 92, RED, font=F, weight=900, align="center", tracking=-30, name="말풍선 글자2")
b = bd(t4)
hl = app.shape("rect", [b[0] - 14, b[1] + b[3] * 0.45, b[2] + 28, b[3] * 0.55], fill=YEL, name="형광펜")
app.ex("layer.moveTo", {"layer": hl, "target": t4, "position": "below"})
app.ex("edit.transform", {"layer": hl, "rotate": -1.5}); app.props(hl, blend="Multiply"); P()

app.save_all("이슈썸네일", exts=("png", "jpg"))
print("ok")
