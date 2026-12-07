"""포토샵 예상도용 Excalidraw 캔버스 생성.

usage: python -X utf8 make_canvas.py OUT.excalidraw [--preset thumb|body] [--frames 1:1,3:2] [--title 주제] [--force]

- 틀(검정)·안전 영역(빨강 점선)·제미나이 별 자리(주황)는 잠금 + customData 표시 → read_sketch.py가 구분한다.
- OUT이 이미 있으면 만들지 않고 EXISTS를 출력(이어 그리기). --force면 덮어씀.
"""
import argparse, json, os, random, sys

SIZES = {
    "thumb": {"1:1": (1080, 1080), "3:2": (1500, 1000), "16:9": (1600, 900), "4:5": (1080, 1350)},
    "body":  {"4:3": (1200, 900), "3:4": (1200, 1600), "3:2": (1200, 800), "16:9": (1200, 675), "1:1": (1200, 1200)},
}
DEFAULT = {"thumb": "1:1,3:2", "body": "4:3,3:4"}
GAP = 240

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--preset", choices=["thumb", "body"], default="thumb")
ap.add_argument("--frames")
ap.add_argument("--title", default="")
ap.add_argument("--force", action="store_true")
a = ap.parse_args()

if os.path.exists(a.out) and not a.force:
    print("EXISTS", a.out)
    sys.exit(0)

els, n = [], [0]

def base(t, x, y, w, h, *, stroke="#1e1e1e", bg="transparent", sw=2, style="solid", opacity=100, data=None):
    n[0] += 1
    return {
        "id": f"pc_{t}_{n[0]}", "type": t, "x": x, "y": y, "width": w, "height": h, "angle": 0,
        "strokeColor": stroke, "backgroundColor": bg, "fillStyle": "solid", "strokeWidth": sw,
        "strokeStyle": style, "roughness": 0, "opacity": opacity, "groupIds": [], "frameId": None,
        "roundness": None, "seed": random.randint(1, 2**31), "version": 1,
        "versionNonce": random.randint(1, 2**31), "isDeleted": False, "boundElements": None,
        "updated": 1, "link": None, "locked": True, "customData": data or {"pc_guide": True},
    }

def rect(x, y, w, h, **kw):
    els.append(base("rectangle", x, y, w, h, **kw))

def text(x, y, s, size=28, color="#1e1e1e"):
    lines = s.split("\n")
    e = base("text", x, y, max(len(l) for l in lines) * size * 0.9, len(lines) * size * 1.25, stroke=color)
    e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 2, "textAlign": "left",
              "verticalAlign": "top", "containerId": None, "lineHeight": 1.25, "baseline": size, "autoResize": True})
    els.append(e)

frames = [f.strip() for f in (a.frames or DEFAULT[a.preset]).split(",") if f.strip()]
x = 0
for i, name in enumerate(frames, 1):
    if name not in SIZES[a.preset]:
        sys.exit(f"알 수 없는 비율 {name} (가능: {', '.join(SIZES[a.preset])})")
    w, h = SIZES[a.preset][name]
    kind = "썸네일" if a.preset == "thumb" else "본문 이미지"
    text(x, -70, f"{'①②③④⑤'[i-1]} {kind} {name} · {w}×{h}", 36)
    rect(x, 0, w, h, sw=4, data={"pc_frame": name, "w": w, "h": h, "preset": a.preset})
    if a.preset == "thumb":   # 검색 썸네일 6:5 가운데 잘림
        if w / h > 6 / 5:
            sw_ = round(h * 6 / 5); sx = (w - sw_) // 2
            rect(x + sx, 0, sw_, h, stroke="#e03131", style="dashed")
            text(x + sx + 16, 16, f"안전 영역 x {sx}~{sx + sw_} (6:5로 잘림)", 24, "#e03131")
        else:
            sh = round(w * 5 / 6); sy = (h - sh) // 2
            rect(x, sy, w, sh, stroke="#e03131", style="dashed")
            text(x + 16, sy + 10, f"안전 영역 y {sy}~{sy + sh} (위아래 {sy}px 검색에서 잘림)", 24, "#e03131")
    z = round(min(w, h) * 0.13)
    rect(x + w - z, h - z, z, z, stroke="#f08c00", bg="#fff3bf", style="dashed", opacity=60)
    text(x + w - z + 6, h - z + z // 3, "제미나이 ★\n자리", 20, "#f08c00")
    x += w + GAP

hint = ("그리는 법: 틀(검정)·점선은 잠겨 있어요. 그 위에 자유롭게 그리세요.\n"
        "· 쓸 사진이 있으면 그 자리에 끌어다 놓기(안 되면 도구 막대의 이미지 넣기, 단축키 9) → 파일을 그대로 꺼내 씁니다\n"
        "· 설명은 T(글자 도구)로 쓰면 정확히 읽어요: 예) '사진: 놀란 얼굴 옆모습 / 제미나이', '제목: 굵게 흰색'\n"
        "· 손글씨·손그림도 괜찮아요(그림으로 읽음). 다 되면 Ctrl+S 후 '저장했어'")
if a.preset == "body":
    hint += "\n참고: 본문은 잘리지 않음 · PC 표시 폭 ≈966px · 업로드 1200px 폭 JPG 화질 90"
else:
    hint += "\n참고: PC 검색 썸네일 250×208(≈6:5, 가운데 기준 잘림) · 업로드 1200px 폭 JPG 화질 90"
maxh = max(SIZES[a.preset][f][1] for f in frames)
text(0, maxh + 60, (a.title + " — " if a.title else "") + hint, 26, "#495057")

scene = {"type": "excalidraw", "version": 2,
         "source": "https://marketplace.visualstudio.com/items?itemName=pomdtr.excalidraw-editor",
         "elements": els, "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"}, "files": {}}
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
with open(a.out, "w", encoding="utf-8") as f:
    json.dump(scene, f, ensure_ascii=False, indent=1)
print("CREATED", a.out, "frames=" + ",".join(frames))
