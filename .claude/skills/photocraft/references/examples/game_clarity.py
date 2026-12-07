"""게임 캡처 선명하게 (뿌연 기 빼기 + 하이패스 겹치기) — 헤드리스, 원본 해상도 그대로.
usage: py -3.12 -X utf8 game_clarity.py <출력폴더> <원본1.png> [원본2 ...] | <프레임폴더> [--strength 1.0]
기법: references/techniques/game_capture_clarity.json (포토샵 레벨 → 곡선 S → 활기 → 하이패스 오버레이 → 언샵 마스크).
레벨 검은점·흰점은 사진마다 잰다(1%·99.7% 지점) — 하위 초반 사막·동굴처럼 검정이 들뜬 화면용.
"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from pcraft import Headless

args = [a for a in sys.argv[1:]]
k = 1.0
if "--strength" in args:
    i = args.index("--strength"); k = float(args[i + 1]); del args[i:i + 2]
OUT, files = args[0], args[1:]
if len(files) == 1 and os.path.isdir(files[0]):   # 폴더를 주면 안의 png·jpg 전부 (움짤 프레임용)
    d = files[0]; files = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith((".png", ".jpg")))


def points(path):
    g = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    lo, hi = np.percentile(g, 0.8), np.percentile(g, 99.7)
    return int(max(0, lo * 0.9 * k)), int(min(255, 255 - (255 - hi) * 0.85 * k))


with Headless([os.path.dirname(os.path.abspath(f)) for f in files], OUT) as app:
    for f in files:
        f = os.path.abspath(f)
        w = Image.open(f).size[0]
        b, wh = points(f)
        app.open(f)
        base = app.inspect()["activeLayer"]
        app.ex("image.adjustments.levels", {"inBlack": b, "inWhite": wh, "gamma": 1.0})
        app.ex("image.adjustments.curves", {"points": [[0, 0], [64, int(64 - 10 * k)], [192, int(192 + 9 * k)], [255, 255]]})
        app.ex("image.adjustments.vibrance", {"vibrance": int(12 * k), "saturation": 0})
        hp = app.ex("layer.duplicate", {"layer": base, "name": "하이패스"})
        hp = hp.get("layers", [hp.get("layer")])[0] if isinstance(hp, dict) else app.inspect()["activeLayer"]
        app.select(hp)
        app.ex("image.adjustments.desaturate", soft=True)
        app.ex("filter.other.highPass", {"radius": 3.0 if w >= 3000 else 1.2})
        big = w >= 3000   # 4K 원본은 세게, 1080 녹화본은 압축 깍두기가 살아나지 않게 약하게
        app.props(hp, blend="Overlay", opacity=min(1.0, (0.75 if big else 0.5) * k))
        app.ex("layer.flattenImage")
        app.ex("filter.sharpen.unsharpMask", {"amount": int((45 if big else 30) * k), "radius": 1.2 if big else 0.6, "threshold": 3 if big else 6})
        stem = os.path.splitext(os.path.basename(f))[0] + "_선명"
        app.save(stem + ".png")
        app.close()
        print("ok", stem, "levels", b, wh, flush=True)
