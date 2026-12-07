"""「웹」으로 열기 = 바깥 크롬(Chrome) 새 탭에 주소 · html 파일을 연다.

쓰는 법: python open_web.py <주소 또는 html 파일 경로>
크롬을 못 찾으면 Windows 기본 브라우저로 연다.
"""
import os, pathlib, shutil, subprocess, sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def chrome_exe():
    for name in ("chrome", "chrome.exe"):
        p = shutil.which(name)
        if p:
            return p
    for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"), os.environ.get("LOCALAPPDATA")):
        if base:
            p = pathlib.Path(base) / "Google/Chrome/Application/chrome.exe"
            if p.exists():
                return str(p)
    return None


target = sys.argv[1]
if not target.startswith(("http://", "https://")):
    f = pathlib.Path(target).resolve()
    if not f.exists():
        sys.exit(f"파일이 없음: {f}")
    target = f.as_uri()

exe = chrome_exe()
if exe:
    subprocess.Popen([exe, "--new-tab", target])
    print("OPENED in Chrome:", target)
else:
    os.startfile(target)
    print("Chrome 을 못 찾아 기본 브라우저로 염:", target)
