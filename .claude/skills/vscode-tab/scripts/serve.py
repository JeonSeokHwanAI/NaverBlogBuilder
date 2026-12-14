"""프로젝트 루트를 로컬 웹으로 띄우는 서버 (python -m http.server 대신).

추가 기능: GET /__open?url=<http(s) 주소>  → 그 주소를 크롬(없으면 기본 브라우저)으로 연다.
  갤러리의 「🌐 웹으로 열기」 버튼이 쓴다 (웹 페이지는 보안상 크롬을 직접 못 띄우므로).
  127.0.0.1 에서 온 요청만, http/https 주소만 받는다.
GET /__play?file=<루트 기준 경로>  → 이 폴더 안 영상을 기본 미디어 플레이어로 연다.

사용 (프로젝트 루트에서): py -3 .claude/skills/vscode-tab/scripts/serve.py [포트=8765]

한 PC 에 이 프로젝트가 둘 있을 때 (원본 + 시험 폴더, 2026-12-07): 8765 는 하나라 먼저 켠 폴더가 잡는다.
  GET /__root → 이 서버가 띄운 폴더 · GET /__quit → 서버 끄기 (둘 다 127.0.0.1 만)
  ensure(root) — 8765 가 다른 폴더를 띄우고 있으면 끄고 root 로 다시 켠다 (start-tabs · open_page 가 씀).
  그래서 다른 폴더의 플래너·화면이 이 폴더 탭에 뜨지 않는다.
"""
import http.server
import os
import threading
import time
import urllib.request
import shutil
import socketserver
import subprocess
import sys
import urllib.parse
import webbrowser

PORT = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 8765   # open_page.py 가 import 할 때 argv[1] 은 경로(12-07 ValueError)


def open_in_chrome(url: str):
    for exe in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")):
        if os.path.exists(exe):
            subprocess.Popen([exe, url])
            return "chrome"
    mac = "/Applications/Google Chrome.app"
    if os.path.exists(mac):
        subprocess.Popen(["open", "-a", "Google Chrome", url])
        return "chrome"
    if shutil.which("google-chrome"):
        subprocess.Popen(["google-chrome", url])
        return "chrome"
    webbrowser.open(url)
    return "default"


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path in ("/__root", "/__quit") and self.client_address[0] == "127.0.0.1":
            body = os.getcwd().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            if u.path == "/__quit":
                threading.Thread(target=self.server.shutdown, daemon=True).start()
            return
        if u.path == "/__open":
            target = urllib.parse.parse_qs(u.query).get("url", [""])[0]
            if self.client_address[0] != "127.0.0.1" or not target.startswith(("http://", "https://")):
                self.send_response(400); self.end_headers(); return
            how = open_in_chrome(target)
            body = how.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if u.path == "/__play":   # 영상은 미디어 플레이어로 (2026-12-14): 이 폴더 안 영상 파일만
            q = urllib.parse.parse_qs(u.query).get("file", [""])[0]
            root, f = os.path.realpath(os.getcwd()), os.path.realpath(self.translate_path(urllib.parse.quote(q)))
            ok = (self.client_address[0] == "127.0.0.1" and os.path.normcase(f).startswith(os.path.normcase(root) + os.sep) and os.path.isfile(f)
                  and f.lower().endswith((".mp4", ".webm", ".mov", ".mkv")))
            if ok:
                os.startfile(f) if sys.platform == "win32" else subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", f])
            self.send_response(204 if ok else 400)
            self.end_headers()
            return
        rng = self.headers.get("Range", "")
        f = self.translate_path(self.path)
        if rng.startswith("bytes=") and os.path.isfile(f):  # 영상 앞뒤로 넘기기 (2026-12-04)
            size = os.path.getsize(f)
            a, _, b = rng[6:].split(",")[0].partition("-")
            start = int(a) if a else max(0, size - int(b))
            end = min(int(b) if a and b else size - 1, size - 1, start + 8 * 1024 * 1024 - 1)
            self.send_response(206)
            self.send_header("Content-Type", self.guess_type(f))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(end - start + 1))
            self.end_headers()
            with open(f, "rb") as fh:
                fh.seek(start)
                left = end - start + 1
                while left > 0:
                    chunk = fh.read(min(1 << 20, left))
                    if not chunk:
                        break
                    try:
                        self.wfile.write(chunk)
                    except (BrokenPipeError, ConnectionResetError):
                        return
                    left -= len(chunk)
            return
        return super().do_GET()

    def end_headers(self):
        # 다시 만든 화면이 브라우저에 남은 옛 화면으로 보이지 않게, 글 파일은 저장하지 못하게 한다 (그림은 그대로)
        if urllib.parse.urlparse(self.path).path.lower().endswith((".html", ".json", ".md", "/")):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):  # 조용히
        pass


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def _get(url, t=1.5):
    try:
        with urllib.request.urlopen(url, timeout=t) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return None, ""


def ensure(root, port=8765, log=print, start=None):
    """port 에 root 를 띄우는 서버가 있게 한다. 다른 폴더 서버면 끄고 다시 켬. 돌려줌: '이미' / '켬' / '바꿈' / 실패 글.
    start = 서버 켜는 방법(부르는 쪽 것, 없으면 여기서 떼어 띄움)."""
    root = os.path.normcase(os.path.abspath(root))
    base = f"http://127.0.0.1:{port}"
    code, served = _get(base + "/__root")
    if code == 200 and os.path.normcase(os.path.abspath(served)) == root:
        return "이미"
    swapped = False
    if code is not None:                                   # 다른 폴더 서버 (또는 /__root 없는 옛 서버)
        log(f"{port} 서버가 다른 폴더를 띄움({served or '옛 서버'}) → 끄고 이 폴더로")
        _get(base + "/__quit")
        for _ in range(20):
            time.sleep(0.15)
            if _get(base + "/__root")[0] is None:
                break
        else:
            return f"{port} 을 다른 서버가 잡고 있어 못 바꿈 (옛 서버면 그 창을 닫거나 프로세스를 끄세요)"
        swapped = True
    if start:
        start()
    else:
        _spawn(root, port)
    for _ in range(40):
        time.sleep(0.15)
        if _get(base + "/__root")[0] == 200:
            return "바꿈" if swapped else "켬"
    return f"{port} 서버를 못 켬"


def _spawn(root, port):
    kw = {"cwd": root, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if sys.platform == "win32":
        kw["creationflags"] = 0x08000000 | 0x00000008 | 0x00000200   # 창 없음 · 떼어 놓기 · 새 그룹
    else:
        kw["start_new_session"] = True
    subprocess.Popen([sys.executable, os.path.abspath(__file__), str(port)], **kw)


if __name__ == "__main__":
    with Server(("127.0.0.1", PORT), Handler) as s:
        print(f"serving {os.getcwd()} on http://127.0.0.1:{PORT}  (+ /__open?url=…)", flush=True)
        s.serve_forever()
