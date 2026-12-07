"""네이버 블로그 검색 → 글마다 대표(첫 본문) 이미지를 썸네일로 수집 → 갤러리 HTML(주제별 분류).

usage:
  python -X utf8 collect_thumbs.py <OUT_DIR> "검색어1" "검색어2" ... [--n 30] [--topic 이름 --group 대주제] [--per 100]
  python -X utf8 collect_thumbs.py <OUT_DIR> --topics [--per 100] [--only 영화,맛집]
      → config/naver_topics.json 의 주제마다 per개씩 (주제명을 '·'로 나눈 말 + '추천'·'후기'·'리뷰'로 검색)
      → 이미 per개가 있는 주제는 건너뜀(이어하기 가능)
  python -X utf8 collect_thumbs.py <OUT_DIR> --sheet [--cols 10] [--topic 이름]  → _sheet_NN.jpg (번호 표시, 고르기용)
  python -X utf8 collect_thumbs.py <OUT_DIR> --keep 1,2,5-9 [--topic 이름]      → 그 주제에서 고른 것만 남김
  python -X utf8 collect_thumbs.py <OUT_DIR> --html "제목"                      → index.html (대주제·주제 필터, 검색)
저장: OUT_DIR/img/NNNN.jpg (긴 변 480, 화질 85), OUT_DIR/data.json. 같은 글·같은 이미지는 건너뜀. 요청 사이 0.3초.
"""
import html as H_, json, os, re, sys, time, io
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/keyword/scripts"))
import requests
from PIL import Image, ImageDraw, ImageFont

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
      "Referer": "https://blog.naver.com/"}
SKIP = ("storep-phinf", "dthumb-phinf", "blogpfthumb", "ssl.pstatic.net/static", "spc.gif", "sticker", "map.pstatic", "simg.pstatic")
FLAGS = ("sheet", "topics", "ocr")

args, opts = [], {}
it = iter(sys.argv[1:])
for a in it:
    if a.startswith("--"):
        opts[a[2:]] = True if a[2:] in FLAGS else next(it)
    else:
        args.append(a)
OUT = os.path.abspath(args[0]); qs = args[1:]
IMG = os.path.join(OUT, "img"); os.makedirs(IMG, exist_ok=True)
DJ = os.path.join(OUT, "data.json")
data = json.load(open(DJ, encoding="utf-8")) if os.path.exists(DJ) else []
RJ = os.path.join(OUT, "rejected.json")        # 걸러 낸 글·이미지 — 다시 수집하지 않음
rejected = json.load(open(RJ, encoding="utf-8")) if os.path.exists(RJ) else {"links": [], "srcs": []}


def reject(items):
    rejected["links"] += [d["link"] for d in items]; rejected["srcs"] += [d["src"] for d in items]
    rejected["maxno"] = max([d["no"] for d in items + data] + [rejected.get("maxno", 0)])   # 번호 재사용 막기
    json.dump(rejected, open(RJ, "w", encoding="utf-8"), ensure_ascii=False)


def fname(no):
    p = os.path.join(IMG, f"{no:04d}.jpg")
    old = os.path.join(IMG, f"{no:03d}.jpg")
    if not os.path.exists(p) and os.path.exists(old):
        os.rename(old, p)
    return p


def save():
    json.dump(data, open(DJ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def first_image(blog, log):
    t = requests.get(f"https://blog.naver.com/PostView.naver?blogId={blog}&logNo={log}", headers=UA, timeout=20).text
    m = re.search(r'<div class="se-main-container"(.*)', t, re.S) or re.search(r'class="se_component_wrap(.*)', t, re.S) \
        or re.search(r'id="postViewArea"(.*)', t, re.S)
    body = m.group(1) if m else t
    for src in re.findall(r'(?:data-lazy-src|src)="(https://[^"]*pstatic[^"]*)"', body):
        if not any(k in src for k in SKIP) and ("postfiles" in src or "blogfiles" in src or "phinf" in src):
            return re.sub(r"\?type=.*$", "", src)
    return None


def collect(queries, topic="", group="", per=10 ** 6, n=30):
    from keyword_cli import search_endpoint
    url, h, _ = search_endpoint("blog")
    seen_post = {d["link"] for d in data} | set(rejected["links"]); seen_img = {d["src"] for d in data} | set(rejected["srcs"])
    have = sum(d.get("topic") == topic for d in data) if topic else 0
    for q in queries:
        if have >= per:
            break
        items = []
        for start in range(1, n + 1, 100):
            try:
                r = requests.get(url, params={"query": q, "display": min(100, n), "start": start, "sort": "sim"}, headers=h, timeout=10).json()
                items += r.get("items", [])
            except Exception:
                pass
        got = 0
        for x in items:
            if have >= per:
                break
            m = re.search(r"blog\.naver\.com/([A-Za-z0-9_-]+)/(\d+)", x["link"])
            if not m or x["link"] in seen_post:
                continue
            seen_post.add(x["link"])
            try:
                src = first_image(m.group(1), m.group(2)); time.sleep(0.3)
                if not src or src in seen_img:
                    continue
                b = requests.get(src + "?type=w966", headers=UA, timeout=20).content
                im = Image.open(io.BytesIO(b)).convert("RGB")
            except Exception:
                continue
            if min(im.size) < 300:
                continue
            seen_img.add(src)
            no = max([d["no"] for d in data] + [rejected.get("maxno", 0)]) + 1
            w, hh = im.size
            im.thumbnail((480, 480))
            for k in range(5):   # 구글 드라이브 폴더가 잠깐 사라지는 경우가 있음 → 다시 만들고 재시도
                try:
                    os.makedirs(IMG, exist_ok=True); im.save(fname(no), quality=85); break
                except OSError:
                    time.sleep(3)
            else:
                continue
            data.append({"no": no, "group": group, "topic": topic, "title": H_.unescape(re.sub("<.*?>", "", x["title"])),
                         "blog": x.get("bloggername", m.group(1)), "blogId": m.group(1),
                         "link": f"https://blog.naver.com/{m.group(1)}/{m.group(2)}", "date": x.get("postdate", ""),
                         "query": q, "src": src, "w": w, "h": hh})
            got += 1; have += 1
        for k in range(5):
            try:
                save(); break
            except OSError:
                time.sleep(3)
        print(f"## [{topic}] {q}: +{got} (주제 {have}, 전체 {len(data)})", flush=True)


per = int(opts.get("per", 10 ** 6))
if qs:
    collect(qs, opts.get("topic", ""), opts.get("group", ""), per, int(opts.get("n", 30)))

if "topics" in opts:
    T = json.load(open(os.path.join(ROOT, "config/naver_topics.json"), encoding="utf-8"))
    only = set(str(opts["only"]).split(",")) if "only" in opts else None
    for group, topics in T.items():
        for topic in topics:
            if only and topic not in only:
                continue
            parts = [p.strip() for p in topic.split("·")]
            suf = (" 추천", " 후기", " 리뷰", " 정보", " 모음", " 정리", " 꿀팁", " 방법", " 베스트", " 총정리", " 순위", " 소개", " 가이드", " 비교")
            queries = parts + [p + x for x in suf for p in parts]
            collect(queries, topic, group, per, n=100)

sel = [d for d in data if not opts.get("topic") or d.get("topic") == opts["topic"]]
if "sheet" in opts:
    cols, cw, ch = int(opts.get("cols", 10)), 200, 250
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 24)
    per_s = cols * 5
    for si in range(0, len(sel), per_s):
        part = sel[si:si + per_s]
        rows = (len(part) + cols - 1) // cols
        S = Image.new("RGB", (cols * cw, rows * ch), "#333")
        for i, d in enumerate(part):
            im = Image.open(fname(d["no"])); im.thumbnail((cw - 6, ch - 6))
            x, y = (i % cols) * cw + 3, (i // cols) * ch + 3
            S.paste(im, (x, y)); dr = ImageDraw.Draw(S)
            dr.rectangle([x, y, x + 70, y + 30], fill="#ffeb3b"); dr.text((x + 4, y + 2), str(d["no"]), fill="black", font=font)
        S.save(os.path.join(OUT, f"_sheet_{si // per_s + 1:02d}.jpg"), quality=80)
    print("sheets:", (len(sel) + per_s - 1) // per_s)

if "keep" in opts:
    keep = set()
    for p in str(opts["keep"]).split(","):
        a, _, b = p.partition("-"); keep |= set(range(int(a), int(b or a) + 1))
    drop = {d["no"] for d in sel if d["no"] not in keep}
    for no in drop:
        f = fname(no)
        if os.path.exists(f):
            os.remove(f)
    reject([d for d in data if d["no"] in drop])
    data = [d for d in data if d["no"] not in drop]; save(); print("남김", len(data), "(삭제", len(drop), ")")

if "ocr" in opts:   # 윈도 OCR로 글자 수를 재서 글자가 거의 없는 '그냥 사진'을 뺀다 (--min 5, 기존 수집 주제는 그대로)
    import subprocess
    oj = os.path.join(OUT, "ocr.json")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    os.path.join(os.path.dirname(__file__), "ocr_text.ps1"), "-Dir", IMG, "-Out", oj], check=True)
    o = json.load(open(oj, encoding="utf-8-sig")); mn = int(opts.get("min", 5))
    for d in data:
        r = o.get(f"{d['no']:04d}")
        if r:
            d["ocr"] = r["c"]
    drop = [d for d in data if d.get("group") != "기존 수집" and d.get("ocr", 99) < mn]
    for d in drop:
        f = fname(d["no"])
        if os.path.exists(f):
            os.remove(f)
    reject(drop)
    data = [d for d in data if d not in drop]; save()
    import collections
    c = collections.Counter(d.get("topic") for d in data)
    print("OCR 제외", len(drop), "→ 남음", len(data)); print(dict(c))

if "html" in opts:
    title = opts["html"]
    T = json.load(open(os.path.join(ROOT, "config/naver_topics.json"), encoding="utf-8"))
    order = [(g, t) for g, ts in T.items() for t in ts]
    extra = sorted({(d.get("group", ""), d.get("topic", "")) for d in data} - set(order))
    order += extra
    cnt = {}
    for d in data:
        cnt[(d.get("group", ""), d.get("topic", ""))] = cnt.get((d.get("group", ""), d.get("topic", "")), 0) + 1
    groups = []
    for g, t in order:
        if g not in groups and any(gg == g for gg, _ in cnt):
            groups.append(g)
    # 릴스 갤러리와 같은 형태: 1줄 = 제목·검색·개수, 2줄 = 같은 폭 선택 상자(그룹·분야·정렬). 선택 상자는 서로 연결(있는 것만 개수와 함께)
    key = {gt: i for i, gt in enumerate(order)}
    rows = sorted(data, key=lambda d: (key.get((d.get("group", ""), d.get("topic", "")), 999), d["no"]))
    cards = "\n".join(
        f'<a class="card" href="{d["link"]}" target="_blank" rel="noopener" data-n="{d["no"]}" data-d="{d["date"]}" data-g="{H_.escape(d.get("group", ""))}" '
        f'data-t="{H_.escape(d.get("topic", ""))}" data-s="{H_.escape((d["title"] + " " + d["blog"] + " " + d.get("query", "")).lower())}">'
        f'<span class="no">{d["no"]}</span><span class="tp">{H_.escape(d.get("topic", ""))}</span>'
        f'<img loading="lazy" src="img/{d["no"]:04d}.jpg" alt=""><div class="meta"><b>{H_.escape(d["title"])}</b>'
        f'<small>{H_.escape(d["blog"])} · {d["date"][:4]}.{d["date"][4:6]}.{d["date"][6:]} · {d["w"]}×{d["h"]}</small></div></a>'
        for d in rows)
    order_js = json.dumps({g: [t for gg, t in order if gg == g and (g, t) in cnt] for g in groups}, ensure_ascii=False)
    page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{H_.escape(title)}</title><style>
:root{{--bg:#f4f3ef;--fg:#1d1d1b;--mut:#6b6b66;--card:#fff;--line:#e2e0da;--acc:#d9480f}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151514;--fg:#ecebe7;--mut:#9a9893;--card:#212120;--line:#34332f;--acc:#ff8a4c}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 "Pretendard","Malgun Gothic",sans-serif}}
header.top{{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 16px}}
.bar{{max-width:1500px;margin:0 auto;display:flex;gap:10px;align-items:center}}.bar+.bar{{margin-top:8px}}
h1{{font-size:18px;margin:0 12px 0 0;white-space:nowrap}}
input,select{{font:inherit;color:var(--fg);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px 10px}}
input[type=search]{{flex:1;min-width:0}}
.count{{color:var(--mut);font-size:13px;white-space:nowrap;min-width:90px;text-align:right}}
.sels{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;flex:1}}.sels select{{width:100%;min-width:0}}
main{{max-width:1500px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px;padding:14px 16px 60px}}
.card{{position:relative;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;text-decoration:none;color:inherit;display:flex;flex-direction:column;transition:transform .12s}}
.card:hover{{transform:translateY(-2px)}}.card img{{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:top;background:#ddd;display:block}}
.no{{position:absolute;top:8px;left:8px;background:#ffeb3b;color:#000;font-weight:800;font-size:13px;padding:2px 7px;border-radius:6px}}
.tp{{position:absolute;top:8px;right:8px;background:rgba(0,0,0,.7);color:#fff;font-size:12px;padding:2px 8px;border-radius:20px}}
.meta{{padding:9px 11px 11px;display:flex;flex-direction:column;gap:4px}}.meta b{{font-size:14px;line-height:1.35;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.meta small{{color:var(--mut);font-size:12px}}
.empty{{grid-column:1/-1;color:var(--mut);padding:40px;text-align:center}}
</style></head><body>
<header class="top"><div class="bar">
  <h1>{H_.escape(title)}</h1>
  <input type="search" id="q" placeholder="검색: 번호(예: 350) · 제목 · 블로그 · 검색어">
  <span class="count" id="cnt"></span>
</div><div class="bar"><div class="sels">
  <select id="fGroup"></select>
  <select id="fTopic"></select>
  <select id="sort"><option value="num">번호순</option><option value="topic">분야순</option><option value="new">최신순</option></select>
</div></div></header>
<main id="g">{cards}<div class="empty" id="e" hidden>조건에 맞는 썸네일이 없습니다</div></main>
<script>
history.scrollRestoration='manual';
const ORDER={order_js};
const $=s=>document.querySelector(s),esc=s=>String(s??'').replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
const C=[...document.querySelectorAll('.card')];const TOPIC_ORDER=C.slice();
function opts(id,allLabel,items){{const el=$(id),cur=el.value;
  el.innerHTML=`<option value="">${{allLabel}}</option>`+items.filter(([v,,n])=>n||v===cur).map(([v,l,n])=>`<option value="${{esc(v)}}">${{esc(l)}} (${{n}})</option>`).join('');
  el.value=items.some(([v,,n])=>v===cur&&n)?cur:'';}}
function refresh(){{const g=$('#fGroup').value;
  opts('#fGroup','그룹 전체',Object.keys(ORDER).map(x=>[x,x,C.filter(c=>c.dataset.g===x).length]));
  const topics=g?ORDER[g]:Object.values(ORDER).flat();
  opts('#fTopic',g?g+' 전체':'분야 전체',topics.map(t=>[t,t,C.filter(c=>c.dataset.t===t&&(!g||c.dataset.g===g)).length]));}}
function render(){{refresh();
  const g=$('#fGroup').value,t=$('#fTopic').value,terms=$('#q').value.trim().toLowerCase().split(/\s+/).filter(Boolean),sort=$('#sort').value;
  const nums=terms.filter(w=>/^#?\d+$/.test(w)).map(w=>+w.replace('#',''));let n=0;
  C.forEach(c=>{{const v=nums.length?nums.includes(+c.dataset.n):(!g||c.dataset.g===g)&&(!t||c.dataset.t===t)&&terms.every(w=>c.dataset.s.includes(w));c.style.display=v?'':'none';if(v)n++}});
  const L=sort==='topic'?TOPIC_ORDER:C.slice().sort((a,b)=>sort==='new'?b.dataset.d.localeCompare(a.dataset.d):a.dataset.n-b.dataset.n);
  const m=$('#g');L.forEach(c=>m.appendChild(c));m.appendChild($('#e'));
  $('#cnt').textContent=n+' / '+C.length+'개';$('#e').hidden=n>0;scrollTo(0,0);}}
$('#fGroup').addEventListener('input',()=>{{$('#fTopic').value='';render()}});
['#q','#fTopic','#sort'].forEach(s=>$(s).addEventListener('input',render));
{{const u=new URLSearchParams(location.search).get('q');if(u){{$('#q').value=u;render()}}}}
render();
</script></body></html>"""
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page); print("html", len(data))
