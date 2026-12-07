"""휠베어링 고장 썸네일 — 토픽별 #2405 구도, 1920x1080, PhotoCraft 창 띄움."""
import sys, time
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))))  # 프로젝트 루트 (어느 PC·OS 든)
PJ = lambda s: os.path.join(ROOT, *s.strip("\\").split("\\"))  # 루트 + 「\a\b」 → OS 에 맞는 경로
sys.path.insert(0, PJ(r"\.claude\skills\photocraft\scripts"))
from pcraft import App

IN = PJ(r"\docs\10.input\images\20261124_휠베어링")
OUT = PJ(r"\docs\30.output\31.posts\images\20261124_휠베어링")
W, H = 1920, 1080
RED, YEL, F = "#E3161B", "#FFE21A", "Pretendard"
P = lambda: time.sleep(0.6)

app = App.launch(IN, OUT, force=True)
app.ex("file.new", {"width": W, "height": H, "background": "black"}); P()


def bd(i):
    for l in app.inspect()["layers"]:
        if l["id"] == i:
            return l["bounds"]


def fit(lid, scale, cx=None, cy=None, left=None, top=None):
    """배율 → 가운데(cx,cy) 또는 왼위(left,top)로 이동."""
    b = bd(lid)
    app.ex("edit.transform", {"layer": lid, "rect": [b[0], b[1], b[0] + b[2], b[1] + b[3]], "scaleX": scale, "scaleY": scale})
    b = bd(lid)
    dx = (cx - (b[0] + b[2] / 2)) if cx is not None else (left - b[0])
    dy = (cy - (b[1] + b[3] / 2)) if cy is not None else (top - b[1])
    app.ex("edit.transform", {"layer": lid, "dx": dx, "dy": dy}); P()


def fx(lid, stroke=None, shadow=True):
    app.select(lid)
    if stroke:
        app.ex("layer.layerStyle.stroke", {"size": stroke[0], "color": stroke[1], "position": "outside"})
    if shadow:
        app.ex("layer.layerStyle.dropShadow", {"color": "#000000", "opacity": 70, "angle": 120, "distance": 8,
                                               "size": (stroke[0] if stroke else 0) + 14, "spread": 30})
    P()


# 1) 배경 — 정비소(2752x1536 → 70.4%), 살짝 어둡게 + 왼쪽 더 어둡게
bg = app.bring(IN + "/소재_01.jpg", "배경 정비소"); fit(bg, 80, left=0, top=-60)   # 80%: 2202x1229 — 오른쪽 아래 별 표시는 캔버스 밖
app.shape("rect", [0, 0, W, H], fill="#000000", name="전체 어둡게");
app.props(app.inspect()["activeLayer"], opacity=0.25)
app.shape("rect", [0, 0, W, H], name="왼쪽 어둡게", fill={"gradient": {"stops": [[0, "#000000"], [1, "#000000"]],
          "opacityStops": [[0, 0.55], [0.5, 0.25], [0.75, 0]], "angle": 0}}); P()

# 2) 휠베어링 — 배경 제거, 오른쪽 아래 크게(제미나이 별 자리 덮음)
hub = app.bring(IN + "/소재_02.jpg", "휠베어링", cutout=True)
fit(hub, 82, cx=1460, cy=700)
app.select(hub); app.ex("layer.layerStyle.dropShadow", {"color": "#000000", "opacity": 75, "angle": 120, "distance": 22, "size": 40}); P()

# 3) 타이어 원형 확대 — 오른쪽 위, 흰 테두리
tire = app.bring(IN + "/소재_03.jpg", "타이어 확대")
CX, CY, R = 1680, 205, 185
b = bd(tire)
app.ex("edit.transform", {"layer": tire, "rect": [b[0], b[1], b[0] + b[2], b[1] + b[3]], "scaleX": 26, "scaleY": 26})
b = bd(tire)   # 타이어 가운데(원본 1230,820)를 원 가운데로
app.ex("edit.transform", {"layer": tire, "dx": CX - (b[0] + 1230 * .26), "dy": CY - (b[1] + 820 * .26)})
app.ex("select.rect", {"x": CX - R, "y": CY - R, "width": 2 * R, "height": 2 * R, "ellipse": True})
app.ex("layer.layerMask.revealSelection", {"layer": tire}); app.ex("select.deselect", soft=True)
fx(tire, stroke=(8, "#FFFFFF")); P()
noise = app.bring(IN + "/아이콘_소음.png", "소음 번개"); fit(noise, 70, cx=1440, cy=250)

# 4) 빨간 느낌표
ex = app.text(1250, 400, "!!", 170, RED, font=F, weight=900, name="느낌표")
fx(ex, stroke=(7, "#FFFFFF"))
b = bd(ex); app.ex("edit.transform", {"layer": ex, "rect": [b[0], b[1], b[0] + b[2], b[1] + b[3]], "rotate": 12}); P()

# 5) 글자
import math, random
random.seed(2405)


def torn(x0, y0, x1, y1, end=40, edge=9, tilt=0, band=(5, 10)):
    """견본 #26 찢어진 종이: 찢는 선 = 큰 굴곡(sin 2개) + 잔 굴곡(랜덤), 투박하게.
    반환 (종이 모양, 섬유 띠 모양) — 섬유 띠는 같은 선을 바깥으로 band px(랜덤) 밀어낸 것(#26 '선택 확대 5px → 흰 띠')."""
    pts, side, h, w = [], [], y1 - y0, x1 - x0
    ty = lambda x: -tilt * (x - x0) / w
    def wob(t, a, ph):   # 큰 굴곡 + 잔 굴곡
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


def torn_piece(rect, color, fiber, name, **kw):
    paper, fib = torn(*rect, **kw)
    f = app.shape("path", [0, 0, W, H], fill=fiber, name=name + " 섬유", path=fib)      # 아래: 찢긴 섬유 띠
    app.select(f); app.ex("layer.layerStyle.dropShadow", {"color": "#000000", "opacity": 55, "angle": 120, "distance": 6, "size": 10})
    app.shape("path", [0, 0, W, H], fill=color, name=name, path=paper); P()
    return f


X0 = 80
torn_piece([X0, 98, X0 + 830, 230], RED, "#F4EFE6", "빨간 띠", end=34, edge=8, tilt=12)
t0 = app.text(X0 + 410, 196, "자동차 휠베어링", 104, "#FFFFFF", font=F, weight=900, align="center", tracking=-30, name="띠 글자")
app.ex("type.setStyle", {"layer": t0, "range": [4, 8], "color": YEL}); P()

t1 = app.text(X0 - 6, 470, "고장 증상과", 210, "#FFFFFF", font=F, weight=900, tracking=-50, name="제목1")
app.ex("type.setStyle", {"layer": t1, "range": [5, 6], "size": 160}); fx(t1, stroke=(14, "#111111"))
t2 = app.text(X0 - 6, 720, "교체 비용", 230, YEL, font=F, weight=900, tracking=-50, name="제목2")
fx(t2, stroke=(15, "#111111"))

torn_piece([X0, 790, X0 + 1040, 1020], "#FFFFFF", "#D8D2C6", "흰 상자", end=42, edge=10)
app.text(X0 + 520, 885, "주행 중 웅웅거리는 소리,", 76, "#111111", font=F, weight=800, align="center", tracking=-30, name="상자 글자1"); P()
app.text(X0 + 520, 990, "원인은?", 92, RED, font=F, weight=900, align="center", tracking=-30, name="상자 글자2"); P()

app.save_all("휠베어링_썸네일", exts=("png", "jpg", "psd"))
print("ok")
