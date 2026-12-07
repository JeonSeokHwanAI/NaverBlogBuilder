"""이미지 작업 정리 (일회성 원칙): 최종 업로드용 JPG만 남기고 소재·시안·PSD·PNG를 지운다.

usage: python -X utf8 cleanup.py <YYYYMMDD_주제> [--keep-psd] [--apply]
       python -X utf8 cleanup.py --list            # 작업 폴더별 용량

- 기본은 미리보기(지울 목록·용량만 출력). --apply 를 붙여야 실제 삭제.
- 결과 폴더(docs/30.output/31.posts/images/<작업>/):
    같은 이름끼리(_v2, _v3 … 은 같은 그림의 시안) 묶어 가장 높은 버전을 최종본으로 본다.
    남김: 최종본 .png(원본 해상도), 모든 *_블로그용.jpg (최종 .png가 없으면 최종 .jpg 남김), --keep-psd 면 최종본 .psd
    지움: 이전 시안(모든 형식), 최종본 .jpg·.psd, _preview*/_shot* 같은 확인용 파일
- 소재 폴더(docs/10.input/images/<작업>/): **받은 소재는 전부 남긴다**(사용자 요청 2026-11-24).
    지우는 것은 예상도 캔버스(*.excalidraw — 소재 사진이 통째로 중복 저장돼 무거움)뿐.
- 빌드 로그의 예상도 PNG(docs/40.buildlog/images/)는 건드리지 않는다.
"""
import argparse, os, re, sys
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
OUT = os.path.join(ROOT, "docs/30.output/31.posts/images")
INP = os.path.join(ROOT, "docs/10.input/images")

ap = argparse.ArgumentParser()
ap.add_argument("job", nargs="?")
ap.add_argument("--keep-psd", action="store_true")
ap.add_argument("--apply", action="store_true")
ap.add_argument("--list", action="store_true")
a = ap.parse_args()

mb = lambda n: f"{n / 1048576:.1f}MB"
def dsize(p):
    return sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(p) for f in fs) if os.path.isdir(p) else 0

if a.list or not a.job:
    jobs = sorted(set(os.listdir(OUT) if os.path.isdir(OUT) else []) | set(os.listdir(INP) if os.path.isdir(INP) else []))
    tot = 0
    for j in jobs:
        o, i = dsize(os.path.join(OUT, j)), dsize(os.path.join(INP, j)); tot += o + i
        print(f"{j:40s} 결과 {mb(o):>8s}  소재 {mb(i):>8s}")
    print(f"{'합계':40s} {mb(tot)}")
    sys.exit(0)

out_dir, in_dir = os.path.join(OUT, a.job), os.path.join(INP, a.job)
if not os.path.isdir(out_dir) and not os.path.isdir(in_dir):
    sys.exit(f"작업 폴더 없음: {a.job}")

keep, delete = [], []
if os.path.isdir(out_dir):
    groups = defaultdict(list)
    for f in os.listdir(out_dir):
        p = os.path.join(out_dir, f)
        if not os.path.isfile(p): continue
        stem, ext = os.path.splitext(f); ext = ext.lower()
        if stem.startswith(("_preview", "_shot")):
            delete.append(p); continue
        if stem.endswith("_블로그용"):
            keep.append(p); continue
        m = re.match(r"(.*)_v(\d+)$", stem)
        base, ver = (m.group(1), int(m.group(2))) if m else (stem, 1)
        groups[base].append((ver, ext, p))
    for base, files in groups.items():
        top = max(v for v, _, _ in files)
        final = {e: p for v, e, p in files if v == top}
        has_jpg = ".jpg" in final or any(os.path.basename(k).startswith(base + "_블로그용") for k in keep)
        for v, e, p in files:
            if v != top: delete.append(p)
            elif e == ".png": keep.append(p)          # 최종 = 원본 해상도 PNG (2026-12-03 사용자)
            elif e == ".jpg" and ".png" not in final: keep.append(p)
            elif e == ".psd" and a.keep_psd: keep.append(p)
            elif e in (".jpg", ".psd"): delete.append(p)
            else: keep.append(p)
if os.path.isdir(in_dir):
    for r, _, fs in os.walk(in_dir):
        for f in fs:
            p = os.path.join(r, f)
            (delete if f.lower().endswith(".excalidraw") else keep).append(p)

rel = lambda p: os.path.relpath(p, ROOT)
print(f"[남김] {len(keep)}개 {mb(sum(map(os.path.getsize, keep)))}")
for p in sorted(keep): print("  ", rel(p))
print(f"[지움] {len(delete)}개 {mb(sum(map(os.path.getsize, delete)))}")
for p in sorted(delete): print("  ", rel(p), mb(os.path.getsize(p)))

if not a.apply:
    print("\n(미리보기 — 실제로 지우려면 --apply)")
    sys.exit(0)
for p in delete:
    os.remove(p)
for d in (in_dir, out_dir):   # 빈 폴더 정리
    if os.path.isdir(d):
        for r, ds, fs in sorted(os.walk(d), key=lambda t: -len(t[0])):
            if not os.listdir(r): os.rmdir(r)
print("DONE")
