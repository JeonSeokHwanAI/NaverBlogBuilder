"""네이버 블로그 일을 조용한 브라우저(vscode-quiet-browser)로 한다.

  naver.py latest <블로그아이디> ...        최신 글 주소·제목 (공개 RSS, 브라우저 안 씀)
  naver.py likers <글주소>                  좋아요 누른 사람 (공개 화면 주소, 비공식, 최대 50명)
  naver.py visit <글주소> ... [--like] [--any]
        차례로 열어 서로이웃·하트를 본다. --like 면 서로이웃 글에 좋아요 1개씩 (--any: 서로이웃 아니어도)
  naver.py buddy <블로그아이디> ... [--group 그룹 --msg-file utf8파일 --send]
        --send 가 없으면 신청할 수 있는지만 본다. 있으면 서로이웃을 신청한다
  naver.py write                            글쓰기 화면을 연다 (글은 넣지 않는다)
  naver.py read                             글쓰기 화면의 문단을 번호와 함께 읽기
  naver.py edit "옛말=>새말" ... [--all]      글 속 낱말·문장을 한 번에 바꾸기 (0.1초 안팎, 사진은 그대로). 한 곳만 있어야 바뀜, --all 이면 모두
  naver.py lines --out <파일>               글 전체를 한 줄 = 한 문단으로 꺼냄. 사진 등은 [[1:image]] 한 줄
  naver.py put <파일> [--title 제목]        고친 줄들을 한 번에 넣기. 같은 문단은 서식 그대로, [[…]] 줄은 순서대로 모두 있어야 함
  naver.py style "문단 앞부분" [--words 그중 낱말] [--size 24] [--bold|--no-bold] [--color #0078cb]   글자 모양 (크기 11·13·15·16·19·24·28·30·34·38)
  naver.py undo                             마지막 edit 전으로 되돌리기 (그 뒤에 손으로 고친 것도 사라짐)
  naver.py para <번호> --old <지금 문단 앞부분> --file <utf8>   그 문단 하나만 새 글로 바꾸기 (줄바꿈 = 새 문단)
  naver.py photo <그림> ...                 글쓰기 화면에 사진 한 장씩 넣기 (파일 창 안 뜸, 프로젝트 안 그림만, 지금 커서 자리)
  naver.py photo <그림> --after "문단 앞부분" [--blank]   그 문단 뒤에 넣기 (--blank: 한 줄 띄우고)
"""
import argparse
import html
import os
import json
import pathlib
import random
import re
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[4]
(ROOT / "docs/20.working/22.state/.typing").mkdir(parents=True, exist_ok=True)  # 새 PC 엔 이 폴더가 없음 (2026-12-07 다른 PC 「.typing 이 없어서 문제」)
sys.path.insert(0, str(ROOT / ".claude/skills/vscode-quiet-browser/scripts"))
sys.dont_write_bytecode = True
import qb  # noqa: E402

MAX_LIKES, MAX_BUDDY = 15, 10
NL = chr(10)
UA = {"User-Agent": "Mozilla/5.0"}


def my_blog():
    """활성 페르소나의 blog_id (없으면 None → 명단 확인 생략)."""
    try:
        name = json.loads((ROOT / "docs/20.working/22.state/.active_persona.json").read_text(encoding="utf8"))["active"]
        return json.loads((ROOT / f"config/personas/{name}.json").read_text(encoding="utf8"))["blog_id"]
    except Exception:
        return None


ME = my_blog()


def get(url, ref=None):
    h = dict(UA, Referer=ref) if ref else UA
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=15).read().decode("utf8", "ignore")


def norm(url):
    m = re.fullmatch(r"https?://(?:m\.)?blog\.naver\.com/([A-Za-z0-9_-]+)/(\d+)(?:\?.*)?", url)
    if not m:
        sys.exit(f"BAD_URL {url}")
    return m[1], m[2], f"https://m.blog.naver.com/{m[1]}/{m[2]}"


def likers(b, n):
    q = f"https://m.blog.naver.com/api/blogs/{b}/posts/{n}/sympathy-users?itemCount=50&timeStamp={int(time.time() * 1000) + 60000}"
    r = json.loads(get(q, f"https://m.blog.naver.com/{b}/{n}"))["result"]
    return r["totalCount"], r["sympathyUserViewList"]


def hearts(br):
    """하트 상태: on / off / 아직 모름(None)"""
    for _ in range(12):
        c = [e.get("cls", "") for e in br.query(sel=".u_likeit_button", hidden=True)["items"]]
        if any(re.search(r"\bon\b", x) for x in c):
            return "on"
        if c and all(re.search(r"\boff\b", x) for x in c):
            return "off"
        time.sleep(0.5)
    return None


def buddy_state(br):
    t = br.text(max=1500)["text"]
    return "서로이웃" if "서로이웃" in t else "이웃추가" if "이웃추가" in t else "?"


def like(br):
    """한 번 누른다. 이미 켜져 있으면 누르지 않고, 켜지지 않아도 같은 곳을 다시 누르지 않는다."""
    if hearts(br) != "off":
        return "not-off"
    q = br.query(sel=".u_likeit_button")
    h = br.info()["view"][1]
    on_screen = [e["i"] for e in q["items"] if e["rect"][1] >= 0 and e["rect"][1] + e["rect"][3] <= h]
    if not q["count"]:
        return "no-heart"
    r = br.click(sel=".u_likeit_button", index=(on_screen or [0])[0])
    if r["result"] != "clicked":
        return "heart " + r["result"]
    time.sleep(2.5)                      # 이미 켜졌는지 본 뒤에만 다음으로 (두 번 누르면 취소됨)
    if hearts(br) == "on":
        return "pressed"
    item = br.query(sel=".u_likeit_list_button[data-type=like]")
    if item["count"] != 1 or not re.search(r"\boff\b", item["items"][0]["cls"]) or hearts(br) != "off":
        return f"layer {item['count']}"
    r = br.click(sel=".u_likeit_list_button[data-type=like]")
    if r["result"] != "clicked":
        return "item " + r["result"]
    time.sleep(2.5)
    return "pressed" if hearts(br) == "on" else "not-on"


def visit(a):
    posts = [norm(u) for u in a.urls]
    if a.like and len(posts) > MAX_LIKES:
        sys.exit(f"TOO_MANY: 한 번에 {MAX_LIKES}개까지")
    br, done = qb.Browser("naver-visit"), 0
    for k, (b, n, url) in enumerate(posts):
        if k:
            time.sleep(random.uniform(8, 18) if a.like else random.uniform(2, 4))
        br.open(url)
        time.sleep(random.uniform(3, 6) if a.like else 1.5)
        i = br.info()
        if not i["href"].startswith(url):
            sys.exit(f"STOP {b}: 다른 화면이 열림 {i['href'].split('?')[0]}")
        st, h = buddy_state(br), hearts(br)
        print(f"{b} | {i['title'][:40]} | {st} | 하트 {h}", flush=True)
        if not a.like or h == "on":
            continue
        if st != "서로이웃" and not a.any:
            print("  서로이웃이 아니라 누르지 않음")
            continue
        r = like(br)
        dg = br.info()["dialogs"]
        if r != "pressed" or dg:
            sys.exit(f"  STOP like: {r} {dg}")
        cnt, L = likers(b, n)
        ok = any(u["userId"] == ME for u in L) if ME else None
        done += 1
        print(f"  좋아요 누름 → 지금 {cnt}개, 네이버 명단에 {ME}: {ok}", flush=True)
        if ok is False:
            sys.exit("  STOP: 네이버 명단에 없음 (제한됐을 수 있음)")
    print(f"끝: 글 {len(posts)}개, 좋아요 {done}개")


def buddy(a):
    if len(a.ids) > MAX_BUDDY:
        sys.exit(f"TOO_MANY: 한 번에 {MAX_BUDDY}명까지")
    msg = pathlib.Path(a.msg_file).read_text(encoding="utf-8-sig").strip() if a.msg_file else None
    if a.send and not (a.group and msg):
        sys.exit("NEED --group 과 --msg-file")
    br = qb.Browser("naver-buddy")
    for k, b in enumerate(a.ids):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", b):
            sys.exit(f"BAD_ID {b}")
        if k:
            time.sleep(random.uniform(8, 18) if a.send else 2)
        br.open(f"https://m.blog.naver.com/BuddyAddForm.naver?blogId={b}")
        time.sleep(2)
        t = br.text(max=800)["text"]
        if "서로이웃을 신청합니다" not in t:
            print(f"{b} | 신청 못 함: {' '.join(t.replace('본문 바로가기', '').split())[:60]}", flush=True)
            continue
        if not a.send:
            print(f"{b} | 서로이웃 신청할 수 있음", flush=True)
            continue
        if br.click(sel="#bothBuddyRadio")["result"] != "clicked" or not br.wait(sel="textarea", sec=6)["found"]:
            sys.exit(f"STOP {b}: 서로이웃을 고르지 못함")
        c = br.select(sel="#buddyGroupSelect", option=a.group)
        if c.get("chosen") != a.group:
            sys.exit(f"STOP {b}: 그룹 {c}")
        if br.type(sel="textarea", value=msg, clear=True)["result"] != "typed":
            sys.exit(f"STOP {b}: 문구를 넣지 못함")
        got = br.query(sel="textarea", max=1)["items"][0]["name"]
        if got != " ".join(msg.split())[:80]:
            sys.exit(f"STOP {b}: 들어간 문구가 다름 「{got}」")
        if br.click(sel="a.btn_ok", text="확인")["result"] != "clicked":
            sys.exit(f"STOP {b}: 확인을 누르지 못함")
        time.sleep(2.5)
        t, dg = " ".join(br.text(max=500)["text"].split()), br.info()["dialogs"]
        if dg or "완료" not in t:
            sys.exit(f"STOP {b}: 끝났는지 알 수 없음 {dg} {t[:120]}")
        print(f"{b} | 서로이웃 신청함: {t[:60]}", flush=True)


TAB_W = os.environ.get("NAVER_TAB", "naver-write")   # 글쓰기 탭 이름 — 다른 글이 열린 탭을 두고 새 글을 쓸 때 NAVER_TAB=naver-write2 (12-10)
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sp = ap.add_subparsers(dest="cmd", required=True)
p = sp.add_parser("latest"); p.add_argument("ids", nargs="+")
p = sp.add_parser("likers"); p.add_argument("url")
p = sp.add_parser("visit"); p.add_argument("urls", nargs="+"); p.add_argument("--like", action="store_true"); p.add_argument("--any", action="store_true")
p = sp.add_parser("buddy"); p.add_argument("ids", nargs="+"); p.add_argument("--group"); p.add_argument("--msg-file"); p.add_argument("--send", action="store_true")
sp.add_parser("write")
sp.add_parser("read"); sp.add_parser("undo")
p = sp.add_parser("quote"); p.add_argument("start"); p.add_argument("--layout", default="quotation_line")   # 소제목 = 인용구2(세로선) + 24·굵게·#0078cb
p = sp.add_parser("style"); p.add_argument("start"); p.add_argument("--words"); p.add_argument("--size", type=int, choices=[11, 13, 15, 16, 19, 24, 28, 30, 34, 38]); p.add_argument("--bold", action="store_true"); p.add_argument("--no-bold", action="store_true"); p.add_argument("--color")
p = sp.add_parser("lines"); p.add_argument("--out", required=True)
p = sp.add_parser("put"); p.add_argument("file"); p.add_argument("--title")
p = sp.add_parser("edit"); p.add_argument("edits", nargs="+"); p.add_argument("--all", action="store_true")
p = sp.add_parser("para"); p.add_argument("no", type=int); p.add_argument("--old", required=True); p.add_argument("--file", required=True)
p = sp.add_parser("photo"); p.add_argument("files", nargs="+"); p.add_argument("--after"); p.add_argument("--blank", action="store_true")
p = sp.add_parser("banner"); p.add_argument("file"); p.add_argument("url")   # 글 맨 끝에 그림 + 그 그림에 링크 (place-banner, 12-07)
a = ap.parse_args()
try:
    if a.cmd == "latest":
        for b in a.ids:
            m = re.search(r"<item>(.*?)</item>", get(f"https://rss.blog.naver.com/{b}.xml"), re.S)
            if not m:
                print(b, "RSS 없음")
                continue
            t = html.unescape(re.search(r"<title>(.*?)</title>", m[1], re.S)[1]).replace("<![CDATA[", "").replace("]]>", "")
            n, d = re.search(r"/(\d{9,})", m[1])[1], re.search(r"<pubDate>(.*?)<", m[1])[1][5:22]
            print(f"https://m.blog.naver.com/{b}/{n} | {d} | {t}")
    elif a.cmd == "likers":
        b, n, _ = norm(a.url)
        cnt, L = likers(b, n)
        print(f"좋아요 {cnt}개")
        for u in L:
            print(f"{time.strftime('%m-%d %H:%M', time.localtime(u['addDate'] / 1e6))} | {u['userId']} | {u['userNickName']} | {u['userBlogName']}")
    elif a.cmd == "visit":
        visit(a)
    elif a.cmd == "buddy":
        buddy(a)
    elif a.cmd in ("read", "edit", "undo", "lines", "put", "style", "quote"):
        br = qb.Browser(TAB_W)
        page = lambda fn, **k: br.plugin(name="naver", fn=fn, args=k)
        bak = ROOT / "docs/20.working/22.state/.typing/edit_before.json"
        if a.cmd == "lines":
            r = page("lines")
            pathlib.Path(a.out).write_text(NL.join(r["lines"]), encoding="utf8")
            print(f"{len(r['lines'])}줄 → {a.out} | 제목: {r['title']}")
            sys.exit()
        if a.cmd == "quote":
            bak.write_text(json.dumps(page("data"), ensure_ascii=False), encoding="utf8")
            r = page("quote", start=a.start, layout=a.layout, style={"fontSizeCode": "fs24", "bold": True, "fontColor": "#0078cb"})
            sys.exit(f"STOP 바꾸지 않음: {r}" if r.get("why") else print("인용구로 바꿈:", a.start, "| 인용구", r["comps"], "개"))
        if a.cmd == "style":
            st = {}
            if a.size:
                st["fontSizeCode"] = f"fs{a.size}"
            if a.bold or a.no_bold:
                st["bold"] = True if a.bold else None
            if a.color:
                if not re.fullmatch(r"#[0-9a-fA-F]{6}", a.color):
                    sys.exit("BAD_COLOR")
                st["fontColor"] = a.color
            bak.write_text(json.dumps(page("data"), ensure_ascii=False), encoding="utf8")
            r = page("style", start=a.start, words=a.words, style=st)
            sys.exit(f"STOP 바꾸지 않음: {r}" if r.get("why") else print("모양 바꿈:", r["text"], r["styles"]))
        if a.cmd == "put":
            L = pathlib.Path(a.file).read_text(encoding="utf-8-sig").replace(chr(13), "").split(NL)
            bak.write_text(json.dumps(page("data"), ensure_ascii=False), encoding="utf8")
            r = page("put", lines=L, title=a.title)
            if r.get("why"):
                sys.exit(f"STOP 바꾸지 않음: {r}")
            print(f"바꿈: 그대로 {r['kept']}문단, 새로 {r['made']}문단, 사진 등 {r['blocks']}개 그대로: {r['sameBlocks']} | 제목: {r['title']}")
            if not r["sameBlocks"]:
                page("restore", data=json.loads(bak.read_text(encoding="utf8")))
                sys.exit("STOP 사진이 달라져 되돌림")
        if a.cmd == "edit":
            E = []
            for x in a.edits:
                old, sep, new = x.partition("=>")
                if not sep or not old:
                    sys.exit(f"BAD_EDIT {x}  (옛말=>새말)")
                E.append({"old": old, "new": new, "count": "all" if a.all else 1})
            bak.write_text(json.dumps(page("data"), ensure_ascii=False), encoding="utf8")
            r = page("replace", edits=E)
            if r.get("why"):
                sys.exit(f"STOP 바꾸지 않음: 「{r.get('old')}」가 {r.get('found')}곳 있음 (한 곳일 때만 바꿈. 모두면 --all)")
            print("바꿈:", ", ".join(f"{d['old']} {d['n']}곳" for d in r["done"]), "| 사진·구성 그대로:", r["sameParts"])
        elif a.cmd == "undo":
            page("restore", data=json.loads(bak.read_text(encoding="utf8")))
            print("되돌림")
        for x in page("read")["paras"]:
            print(x["i"], "제목" if x["type"] == "documentTitle" else "", x["text"])
    elif a.cmd == "para":
        br, P = qb.Browser(TAB_W), ".se-component.se-text .se-text-paragraph"
        L = [e["name"] for e in br.query(sel=P, hidden=True, max=200)["items"]]
        if a.cmd == "para":
            if not (0 <= a.no < len(L)) or not L[a.no].startswith(a.old):
                sys.exit(f"STOP 문단이 다름: {L[a.no] if 0 <= a.no < len(L) else '없음'}")
            new = pathlib.Path(a.file).read_text(encoding="utf-8-sig").strip()
            r = br.click(sel=P, index=a.no, hidden=True, times=3)
            if r["result"] != "clicked":
                sys.exit(f"STOP {r}")
            time.sleep(0.5)
            r = br.insert(value=new)
            if r["result"] != "inserted":
                sys.exit(f"STOP {r}")
            time.sleep(1.5)
            L = [e["name"] for e in br.query(sel=P, hidden=True, max=200)["items"]]
        for i, x in enumerate(L):
            print(i, x)
    elif a.cmd == "photo":
        br = qb.Browser(TAB_W)
        page = lambda fn, **k: br.plugin(name="naver", fn=fn, args=k)
        is_tag = lambda x: x.startswith("[[") and x.endswith("]]")
        if a.after:
            if len(a.files) != 1:
                sys.exit("STOP --after 는 사진 한 장씩")
            L = page("lines")["lines"]
            at = [i for i, x in enumerate(L) if x.startswith(a.after)]
            if len(at) != 1:
                sys.exit(f"STOP 「{a.after}」로 시작하는 문단이 {len(at)}개")
            (ROOT / "docs/20.working/22.state/.typing/edit_before.json").write_text(json.dumps(page("data"), ensure_ascii=False), encoding="utf8")
            nth = sum(not is_tag(x) for x in L[:at[0] + 1])      # 새 빈 문단의 화면 순서
            if page("put", lines=L[:at[0] + 1] + [""] + L[at[0] + 1:]).get("why"):
                sys.exit("STOP 자리를 못 만듦")
            time.sleep(0.8)
            PS = ".se-component.se-text .se-text-paragraph"
            tot = br.query(sel=PS, hidden=True, max=300)["count"]
            for far in (None, 0, tot - 1):      # 글감 막대·머리줄에 가리면 먼 문단을 먼저 눌러 화면을 옮긴 뒤 다시 (12-04)
                if far is not None:
                    br.click(sel=PS, index=far, hidden=True)
                    time.sleep(0.5)
                r = br.click(sel=PS, index=nth, hidden=True)
                if r["result"] == "clicked":
                    break
            if r["result"] != "clicked":
                sys.exit(f"STOP 자리를 못 누름 {r['result']} (undo 로 되돌림)")
            time.sleep(0.4)
        for f in a.files:
            # hidden=True: 화면 밖 사진까지 센다. 없으면 사진이 8장쯤 넘어 새 사진이 화면 밖에 생길 때 「안 나타남」으로 잘못 멈춤 (12-11 메타 뮤즈 9번째)
            IMQ = dict(sel=".se-component.se-image", hidden=True, max=300)
            n = br.query(**IMQ)["count"]
            r = br.upload(sel="button.se-image-toolbar-button", files=[str(pathlib.Path(f).resolve())])
            if r["result"] != "uploaded":
                sys.exit(f"STOP {f}: {r}")
            for _ in range(40):
                if br.query(**IMQ)["count"] > n:
                    break
                time.sleep(0.7)
            else:
                sys.exit(f"STOP {f}: 사진이 안 나타남 {br.info()['dialogs']}")
            print("넣음", pathlib.Path(f).name, flush=True)
            time.sleep(1.5)
        if a.after and a.blank:
            L = page("lines")["lines"]
            i = next(k for k, x in enumerate(L) if x.startswith(a.after)) + 1      # 네이버가 빈 줄을 사진 자리로 쓰므로 다시 띄운다
            if i < len(L) and is_tag(L[i]):
                print("한 줄 띄움:", page("put", lines=L[:i] + [""] + L[i:]).get("sameBlocks"))
    elif a.cmd == "banner":
        # 글 맨 끝 문단 끝에 커서 → 그림 올리기 → 그 그림 선택 → 그림 단추줄 「링크」 → 주소 → 링크 입력 (화면으로만, 글 데이터를 다시 넣지 않아 움짤이 안 깨짐)
        if not re.match(r"https?://", a.url):
            sys.exit("STOP 링크는 http(s) 주소")
        br = qb.Browser(TAB_W)
        page = lambda fn, **k: br.plugin(name="naver", fn=fn, args=k)
        PS, IM = ".se-component.se-text .se-text-paragraph", ".se-component.se-image"
        if br.query(sel=".se-popup-dim")["count"]:
            sys.exit("STOP 네이버 창이 떠 있음 (작성 중인 글 이어 쓰기 등) — 사용자에게 고르게 한 뒤 다시")
        tot = br.query(sel=PS, hidden=True, max=300)["count"]
        if not tot or br.click(sel=PS, index=tot - 1, hidden=True)["result"] != "clicked":
            sys.exit("STOP 마지막 문단을 못 누름")
        br.key(key="End"); time.sleep(0.3)
        n = br.query(sel=IM, hidden=True, max=200)["count"]
        r = br.upload(sel="button.se-image-toolbar-button", files=[str(pathlib.Path(a.file).resolve())])
        if r["result"] != "uploaded":
            sys.exit(f"STOP 그림 올리기: {r}")
        for _ in range(40):
            if br.query(sel=IM, hidden=True, max=200)["count"] > n:
                break
            time.sleep(0.7)
        else:
            sys.exit("STOP 그림이 안 나타남")
        time.sleep(1.5)
        imgs = [c for c in page("data")["document"]["components"] if c["@ctype"] == "image"]
        k = len(imgs) - 1 if imgs[-1].get("fileName") == pathlib.Path(a.file).name else next(
            (i for i, c in enumerate(imgs) if c.get("fileName") == pathlib.Path(a.file).name and not c.get("link")), len(imgs) - 1)
        for step in ({"sel": f"{IM} img", "index": k, "hidden": True}, {"sel": "button.se-link-toolbar-button"}):
            if br.click(**step)["result"] != "clicked":
                sys.exit(f"STOP 링크 칸을 못 엶 ({step['sel']})")
            time.sleep(0.6)
        br.type(sel="input.se-custom-layer-link-input", value=a.url, clear=True)
        br.click(sel="button.se-custom-layer-link-apply-button")
        time.sleep(0.8)
        got = [c for c in page("data")["document"]["components"] if c["@ctype"] == "image"][k].get("link")
        br.key(key="Escape")
        if got != a.url:
            sys.exit(f"STOP 링크가 안 걸림 (지금: {got})")
        print("넣음", pathlib.Path(a.file).name, "| 링크", got)
    else:
        if not ME:
            sys.exit("NO_BLOG: 활성 페르소나가 없음")
        br = qb.Browser(TAB_W)
        url = f"https://blog.naver.com/PostWriteForm.naver?blogId={ME}"
        r = br.open(url, keep=True, guard=True)
        w = br.wait(sel=".se-documentTitle", sec=20)
        if not w["found"] and "PostWriteForm" not in br.info()["href"]:
            # 처음 새 탭은 블로그 첫 화면으로 넘어가기도 함(12-07) — 글쓰기 화면이 아니면(쓰던 글 없음) 한 번 더 연다
            br.open(url, force=True)
            w = br.wait(sel=".se-documentTitle", sec=20)
        print("글쓰기 화면:", "이미 열려 있어 그대로 둠" if r.get("kept") else "새 탭으로 열음", w, br.info()["dialogs"])
        pop = br.query(sel=".se-popup .se-popup-title, .se-popup-content")["items"]
        if pop:   # 「작성 중인 글이 있습니다 … 이어서 작성하시겠습니까?」 — 고르는 것은 사용자
            print("ASK 네이버가 묻는 중:", " / ".join(x["name"] for x in pop), "→ 확인(이어 쓰기) · 취소(새 글) 중 사용자에게 묻는다")
except qb.QBError as e:
    sys.exit(f"STOP {e}")
