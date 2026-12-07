"""네이버 블로그 '본문 이미지' 중 글자를 얹은(편집한) 이미지만 수집 — 업종별. 갤러리는 collect_thumbs.py --html 로.

usage: python -X utf8 -u collect_inner.py <OUT_DIR> <cats.json> [--per 100] [--max-per-post 4] [--min 5] [--only 시술,학원]
  cats.json: {"그룹": {"분류": ["검색어", ...], ...}, ...}
  흐름(분류마다, per개 찰 때까지): 검색 → 글마다 본문 이미지 전부 내려받기(_stage) → 윈도 OCR(ocr_text.ps1)로 글자 수 측정
        → 글자 min자 이상인 것만 img/NNNN.jpg 로 (한 글에서 최대 max-per-post장) → data.json. 나머지는 삭제.
  같은 글·같은 이미지는 다시 받지 않음(data.json + rejected.json). 이어하기 가능.
"""
import html as H_, io, json, os, re, shutil, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/keyword/scripts"))
import requests
from PIL import Image

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
      "Referer": "https://blog.naver.com/"}
SKIP = ("storep-phinf", "dthumb-phinf", "blogpfthumb", "ssl.pstatic.net/static", "spc.gif", "sticker", "map.pstatic", "simg.pstatic")

args, opts = [], {}
it = iter(sys.argv[1:])
for a in it:
    if a.startswith("--"):
        opts[a[2:]] = next(it)
    else:
        args.append(a)
OUT = os.path.abspath(args[0]); CATS = json.load(open(args[1], encoding="utf-8"))
PER, MAXP, MIN = int(opts.get("per", 100)), int(opts.get("max-per-post", 4)), int(opts.get("min", 5))
ONLY = set(opts["only"].split(",")) if "only" in opts else None
KEEP_ALL = opts.get("keep-all") == "1"   # 시험용: 거르지 않고 전부 남김(점수 비교)
IMG, STG = os.path.join(OUT, "img"), os.path.join(OUT, "_stage")
DJ, RJ = os.path.join(OUT, "data.json"), os.path.join(OUT, "rejected.json")
data = json.load(open(DJ, encoding="utf-8")) if os.path.exists(DJ) else []
rej = json.load(open(RJ, encoding="utf-8")) if os.path.exists(RJ) else {"links": [], "srcs": []}
OCR = os.path.join(os.path.dirname(__file__), "ocr_text.ps1")


def retry(fn):
    for _ in range(5):
        try:
            return fn()
        except OSError:
            time.sleep(3)
    return None


def dump(obj, path):
    retry(lambda: json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1))


def body_images(blog, log):
    t = requests.get(f"https://blog.naver.com/PostView.naver?blogId={blog}&logNo={log}", headers=UA, timeout=20).text
    m = re.search(r'<div class="se-main-container"(.*)', t, re.S) or re.search(r'class="se_component_wrap(.*)', t, re.S) \
        or re.search(r'id="postViewArea"(.*)', t, re.S)
    out = []
    for src in re.findall(r'(?:data-lazy-src|src)="(https://[^"]*pstatic[^"]*)"', m.group(1) if m else t):
        if not any(k in src for k in SKIP) and ("postfiles" in src or "blogfiles" in src or "phinf" in src):
            src = re.sub(r"\?type=.*$", "", src)
            if src not in out:
                out.append(src)
    return out


def ocr_stage():
    oj = os.path.join(STG, "_ocr.json")
    if os.path.exists(oj):
        os.remove(oj)
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", OCR, "-Dir", STG, "-Out", oj],
                   check=True, stdout=subprocess.DEVNULL)
    return json.load(open(oj, encoding="utf-8-sig"))


from keyword_cli import search_endpoint
url, hdr, _ = search_endpoint("blog")
for group, cats in CATS.items():
    for cat, queries in cats.items():
        if ONLY and cat not in ONLY:
            continue
        have = sum(d.get("topic") == cat for d in data)
        for q in queries:
            if have >= PER:
                break
            try:
                items = requests.get(url, params={"query": q, "display": 100, "sort": "sim"}, headers=hdr, timeout=10).json().get("items", [])
            except Exception:
                items = []
            seen_post = {d["link"] for d in data} | set(rej["links"])
            seen_img = {d["src"] for d in data} | set(rej["srcs"])
            # 10개 글씩 묶어 내려받기 → OCR → 고르기
            for b0 in range(0, len(items), 10):
                if have >= PER:
                    break
                shutil.rmtree(STG, ignore_errors=True); os.makedirs(STG, exist_ok=True)
                meta, k = {}, 0
                for x in items[b0:b0 + 10]:
                    m = re.search(r"blog\.naver\.com/([A-Za-z0-9_-]+)/(\d+)", x["link"])
                    if not m:
                        continue
                    link = f"https://blog.naver.com/{m.group(1)}/{m.group(2)}"
                    if link in seen_post:
                        continue
                    seen_post.add(link); rej["links"].append(link)       # 결과와 상관없이 다시 안 봄
                    try:
                        srcs = body_images(m.group(1), m.group(2)); time.sleep(0.3)
                    except Exception:
                        continue
                    for i, src in enumerate(srcs[:30]):
                        if src in seen_img:
                            continue
                        seen_img.add(src)
                        try:
                            im = Image.open(io.BytesIO(requests.get(src + "?type=w773", headers=UA, timeout=20).content)).convert("RGB")
                        except Exception:
                            continue
                        if min(im.size) < 300:
                            continue
                        w, h = im.size; im.thumbnail((480, 480)); k += 1
                        key = f"s{k:04d}"; im.save(os.path.join(STG, key + ".jpg"), quality=85)
                        meta[key] = {"link": link, "src": src, "idx": i + 1, "n": len(srcs), "w": w, "h": h,
                                     "title": H_.unescape(re.sub("<.*?>", "", x["title"])), "blog": x.get("bloggername", m.group(1)),
                                     "blogId": m.group(1), "date": x.get("postdate", "")}
                if not meta:
                    continue
                o = ocr_stage()
                per_post = {}
                os.makedirs(IMG, exist_ok=True)
                for key in sorted(meta, key=lambda s: -o.get(s, {}).get("big", 0)):   # 큰 글자 많은 순
                    r, mt = o.get(key, {}), meta[key]
                    if KEEP_ALL:
                        if have >= PER:
                            continue
                    elif r.get("big", 0) < MIN or r.get("c", 0) > 160 or per_post.get(mt["link"], 0) >= MAXP or have >= PER:
                        continue
                    no = max([d["no"] for d in data] + [rej.get("maxno", 0)]) + 1
                    if retry(lambda: shutil.move(os.path.join(STG, key + ".jpg"), os.path.join(IMG, f"{no:04d}.jpg"))) is None:
                        continue
                    per_post[mt["link"]] = per_post.get(mt["link"], 0) + 1; have += 1
                    data.append(dict(mt, no=no, group=group, topic=cat, query=q, ocr=r.get("c"), big=r.get("big"), mh=r.get("mh"), text=r.get("t", "")[:120]))
                rej["srcs"] += [mt["src"] for key, mt in meta.items() if key not in {}]   # 본 이미지는 다시 안 받음
                rej["maxno"] = max([d["no"] for d in data] + [rej.get("maxno", 0)])
                dump(data, DJ); dump(rej, RJ)
            print(f"## [{cat}] {q}: 분류 {have}/{PER}, 전체 {len(data)}", flush=True)
shutil.rmtree(STG, ignore_errors=True)
print("끝", len(data))
