# -*- coding: utf-8 -*-
"""릴스분석 — 인스타 계정의 릴스를 모아 잘된 것과 못된 것을 견준다 (2026-12-14). 자세한 순서는 SKILL.md.

  teardown.py key [--make]                맨 먼저: Apify 토큰이 있나 (KEY_OK / KEY_NONE / KEY_BAD). --make = 빈 토큰 파일 만들기(토큰을 받은 뒤에만)
  teardown.py link <릴스 주소> [--file 영상.mp4] [--name 이름]   Apify 없이 릴스 하나만 (조회수·견주기·대본 없음)
  teardown.py who 1 2 3                   릴스 갤러리 번호 → 계정 이름
  teardown.py fetch 계정1,계정2 [--n 30] [--name 이름] [--go]   --go 없으면 예상 금액만
  teardown.py prep <폴더> [--deep 코드,코드] [--no-script]      표지·영상·장면·대본, 장면표_*.jpg, 분석.json 틀
  teardown.py build <폴더>                분석.json → index.html (틀 = references/template.html)
  teardown.py clean <폴더> [--apply]      다 본 영상(mp4)과 장면표만 지움, 장면·분석은 남김
  teardown.py formula list | add "공식" "본 곳" "못된 쪽" | result 번호 "써 본 곳과 결과"
"""
import argparse, datetime, io, json, math, os, pathlib, re, statistics, sys, time, urllib.error, urllib.request

PROJ = pathlib.Path(__file__).resolve().parents[4]
BASE = PROJ / "docs/90.reference/99.private/릴스뜯어보기"
KEY = PROJ / "config/apify.local.json"
TPL = pathlib.Path(__file__).resolve().parents[1] / "references/template.html"
BOOK = BASE / "공식장부.json"
GAL = PROJ / "docs/90.reference/92.clips/reels"
ACTOR = "apify~instagram-reel-scraper"
REEL, START, SCRIPT = 0.0026, 0.001, 0.048          # 무료 요금제 값 (2026-12-14), 대본은 시작된 1분마다
OLD_DAYS = 5                                         # 올린 지 이만큼 안 된 것은 못된 쪽에서 뺌


NONE = "KEY_NONE Apify 토큰 없음. 다른 방법으로 알아서 하지 말고 사용자에게 묻는다: 1) Apify 로 계정 분석  2) 릴스 링크 하나만 (SKILL.md 0단계)"


def load(p): return json.loads(pathlib.Path(p).read_text(encoding="utf-8-sig"))
def save(p, d): pathlib.Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def api(path, body=None):
    tok = (load(KEY).get("token") or "").strip() if KEY.exists() else ""
    if not tok:
        sys.exit(NONE)
    r = urllib.request.Request("https://api.apify.com/v2/" + path, data=None if body is None else json.dumps(body).encode(),
                               headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=90) as h:
            return json.load(h)
    except urllib.error.HTTPError as e:
        sys.exit(f"Apify 오류 {e.code}: {e.read()[:300].decode('utf-8', 'replace')}")


def left():
    d = api("users/me/limits")["data"]
    return d["limits"]["maxMonthlyUsageUsd"] - d["current"]["monthlyUsageUsd"]


def run(body, cap):
    r = api(f"acts/{ACTOR}/runs?maxTotalChargeUsd={cap:.2f}&timeout=420", body)["data"]
    end = time.time() + 450
    while time.time() < end:
        r = api("actor-runs/" + r["id"])["data"]
        if r["status"] not in ("READY", "RUNNING"):
            break
        time.sleep(8)
    if r["status"] != "SUCCEEDED":
        print("주의: 수집 상태", r["status"])
    return api(f"datasets/{r['defaultDatasetId']}/items?clean=true")


def get(url, limit=60_000_000):
    for k in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as h:
                b = h.read(limit)
                if len(b) == int(h.headers.get("Content-Length") or len(b)):
                    return b
        except Exception as e:
            err = e
            time.sleep(6 if "429" in str(e) else 3)
    print("  못 받음:", locals().get("err", "덜 받음"))
    return None


def folder(x):
    p = pathlib.Path(x)
    p = p if p.is_absolute() else (BASE / x if (BASE / x).exists() else PROJ / x)
    if not p.exists():
        sys.exit(f"폴더 없음: {p}")
    return p


def groups(d):
    g = {}
    for x in d:
        g.setdefault(x["u"], []).append(x)
    for v in g.values():
        v.sort(key=lambda x: -x["p"])
    return g


def pick(v, day):
    """위 3개, 아래 3개(올린 지 OLD_DAYS 안 된 것 뺌, 위와 겹치지 않게)"""
    lim = (datetime.date.fromisoformat(day) - datetime.timedelta(days=OLD_DAYS)).isoformat()
    return v[:3], [x for x in v[3:] if x["d"] <= lim][-3:]


def cmd_key(a):
    if a.make and not KEY.exists():
        KEY.parent.mkdir(exist_ok=True)
        KEY.write_text('{\n  "token": ""\n}\n', encoding="utf-8")
        print("KEY_FILE", KEY)
        return
    try:
        tok = (load(KEY).get("token") or "").strip() if KEY.exists() else ""
    except ValueError:
        sys.exit("KEY_BAD config/apify.local.json 모양이 깨짐 (따옴표·괄호 확인)")
    if not tok:
        print(NONE)
        return
    print(f"KEY_OK 이번 달 남은 한도 {left():.2f}달러")


def cmd_link(a):
    """Apify 없이 릴스 하나: yt-dlp 로 공개 릴스의 영상·글·좋아요·댓글 수. 막히면 사용자가 준 영상 파일(--file)"""
    import shutil
    m = re.search(r"instagram\.com/(?:[\w.]+/)?(?:reels?|p)/([\w-]+)", a.url) or sys.exit("인스타 릴스 주소가 아님")
    c, i = m.group(1), {}
    url = f"https://www.instagram.com/reel/{c}/"
    day = datetime.date.today()
    tmp = BASE / f"{day:%Y%m%d}_{a.name or c}"
    tmp.mkdir(parents=True, exist_ok=True)
    mp4 = tmp / f"{c}.mp4"
    try:
        import yt_dlp
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "socket_timeout": 30, "retries": 2, "format": "b[ext=mp4]/b", "outtmpl": str(mp4)}) as y:
            i = y.extract_info(url, download=not a.file)
    except Exception as e:
        print("링크로 못 받음:", str(e)[:200])
    if a.file:
        shutil.copy(a.file, mp4)
    if not mp4.exists():
        sys.exit("LINK_FAIL 인스타가 막았거나 비공개 릴스. 사용자에게 영상 파일을 받아 --file 로 다시 (로그인 정보를 받지 않는다)")
    d = datetime.date.fromtimestamp(i["timestamp"]) if i.get("timestamp") else day
    save(tmp / "수집.json", {"day": day.isoformat(), "mode": "link", "reels": [dict(c=c, u=i.get("channel") or "계정 모름", url=url, d=d.isoformat(), p=None,
         l=i.get("like_count"), m=i.get("comment_count"), s=0, t=i.get("description") or "", img=i.get("thumbnail"), vid=None)]})
    print(f"폴더 {tmp}\n{i.get('channel')} · 좋아요 {i.get('like_count')} · 댓글 {i.get('comment_count')} (조회수는 이 방법으로 못 받음)\n{(i.get('description') or '')[:600]}\n다음: prep")


def cmd_who(a):
    n = load(GAL / "_numbers.json") if (GAL / "_numbers.json").exists() else {}
    code = lambda u: (re.search(r"/(?:reels?|p)/([\w-]+)", str(u)) or [None, str(u)])[1]
    acc = {}
    for f in GAL.glob("*/reels.jsonl"):
        for l in f.read_text(encoding="utf-8").split("\n"):
            if l.strip():
                r = json.loads(l)
                acc[code(r.get("url"))] = r.get("account")
    inv = {str(v): k for k, v in n.items()}
    for x in a.no:
        print(x, acc.get(inv.get(str(x))) or "못 찾음")


def cmd_fetch(a):
    us = [u.strip().lstrip("@") for u in a.accounts.split(",") if u.strip()]
    cost = START + len(us) * a.n * REEL
    print(f"계정 {len(us)}개 × {a.n}개 = 많아야 {cost:.2f}달러 · 남은 한도 {left():.2f}달러 (깊게 볼 때 대본 값 따로, 1분에 {SCRIPT}달러)")
    if not a.go:
        print("예상만 봄. 하려면 --go")
        return
    raw = run({"username": us, "resultsLimit": a.n, "skipPinnedPosts": True}, math.ceil(cost * 100 + 1) / 100)
    d = [dict(c=x["shortCode"], u=x["ownerUsername"], url=x["url"], d=x["timestamp"][:10], p=x["videoPlayCount"], l=x.get("likesCount") or 0,
              m=x.get("commentsCount") or 0, s=round(x.get("videoDuration") or 0, 1), t=x.get("caption") or "", img=x.get("displayUrl"), vid=x.get("videoUrl"))
         for x in raw if x.get("videoPlayCount") is not None]
    if not d:
        sys.exit("받은 릴스 없음 (비공개 계정이거나 이름이 다름)")
    day = datetime.date.today()
    o = BASE / f"{day:%Y%m%d}_{a.name or us[0]}"
    o.mkdir(parents=True, exist_ok=True)
    save(o / "수집.json", {"day": day.isoformat(), "reels": d})
    print("폴더", o)
    for u in us:
        v = groups(d).get(u)
        if not v:
            print(f"\n## {u}: 받은 것 없음")
            continue
        med = statistics.median(x["p"] for x in v)
        print(f"\n## {u} {len(v)}개 · 조회 중간값 {med:,.0f}")
        for x in v:
            print(f"{x['c']} {x['d'][5:]} {x['p']:>9,} {x['p'] / med:5.1f}배 ♥{x['l']:,} 댓{x['m']:,} {x['s']:.0f}초 | {x['t'].splitlines()[0][:60] if x['t'] else ''}")
    print(f"\n남은 한도 {left():.2f}달러 · 다음: prep (영상 주소는 며칠 안에 막힘)")


def frames(mp4, out, code, sheet):
    """0.5초마다 장면 사진 + 화면 바뀌는 때 + 장면표 (opencv, ffmpeg 없이)"""
    import cv2, numpy as np
    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    i, nxt, n, prev, cuts, small = 0, 0.0, 0, None, [], []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        t = i / fps
        g = cv2.resize(im, (64, 114)).astype(np.int16)
        if prev is not None and t > .3 and np.abs(g - prev).mean() > 28 and (not cuts or t - cuts[-1] > .4):
            cuts.append(round(t, 1))
        prev = g
        if t >= nxt:
            n += 1
            w = cv2.resize(im, (360, int(im.shape[0] * 360 / im.shape[1])))
            cv2.imencode(".jpg", w, [cv2.IMWRITE_JPEG_QUALITY, 78])[1].tofile(str(out / f"{code}_{n:03d}.jpg"))
            small.append((t, cv2.resize(w, (180, 320))))
            nxt += .5
        i += 1
    cap.release()
    step = max(1, round(len(small) / 40))
    s = small[::step]
    k = 10
    S = np.full((-(-len(s) // k) * 325, k * 183, 3), 255, np.uint8)
    for j, (t, w) in enumerate(s):
        y, x = j // k * 325, j % k * 183
        cv2.putText(w, f"{t:.1f}", (4, 16), 0, .5, (0, 0, 255), 2)
        S[y:y + 320, x:x + 180] = w
    cv2.imencode(".jpg", S, [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tofile(str(sheet))
    return cuts, n, round(i / fps, 1)


def cmd_prep(a):
    from PIL import Image
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)     # 낮은 우선순위
    o = folder(a.folder)
    j = load(o / "수집.json")
    D = {x["c"]: x for x in j["reels"]}
    G = groups(j["reels"]) if j.get("mode") != "link" else {"": j["reels"]}
    (o / "표지").mkdir(exist_ok=True)
    (o / "장면").mkdir(exist_ok=True)
    link = j.get("mode") == "link"
    for v in [] if link else G.values():
        for x in sum(pick(v, j["day"]), []):
            p = o / "표지" / f"{x['c']}.jpg"
            if not p.exists():
                b = get(x["img"])
                if b:
                    im = Image.open(io.BytesIO(b)).convert("RGB")
                    im.thumbnail((240, 430))
                    im.save(p, quality=82)
                time.sleep(3)                                                    # 잇달아 받으면 429
    deep = a.deep.split(",") if a.deep else [v[0]["c"] for v in G.values()]
    A = load(o / "분석.json") if (o / "분석.json").exists() else {"deep": [], "formulas": []}
    for c in deep:
        mp4 = o / f"{c}.mp4"
        if not mp4.exists():
            b = get(D[c]["vid"])
            if not b:
                print(c, "영상을 못 받음 → 다른 릴스를 --deep 으로")
                continue
            mp4.write_bytes(b)
        cuts, n, L = frames(mp4, o / "장면", c, o / f"장면표_{c}.jpg")
        e = next((x for x in A["deep"] if x["c"] == c), None)
        if not e:
            e = dict(c=c, n="", acts=[], why=[], use="", no="", say="", at=[])
            A["deep"].append(e)
        e.update(L=L, cut=cuts, fn=n)
        print(f"{c} {L}초 · 화면 바뀜 {len(cuts)}번 {cuts} · 장면표_{c}.jpg")
    need = [] if a.no_script or link else [e["c"] for e in A["deep"] if not e["say"] and e["c"] in deep]
    if need:
        cost = START + sum(REEL + math.ceil(D[c]["s"] / 60) * SCRIPT for c in need)
        print(f"대본 {len(need)}개, 많아야 {cost:.2f}달러")
        for x in run({"username": [D[c]["url"] for c in need], "resultsLimit": 1, "includeTranscript": True}, math.ceil(cost * 100 + 1) / 100):
            for e in A["deep"]:
                if e["c"] == x.get("shortCode"):
                    e["say"] = x.get("transcript") or ""
                    print("##", e["c"], e["say"] or "(말 없음)")
    save(o / "분석.json", A)
    print("다음: 장면표를 보고 분석.json 을 채운 뒤 build")


def lines(say, at, L):
    """대본을 짧은 줄로 나누고, 자막에서 본 [초, 그때 글자] 사이를 글자 수로 나눠 시간을 매긴다"""
    if not say:
        return []
    P = [(0, 0.0)]
    for t, w in sorted(at):
        k = say.find(w, P[-1][0])
        if k < 0:
            print(f"  시간 맞추기: 대본에 없는 말 「{w}」({t}초) 건너뜀")
        elif k > P[-1][0] and t > P[-1][1]:
            P.append((k, float(t)))
    P.append((len(say), L))
    out, st = [], 0
    for m in re.finditer(r"\S+\s*", say):
        n = m.end() - st
        w = m.group().strip()
        if n >= 34 or (n >= 8 and w[-1] in ".?!") or (n >= 18 and w[-1] == ",") or m.end() == len(say):
            for (a, ta), (b, tb) in zip(P, P[1:]):
                if a <= st <= b:
                    out.append([round(ta + (st - a) / max(1, b - a) * (tb - ta), 1), say[st:m.end()].strip()])
                    break
            st = m.end()
    return out


def cmd_build(a):
    o = folder(a.folder)
    j, A = load(o / "수집.json"), load(o / "분석.json")
    D = {x["c"]: x for x in j["reels"]}
    link = j.get("mode") == "link"
    G = {} if link else groups(j["reels"])
    first = lambda x, n: (x["t"].splitlines() or [""])[0][:n]
    acc = []
    for u, v in G.items():
        med = statistics.median(x["p"] for x in v)
        top, low = pick(v, j["day"])
        card = lambda x, g: dict(c=x["c"], u=x["url"], g=g, t=first(x, 48), p=x["p"], s=round(x["s"]), r=round(x["p"] / med, 1), img=(o / "표지" / f"{x['c']}.jpg").exists())
        acc.append(dict(u=u, med=med, bars=[[x["p"], x["url"], first(x, 40)] for x in v], cards=[card(x, 1) for x in top] + [card(x, 0) for x in low]))
    V = []
    for e in A["deep"]:
        bad = [k for k in ("n", "acts", "why", "use", "no") if not e.get(k)]
        if bad:
            sys.exit(f"{e['c']} 분석.json 빈칸: {bad}")
        if e["acts"][0][0] != 0 or any(abs(p[1] - q[0]) > .05 for p, q in zip(e["acts"], e["acts"][1:])):
            sys.exit(f"{e['c']} 막 시간이 이어지지 않음")
        x = D[e["c"]]
        tag = "릴스 하나만 봄 · 견준 릴스 없음" if link else f"평소의 {x['p'] / statistics.median(y['p'] for y in G[x['u']]):.0f}배"
        V.append({**{k: e[k] for k in ("c", "n", "L", "cut", "fn", "acts", "why", "use", "no")}, "u": x["u"], "x": tag, "p": x["p"], "l": x["l"], "m": x["m"],
                  "d": x["d"], "url": x["url"], "mp4": (o / f"{e['c']}.mp4").exists(), "tx": lines(e.get("say", ""), e.get("at", []), e["L"])})
    js = lambda d: json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    h = TPL.read_text(encoding="utf-8").replace("/*DATA*/", f"const A={js(acc)},V={js(V)},F={js(A.get('formulas', []))},DAY={js(j['day'])};")
    (o / "index.html").write_text(h, encoding="utf-8")
    print("만듦", (o / "index.html").relative_to(PROJ).as_posix())


def cmd_clean(a):
    o = folder(a.folder)
    L = [*o.glob("*.mp4"), *o.glob("장면표_*.jpg")]
    print(f"{len(L)}개 {sum(p.stat().st_size for p in L) / 1e6:.0f}MB:", *[p.name for p in L])
    if a.apply:
        for p in L:
            p.unlink()
        if (o / "분석.json").exists():
            cmd_build(a)
        print("지움")


def cmd_formula(a):
    B = load(BOOK) if BOOK.exists() else []
    if a.op == "add":
        f, good, bad = a.rest
        x = next((x for x in B if x["f"] == f), None)
        if x:
            x["good"] += " / " + good
            x["bad"] += " / " + bad
        else:
            B.append(dict(no=len(B) + 1, f=f, good=good, bad=bad, day=datetime.date.today().isoformat(), used=[]))
    elif a.op == "result":
        x = next((x for x in B if str(x["no"]) == a.rest[0]), None) or sys.exit("그 번호 없음")
        x["used"].append(f"{datetime.date.today()} {a.rest[1]}")
    if a.op != "list":
        BASE.mkdir(parents=True, exist_ok=True)
        save(BOOK, B)
    for x in B:
        print(f"{x['no']}. {x['f']} | 본 곳: {x['good']} | 못된 쪽: {x['bad']} | 써 본 결과: {' / '.join(x['used']) or '아직'}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("key"); p.add_argument("--make", action="store_true")
    p = s.add_parser("link"); p.add_argument("url"); p.add_argument("--file"); p.add_argument("--name")
    p = s.add_parser("who"); p.add_argument("no", nargs="+")
    p = s.add_parser("fetch"); p.add_argument("accounts"); p.add_argument("--n", type=int, default=30); p.add_argument("--name"); p.add_argument("--go", action="store_true")
    p = s.add_parser("prep"); p.add_argument("folder"); p.add_argument("--deep"); p.add_argument("--no-script", action="store_true")
    p = s.add_parser("build"); p.add_argument("folder")
    p = s.add_parser("clean"); p.add_argument("folder"); p.add_argument("--apply", action="store_true")
    p = s.add_parser("formula"); p.add_argument("op", choices=["list", "add", "result"]); p.add_argument("rest", nargs="*")
    a = ap.parse_args()
    globals()["cmd_" + a.cmd](a)
