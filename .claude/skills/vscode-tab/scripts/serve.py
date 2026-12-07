"""프로젝트 루트를 로컬 웹으로 띄우는 서버 (python -m http.server 대신).

추가 기능: GET /__open?url=<http(s) 주소>  → 그 주소를 크롬(없으면 기본 브라우저)으로 연다.
  갤러리의 「🌐 웹으로 열기」 버튼이 쓴다 (웹 페이지는 보안상 크롬을 직접 못 띄우므로).
  127.0.0.1 에서 온 요청만, http/https 주소만 받는다.

사용 (프로젝트 루트에서): py -3 .claude/skills/vscode-tab/scripts/serve.py [포트=8765]
"""
import http.server
import os
import shutil
import socketserver
import subprocess
import sys
import urllib.parse
import webbrowser

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765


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


if __name__ == "__main__":
    with Server(("127.0.0.1", PORT), Handler) as s:
        print(f"serving {os.getcwd()} on http://127.0.0.1:{PORT}  (+ /__open?url=…)", flush=True)
        s.serve_forever()
