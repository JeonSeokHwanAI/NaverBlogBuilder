"""프로젝트 화면을 한 번에 연다: 서버 확인 → 없으면 켜기 → VS Code 탭 열기 → 뜬 것 확인 → 창 캡처.

사용:
    py -3 .claude/skills/vscode-tab/scripts/open_page.py 인스타샘플 --out <스크래치패드 png>
    py -3 .claude/skills/vscode-tab/scripts/open_page.py docs/30.output/33.reports/xxx.html --out <png>
    py -3 .claude/skills/vscode-tab/scripts/open_page.py --list      # 별명 목록

서버는 이 명령이 끝나도 계속 떠 있다 (사용자가 끄라고 할 때만 끈다).
"""
import argparse
import html
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = Path(__file__).resolve().parent
PORT = 8765
WIN = sys.platform == "win32"

REELS = "docs/90.reference/92.clips/reels/index.html"
CRAFT = "docs/90.reference/97.guides/포토크래프트_견본.html"
KEYWORD = "docs/30.output/33.reports/keywords/키워드목록.html"
MOTION = "docs/90.reference/97.guides/motion/motion.html"
TEARDOWN = "docs/90.reference/99.private/릴스뜯어보기/index.html"   # 없으면 reels-teardown 의 teardown.py home
ALIASES = {
    "인스타샘플": REELS, "릴스샘플": REELS, "릴스갤러리": REELS, "릴스참고갤러리": REELS,
    "릴스분석": TEARDOWN, "릴스분석모음": TEARDOWN, "릴스분석보기": TEARDOWN, "공식장부": TEARDOWN,
    "포토크래프트견본": CRAFT,
    "키워드목록": KEYWORD,
    "모션견본": MOTION,
}
# 썸네일 수집 갤러리 (2026-12-07 사용자 「썸네일 견본을 열라고 하니 왜 포토크래프트 견본을 여노?」) — 날짜 폴더라 열 때 가장 최근 것을 찾는다
THUMBS = "docs/90.reference/92.clips/thumbnails"
THUMB_ALIASES = {"썸네일견본": "토픽별", "썸네일샘플": "토픽별", "썸네일모음": "토픽별", "썸네일수집": "토픽별",
                 "썸네일갤러리": "토픽별", "토픽별썸네일": "토픽별", "업종별썸네일": "업종별", "업종별본문": "업종별"}


def thumb_page(kind):
    """가장 최근 <날짜>_<kind…>/index.html (없으면 아무 날짜 폴더). 없으면 None."""
    base = ROOT / THUMBS
    if not base.is_dir():
        return None
    dirs = sorted((d for d in base.iterdir() if (d / "index.html").is_file()), key=lambda d: d.name, reverse=True)
    hit = [d for d in dirs if kind in d.name] or dirs
    return f"{THUMBS}/{hit[0].name}/index.html" if hit else None


def status(url):
    """HTTP 상태 코드. 서버가 안 떠 있으면 None."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError:
        return None


def run_apart(cmd, log=None):
    """서버를 따로 돌린다: 이 명령이 중간에 끊겨도 서버는 꺼지지 않는다. 포커스를 다루는 것은 이렇게 돌리지 않는다."""
    if not WIN:
        out = open(log, "w") if log else subprocess.DEVNULL
        subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)
        return
    flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    inner = ("import subprocess,sys\n"
             "o=open(sys.argv[1],'ab',0) if sys.argv[1] else subprocess.DEVNULL\n"
             "r=subprocess.run(sys.argv[2:],stdin=subprocess.DEVNULL,stdout=o,stderr=o,"
             f"creationflags={subprocess.CREATE_NO_WINDOW}).returncode\n"
             "sys.argv[1] and o.write(b'EXIT %d' % r)\n")
    outer = ("import subprocess,sys\n"
             "subprocess.Popen([sys.executable,'-c']+sys.argv[1:],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,"
             f"stderr=subprocess.DEVNULL,creationflags={flags})\n")
    subprocess.run([sys.executable, "-c", outer, inner, log or ""] + cmd, cwd=ROOT, check=True, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)


def start_server():
    run_apart([sys.executable, str(SCRIPTS / "serve.py"), str(PORT)])


def open_tab(url, name):
    """정본 open_tab.py 를 그대로 부른다 (포커스 되돌리기·한글 풀기 포함). 떼어 돌리면 한글 풀기가 실패한다(2026-12-01) → 떼지 않는다.
    클릭했거나 다른 창에 있어 풀기가 빠졌으면 정본 ime_reset.ps1 을 한 번 더 부른다."""
    r = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPTS / "open_tab.py"), url, "--name", name, "--folder", str(ROOT)],
                       check=True, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
    text = r.stdout.decode("utf-8", "replace").strip()
    print(text)
    if WIN and "IME_RESET_OK" not in text:
        r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File",
                            str(SCRIPTS / "ime_reset.ps1"), "-Folder", ROOT.name], stdin=subprocess.DEVNULL, capture_output=True)
        print("한글 풀기 다시:", r.stdout.decode("utf-8", "replace").strip())


def vscode_titles(foreground=False):
    """이 프로젝트가 열린 VS Code 창 제목들 (foreground=True 면 맨 앞 창만)."""
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    u.GetForegroundWindow.restype = wintypes.HWND
    u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    u.IsWindowVisible.argtypes = [wintypes.HWND]
    out = []

    def add(h):
        buf = ctypes.create_unicode_buffer(512)
        u.GetWindowTextW(h, buf, 512)
        if ROOT.name in buf.value and "Visual Studio Code" in buf.value:
            out.append(buf.value)

    if foreground:
        add(u.GetForegroundWindow())
        return out
    proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def each(h, _):
        if u.IsWindowVisible(h):
            add(h)
        return True

    u.EnumWindows(proc(each), 0)
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    ap = argparse.ArgumentParser()
    ap.add_argument("page", nargs="?", help="별명 또는 프로젝트 루트 기준 HTML 경로")
    ap.add_argument("--out", help="창 캡처 PNG 경로 (스크래치패드)")
    ap.add_argument("--list", action="store_true", help="별명 목록")
    a = ap.parse_args()
    if a.list or not a.page:
        for k, v in list(ALIASES.items()) + [(k, f"{THUMBS}/<최근 날짜>_{v}…/index.html") for k, v in THUMB_ALIASES.items()]:
            print(f"{k} → {v}")
        return

    key = a.page.replace(" ", "")
    if key in THUMB_ALIASES:
        rel = thumb_page(THUMB_ALIASES[key])
        if not rel:
            sys.exit("썸네일 수집이 아직 없습니다 — /photocraft 로 먼저 모으세요 "
                     "(py -3 .claude/skills/photocraft/scripts/collect_thumbs.py --topics). 다른 견본을 대신 열지 않음")
    else:
        rel = ALIASES.get(key, a.page).replace("\\", "/")
    path = ROOT / rel
    if not path.is_file():
        sys.exit(f"파일이 없습니다: {rel}  (별명은 --list)")
    url = f"http://127.0.0.1:{PORT}/" + urllib.parse.quote(rel)

    # 8765 가 다른 폴더(원본·시험 폴더)를 띄우고 있으면 이 폴더 서버로 바꾼다 (2026-12-07)
    sys.path.insert(0, str(SCRIPTS))
    import serve
    print("서버", serve.ensure(ROOT, PORT, start=start_server))
    code = status(url)
    if code != 200:
        sys.exit(f"서버 응답 {code}: {url}  (포트 {PORT}를 다른 서버가 쓰는지 확인)")

    open_tab(url, path.stem)

    if not WIN:
        print("Mac: 캡처는 따로 확인")
        return
    with path.open(encoding="utf-8", errors="ignore") as f:
        m = re.search(r"<title>(.*?)</title>", f.read(20000), re.S | re.I)
    title = html.unescape(m.group(1)).strip() if m else ""
    want = title[:20] or f"127.0.0.1:{PORT}"
    ok = False
    for _ in range(40):
        if any(want in t for t in vscode_titles()):
            ok = True
            break
        time.sleep(0.25)
    print(f"탭 제목 확인: {'OK' if ok else '안 됨 - 캡처를 보고 판단'} ({want})")
    if a.out:
        time.sleep(1.5)  # 그림이 그려질 시간
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        str(SCRIPTS / "snap_window.ps1"), "-Folder", ROOT.name, "-Out", a.out, "-Full"],
                       check=True, stdout=subprocess.DEVNULL)
        print(f"캡처: {a.out}")
    print(f"{time.time() - t0:.1f}초")


if __name__ == "__main__":
    main()
