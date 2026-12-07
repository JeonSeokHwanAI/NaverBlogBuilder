"""이미지 만들기 한 번에: 새 대화 열기 → 프롬프트 넣고 보내기 → 다 될 때까지 기다리기 → 파일로 받기 → 그 탭 닫기 → 이미지를 작업창에 열기. 백그라운드로 돌린다.

  ai_image.py gemini|chatgpt --prompt-file <utf8> --out <파일> [--sec 300]
  ai_image.py gemini|chatgpt --only-save --out <파일>      지금 탭에 있는 마지막 이미지만 받기
"""
import argparse
import base64
import pathlib
import sys
import time
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
import qb  # noqa: E402

SITES = {
    "gemini": dict(url="https://gemini.google.com/app", box="div.ql-editor[contenteditable=true]", send=dict(text="메시지 보내기", exact=True),
                   img="generated-image img, single-image img", grab=dict(text="원본 크기 이미지 다운로드", exact=True, match="googleusercontent.com"), busy="button.stop, button[aria-label*='중지']"),
    "chatgpt": dict(url="https://chatgpt.com/", box="div.ProseMirror[contenteditable=true]", send=dict(sel="form button", text="Send"),
                    img="img[alt^='Generated image']", busy="form button[aria-label*='Stop'], button[data-testid='stop-button']"),
}


def save(b, s, out):
    q = b.query(sel=s["img"])
    if not q["count"]:
        sys.exit("STOP 이미지가 없음")
    if "grab" in s:                      # 제미나이: 화면 이미지는 줄어 있으므로 다운로드 단추의 원본을 받는다 (저장 창 안 뜸)
        n = b.query(text=s["grab"]["text"], exact=True)["count"]
        if not n:
            sys.exit("STOP 원본 다운로드 단추가 없음")
        d = b.grab(index=n - 1, **s["grab"])
    else:                                # 챗GPT: 화면 이미지가 원본 (12-01 저장 창으로 받은 것과 같은 파일)
        d = b.image(sel=s["img"], index=q["count"] - 1)
    if d["result"] != "image":
        sys.exit(f"STOP 받지 못함: {d['result']}")
    raw = base64.b64decode(d["data"])
    ext = ".png" if raw[1:4] == b"PNG" else ".jpg" if raw[:2].hex() == "ffd8" else ".webp" if raw[8:12] == b"WEBP" else out.suffix
    out = out.with_suffix(ext)
    if out.exists():
        sys.exit(f"STOP 같은 이름이 있음 {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(raw)
    print(f"SAVED {out} {len(raw)}", flush=True)
    return out


def show(f):
    """프로젝트 화면 서버(8765)로 브라우저 탭에 연다. VS Code 이미지 보기는 커서를 가져가서 쓰지 않는다."""
    url = "http://127.0.0.1:8765/" + urllib.parse.quote(f.resolve().relative_to(qb.ROOT).as_posix())
    try:
        urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=5)
        print("열어 줌:", qb.Browser("이미지:" + f.name).open(url).get("title"))
    except Exception as e:
        print("이미지 열기 못 함 (파일은 받음):", e)


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("site", choices=SITES)
ap.add_argument("--prompt-file")
ap.add_argument("--out", required=True, type=pathlib.Path)
ap.add_argument("--only-save", action="store_true")
ap.add_argument("--sec", type=int, default=300)
ap.add_argument("--tab")
ap.add_argument("--keep-tab", action="store_true", help="다 만든 뒤 탭을 닫지 않음")
ap.add_argument("--no-show", action="store_true", help="이미지를 작업창에 열지 않음")
a = ap.parse_args()
s = SITES[a.site]
try:
    b = qb.Browser(a.tab or f"{a.site}-image")
    if not a.only_save:
        if not a.prompt_file:
            sys.exit("NEED --prompt-file")
        b.open(s["url"])
        if not b.wait(sel=s["box"], sec=30)["found"]:
            sys.exit("STOP 입력칸이 없음 (로그인이 풀렸을 수 있음)")
        time.sleep(2)
        r = b.type(sel=s["box"], value=pathlib.Path(a.prompt_file).read_text(encoding="utf-8-sig").strip())
        if r["result"] != "typed":
            sys.exit(f"STOP 글 넣기: {r['result']}")
        time.sleep(1)
        r = b.click(**s["send"])
        if r["result"] != "clicked":
            sys.exit(f"STOP 보내기: {r['result']}")
        if not b.wait(sel=s["img"], sec=a.sec)["found"]:
            sys.exit("STOP 시간 안에 이미지가 안 나옴: " + " ".join(b.text(max=20000)["text"].split())[-200:])
        b.wait(sel=s["busy"], gone=True, sec=120)
        time.sleep(6)
    f = save(b, s, a.out)
    if not a.only_save and not a.keep_tab:      # 이 일을 위해 연 탭만 닫는다 (실패하면 보라고 남김)
        print("탭 닫음:", b.close().get("closed"))
    if not a.no_show:
        show(f)
except qb.QBError as e:
    sys.exit(f"STOP {e}")
