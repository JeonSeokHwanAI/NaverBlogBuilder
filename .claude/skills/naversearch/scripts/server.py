#!/usr/bin/env python3
"""네이버 검색 화면(로컬 HTML) 서버.

구 NaverAPI 크롬 확장(extension/)을 확장 없이 쓰도록 옮긴 것.
- web/ 폴더의 search.html·options.html 을 http://127.0.0.1:{port}/ 로 띄운다.
- 화면이 외부 주소를 부르면 /proxy 로 중계한다 (브라우저 CORS 우회).
  · openapi.naver.com/v1/search/{종류}.json   → NAVER API HUB /search/v1/{종류}
  · openapi.naver.com/v1/datalab/search        → NAVER API HUB /search-trend/v1/search
  · openapi.naver.com/v1/datalab/shopping/...  → NAVER API HUB /shopping/v1/...
  · datalab.naver.com/shoppingInsight/*        → Referer 를 붙여 전달 (분야별 인기검색어, 비공식)
  · 그 외 공개 주소 GET (RSS·자동완성·구글 트렌드·og:image) → 그대로 전달
- API 키는 config/keyword_config.local.json 에서 서버가 읽어 붙인다. 브라우저에는 두지 않는다.

사용: python -X utf8 .claude/skills/naversearch/scripts/server.py [--port 8765] [--no-open]
종료: Ctrl+C
"""
import os
import sys
import re
import json
import socket
import argparse
import ipaddress
import threading
import webbrowser
import urllib.parse
import urllib.request
import urllib.error
from http.server import HTTPServer, SimpleHTTPRequestHandler
from socketserver import ThreadingMixIn

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "web")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT_DIR = os.path.join(ROOT, "docs", "30.output")
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "keyword", "scripts")))
from keyword_cli import read_cfg, _ok  # noqa: E402

HUB = "https://naverapihub.apigw.ntruss.com"
DATALAB_REFERER = "https://datalab.naver.com/shoppingInsight/sCategory.naver"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
MAX_BODY = 5 * 1024 * 1024


def hub_headers():
    c = read_cfg()
    hid, hsec = c.get("NAVER_APIHUB_CLIENT_ID"), c.get("NAVER_APIHUB_CLIENT_SECRET")
    if _ok(hid) and _ok(hsec):
        return {"X-NCP-APIGW-API-KEY-ID": hid, "X-NCP-APIGW-API-KEY": hsec}
    return None


def legacy_headers():
    c = read_cfg()
    cid, sec = c.get("NAVER_BLOG_CLIENT_ID"), c.get("NAVER_BLOG_CLIENT_SECRET")
    if _ok(cid) and _ok(sec):
        return {"X-Naver-Client-Id": cid, "X-Naver-Client-Secret": sec}
    return None


def map_naver_api(url):
    """openapi.naver.com 주소 → (실제 주소, 인증 헤더). HUB 키 우선, 없으면 레거시."""
    p = urllib.parse.urlsplit(url)
    path, qs = p.path, ("?" + p.query if p.query else "")
    hub = hub_headers()
    if hub:
        if path.startswith("/v1/search/"):
            kind = path[len("/v1/search/"):].replace(".json", "")
            return f"{HUB}/search/v1/{kind}{qs}", hub
        if path == "/v1/datalab/search":
            return f"{HUB}/search-trend/v1/search", hub
        if path.startswith("/v1/datalab/shopping/"):
            return f"{HUB}/shopping/v1/{path[len('/v1/datalab/shopping/'):]}{qs}", hub
    leg = legacy_headers()
    if leg:
        return url, leg
    return None, None


def is_public_host(host):
    try:
        for info in socket.getaddrinfo(host, None):
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return False
        return True
    except Exception:
        return False


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=WEB, **kw)

    def log_message(self, fmt, *args):  # 조용히
        pass

    def translate_path(self, path):
        # /out/... → docs/30.output/... (키워드 목록·상세, 성적표 등 결과 화면을 VS Code 안에서 보기 위함, 읽기 전용)
        raw = urllib.parse.unquote(urllib.parse.urlsplit(path).path)
        if raw.startswith("/out/"):
            base = os.path.normpath(OUT_DIR)
            full = os.path.normpath(os.path.join(base, raw[len("/out/"):]))
            if full == base or full.startswith(base + os.sep):
                return full
            return os.path.join(WEB, "__forbidden__")
        return super().translate_path(path)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        # VS Code Live Preview(예: 127.0.0.1:3001)처럼 내 PC의 다른 로컬 서버에서 연 화면만 허용
        origin = self.headers.get("Origin") or ""
        if re.match(r"^http://(127\.0\.0\.1|localhost)(:\d+)?$", origin):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "GET, POST")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Vary", "Origin")
        super().end_headers()

    def do_OPTIONS(self):
        if not self._host_ok():
            return self._send(403, '{"error":"forbidden host"}')
        self.send_response(204)
        self.end_headers()

    def _host_ok(self):
        # 다른 웹사이트가 이 로컬 서버를 쓰지 못하게 (DNS 리바인딩·교차 출처 방지)
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, '{"error":"forbidden host"}')
        if self.path in ("/", ""):
            self.send_response(302)
            self.send_header("Location", "/search.html")
            return self.end_headers()
        if self.path == "/status":
            return self._send(200, json.dumps({"hub": bool(hub_headers()), "legacy": bool(legacy_headers())}))
        return super().do_GET()

    def do_POST(self):
        if not self._host_ok() or self.path != "/proxy":
            return self._send(403, '{"error":"forbidden"}')
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            return self._send(415, '{"error":"json only"}')
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            url, method = req["url"], (req.get("method") or "GET").upper()
        except Exception:
            return self._send(400, '{"error":"bad request"}')

        p = urllib.parse.urlsplit(url)
        host = (p.hostname or "").lower()
        if p.scheme not in ("http", "https") or not host:
            return self._send(400, '{"error":"bad url"}')

        headers = {"User-Agent": UA}
        for k, v in (req.get("headers") or {}).items():
            if k.lower() in ("content-type", "accept", "x-requested-with"):
                headers[k] = v
        body = req.get("body")
        data = body.encode("utf-8") if isinstance(body, str) else None

        if host == "openapi.naver.com":
            url, auth = map_naver_api(url)
            if not url:
                return self._send(401, json.dumps({"errorMessage": "API 키 없음 — config/keyword_config.local.json 에 NAVER_APIHUB_CLIENT_ID/SECRET 를 넣으세요."}, ensure_ascii=False))
            headers.update(auth)
        elif host == "datalab.naver.com" and p.path.startswith("/shoppingInsight/"):
            headers["Referer"] = DATALAB_REFERER
        elif method != "GET":
            return self._send(403, '{"error":"POST not allowed for this host"}')
        elif host == "blog.naver.com":
            # PC 블로그 글은 프레임만 있어 og:image가 없다 → 모바일 주소로 (썸네일용)
            url = urllib.parse.urlunsplit((p.scheme, "m.blog.naver.com", p.path, p.query, ""))
        if not is_public_host(urllib.parse.urlsplit(url).hostname):
            return self._send(403, '{"error":"private host"}')

        try:
            r = urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers, method=method), timeout=20)
            code, ctype, payload = r.status, r.headers.get("Content-Type", "text/plain"), r.read(MAX_BODY)
        except urllib.error.HTTPError as e:
            code, ctype, payload = e.code, e.headers.get("Content-Type", "text/plain"), e.read(MAX_BODY)
        except Exception as e:
            return self._send(502, json.dumps({"errorMessage": f"중계 실패: {e}"}, ensure_ascii=False))
        self._send(code, payload, ctype)


class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = False   # Windows는 재사용 허용 시 같은 포트에 서버가 둘 뜬다 → 사용 중이면 실패하게


def open_in_vscode(url):
    """VS Code Simple Browser로 연다. 로컬 확장 nbb.simple-opener(scripts/vscode-opener)가 vscode:// 링크를 받아 연다."""
    import shutil
    import subprocess
    code = shutil.which("code") or shutil.which("code.cmd")
    if not code:
        print("VS Code(code 명령)를 찾지 못했습니다 — 주소를 직접 여세요:", url)
        return
    link = "vscode://nbb.simple-opener/open?url=" + urllib.parse.quote(url, safe="")
    subprocess.Popen([code, "--open-url", link], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description="네이버 검색 로컬 HTML 서버")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--open", action="store_true", help="외부 브라우저로 열기 (기본: VS Code Simple Browser)")
    ap.add_argument("--no-show", action="store_true", help="화면을 열지 않고 서버만")
    a = ap.parse_args()
    url = f"http://127.0.0.1:{a.port}/search.html"
    show = (lambda: webbrowser.open(url)) if a.open else (lambda: open_in_vscode(url))
    try:
        srv = Server(("127.0.0.1", a.port), Handler)
    except OSError:
        # 이미 서버가 떠 있으면 화면만 연다
        print(f"서버가 이미 실행 중입니다 — 화면만 엽니다: {url}")
        if not a.no_show:
            show()
        return
    print(f"네이버 검색 화면: {url}")
    print("키:", "API HUB" if hub_headers() else ("개발자센터(레거시)" if legacy_headers() else "없음 — config/keyword_config.local.json 확인"))
    print("종료: Ctrl+C")
    if not a.no_show:
        threading.Timer(0.5, show).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
