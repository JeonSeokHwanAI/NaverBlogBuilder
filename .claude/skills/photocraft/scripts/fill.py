#!/usr/bin/env python3
"""템플릿 채우기: 템플릿 PSD의 이름 붙은 레이어(텍스트·스마트 오브젝트)를 행마다 바꿔 이미지 여러 장을 만든다. 헤드리스(창 없음).

사용:
    python -X utf8 .claude/skills/photocraft/scripts/fill.py <template.json> <rows.csv|rows.json> --out <폴더> [--psd] [--jpg-width 1200]

rows.csv 열: 파일명, 그리고 template.json의 texts·images 칸 이름(빈 칸 = 템플릿 기본값 유지).
  - 텍스트 칸: 줄바꿈은 \\n. max_width를 넘으면 글자 크기를 줄여 맞춘다.
  - 이미지 칸: 파일 경로(프로젝트 기준 상대 또는 절대) 또는 아이콘 이름(references/icons/<이름>.png).
결과: <폴더>/<파일명>.png (+ 업로드용 <파일명>_블로그용.jpg, --psd면 .psd)
"""
import os, sys, csv, json, time, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pcraft import Headless, CLI, PCError

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ICONS = os.path.abspath(os.path.join(HERE, "..", "references", "icons"))


def load_rows(p):
    if p.endswith(".json"):
        return json.load(open(p, encoding="utf-8"))
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def resolve_image(v):
    if os.path.isabs(v) and os.path.exists(v):
        return v
    for cand in (os.path.join(ROOT, v), os.path.join(ICONS, v + ".png"), os.path.join(ICONS, v)):
        if os.path.exists(cand):
            return cand
        if cand.endswith(".png") and os.path.exists(cand[:-4] + ".svg"):
            subprocess.run([CLI, "convert", cand[:-4] + ".svg", cand], check=True, capture_output=True)
            return cand
    raise SystemExit(f"이미지를 찾을 수 없음: {v}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("template")
    ap.add_argument("rows")
    ap.add_argument("--out", required=True)
    ap.add_argument("--psd", action="store_true", help="행마다 PSD도 저장")
    ap.add_argument("--jpg-width", type=int, default=1200, help="업로드용 JPG 폭(0이면 생략)")
    a = ap.parse_args()

    tdir = os.path.dirname(os.path.abspath(a.template))
    T = json.load(open(a.template, encoding="utf-8"))
    psd = os.path.join(tdir, T["file"])
    rows = load_rows(a.rows)
    from PIL import Image
    fitdir = os.path.join(os.path.abspath(a.out), "_fit")
    plan = []
    for r in rows:
        imgs = {k: resolve_image(r[k].strip()) for k in T["images"] if (r.get(k) or "").strip()}
        for k, path in list(imgs.items()):
            fit = T["images"][k].get("fit")
            if fit and Image.open(path).size != tuple(fit):     # 스마트 오브젝트는 원래 픽셀 크기를 유지 → 같은 크기로 맞춰야 칸을 채움
                os.makedirs(fitdir, exist_ok=True)
                im = Image.open(path).convert("RGB")
                sc = max(fit[0] / im.width, fit[1] / im.height)
                im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
                l, t = (im.width - fit[0]) // 2, (im.height - fit[1]) // 2
                out = os.path.join(fitdir, f"{len(plan)}_{k}.png")
                im.crop((l, t, l + fit[0], t + fit[1])).save(out)
                imgs[k] = out
        plan.append((r, imgs))
    roots = sorted({tdir, ICONS} | {os.path.dirname(p) for _, im in plan for p in im.values()})

    t0 = time.time()
    with Headless(roots, a.out) as h:
        for r, imgs in plan:
            name = r.get("파일명") or r.get("name")
            h.open(psd)
            ids = h.layers()
            for k, spec in T["texts"].items():
                v = (r.get(k) or "").strip()
                if not v:
                    continue
                v = v.replace("\\n", "\n")
                h.ex("type.edit", {"layer": ids[k], "text": v})
                mw = spec.get("max_width")
                if mw:
                    b = next(l for l in h.inspect()["layers"] if l["id"] == ids[k])["bounds"]   # [x, y, w, h]
                    if b and b[2] > mw:
                        h.ex("type.setStyle", {"layer": ids[k], "size": round(spec["size"] * mw / b[2], 1)})
            for k, path in imgs.items():
                h.replace(k, path)
            h.save(f"{name}.png")
            if a.psd:
                h.save(f"{name}.psd")
            h.close()
            print(f"[{time.time() - t0:5.1f}s] {name}", flush=True)

    if os.path.isdir(fitdir):
        import shutil
        shutil.rmtree(fitdir)
    if a.jpg_width:
        for r, _ in plan:
            name = r.get("파일명") or r.get("name")
            im = Image.open(os.path.join(a.out, name + ".png")).convert("RGB")
            hgt = round(im.height * a.jpg_width / im.width)
            im.resize((a.jpg_width, hgt), Image.LANCZOS).save(os.path.join(a.out, name + "_블로그용.jpg"),
                                                               quality=90, optimize=True, progressive=True)
    print(f"완료: {len(plan)}장 → {a.out}")


if __name__ == "__main__":
    main()
