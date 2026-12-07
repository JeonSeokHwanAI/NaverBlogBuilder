"""저장된 예상도(.excalidraw)를 틀별 PNG로 그리고, 요소 위치표(JSON)를 출력한다.

usage: python -X utf8 read_sketch.py SKETCH.excalidraw [--preview-dir DIR] [--extract-to INPUT_DIR]

- 틀: customData.pc_frame 이 있는 사각형. 가이드(customData.pc_guide)는 요소 목록에서 뺀다.
- 손그림(freedraw)은 가까운 획끼리 묶어 '덩어리' 하나로 보고한다(정체는 PNG를 보고 판단).
- 끌어다 놓은 이미지는 --extract-to 폴더에 소재_{틀}_{n}.{ext}로 꺼낸다(원본 해상도).
- 좌표는 틀 기준 px(실제 결과물 크기)와 %.
"""
import argparse, base64, json, os, re, sys
from PIL import Image, ImageDraw, ImageFont
import io

ap = argparse.ArgumentParser()
ap.add_argument("sketch")
ap.add_argument("--preview-dir")
ap.add_argument("--extract-to")
a = ap.parse_args()

d = json.load(open(a.sketch, encoding="utf-8"))
alive = [e for e in d["elements"] if not e.get("isDeleted")]
files = d.get("files", {})
frames = [e for e in alive if (e.get("customData") or {}).get("pc_frame")]
if not frames:
    sys.exit("틀(pc_frame)이 없습니다 — make_canvas.py로 만든 캔버스가 아님")
guides = {e["id"] for e in alive if (e.get("customData") or {}).get("pc_guide") or (e.get("customData") or {}).get("pc_frame")}
user = [e for e in alive if e["id"] not in guides]

FONT = "C:/Windows/Fonts/malgun.ttf"
def font(sz):
    try: return ImageFont.truetype(FONT, max(8, int(sz)))
    except Exception: return ImageFont.load_default()

def bbox(e):
    if e["type"] in ("freedraw", "line", "arrow") and e.get("points"):
        xs = [e["x"] + p[0] for p in e["points"]]; ys = [e["y"] + p[1] for p in e["points"]]
        return min(xs), min(ys), max(xs), max(ys)
    return e["x"], e["y"], e["x"] + e["width"], e["y"] + e["height"]

def frame_of(e):
    x0, y0, x1, y1 = bbox(e); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for f in frames:
        if f["x"] <= cx <= f["x"] + f["width"] and f["y"] <= cy <= f["y"] + f["height"]:
            return f
    return None

def cluster(es, pad=40):
    boxes = [list(bbox(e)) for e in es]
    merged = True
    while merged:
        merged = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a_, b_ = boxes[i], boxes[j]
                if a_[0] - pad <= b_[2] and b_[0] - pad <= a_[2] and a_[1] - pad <= b_[3] and b_[1] - pad <= a_[3]:
                    boxes[i] = [min(a_[0], b_[0]), min(a_[1], b_[1]), max(a_[2], b_[2]), max(a_[3], b_[3])]
                    boxes.pop(j); merged = True; break
            if merged: break
    return boxes

def decode(fid):
    f = files.get(fid)
    if not f: return None, None
    m = re.match(r"data:([^;]+);base64,(.*)", f.get("dataURL", ""), re.S)
    if not m: return None, None
    return m.group(1), base64.b64decode(m.group(2))

report = {"sketch": a.sketch, "frames": []}
for fi, F in enumerate(frames, 1):
    cd = F["customData"]; W, H = cd["w"], cd["h"]
    fx, fy = F["x"], F["y"]; sx, sy = W / F["width"], H / F["height"]
    mine = [e for e in user if frame_of(e) is F]
    loc = lambda b: {"px": [round((b[0] - fx) * sx), round((b[1] - fy) * sy), round((b[2] - fx) * sx), round((b[3] - fy) * sy)]}
    def pct(p): return [round(p[0] / W * 100), round(p[1] / H * 100), round(p[2] / W * 100), round(p[3] / H * 100)]
    safe = None
    if cd.get("preset") == "thumb":
        if W / H > 6 / 5:
            s = round(H * 6 / 5); safe = [(W - s) // 2, 0, (W - s) // 2 + s, H]
        else:
            s = round(W * 5 / 6); safe = [0, (H - s) // 2, W, (H - s) // 2 + s]
    z = round(min(W, H) * 0.13); star = [W - z, H - z, W, H]
    items = []
    def add(kind, b, pts=None, **extra):
        p = loc(b)["px"]
        it = {"kind": kind, "px": p, "pct": pct(p), **extra}
        flags = []
        inside = lambda q, r: r[0] <= q[0] <= r[2] and r[1] <= q[1] <= r[3]
        if pts is not None:   # 손그림: 실제 획 좌표로 판정
            out_safe = safe and any(not inside(q, safe) for q in pts)
            on_star = any(inside(q, star) for q in pts)
        else:
            out_safe = safe and (p[0] < safe[0] - 2 or p[1] < safe[1] - 2 or p[2] > safe[2] + 2 or p[3] > safe[3] + 2)
            on_star = p[0] < star[2] and p[2] > star[0] and p[1] < star[3] and p[3] > star[1]
        if out_safe:
            flags.append("안전영역 밖(검색 썸네일에서 잘릴 수 있음)")
        if on_star:
            flags.append("제미나이 별 자리와 겹침")
        if flags: it["flags"] = flags
        items.append(it)
    img_n = 0
    for e in mine:
        t = e["type"]
        if t == "text":
            add("글자", bbox(e), text=e.get("text", ""), size=round(e.get("fontSize", 20) * sy), color=e.get("strokeColor"))
        elif t == "image":
            img_n += 1; extra = {}
            mime, raw = decode(e.get("fileId"))
            if raw and a.extract_to:
                os.makedirs(a.extract_to, exist_ok=True)
                ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "image/svg+xml": "svg"}.get(mime, "bin")
                path = os.path.join(a.extract_to, f"소재_{fi}_{img_n}.{ext}")
                open(path, "wb").write(raw); extra["saved"] = path
            if raw and mime != "image/svg+xml":
                try: extra["source_size"] = list(Image.open(io.BytesIO(raw)).size)
                except Exception: pass
            add("이미지", bbox(e), **extra)
        elif t in ("rectangle", "ellipse", "diamond"):
            add({"rectangle": "사각형", "ellipse": "원", "diamond": "마름모"}[t], bbox(e),
                fill=e.get("backgroundColor"), stroke=e.get("strokeColor"))
        elif t in ("arrow", "line"):
            pts = [[round((e["x"] + p[0] - fx) * sx), round((e["y"] + p[1] - fy) * sy)] for p in e.get("points", [])]
            add("화살표" if t == "arrow" else "선", bbox(e), points=[pts[0], pts[-1]] if pts else [])
    fd = [e for e in mine if e["type"] == "freedraw"]
    for b in cluster(fd, pad=12):
        if (b[2] - b[0]) * sx < 6 and (b[3] - b[1]) * sy < 6:
            continue  # 점 하나(실수로 찍힌 것)
        pts = [((e["x"] + q[0] - fx) * sx, (e["y"] + q[1] - fy) * sy)
               for e in fd for q in e["points"]
               if b[0] <= e["x"] + q[0] <= b[2] and b[1] <= e["y"] + q[1] <= b[3]]
        add("손그림 덩어리", b, pts=pts)
    items.sort(key=lambda it: (it["px"][1], it["px"][0]))

    prev = None
    if a.preview_dir:
        os.makedirs(a.preview_dir, exist_ok=True)
        k = min(1.0, 900 / max(W, H))
        im = Image.new("RGB", (round(W * k), round(H * k)), "white"); dr = ImageDraw.Draw(im)
        P = lambda x, y: (((x - fx) * sx) * k, ((y - fy) * sy) * k)
        if safe: dr.rectangle([safe[0] * k, safe[1] * k, safe[2] * k - 1, safe[3] * k - 1], outline="#ffb3b3", width=2)
        dr.rectangle([star[0] * k, star[1] * k, star[2] * k - 1, star[3] * k - 1], outline="#ffd08a", width=2)
        order = sorted(mine, key=lambda e: 0 if e["type"] == "image" else 1)
        for e in order:
            t = e["type"]; col = e.get("strokeColor", "#000")
            if t == "image":
                mime, raw = decode(e.get("fileId"))
                x0, y0 = P(e["x"], e["y"]); x1, y1 = P(e["x"] + e["width"], e["y"] + e["height"])
                try:
                    src = Image.open(io.BytesIO(raw)).convert("RGBA").resize((max(1, round(x1 - x0)), max(1, round(y1 - y0))))
                    im.paste(src, (round(x0), round(y0)), src)
                except Exception:
                    dr.rectangle([x0, y0, x1, y1], outline="#888", width=2); dr.line([x0, y0, x1, y1], fill="#888")
            elif t in ("rectangle", "ellipse", "diamond"):
                x0, y0 = P(e["x"], e["y"]); x1, y1 = P(e["x"] + e["width"], e["y"] + e["height"])
                fill = None if e.get("backgroundColor") in (None, "transparent") else e["backgroundColor"]
                if t == "ellipse": dr.ellipse([x0, y0, x1, y1], outline=col, fill=fill, width=2)
                elif t == "diamond":
                    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                    dr.polygon([(cx, y0), (x1, cy), (cx, y1), (x0, cy)], outline=col, fill=fill)
                else: dr.rectangle([x0, y0, x1, y1], outline=col, fill=fill, width=2)
            elif t in ("freedraw", "line", "arrow") and e.get("points"):
                pts = [P(e["x"] + p[0], e["y"] + p[1]) for p in e["points"]]
                if len(pts) > 1: dr.line(pts, fill=col, width=3, joint="curve")
                else: dr.ellipse([pts[0][0] - 2, pts[0][1] - 2, pts[0][0] + 2, pts[0][1] + 2], fill=col)
                if t == "arrow" and len(pts) > 1:
                    (ax, ay), (bx, by) = pts[-2], pts[-1]
                    dr.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=col)
            elif t == "text":
                x0, y0 = P(e["x"], e["y"])
                dr.multiline_text((x0, y0), e.get("text", ""), fill=col, font=font(e.get("fontSize", 20) * sy * k))
        dr.rectangle([0, 0, im.width - 1, im.height - 1], outline="black", width=2)
        prev = os.path.join(a.preview_dir, f"예상도_{fi}_{cd['pc_frame'].replace(':', 'x')}.png")
        im.save(prev)
    report["frames"].append({"no": fi, "ratio": cd["pc_frame"], "size": [W, H], "preset": cd.get("preset"),
                             "safe_area": safe, "star_zone": star, "preview": prev,
                             "empty": not items, "items": items})

outside = [e for e in user if frame_of(e) is None]
if outside:
    report["outside_frames"] = len(outside)
J = lambda o: json.dumps(o, ensure_ascii=False)
print(f"sketch: {a.sketch}")
for fr in report["frames"]:
    print(f"\n[{fr['no']}] {fr['ratio']} {fr['size'][0]}x{fr['size'][1]} ({fr['preset']}) "
          f"safe={fr['safe_area']} star={fr['star_zone']} preview={fr['preview']}")
    if fr["empty"]:
        print("  (비어 있음)")
    for it in fr["items"]:
        print("  " + J(it))
if report.get("outside_frames"):
    print(f"\n틀 밖 요소 {report['outside_frames']}개 (무시함)")
