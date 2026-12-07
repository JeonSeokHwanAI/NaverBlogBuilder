"""수집 폴더(img/ + data.json)에서 '같은 틀(배경·배치·색)에 글자만 바뀐' 이미지를 묶어 하나만 남긴다 (번호 작은 것 유지).

usage: python -X utf8 dedupe_thumbs.py <OUT_DIR> [<OUT_DIR2> ...] [--th 18] [--sheet] [--apply] [--skip 12,40] [--del 101,205]
  - 이미지를 크게 흐려(글자 뭉갬) 12x12 색 격자로 만든 뒤 평균 색 차이(0~255)가 th 이하면 같은 틀로 본다. 같은 src도 중복.
  - 지문은 각 폴더 _hash.json에 저장(다음 실행은 빠름).
  - --sheet: 묶음마다 한 줄씩 붙인 확인용 이미지(_dup_NN.jpg, 첫 칸이 남길 것) — 눈으로 확인용.
  - --skip: 묶음 번호(시트에 표시) 중 중복이 아닌 것 — 지우지 않음.
  - --apply: 묶음에서 첫 번째만 남기고 삭제, rejected.json에 넣어 다시 수집 안 함. 여러 폴더면 앞 폴더 것을 남김.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter

argv = sys.argv[1:]
def opt(k, d=None):
    if k in argv:
        i = argv.index(k); v = argv[i + 1]; del argv[i:i + 2]; return v
    return d
DEL = {int(x) for x in opt("--del", "").split(",") if x}   # 지울 번호를 직접 지정(시트 확인 후) — 주면 묶음 대신 이것만 삭제
TH = float(opt("--th", 18)); SKIP = {int(x) for x in opt("--skip", "").split(",") if x}
FLAGS = {a for a in argv if a.startswith("--")}; DIRS = [a for a in argv if not a.startswith("--")]
G = 12


def sig(path):
    im = Image.open(path).convert("RGB"); im.thumbnail((240, 240))
    im = im.filter(ImageFilter.GaussianBlur(max(im.size) * 0.04)).resize((G, G), Image.BILINEAR)
    return [c for px in im.getdata() for c in px]


items = []   # [folder, entry, sig]
for d in DIRS:
    data = json.load(open(os.path.join(d, "data.json"), encoding="utf-8"))
    HJ = os.path.join(d, "_hash.json")
    cache = json.load(open(HJ, encoding="utf-8")) if os.path.exists(HJ) else {}
    for e in sorted(data, key=lambda x: x["no"]):
        k = f"{e['no']:04d}"; p = os.path.join(d, "img", k + ".jpg")
        if k not in cache and os.path.exists(p):
            cache[k] = sig(p)
        if k in cache:
            items.append((d, e, cache[k]))
    json.dump(cache, open(HJ, "w"), separators=(",", ":"))

# 묶기 (union-find)
par = list(range(len(items)))
def root(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
import numpy as np
M = np.array([x[2] for x in items], dtype=np.int16)
srcs = [x[1].get("src") for x in items]
flat = M.std(axis=1) < 25          # 거의 단색(흰 배경 등)은 흐리면 다 비슷해 보여서 틀 비교에서 뺌(같은 src만)
used = np.zeros(len(items), bool); groups = []
for i in range(len(items)):        # 대표(번호 작은 것)와 직접 비교 — 줄줄이 이어 붙지 않게
    if used[i]:
        continue
    near = np.abs(M - M[i]).mean(axis=1) <= TH
    near &= ~used & ~flat if not flat[i] else np.zeros(len(items), bool)
    near |= np.array([bool(s) and s == srcs[i] for s in srcs]) & ~used
    near[i] = True; idx = np.nonzero(near)[0].tolist()
    used[idx] = True
    if len(idx) > 1:
        groups.append(idx)
print(f"전체 {len(items)}, 묶음 {len(groups)}, 지울 후보 {sum(len(g) - 1 for g in groups)}")
for gi, g in enumerate(groups, 1):
    print(f"  [{gi}] " + ", ".join(f"{os.path.basename(items[i][0])[9:]}#{items[i][1]['no']}" for i in g))

if "--sheet" in FLAGS:
    C, R = 150, 16   # 칸 크기, 시트당 줄 수
    d0 = DIRS[0]
    for s in range(0, len(groups), R):
        part = groups[s:s + R]; cols = min(8, max(len(g) for g in part))
        S = Image.new("RGB", (60 + cols * C, len(part) * C), "white"); dr = ImageDraw.Draw(S)
        for r, g in enumerate(part):
            dr.text((6, r * C + 60), f"[{s + r + 1}]", fill="red")
            for c, i in enumerate(g[:cols]):
                im = Image.open(os.path.join(items[i][0], "img", f"{items[i][1]['no']:04d}.jpg")).convert("RGB"); im.thumbnail((C - 6, C - 6))
                S.paste(im, (60 + c * C, r * C + 3))
                dr.rectangle([60 + c * C, r * C + 3, 60 + c * C + 44, r * C + 17], fill="black")
                dr.text((62 + c * C, r * C + 4), str(items[i][1]["no"]), fill="yellow")
        S.save(os.path.join(d0, f"_dup_{s // R + 1:02d}.jpg"), quality=80)
    print("시트:", (len(groups) + R - 1) // R)

if "--apply" in FLAGS:
    gone = {}
    if DEL:
        for d, e, _ in items:
            if e["no"] in DEL:
                gone.setdefault(d, []).append(e)
        groups = []
    for gi, g in enumerate(groups, 1):
        if gi not in SKIP:
            for i in g[1:]:
                gone.setdefault(items[i][0], []).append(items[i][1])
    for d, es in gone.items():
        nos = {e["no"] for e in es}
        DJ, RJ = os.path.join(d, "data.json"), os.path.join(d, "rejected.json")
        data = json.load(open(DJ, encoding="utf-8"))
        rej = json.load(open(RJ, encoding="utf-8")) if os.path.exists(RJ) else {"links": [], "srcs": []}
        rej["srcs"] += [e["src"] for e in es if e.get("src")]
        rej["maxno"] = max([e["no"] for e in data] + [rej.get("maxno", 0)])
        for n in nos:
            try:
                os.remove(os.path.join(d, "img", f"{n:04d}.jpg"))
            except OSError:
                pass
        json.dump([e for e in data if e["no"] not in nos], open(DJ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(rej, open(RJ, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"{os.path.basename(d)}: {len(nos)}개 삭제")
    for d in DIRS:
        for f in os.listdir(d):
            if f.startswith("_dup_"):
                os.remove(os.path.join(d, f))
