"""예시: '2027 재수 결정' 썸네일 (3:2, 1500x1000) — 정보형 카드 레이아웃.
구도: 왼쪽 위 큰 제목 → 알약 부제+불꽃선 → 2x2 카드(아이콘+이름) / 오른쪽 인물 사진 / 모서리 도형.
그래픽은 전부 shape.create 벡터(수정 가능), 아이콘만 SVG→PNG.
실행: python -X utf8 .claude/skills/photocraft/references/examples/jaesu_decision.py
※ 2026-11-24 정리로 IN/icons/ 가 지워짐(인물 사진은 복구됨) → 다시 돌리려면
  references/icons/의 성적분석·생활패턴·학원건물·비용지갑 SVG를 IN/icons/1_성적분석.svg … 4_1년비용.svg 로 복사.
"""
import os, sys, re, subprocess, time
SK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
sys.path.insert(0, SK)
from pcraft import App, CLI

ROOT = os.path.abspath(os.path.join(SK, "..", "..", "..", ".."))
IN = os.path.join(ROOT, "docs/10.input/images/20261123_재수결정")
OUT = os.path.join(ROOT, "docs/30.output/31.posts/images/20261123_재수결정")
STEM = "썸네일_재수결정_v2"
W, H = 1500, 1000
NAVY, MUST, CARD, WALL = "#1E2A4A", "#F2B33D", "#BFDFD2", "#EBE6DA"
X0 = 150                                   # 3:2 → 검색 6:5 자르기에서 좌우 10% 안전
CW, CH, GAP = 280, 225, 16
CARDS = [(X0, 395), (X0 + CW + GAP, 395), (X0, 640), (X0 + CW + GAP, 640)]
LABELS = ["성적 분석", "생활 패턴", "학원 형태", "1년 비용"]
ICONS = ["1_성적분석", "2_생활패턴", "3_학원형태", "4_1년비용"]
SHIFT = 40                                 # 인물 사진을 오른쪽으로 (카드와 안 겹치게, 노트북은 보이게)

t0 = time.time()
app = App.launch(IN, OUT)

# 1) 인물 사진 → 1500 폭 → 오른쪽으로 SHIFT → 1500x1000
app.open("1_엄마와아들.png")
app.ex("image.imageSize", {"width": W, "height": round(1696 * W / 2528)})
app.ex("image.canvasSize", {"width": W + SHIFT, "height": round(1696 * W / 2528), "anchor": "right", "extensionColor": WALL})
app.ex("image.crop", {"x": 0, "y": 0, "width": W, "height": H})

# 2) 벡터 그래픽
app.shape("rect", [0, 0, W, H], name="왼쪽 페이드",
          fill={"gradient": {"stops": [[0, WALL], [1, WALL]], "opacityStops": [[0, 1], [600 / W, 1], [735 / W, 0]], "angle": 0}})
app.shape("ellipse", [-200, -230, 320, 320], fill=NAVY, name="모서리 남색")
app.shape("path", [0, 0, W, H], fill=MUST, name="모서리 물결", path={"subpaths": [{"closed": True, "knots": [
    {"anchor": [1320, 1000], "in": [1320, 1000], "out": [1385, 962]},
    {"anchor": [1500, 898], "in": [1435, 925], "out": [1500, 898]},
    [1500, 1000]]}]})
app.shape("roundedRect", [X0, 268, 700, 92], fill=MUST, radius=46, name="알약")
for (a, b) in (((868, 262), (884, 236)), ((880, 284), (910, 270)), ((884, 308), (914, 306))):
    app.shape("line", [0, 0, 1, 1], fill=MUST, name="불꽃", **{"from": list(a), "to": list(b), "weight": 8})
cards = [app.shape("roundedRect", [x, y, CW, CH], fill=CARD, radius=28, name=f"카드{i+1}") for i, (x, y) in enumerate(CARDS)]
for c in cards:
    app.select(c)
    app.ex("layer.layerStyle.dropShadow", {"color": NAVY, "opacity": 22, "angle": 120, "distance": 4, "size": 10})
    app.ex("layer.layerStyle.stroke", {"size": 1, "color": "#ffffff", "position": "inside"})

# 3) 아이콘 (SVG → PNG 110px → 카드 위 가운데)
for (x, y), ic in zip(CARDS, ICONS):
    png = os.path.join(IN, "icons", ic + ".png")
    if not os.path.exists(png):
        subprocess.run([CLI, "convert", png[:-4] + ".svg", png], check=True, capture_output=True)
    lid = app.bring(f"icons/{ic}.png", f"아이콘 {ic[2:]}", at=[x + CW / 2, y + 28 + 55])
    app.ex("edit.transform", {"layer": lid, "rect": [x + CW / 2 - 240, y + 83 - 240, x + CW / 2 + 240, y + 83 + 240],
                              "scaleX": 110 / 480 * 100, "scaleY": 110 / 480 * 100})

# 4) 글자 (텍스트 레이어)
app.text(X0 + 8, 183, "2027 재수 결정", 150, NAVY, weight=900, name="제목")
app.text(X0 + 350, 332, "시작 전 꼭 따져볼 네 가지", 50, NAVY, weight=800, align="center", name="부제")
for (x, y), lab in zip(CARDS, LABELS):
    app.text(x + CW / 2, y + 198, lab, 42, NAVY, weight=800, align="center", name=f"카드글자 {lab}")

app.save_all(STEM)
print(f"{time.time() - t0:.1f}s →", os.path.join(OUT, STEM + ".png"))
