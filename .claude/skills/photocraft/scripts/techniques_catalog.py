"""학습한 기법(references/techniques/*.json) → 번호 붙이기 + index.json + 견본 카탈로그 HTML.

usage: python -X utf8 techniques_catalog.py

- 번호는 references/techniques/numbers.json(id→번호)에 고정 — 한 번 붙으면 바꾸지 않는다(사용자와 번호로 대화). 새 기법만 max+1.
- 미리보기: references/techniques/previews1200/{id}.jpg (긴 변 1200px)
    우리 결과물(verified.result)이 있으면 그걸, 없으면 강좌 결과 이미지(preview_source)를 600px로 줄여 저장.
- 출력: references/techniques/index.json (Claude용 목록), docs/90.reference/97.guides/포토크래프트_견본.html (사용자용)
"""
import glob, html, json, os, time
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(SK, "../../.."))
TD = os.path.join(SK, "references/techniques")
PV = os.path.join(TD, "previews1200")   # 2026-11-25: 1200px로 새로 (옛 previews/는 드라이브 동기화로 잠긴 파일이 남아 폐기)
OUT_HTML = os.path.join(ROOT, "docs/90.reference/97.guides/포토크래프트_견본.html")
os.makedirs(PV, exist_ok=True)

items = []
for f in sorted(glob.glob(os.path.join(TD, "*.json"))):
    if os.path.basename(f) in ("index.json", "numbers.json"):
        continue
    d = json.load(open(f, encoding="utf-8"))
    d["_file"] = f
    items.append(d)
# 포토샵 기능 학습(references/features/*.json) — 같은 번호표·같은 카탈로그, 분류 'feature'
for f in sorted(glob.glob(os.path.join(SK, "references/features", "*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    d["_file"] = f; d["category"] = "feature"; d["_feature"] = True
    d.setdefault("looks_like", [d.get("what_it_does", "")])
    d.setdefault("use_for", d.get("when_to_use_blog", []))
    items.append(d)

# 번호: numbers.json(id→번호)이 기준 — JSON 파일이 다시 쓰여도 번호는 그대로. 새 id만 max+1(파일 수정 시각 순)
NUMF = os.path.join(TD, "numbers.json")
nums = json.load(open(NUMF, encoding="utf-8")) if os.path.exists(NUMF) else {}
for d in items:                                   # 예전 방식(JSON 안의 no)도 번호표로 옮김
    if d["id"] not in nums and d.get("no"):
        nums[d["id"]] = d["no"]
nxt = max(list(nums.values()) + [0]) + 1
for d in sorted([d for d in items if d["id"] not in nums], key=lambda d: os.path.getmtime(d["_file"])):
    nums[d["id"]] = nxt; nxt += 1
json.dump(dict(sorted(nums.items(), key=lambda kv: kv[1])), open(NUMF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for d in items:
    d["no"] = nums[d["id"]]
items.sort(key=lambda d: d["no"])

def preview(d):
    dst = os.path.join(PV, d["id"] + ".jpg")
    v = d.get("verified") or {}
    src = v.get("result") if isinstance(v, dict) else None
    src = os.path.join(ROOT, src) if src else None
    if not (src and os.path.exists(src)):
        src = d.get("preview_source")
        src = src if src and os.path.isabs(src) else (os.path.join(TD, src) if src else None)
    ok = False
    try:
        ok = os.path.exists(dst) and open(dst, 'rb').read(4) != b''
    except OSError:
        ok = False
    if src and os.path.exists(src) and (not ok or os.path.getmtime(src) > os.path.getmtime(dst)):
        im = Image.open(src).convert("RGB"); im.thumbnail((1200, 1200))
        for _ in range(10):   # 구글 드라이브 동기화가 파일을 잠깐 잡고 있으면 재시도
            try:
                im.save(dst, quality=90); break
            except PermissionError:
                time.sleep(2)
    return dst if os.path.exists(dst) else None

idx = []
for d in items:
    v = d.get("verified")
    idx.append({"no": d["no"], "id": d["id"], "name": d["name"], "category": d.get("category"),
                "looks_like": d.get("looks_like", []), "file": os.path.basename(d["_file"]),
                "verified": bool(v), "preview": preview(d) and f"previews1200/{d['id']}.jpg",
                **({"learn": d["learn"]} if d.get("learn") else {})})
json.dump(idx, open(os.path.join(TD, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- HTML
CAT = {"feature": "포토샵 기능", "texture": "질감", "text": "글자", "shape": "도형", "photo": "사진 보정", "composite": "합성",
       "background": "배경", "light": "빛·광택"}
E = lambda x: html.escape(' / '.join(map(str, x)) if isinstance(x, (list, tuple)) else ('' if x is None else str(x)))
rel = os.path.relpath(PV, os.path.dirname(OUT_HTML)).replace("\\", "/")
cards = []
for d, it in zip(items, idx):
    img = f'<img src="{rel}/{d["id"]}.jpg" alt="">' if it["preview"] else '<div class="noimg">미리보기 없음</div>'
    badge = '<span class="b ok">검증됨</span>' if it["verified"] else '<span class="b no">미검증 · 참고 그림</span>'
    src = "".join(f'<a href="{E(s["url"])}" target="_blank">{E(s["title"])}</a>' for s in d.get("source", []) if s.get("url"))
    cards.append(f'''<article class="card" data-cat="{E(d.get("category",""))}" data-text="{E(d["name"] + " " + " ".join(d.get("looks_like", [])))}">
  <div class="pic">{img}<span class="no">{d["no"]}</span></div>
  <div class="body">
    <h2>{E(d["name"])}</h2>
    <div class="meta"><span class="cat">{E(CAT.get(d.get("category"), d.get("category") or ""))}</span>{badge}</div>
    <ul>{"".join(f"<li>{E(x)}</li>" for x in d.get("looks_like", [])[:4])}</ul>
    <p class="use">쓰임: {E(", ".join(d.get("use_for", [])))}</p>
    {f'<p class="src">출처: {src}</p>' if src else ''}
  </div>
</article>''')

cats = sorted({d.get("category") for d in items if d.get("category")})
buttons = '<button class="on" data-c="">전체</button>' + "".join(f'<button data-c="{c}">{CAT.get(c, c)}</button>' for c in cats)
page = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>포토크래프트 견본</title>
<style>
:root{{--bg:#f6f4ef;--card:#fff;--ink:#1f2328;--sub:#667;--line:#e4e0d6;--accent:#e8590c;--ok:#2b8a3e;--no:#868e96}}
@media (prefers-color-scheme:dark){{:root{{--bg:#16181c;--card:#20242a;--ink:#e9ecef;--sub:#a0a7b0;--line:#30353d;--accent:#ff922b;--ok:#69db7c;--no:#adb5bd}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:Pretendard,"Noto Sans KR","Malgun Gothic",sans-serif}}
header{{padding:28px 16px 8px;max-width:1200px;margin:auto}}h1{{margin:0 0 6px;font-size:26px}}header p{{margin:0;color:var(--sub)}}
.bar{{max-width:1200px;margin:12px auto;padding:0 16px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}}
.bar button{{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:6px 14px;cursor:pointer;font:inherit}}
.bar button.on{{background:var(--accent);border-color:var(--accent);color:#fff}}
.bar input{{flex:1;min-width:180px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:8px 12px;font:inherit}}
main{{max-width:1200px;margin:auto;padding:8px 16px 40px;display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}}
.pic{{position:relative;aspect-ratio:4/3;background:#ddd;display:flex;align-items:center;justify-content:center}}
.pic img{{width:100%;height:100%;object-fit:cover}}.noimg{{color:#777}}
.no{{position:absolute;left:10px;top:10px;background:var(--accent);color:#fff;font-weight:800;font-size:22px;min-width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;padding:0 8px;box-shadow:0 2px 6px #0004}}
.body{{padding:12px 14px 14px}}h2{{font-size:17px;margin:0 0 6px}}
.meta{{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}}.cat,.b{{font-size:12px;border-radius:6px;padding:2px 8px;border:1px solid var(--line)}}
.b.ok{{color:var(--ok);border-color:var(--ok)}}.b.ap{{color:var(--accent);border-color:var(--accent)}}.b.no{{color:var(--no)}}
ul{{margin:0 0 8px;padding-left:18px;font-size:13.5px;line-height:1.5}}.use,.src{{font-size:12.5px;color:var(--sub);margin:4px 0 0}}
.src a{{color:var(--sub);display:block}}

</style></head><body>
<header><h1>포토크래프트 견본</h1><p>번호로 말해 주세요 — 예: “7번으로 썸네일 만들어줘”, “3번 느낌에 12번 글자”. 미검증은 강좌의 결과 그림이고, 처음 쓸 때 PhotoCraft로 검증해 바꿔 넣습니다. ‘포토샵 기능’은 모양이 아니라 사용법(리터칭·보정·누끼 등) — 사진은 왼쪽 ‘전’, 오른쪽 ‘후’. ({len(items)}개)</p></header>
<div class="bar">{buttons}<input id="q" placeholder="찾기: 금색, 종이, 그림자…"></div>
<main>{"".join(cards)}</main>
<script>
let cat="";const q=document.getElementById("q");
function f(){{const t=q.value.trim();document.querySelectorAll(".card").forEach(c=>{{c.style.display=(!cat||c.dataset.cat===cat)&&(!t||c.dataset.text.includes(t))?"":"none"}})}}
document.querySelectorAll(".bar button").forEach(b=>b.onclick=()=>{{document.querySelectorAll(".bar button").forEach(x=>x.classList.remove("on"));b.classList.add("on");cat=b.dataset.c;f()}});
q.oninput=f;
</script></body></html>'''
os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
open(OUT_HTML, "w", encoding="utf-8").write(page)
print(f"{len(items)}개 → {OUT_HTML}")
for it in idx:
    print(f"  {it['no']:>3}  {it['id']:32s} {'검증' if it['verified'] else '미검증'}  {'' if it['preview'] else '(미리보기 없음)'}")
