"""글 임시저장 뒤 결과 이미지 폴더 정리 (2026-12-06 작성자: 「글 작성 후 임시저장하면 처리하는 것으로 하자」).

usage: python -X utf8 post_cleanup.py <글.md> [--apply]

- 글 본문의 [[IMG:파일]] 로 쓴 그림이 든 결과 폴더(docs/30.output/31.posts/images/<작업>/)를 찾는다.
- 남김: 본문에 쓴 파일, 같은 이름(확장자만 다른 것: 최종 PNG·PSD 원본), 글 어디든 파일 이름이 적힌 것(영상 mp4 등).
- 지움: 그 밖의 시안·비교 시트·확인용·안 쓴 사진·움짤.
- 받은 소재(docs/10.input/images/)는 건드리지 않는다.
- 기본은 미리보기, --apply 로 지운다. G: 드라이브는 구글 드라이브 휴지통으로 가서 30일 안에 되살릴 수 있다.
"""
import argparse, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
OUT = os.path.join(ROOT, "docs/30.output/31.posts/images")

ap = argparse.ArgumentParser()
ap.add_argument("md")
ap.add_argument("--apply", action="store_true")
a = ap.parse_args()

text = open(a.md, encoding="utf-8").read()
body = text.split("## 본문", 1)[-1].split("\n## ", 1)[0]
used = re.findall(r"\[\[IMG:([^\]]+)\]\]", body)
if not used:
    sys.exit("본문에 [[IMG:]] 가 없음 — 정리하지 않음")

dirs = {}
for d in os.listdir(OUT):
    p = os.path.join(OUT, d)
    if os.path.isdir(p):
        n = sum(os.path.isfile(os.path.join(p, u)) for u in used)
        if n: dirs[d] = n
if not dirs:
    sys.exit("본문 그림이 든 결과 폴더를 못 찾음")
job = max(dirs, key=dirs.get)
out = os.path.join(OUT, job)
missing = [u for u in used if not os.path.isfile(os.path.join(out, u))]
if missing:
    sys.exit(f"{job}: 본문 그림 중 폴더에 없는 것 {missing} — 정리하지 않음")

stems = {os.path.splitext(u)[0] for u in used}
keep, delete = [], []
for f in sorted(os.listdir(out)):
    p = os.path.join(out, f)
    if not os.path.isfile(p): continue
    (keep if f in used or os.path.splitext(f)[0] in stems or f in text else delete).append(p)

mb = lambda n: f"{n / 1048576:.1f}MB"
print(f"작업 폴더: {job}  (본문 그림 {len(used)}개)")
print(f"남김 {len(keep)}개 {mb(sum(map(os.path.getsize, keep)))}")
for p in delete: print("  지움", os.path.basename(p), mb(os.path.getsize(p)))
print(f"지움 {len(delete)}개 {mb(sum(map(os.path.getsize, delete)))}")
if a.apply:
    for p in delete: os.remove(p)
    print("DELETED")
else:
    print("(미리보기 — --apply 로 지움)")
