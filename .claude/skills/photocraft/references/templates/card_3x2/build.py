"""템플릿 만들기: '카드형 3:2' (1500x1000) — 큰 제목 + 알약 부제 + 2x2 카드(아이콘+이름) + 오른쪽 인물 사진.
바뀌는 칸은 이름 붙은 레이어: 텍스트(제목·부제·카드1~4), 스마트 오브젝트(인물·아이콘1~4).
결과: 이 폴더의 template.psd (+ preview.png). 헤드리스로 만들어 창이 안 뜬다.
실행: python -X utf8 .claude/skills/photocraft/references/templates/card_3x2/build.py
"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.abspath(os.path.join(HERE, "..", "..", "..", "scripts"))
sys.path.insert(0, SK)
from pcraft import Headless, CLI

T = json.load(open(os.path.join(HERE, "template.json"), encoding="utf-8"))
ICONS = os.path.abspath(os.path.join(HERE, "..", "..", "icons"))
ROOT = os.path.abspath(os.path.join(SK, "..", "..", "..", ".."))
PHOTO = os.path.join(ROOT, T["images"]["인물"]["default"])
W, H = T["size"]
C = T["colors"]
L = T["layout"]
X0, CW, CH, GAP = L["x0"], L["card_w"], L["card_h"], L["gap"]
CARDS = [(X0, L["card_y1"]), (X0 + CW + GAP, L["card_y1"]), (X0, L["card_y2"]), (X0 + CW + GAP, L["card_y2"])]

for ic in set(v["default"] for k, v in T["images"].items() if k.startswith("아이콘")):
    png = os.path.join(ICONS, ic + ".png")
    if not os.path.exists(png):
        subprocess.run([CLI, "convert", png[:-4] + ".svg", png], check=True, capture_output=True)

with Headless([os.path.dirname(PHOTO), ICONS], HERE) as h:
    h.new(W, H, background="white")
    # 인물 (스마트 오브젝트) — 3:2 사진을 폭에 맞춰 오른쪽으로 shift
    ph = L["photo"]
    h.place(PHOTO, scale=ph["scale"], center=ph["center"], name="인물")
    # 그래픽 (벡터)
    h.shape("rect", [0, 0, W, H], name="왼쪽 페이드", fill={"gradient": {"stops": [[0, C["wall"]], [1, C["wall"]]],
            "opacityStops": [[0, 1], [L["fade_from"] / W, 1], [L["fade_to"] / W, 0]], "angle": 0}})
    h.shape("ellipse", [-200, -230, 320, 320], fill=C["navy"], name="모서리 남색")
    h.shape("path", [0, 0, W, H], fill=C["accent"], name="모서리 물결", path={"subpaths": [{"closed": True, "knots": [
        {"anchor": [1320, 1000], "in": [1320, 1000], "out": [1385, 962]},
        {"anchor": [1500, 898], "in": [1435, 925], "out": [1500, 898]}, [1500, 1000]]}]})
    px, py, pw, phh = L["pill"]
    h.shape("roundedRect", [px, py, pw, phh], fill=C["accent"], radius=phh / 2, name="알약")
    for (a, b) in (((868, 262), (884, 236)), ((880, 284), (910, 270)), ((884, 308), (914, 306))):
        h.shape("line", [0, 0, 1, 1], fill=C["accent"], name="불꽃", **{"from": list(a), "to": list(b), "weight": 8})
    for i, (x, y) in enumerate(CARDS, 1):
        c = h.shape("roundedRect", [x, y, CW, CH], fill=C["card"], radius=28, name=f"카드배경{i}")
        h.select(c)
        h.ex("layer.layerStyle.dropShadow", {"color": C["navy"], "opacity": 22, "angle": 120, "distance": 4, "size": 10})
        h.ex("layer.layerStyle.stroke", {"size": 1, "color": "#ffffff", "position": "inside"})
    # 아이콘 (스마트 오브젝트, 480px PNG → 110px)
    for i, (x, y) in enumerate(CARDS, 1):
        ic = T["images"][f"아이콘{i}"]["default"]
        h.place(os.path.join(ICONS, ic + ".png"), scale=110 / 480 * 100, center=[x + CW / 2, y + 83], name=f"아이콘{i}")
    # 텍스트
    tx = T["texts"]
    h.text(X0 + 8, 183, tx["제목"]["default"], tx["제목"]["size"], C["navy"], weight=900, name="제목")
    h.text(px + pw / 2, py + 64, tx["부제"]["default"], tx["부제"]["size"], C["navy"], weight=800, align="center", name="부제")
    for i, (x, y) in enumerate(CARDS, 1):
        h.text(x + CW / 2, y + 198, tx[f"카드{i}"]["default"], tx[f"카드{i}"]["size"], C["navy"], weight=800, align="center", name=f"카드{i}")
    h.save("template.psd")
    h.save("preview.png")
print("template.psd + preview.png →", HERE)
