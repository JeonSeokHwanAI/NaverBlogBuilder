#!/usr/bin/env python3
"""PhotoCraft 제어 라이브러리 + CLI (데스크톱 앱 '창 띄워서' 조작).

라이브러리:
    from pcraft import App
    app = App.launch(read_root, write_root)     # 앱을 제어 모드로 띄움(이미 떠 있으면 연결)
    bg = app.open("1_배경.png")                  # 읽기 폴더 기준 상대/절대 경로
    p = app.bring("2_사람.png", "사람", cutout=True)   # 따로 열어 배경 제거 → 메인 문서로 복사
    app.ex("edit.transform", {"layer": p, "dx": 100})
    app.text(100, 200, "제목", 120, "#1E2A4A", weight=900)
    app.shape("roundedRect", [x, y, w, h], fill="#BFDFD2", radius=28, name="카드")
    app.save_all("썸네일_xxx")                    # png·jpg·psd → 쓰기 폴더
    app.preview()                                # 쓰기 폴더에 _preview.png (눈으로 확인용)

CLI:
    python pcraft.py launch --in <읽기폴더> --out <쓰기폴더> [--force]
    python pcraft.py status | layers | quit [--force]
    python pcraft.py call <method> ['{json}']            # 제어 메서드 1개
    python pcraft.py ex <command> ['{json}']             # 엔진 명령 1개 (engine.execute)
    python pcraft.py find <text>                         # 명령 찾기 (references/commands.json)
    python pcraft.py shot <out.png>                      # 앱 창 스크린샷

보안: 토큰은 ~/.config/photocraft/control.token (프로젝트 밖, 출력하지 않음). 127.0.0.1 전용.
"""
import os
import sys
import json
import time
import socket
import subprocess

EXE = os.environ.get("PHOTOCRAFT_EXE", r"C:\Program Files\ArtCraft\PhotoCraft\photocraft.exe")
CLI = os.environ.get("PHOTOCRAFT_CLI", r"C:\Program Files\ArtCraft\PhotoCraft\photocraft-cli.exe")
PORT = int(os.environ.get("PHOTOCRAFT_PORT", "7878"))
TOKEN_FILE = os.environ.get("PHOTOCRAFT_TOKEN_FILE",
                            os.path.join(os.path.expanduser("~"), ".config", "photocraft", "control.token"))
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "references")


class PCError(RuntimeError):
    pass


def _port_open(port=PORT):
    try:
        socket.create_connection(("127.0.0.1", port), timeout=0.5).close()
        return True
    except OSError:
        return False


def _app_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq photocraft.exe"], capture_output=True).stdout  # 한글 Windows는 cp949 출력 → 바이트로 비교
    return b"photocraft.exe" in out.lower()


class App:
    def __init__(self, port=PORT, read_root=None, write_root=None):
        self.read_root, self.write_root = read_root, write_root
        self.s = socket.create_connection(("127.0.0.1", port), timeout=70)
        self.f = self.s.makefile("rwb")
        self.n = 0
        tok = open(TOKEN_FILE, encoding="utf-8").read().strip()
        r = self.call("auth", {"token": tok}, raw=True)
        if not r.get("ok"):
            raise PCError("auth 실패: " + json.dumps(r.get("error"), ensure_ascii=False))

    # ---------- 연결·실행
    @classmethod
    def launch(cls, read_root, write_root, force=False, wait=20):
        """제어 모드로 앱을 띄운다. 이미 제어 모드로 떠 있으면: 문서가 열려 있으면 멈춤(force=True면 닫고 재시작)."""
        read_root, write_root = os.path.abspath(read_root), os.path.abspath(write_root)
        os.makedirs(write_root, exist_ok=True)
        os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
        if _port_open():
            app = cls()
            docs = app.doc_count()
            if docs and not force:
                raise PCError(f"PhotoCraft에 문서 {docs}개가 열려 있음 — 저장 후 닫거나 force로 (저장 안 한 내용은 사라짐)")
            app.call("engine.execute", {"command": "file.closeAll", "params": {}}, raw=True)
            app.call("app.quit", {}, raw=True)
            for _ in range(40):
                if not _app_running():
                    break
                time.sleep(0.25)
        elif _app_running():
            raise PCError("PhotoCraft가 제어 모드 없이 실행 중 — 사용자가 직접 닫은 뒤 다시 실행")
        subprocess.Popen([EXE, "--control", str(PORT), "--control-token-file", TOKEN_FILE,
                          "--automation-read-root", read_root, "--automation-write-root", write_root])
        for _ in range(wait * 4):
            if _port_open() and os.path.exists(TOKEN_FILE):
                return cls(read_root=read_root, write_root=write_root)
            time.sleep(0.25)
        raise PCError("PhotoCraft 제어 포트가 열리지 않음")

    def call(self, method, params=None, raw=False):
        self.n += 1
        req = {"id": self.n, "method": method, "params": params or {}}
        self.f.write((json.dumps(req, ensure_ascii=False) + "\n").encode("utf-8"))
        self.f.flush()
        while True:
            line = self.f.readline()
            if not line:
                raise PCError("연결 끊김")
            msg = json.loads(line)
            if msg.get("id") == self.n:
                break
        if raw:
            return msg
        if not msg.get("ok"):
            raise PCError(f"{method}: {msg.get('error')}")
        return msg.get("result")

    def ex(self, command, params=None, soft=False):
        """엔진 명령. soft=True면 실패해도 None 반환."""
        r = self.call("engine.execute", {"command": command, "params": params or {}}, raw=True)
        if not r.get("ok"):
            if soft:
                return None
            raise PCError(f"{command}: {r.get('error')}")
        return r.get("result")

    def batch(self, steps, stop_on_error=True):
        """여러 단계: steps = [("cmd", {params}) | {"method":..,"params":..}].
        데스크톱 제어 채널엔 'batch' 메서드가 없어(헤드리스 serve 전용) 한 줄씩 보낸다. 반환: 결과 리스트."""
        out = []
        for s in steps:
            if isinstance(s, tuple):
                r = self.call("engine.execute", {"command": s[0], "params": s[1] if len(s) > 1 else {}}, raw=True)
            else:
                r = self.call(s["method"], s.get("params", {}), raw=True)
            out.append(r.get("result") if r.get("ok") else {"error": r.get("error")})
            if not r.get("ok") and stop_on_error:
                raise PCError(f"batch {s}: {r.get('error')}")
        return out

    # ---------- 문서
    def doc_count(self):
        n = 0
        while self.call("engine.execute", {"command": "document.inspect", "params": {"document": n}}, raw=True).get("ok"):
            n += 1
        return n

    def inspect(self):
        return self.ex("document.inspect")

    def layers(self):
        """{이름: id} (위→아래 순서)"""
        return {l["name"]: l["id"] for l in self.inspect()["layers"]}

    def open(self, path):
        self.call("app.open", {"path": path})
        return self.inspect()["activeLayer"]

    def bring(self, path, name, cutout=False, apply_mask=False, at=None, into=0):
        """다른 이미지를 따로 열어 (배경 제거) 메인 문서(into)로 복사. 반환: 새 레이어 id.
        주의: 데스크톱에선 경로 place가 막혀 있어 이 방식을 쓴다. 복사하면 대상 문서가 활성화된다."""
        self.call("app.open", {"path": path})
        src_idx = self.doc_count() - 1
        lid = self.inspect()["activeLayer"]
        if cutout:
            self.ex("layer.removeBackground")
            if apply_mask:
                self.ex("layer.layerMask.apply", {"layer": lid})
        p = {"document": into, "source": src_idx, "layers": [lid], "name": name}
        if at:
            p["at"] = at
        new = self.ex("layer.copyToDocument", p)["layers"][0]
        self.ex("file.closeOthers", {"document": into})
        self.ex("document.activate", {"document": into}, soft=True)
        return new

    # ---------- 만들기
    def text(self, x, y, s, size, color, font="Pretendard", weight=None, align=None, name=None, **char):
        """점 텍스트 (x,y = 첫 줄 기준선, align=center면 x가 가운데). 줄바꿈은 \\n."""
        p = {"x": x, "y": y, "text": s, "font": font, "size": size, "color": color, "name": name or s.split("\n")[0]}
        if align:
            p["align"] = align
        p.update(char)
        lid = self.ex("type.create", p)["layer"]
        if weight:
            self.ex("type.setStyle", {"layer": lid, "font": font, "weight": weight})
        return lid

    def shape(self, kind, rect, fill=None, radius=None, stroke=None, name=None, **extra):
        """벡터 도형: kind = rect|roundedRect|ellipse|polygon|star|line|path. fill='#hex' 또는 {'gradient':...}"""
        p = {"kind": kind, "rect": rect}
        if fill is not None:
            p["fill"] = fill
        if radius is not None:
            p["radii"] = radius
        if stroke is not None:
            p["stroke"] = stroke
        if name:
            p["name"] = name
        p.update(extra)
        r = self.ex("shape.create", p)
        return r.get("layer") if isinstance(r, dict) else r

    def props(self, layer, **kw):
        """layer.setProps: name, visible, opacity(0~1), fill, blend('Multiply'…), clipped, locked"""
        return self.ex("layer.setProps", dict({"layer": layer}, **kw))

    def select(self, layer):
        return self.ex("layer.select", {"layer": layer})

    # ---------- 저장·확인
    def save(self, path, **kw):
        return self.call("app.save", dict({"path": path}, **kw))

    def save_all(self, stem, exts=("png", "jpg", "psd")):
        for e in exts:
            self.save(f"{stem}.{e}", **({"quality": 12} if e == "jpg" else {}))   # 0~12, 최고 화질

    def preview(self, name="_preview.png"):
        """쓰기 폴더에 미리보기 PNG 저장 후 경로 반환 (Read 도구로 눈으로 확인)."""
        self.save(name)
        return os.path.join(self.write_root, name) if self.write_root else name

    def screenshot(self, path):
        return self.call("ui.screenshot", {"path": path})

    def quit(self, force=False):
        if self.doc_count() and not force:
            raise PCError("열린 문서가 있음 — force=True면 저장 안 한 내용은 버리고 종료")
        self.ex("file.closeAll", soft=True)
        self.call("app.quit", {}, raw=True)


class Headless(App):
    """창 없는 엔진(photocraft-cli serve, stdio). 빠르고, 경로로 넣기(place)·스마트 오브젝트 교체가 된다.
    글자·도형·레이어 메서드(text/shape/props/select/layers/ex)는 App과 같다.

        with Headless(read_roots=[IN, TPL_DIR], write_root=OUT) as h:
            h.new(1500, 1000); h.place(IN + "/a.png", scale=59.3, center=[790, 503], name="인물")
            h.replace("인물", IN + "/b.png"); h.save("out.png")
    읽기 루트는 여러 개 가능(절대경로로 지정), 쓰기 루트는 하나."""

    def __init__(self, read_roots, write_root, gpu=False):
        self.write_root = os.path.abspath(write_root)
        os.makedirs(self.write_root, exist_ok=True)
        args = [CLI, "serve"]
        for r in ([read_roots] if isinstance(read_roots, str) else read_roots):
            args += ["--automation-read-root", os.path.abspath(r)]
        args += ["--automation-write-root", self.write_root] + (["--gpu"] if gpu else [])
        self.p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.n = 0

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close_server()

    def close_server(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=10)
        except Exception:
            self.p.kill()

    def call(self, method, params=None, raw=False):
        self.n += 1
        self.p.stdin.write((json.dumps({"id": self.n, "method": method, "params": params or {}}, ensure_ascii=False) + "\n").encode("utf-8"))
        self.p.stdin.flush()
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise PCError("serve 종료됨: " + self.p.stderr.read().decode("utf-8", "replace")[:500])
            msg = json.loads(line)
            if msg.get("id") == self.n:
                break
        if raw:
            return msg
        if not msg.get("ok"):
            raise PCError(f"{method}: {msg.get('error')}")
        return msg.get("result")

    # 문서 단위 (doc.*)
    def new(self, w, h, **kw):
        return self.call("doc.new", dict({"width": w, "height": h}, **kw))

    def open(self, path):
        self.call("doc.open", {"path": os.path.abspath(path)})
        return self.inspect()["activeLayer"]

    def place(self, path, scale=None, center=None, name=None, fit=False):
        """파일을 스마트 오브젝트 레이어로 넣는다. scale=%, center=[x,y](캔버스 좌표)."""
        p = {"path": os.path.abspath(path), "fit": fit}
        if scale is not None:
            p["scale"] = scale
        if center is not None:
            p["center"] = center
        lid = self.call("doc.place", p)["layer"]
        if name:
            self.props(lid, name=name)
        return lid

    def replace(self, layer, path):
        """스마트 오브젝트 내용 교체(위치·크기·효과 유지). layer = id 또는 이름."""
        return self.call("doc.replaceSmartObject", {"path": os.path.abspath(path), "layer": layer})

    def bring(self, path, name, cutout=False, apply_mask=False, at=None, into=0):
        lid = self.place(path, center=at, name=name)
        if cutout:
            self.ex("layer.rasterize.smartObject", {"layer": lid}, soft=True)
            self.ex("layer.removeBackground", {"layer": lid})
            if apply_mask:
                self.ex("layer.layerMask.apply", {"layer": lid})
        return lid

    def save(self, path, **kw):
        return self.call("doc.save", dict({"path": path}, **kw))

    def save_all(self, stem, exts=("png", "jpg", "psd")):
        for e in exts:
            self.save(f"{stem}.{e}", **({"quality": 90} if e == "jpg" else {}))

    def render(self, path, max_side=0):
        return self.call("doc.render", {"path": path, "maxSide": max_side})

    def close(self):
        return self.call("doc.close", {})

    def doc_count(self):
        return len((self.call("session.list") or {}).get("documents", []))

    def screenshot(self, path):
        raise PCError("헤드리스에는 창이 없음 — render/preview 사용")


# ---------- CLI
def _find(text):
    cmds = json.load(open(os.path.join(REF, "commands.json"), encoding="utf-8"))
    t = text.lower()
    for c in cmds:
        if t in c["id"].lower() or t in (c.get("label") or "").lower():
            print(f"{c['id']}  |  {c.get('label')}\n    {c['params'][:700]}\n")


def main():
    import argparse
    ap = argparse.ArgumentParser(description="PhotoCraft 제어")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("launch"); sp.add_argument("--in", dest="inp", required=True); sp.add_argument("--out", required=True); sp.add_argument("--force", action="store_true")
    sub.add_parser("status"); sub.add_parser("layers")
    sp = sub.add_parser("quit"); sp.add_argument("--force", action="store_true")
    sp = sub.add_parser("call"); sp.add_argument("method"); sp.add_argument("params", nargs="?", default="{}")
    sp = sub.add_parser("ex"); sp.add_argument("command"); sp.add_argument("params", nargs="?", default="{}")
    sp = sub.add_parser("find"); sp.add_argument("text")
    sp = sub.add_parser("shot"); sp.add_argument("path")
    a = ap.parse_args()
    if a.cmd == "find":
        return _find(a.text)
    if a.cmd == "launch":
        App.launch(a.inp, a.out, force=a.force)
        return print("PhotoCraft 제어 모드 실행됨")
    if a.cmd == "status":
        if not _port_open():
            return print("제어 포트 닫힘 —", "앱은 실행 중(제어 모드 아님)" if _app_running() else "앱 꺼짐")
        try:
            app = App()
            n = app.doc_count()
        except (OSError, PCError) as e:
            return print("연결 실패(앱 종료 중이거나 다른 토큰으로 실행됨):", e)
        print(f"연결됨 · 열린 문서 {n}개")
        if n:
            d = app.inspect()
            print(f"활성 문서: {d.get('name')} {d.get('width')}x{d.get('height')} · 레이어 {len(d['layers'])}개")
        return
    app = App()
    if a.cmd == "layers":
        for l in app.inspect()["layers"]:
            print(l["id"], l["name"], l.get("kind"), l.get("bounds"))
    elif a.cmd == "quit":
        app.quit(force=a.force); print("종료")
    elif a.cmd == "call":
        print(json.dumps(app.call(a.method, json.loads(a.params)), ensure_ascii=False)[:3000])
    elif a.cmd == "ex":
        print(json.dumps(app.ex(a.command, json.loads(a.params)), ensure_ascii=False)[:3000])
    elif a.cmd == "shot":
        print(app.screenshot(os.path.abspath(a.path)))


if __name__ == "__main__":
    main()
