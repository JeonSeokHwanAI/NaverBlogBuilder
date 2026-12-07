# -*- coding: utf-8 -*-
"""vscode-explorer — VS Code 작업창 탭에서 쓰는 파일 탐색기 서버.

py -3 explorer_server.py [--root 이름=폴더 …] [--port 8800] [--folder <VS Code 프로젝트 폴더>] [--copy-to <복사 대상>]
127.0.0.1 에서만 열린다. --root 를 안 주면 이 컴퓨터의 드라이브를 모두 읽어 보여 준다. 정해진 root 들 밖은 못 본다.
경로 = "<root 이름>/<그 아래 경로>". 빈 경로 = 맨 위(root 목록, 「내 PC」처럼).
기능: 폴더 이동·정렬·검색·미리보기(그림·글·HTML·PDF), 작업창/기본 프로그램/Windows 탐색기로 열기,
체크 → copy-to 로 복사, 체크 → 휴지통으로 삭제. 체크 목록은 /api/selection 으로 Claude 가 읽는다.
"""
import argparse
import json
import mimetypes
import os
import re
import subprocess
import sys
import time
import urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT_EXT = {".md", ".txt", ".py", ".ps1", ".js", ".ts", ".json", ".yaml", ".yml", ".csv",
            ".css", ".log", ".ini", ".toml", ".bat", ".sh", ".xml", ".sql", ".tsx", ".jsx"}
SEARCH_LIMIT = 300
SEARCH_SECONDS = 6
ROOTS = {}   # 이름(영문) -> 폴더. 이 폴더들 안만 보인다
LABELS = {"Downloads": "다운로드", "Home": "홈"}   # 화면에 보일 이름
WIN = sys.platform == "win32"
MAC = sys.platform == "darwin"
NOWIN = {"creationflags": 0x08000000} if WIN else {"start_new_session": True}   # 창 없이 (Windows) / 따로 (Mac·Linux)
COPY_TO = None  # type: Path | None
VSCODE_FOLDER: Path = Path.cwd()   # 이 폴더를 연 VS Code 창에서 파일을 연다 (--folder)
SELECTION = {"paths": [], "updated": 0}   # 화면에서 체크한 목록 (Claude 가 GET /api/selection 으로 읽음)


def split_path(rel: str):
    """"이름/아래 경로" → (이름, 실제 경로). 그 root 밖으로 나가는 경로는 막는다."""
    key, _, rest = rel.replace("\\", "/").lstrip("/").partition("/")
    if key not in ROOTS:
        raise PermissionError("root 밖 경로")
    base = ROOTS[key]
    p = (base / rest.lstrip("/")).resolve()
    if p != base and base not in p.parents:
        raise PermissionError("root 밖 경로")
    return key, p


def safe_path(rel: str) -> Path:
    return split_path(rel)[1]


def item_path(rel: str) -> Path:
    """복사·삭제·체크용. root 자체(또는 다른 root 를 품은 폴더)는 거부."""
    p = safe_path(rel)
    if any(p == r or p in r.parents for r in ROOTS.values()):
        raise PermissionError("드라이브·루트 폴더는 통째로 복사·삭제할 수 없음")
    return p


def rel_of(key: str, p: Path) -> str:
    base = ROOTS[key]
    return key if p == base else key + "/" + p.relative_to(base).as_posix()


def label_of(key: str) -> str:
    base = ROOTS[key]
    if key in LABELS:
        return LABELS[key]
    if base.drive.startswith("\\\\") and base.parent == base:   # 네트워크 드라이브: 글자 + 공유 이름
        return f"{key}: {base.drive.rsplit(chr(92), 1)[-1]}" if len(key) == 1 else base.drive
    return base.drive if base.parent == base else key


def root_list() -> list:
    return [{"name": label_of(k), "dir": True, "size": None, "mtime": 0, "ext": "", "path": k, "where": str(b)}
            for k, b in ROOTS.items()]


def find_drives() -> list:
    """이 컴퓨터에서 지금 쓸 수 있는 드라이브(C, D, …). 빈 CD·끊긴 네트워크 드라이브는 뺀다(3초 안에 답 없으면 제외).
    Mac·Linux = 홈 폴더 + 붙은 디스크(/Volumes · /media 아래)."""
    if not WIN:
        out = [f"Home={Path.home()}"]
        for top in (Path("/Volumes"), Path("/media") / os.environ.get("USER", ""), Path("/mnt")):
            try:
                for d in sorted(top.iterdir()):
                    key = re.sub(r"[^A-Za-z0-9_-]", "", d.name) or "disk"
                    if d.is_dir() and not d.is_symlink() and key not in ("Home",):
                        out.append(f"{key}={d}")
            except OSError:
                pass
        return out
    import ctypes
    import string
    import threading
    mask = ctypes.windll.kernel32.GetLogicalDrives()
    ok = {}

    def check(c):
        ok[c] = os.path.isdir(f"{c}:\\")

    ts = [threading.Thread(target=check, args=(c,), daemon=True)
          for i, c in enumerate(string.ascii_uppercase) if mask >> i & 1]
    for t in ts:
        t.start()
    end = time.time() + 3
    for t in ts:
        t.join(max(0, end - time.time()))
    return [f"{c}={c}:\\" for c in sorted(ok) if ok[c]]


def start_path() -> str:
    """처음 보여 줄 위치 = 지금 VS Code 프로젝트 폴더(--folder). root 밖이면 맨 위."""
    for k, b in ROOTS.items():
        if VSCODE_FOLDER == b or b in VSCODE_FOLDER.parents:
            return rel_of(k, VSCODE_FOLDER)
    return ""


def parse_root(v: str):
    m = re.match(r"^([A-Za-z0-9_-]+)=(.+)$", v)
    p = Path(m.group(2) if m else v).resolve()
    key = m.group(1) if m else re.sub(r"[^A-Za-z0-9_-]", "", p.name or p.drive) or "root"
    return key, p


def has_recycle_bin(p: Path) -> bool:
    """내장 디스크(DRIVE_FIXED)만 휴지통이 있다. 네트워크·USB 는 휴지통 없이 영구 삭제되므로 False.
    Mac = 홈 폴더와 같은 디스크면 ~/.Trash 로 보냄. Linux = 휴지통 없음(False)."""
    if MAC:
        try:
            return p.stat().st_dev == Path.home().stat().st_dev
        except OSError:
            return False
    if not WIN:
        return False
    import ctypes
    return not p.drive.startswith("\\\\") and ctypes.windll.kernel32.GetDriveTypeW(p.drive + "\\") == 3


def to_recycle_bin(p: Path) -> None:
    """Windows 휴지통으로 보낸다(SHFileOperationW + FOF_ALLOWUNDO). 영구 삭제 아님. Mac = ~/.Trash 로 옮김."""
    if MAC:
        import shutil
        trash = Path.home() / ".Trash"
        dest = trash / p.name
        n = 1
        while dest.exists():
            dest = trash / f"{p.stem} {n}{p.suffix}"
            n += 1
        shutil.move(str(p), str(dest))
        return
    if not WIN:
        raise OSError("이 컴퓨터는 휴지통 보내기를 지원하지 않음")
    import ctypes
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT),
                    ("pFrom", wintypes.LPCWSTR), ("pTo", wintypes.LPCWSTR),
                    ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", wintypes.BOOL),
                    ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]
    FO_DELETE, FOF_SILENT, FOF_NOCONFIRMATION, FOF_ALLOWUNDO, FOF_NOERRORUI = 3, 0x4, 0x10, 0x40, 0x400
    op = SHFILEOPSTRUCTW(None, FO_DELETE, str(p) + "\0", None,
                         FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI, False, None, None)
    rc = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    if rc != 0 or op.fAnyOperationsAborted:
        raise OSError(f"휴지통 보내기 실패 (코드 {rc})")
    if p.exists():
        raise OSError("휴지통 보내기 후에도 파일이 남아 있음")


def entry(e: os.DirEntry, base_rel: str) -> dict:
    try:
        st = e.stat()
        size, mtime = st.st_size, st.st_mtime
    except OSError:
        size, mtime = 0, 0
    is_dir = e.is_dir()
    return {"name": e.name, "dir": is_dir, "size": None if is_dir else size, "mtime": mtime,
            "ext": "" if is_dir else os.path.splitext(e.name)[1].lower(),
            "path": (base_rel + "/" + e.name).lstrip("/")}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if self.path.startswith("/raw/"):   # 미리보기한 HTML 안의 스크립트가 이 서버의 복사·삭제를 못 부르게 격리
            self.send_header("Content-Security-Policy", "sandbox allow-scripts")
        self.end_headers()
        self.wfile.write(body)

    def host_ok(self):
        # 다른 사이트가 자기 주소를 127.0.0.1 로 돌려 부르는 것(DNS rebinding)을 막는다
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        if not self.host_ok():
            return self.send(403, {"error": "거부"})
        u = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        try:
            if u.path in ("/", "/index.html"):
                return self.send(200, (HERE / "explorer.html").read_bytes(), "text/html; charset=utf-8")
            if u.path == "/api/list":
                if not q.get("path", "").strip("/"):
                    return self.send(200, {"path": "", "items": root_list()})
                key, p = split_path(q["path"])
                rel = rel_of(key, p)
                with os.scandir(p) as it:
                    items = [entry(e, rel) for e in it if not e.name.startswith("~$")]
                return self.send(200, {"path": rel, "items": items})
            if u.path == "/api/selection":
                return self.send(200, {"roots": {k: str(b) for k, b in ROOTS.items()}, "copy_to": str(COPY_TO) if COPY_TO else None, **SELECTION})
            if u.path == "/api/search":
                key, base = split_path(q.get("path", ""))
                word = q.get("q", "").strip().lower()
                out, t0, cut = [], time.time(), False
                for dirpath, dirs, files in os.walk(base):
                    dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "__pycache__")]
                    for name in dirs + files:
                        if word in name.lower():
                            full = Path(dirpath) / name
                            try:
                                st = full.stat()
                            except OSError:
                                continue
                            is_dir = full.is_dir()
                            out.append({"name": name, "dir": is_dir, "size": None if is_dir else st.st_size,
                                        "mtime": st.st_mtime, "path": rel_of(key, full),
                                        "ext": "" if is_dir else full.suffix.lower(),
                                        "where": rel_of(key, Path(dirpath))})
                    if len(out) >= SEARCH_LIMIT or time.time() - t0 > SEARCH_SECONDS:
                        cut = True
                        break
                return self.send(200, {"items": out[:SEARCH_LIMIT], "cut": cut})
            if u.path == "/api/pdfpage":
                # 작업창 브라우저엔 PDF 보기가 없어서 한 쪽씩 PNG 로 바꿔 준다
                import fitz
                p = safe_path(q.get("path", ""))
                with fitz.open(p) as doc:
                    n = max(0, min(int(q.get("n", 0)), doc.page_count - 1))
                    png = doc[n].get_pixmap(dpi=110).tobytes("png")
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("X-Pages", str(doc.page_count))
                    self.send_header("Content-Length", str(len(png)))
                    self.end_headers()
                    self.wfile.write(png)
                return
            if u.path.startswith("/raw/"):
                p = safe_path(urllib.parse.unquote(u.path[5:]))
                if not p.is_file():
                    return self.send(404, {"error": "없는 파일"})
                ext = p.suffix.lower()
                ctype = "text/plain; charset=utf-8" if ext in TEXT_EXT else (mimetypes.guess_type(p.name)[0] or "application/octet-stream")
                return self.send(200, p.read_bytes(), ctype)
            return self.send(404, {"error": "없음"})
        except PermissionError as e:
            return self.send(403, {"error": str(e)})
        except FileNotFoundError:
            return self.send(404, {"error": "없는 경로"})
        except Exception as e:  # noqa
            return self.send(500, {"error": str(e)})

    def do_POST(self):
        # 다른 사이트가 몰래 부르지 못하게 직접 만든 헤더가 있어야만 받는다
        if self.headers.get("X-Explorer") != "1" or not self.host_ok():
            return self.send(403, {"error": "거부"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/reveal":
                p = safe_path(data.get("path", ""))
                if p.is_dir():
                    subprocess.Popen(["explorer", str(p)])
                else:
                    subprocess.Popen(f'explorer /select,"{p}"')
                return self.send(200, {"ok": True})
            if self.path == "/api/copy":
                # 체크한 파일·폴더를 COPY_TO 로 복사. 원본은 그대로, 같은 이름은 건너뜀(덮어쓰지 않음)
                import shutil
                if COPY_TO is None:
                    return self.send(400, {"error": "복사 대상 폴더(--copy-to)가 정해지지 않음"})
                # done_paths: 폴더가 달라도 이름이 같은 파일이 섞일 수 있어 결과는 경로로 구분한다
                done, done_paths, skipped, failed = [], [], [], []
                srcs = [(rel, item_path(rel)) for rel in data.get("paths", [])]  # 하나라도 root 밖이면 아무것도 안 함
                for rel, src in srcs:
                    dst = COPY_TO / src.name
                    if src == COPY_TO or src in COPY_TO.parents:
                        failed.append(f"{src.name} (복사 대상 폴더를 품고 있어 복사할 수 없음)")
                        continue
                    if dst.exists():
                        skipped.append(src.name)
                        continue
                    try:
                        if src.is_dir():
                            shutil.copytree(src, dst)
                        else:
                            shutil.copy2(src, dst)
                        done.append(src.name)
                        done_paths.append(rel)
                    except Exception as e:  # noqa
                        failed.append(f"{src.name} ({e})")
                return self.send(200, {"to": str(COPY_TO), "done": done, "done_paths": done_paths, "skipped": skipped, "failed": failed})
            if self.path == "/api/delete":
                # 체크한 것을 휴지통으로. 루트 자체는 못 지움. 하나라도 root 밖이면 전체 거부.
                srcs = [(rel, item_path(rel)) for rel in data.get("paths", [])]
                no_bin = [s.name for _, s in srcs if not has_recycle_bin(s)]
                if no_bin:
                    return self.send(403, {"error": "네트워크·USB 드라이브는 휴지통이 없어(영구 삭제됨) 여기서 지울 수 없음 — 아무것도 지우지 않음: " + ", ".join(no_bin)})
                done, done_paths, failed = [], [], []
                for rel, src in srcs:
                    try:
                        to_recycle_bin(src)
                        done.append(src.name)
                        done_paths.append(rel)
                    except Exception as e:  # noqa
                        failed.append(f"{src.name} ({e})")
                return self.send(200, {"done": done, "done_paths": done_paths, "failed": failed})
            if self.path == "/api/selection":
                paths = [p for p in data.get("paths", []) if isinstance(p, str)]
                for p in paths:
                    item_path(p)
                SELECTION.update(paths=paths, updated=time.time())
                return self.send(200, {"ok": True, "count": len(paths)})
            if self.path == "/api/config":
                return self.send(200, {"copy_to": str(COPY_TO) if COPY_TO else None,
                                       "copy_label": COPY_TO.name if COPY_TO else None,
                                       "roots": root_list(), "start": start_path(), "start_name": VSCODE_FOLDER.name})
            if self.path == "/api/vscode":
                # VS Code 작업창(이 프로젝트 창)에서 연다 → 엑셀·워드 등은 Office Viewer 확장으로 보임
                # 여는 것과 포커스 되돌리기(터미널로)는 vscode-tab 의 open_file.py 가 한다
                import shutil
                p = safe_path(data.get("path", ""))
                opener = HERE.parents[1] / "vscode-tab" / "scripts" / "open_file.py"
                if opener.is_file():
                    subprocess.Popen([sys.executable, str(opener), str(p), "--folder", str(VSCODE_FOLDER)],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **NOWIN)
                    return self.send(200, {"ok": True})
                code = shutil.which("code") or shutil.which("code.cmd")
                if not code:
                    return self.send(500, {"error": "code 명령을 찾을 수 없음"})
                subprocess.Popen([code, "-r", str(VSCODE_FOLDER), str(p)])
                return self.send(200, {"ok": True})
            if self.path == "/api/open":
                target = str(safe_path(data.get("path", "")))
                if WIN:
                    os.startfile(target)
                else:
                    subprocess.Popen(["open" if MAC else "xdg-open", target], **NOWIN)
                return self.send(200, {"ok": True})
            return self.send(404, {"error": "없음"})
        except PermissionError as e:
            return self.send(403, {"error": str(e)})
        except Exception as e:  # noqa
            return self.send(500, {"error": str(e)})


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    global COPY_TO, VSCODE_FOLDER
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", action="append", metavar="이름=폴더", help="여러 번 줄 수 있음. 이름은 영문. 안 주면 이 컴퓨터의 드라이브 전부")
    ap.add_argument("--port", type=int, default=8800)
    ap.add_argument("--folder", default=str(Path.cwd()), help="파일을 열 VS Code 창의 프로젝트 폴더")
    ap.add_argument("--copy-to", default=None, help="체크 → 복사 대상 (기본: <folder>/docs/10_input 이 있으면 그것)")
    a = ap.parse_args()
    VSCODE_FOLDER = Path(a.folder).resolve()
    if a.copy_to:
        COPY_TO = Path(a.copy_to).resolve()
        if not COPY_TO.is_dir():
            sys.exit(f"복사할 폴더가 없음: {COPY_TO}")
    else:
        d = VSCODE_FOLDER / "docs" / "10_input"
        COPY_TO = d if d.is_dir() else None
    for v in a.root or find_drives():
        key, p = parse_root(v)
        if key in ROOTS:
            sys.exit(f"root 이름이 겹침: {key}")
        if p.is_dir():
            ROOTS[key] = p
        else:
            print(f"건너뜀 — 폴더가 없음: {v}", flush=True)
    if not ROOTS:
        sys.exit("열 수 있는 root 폴더가 없음")
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print(f"READY http://127.0.0.1:{a.port}/  roots={[str(b) for b in ROOTS.values()]}  copy_to={COPY_TO}  vscode={VSCODE_FOLDER}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    sys.exit(main())
