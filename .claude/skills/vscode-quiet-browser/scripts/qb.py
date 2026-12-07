"""조용한 브라우저 명령 (범용). 이 프로젝트 창의 확장(vscode-quiet-browser)에 정한 일만 시킨다.

  qb.py ping | tabs | info | back | close | reload
  qb.py open <주소> [--keep]      같은 이름이면 그 탭, 아니면 새 탭 (이름이 없으면 사이트 주소가 이름). --keep = 이미 있으면 그대로 둠, --guard = 글 쓰는 탭으로 잠금(--force 없이는 옮기거나 닫지 못함)
  모든 명령에 --tab <이름> (없으면 마지막에 연 탭)
  qb.py text [--sel CSS] [--max 4000] [--from 0]
  qb.py query [--sel CSS] [--text 글자] [--exact] [--max 40] [--hidden]
  qb.py click  (--sel CSS | --text 글자) [--exact] [--index N]
  qb.py image  --sel CSS [--index N] --out <파일>   화면의 이미지를 저장 창 없이 받기 (확장자는 형식에 맞게 고쳐짐)
  qb.py type   (--sel CSS | --text 글자) (--value 글 | --file utf8파일) [--clear] [--enter]
  qb.py select --sel CSS --option 보이는글자
  qb.py key Enter|Escape|Tab|Backspace|Delete|Arrow…|PageUp|PageDown|Home|End
  qb.py scroll 600
  qb.py wait   (--sel CSS | --text 글자) [--gone] [--sec 20]
  qb.py shot --out <jpg> [--full]
  qb.py restore [--wait 초]        이 창이 앞에 오면 커서를 터미널로, 한글 풀기

다른 스킬에서: sys.path 에 이 폴더를 넣고  import qb; b = qb.Browser(); b.open(url); b.click(text="확인")
"""
import argparse
import base64
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[4]
TAB = next((d for d in (ROOT / ".claude/skills/vscode-tab/scripts", pathlib.Path.home() / ".claude/skills/vscode-tab/scripts") if d.exists()), ROOT)


class QBError(Exception):
    pass


def _call(j, op, **a):
    body = json.dumps(dict({k: v for k, v in a.items() if v is not None}, op=op)).encode()
    r = urllib.request.Request(f"http://127.0.0.1:{j['port']}/", body, {"x-token": j["token"]})
    return json.loads(urllib.request.urlopen(r, timeout=90).read())


class Browser:
    """확장에 연결. 실패하면 QBError."""

    def __init__(self, tab=None):
        self.tab = tab
        d, dev, self.j = pathlib.Path.home() / ".vscode-quiet-browser", os.environ.get("QB_DEV") == "1", None
        for p in sorted(d.glob("*.json"), key=lambda f: -f.stat().st_mtime) if d.exists() else []:
            try:
                j = json.loads(p.read_text(encoding="utf8"))
                mine = j["dev"] if dev else (not j["dev"] and j.get("folder") and pathlib.Path(j["folder"]).resolve() == ROOT)
                if mine and _call(j, "ping")["ok"]:
                    self.j = j
                    break
            except Exception:
                continue
        if not self.j:
            raise QBError("NOT_RUNNING: 이 창에서 확장이 안 켜짐 → install.py, 그래도면 VS Code 창 다시 읽기(사용자에게 먼저 묻기)")

    def do(self, op, **a):
        a.setdefault("tab", self.tab)
        r = _call(self.j, op, **a)
        if not r.get("ok"):
            raise QBError(f"{op}: {r.get('error')}")
        return r["data"]

    def __getattr__(self, op):
        return lambda **a: self.do(op, **a)

    def wait(self, sec=20, **a):
        """짧게 여러 번 물어본다. 확장을 붙잡지 않으므로 기다리는 동안 다른 탭에서 다른 일을 할 수 있다."""
        end = time.time() + (sec or 20)
        while True:
            if self.do("wait", sec=0.3, **a)["found"]:
                return {"found": True}
            if time.time() > end:
                return {"found": False}
            time.sleep(1.5)

    def open(self, url, keep=None, guard=None, force=None):
        return self.do("open", url=url, keep=keep, guard=guard, force=force)


def _ps(name):
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(TAB / name), "-Folder", ROOT.name],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=60)
    return (r.stdout or "").strip()


def restore(wait=0):
    if sys.platform != "win32":   # Mac: 커서를 터미널로만 (vscode-tab 확장 1.2.0 링크). 한글 두 번 입력 문제는 Windows 것
        r = subprocess.run(["open", "vscode://local.vscode-tab/focus-terminal"], capture_output=True)
        print("RESTORED mac" if r.returncode == 0 else "NOT_RESTORED mac")
        return 0 if r.returncode == 0 else 2
    end = time.time() + wait
    while True:
        o = _ps("focus_terminal.ps1")
        if "FOCUS_TERMINAL_OK" in o:
            for _ in range(4):
                o = _ps("ime_reset.ps1")
                if "IME_RESET_OK" in o:
                    print("RESTORED", o)
                    return 0
                time.sleep(2)
        if time.time() > end:
            print("NOT_RESTORED", o)
            return 2
        time.sleep(2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    P = {c: sp.add_parser(c) for c in "ping tabs reload info back close open text query click image type select key scroll wait shot restore".split()}
    P["open"].add_argument("url"); P["open"].add_argument("--keep", action="store_true"); P["open"].add_argument("--guard", action="store_true")
    for c in ("open", "close"):
        P[c].add_argument("--force", action="store_true")
    for c in P:
        if c != "restore":
            P[c].add_argument("--tab")
    for c in ("text", "query", "click", "image", "type", "wait"):
        P[c].add_argument("--sel")
    for c in ("query", "click", "image", "type", "wait"):
        P[c].add_argument("--text")
    for c in ("query", "click", "image", "type"):
        P[c].add_argument("--exact", action="store_true")
    P["click"].add_argument("--accept", help="이 글이 든 질문 창이면 확인을 누름 (사용자가 시킨 일만)")
    P["image"].add_argument("--out", required=True)
    for c in ("click", "image", "type"):
        P[c].add_argument("--index", type=int)
    P["text"].add_argument("--max", type=int); P["text"].add_argument("--from", dest="from_", type=int)
    P["query"].add_argument("--max", type=int); P["query"].add_argument("--hidden", action="store_true")
    P["type"].add_argument("--value"); P["type"].add_argument("--file"); P["type"].add_argument("--clear", action="store_true"); P["type"].add_argument("--enter", action="store_true")
    P["select"].add_argument("--sel", required=True); P["select"].add_argument("--option", required=True)
    P["key"].add_argument("key")
    P["scroll"].add_argument("dy", type=int)
    P["wait"].add_argument("--gone", action="store_true"); P["wait"].add_argument("--sec", type=int)
    P["shot"].add_argument("--out", required=True); P["shot"].add_argument("--full", action="store_true")
    P["restore"].add_argument("--wait", type=int, default=0)
    a = vars(ap.parse_args())
    cmd = a.pop("cmd")
    tab = a.pop("tab", None)
    if cmd == "restore":
        return restore(a["wait"])
    out, f = a.pop("out", None), a.pop("file", None)
    if f:
        a["value"] = pathlib.Path(f).read_text(encoding="utf-8-sig")
    if "from_" in a:
        a["from"] = a.pop("from_")
    try:
        br = Browser(tab)
        d = br.wait(**a) if cmd == "wait" else br.do(cmd, **a)
    except QBError as e:
        print(e)
        return 1
    if cmd == "shot":
        pathlib.Path(out).write_bytes(base64.b64decode(d["jpeg"]))
        print("SAVED", out)
    elif cmd == "image":
        if d["result"] != "image":
            print(json.dumps(d, ensure_ascii=False))
            return 1
        raw, o = base64.b64decode(d["data"]), pathlib.Path(out)
        ext = ".png" if raw[1:4] == b"PNG" else ".jpg" if raw[:2].hex() == "ffd8" else ".webp" if raw[8:12] == b"WEBP" else ".avif" if raw[4:12] == b"ftypavif" else o.suffix
        o = o.with_suffix(ext)
        if o.exists():
            print("EXISTS", o)
            return 1
        o.write_bytes(raw)
        print("SAVED", o, f"{d['w']}x{d['h']}", len(raw))
    elif cmd == "text":
        print(d["text"])
    elif cmd == "query":
        print("count", d["count"])
        for e in d["items"]:
            print(" ".join(f"{k}={v}" for k, v in e.items() if v not in (None, "")))
    else:
        print(json.dumps(d, ensure_ascii=False))
    return 0 if isinstance(d, list) or d.get("result") in (None, "clicked", "typed", "image") else 1


if __name__ == "__main__":
    sys.exit(main())
