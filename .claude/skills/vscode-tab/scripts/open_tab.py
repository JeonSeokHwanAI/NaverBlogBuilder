"""VS Code 작업창 안 내장 브라우저 탭에 주소를 연다 — 키 입력 · 확장 설치 없이.

쓰는 법: python open_tab.py <주소> [--name 탭이름] [--folder 작업폴더] [--restore-focus]
  --folder 기본값 = 지금 폴더(cwd). 그 폴더를 연 VS Code 창에서 열린다.
  키보드 포커스는 기본으로 원래 자리(터미널)로 되돌린다. --take-focus = 탭이 포커스를 갖게 둔다.
  --restore-focus = 옛 이름(이제 기본이라 있으나 없으나 같음).
  --install = 확장이 필요 없으므로 할 일이 없다고 알리고 끝난다 (NaverBlogBuilder 호환).
다른 파이썬에서: from open_tab import KeepFocus
"""
import argparse, html, json, pathlib, shutil, subprocess, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _vscode import KeepFocus, PAGE_DIR, ensure_association, open_in_window  # KeepFocus = 다른 스크립트가 여기서 가져다 씀


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url", nargs="?")
    ap.add_argument("--name", default="page")
    ap.add_argument("--folder", default=".")
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--webview", action="store_true")
    ap.add_argument("--restore-focus", action="store_true")
    ap.add_argument("--take-focus", action="store_true")
    a = ap.parse_args()
    mac = pathlib.Path(__file__).resolve().parent / "open_tab_mac.py"
    if sys.platform == "darwin" and mac.exists():  # Mac 은 확장 방식 (그 파일이 있는 판에서만)
        sys.exit(subprocess.run([sys.executable, str(mac)] + sys.argv[1:]).returncode)
    if a.install:
        print("확장이 필요 없음 — 할 일 없음")
        return
    if a.webview:
        sys.exit("--webview 는 이 판에 없음 (확장 방식)")
    if not a.url or not a.url.startswith(("http://", "https://")):
        sys.exit("주소는 http(s):// 로 시작해야 함")
    folder = pathlib.Path(a.folder).resolve()

    if ensure_association():
        print("VS Code 사용자 설정에 연결 한 줄 넣음/고침 (백업 = settings.json.vscode-tab-backup)")

    pages = folder / PAGE_DIR  # 내장 브라우저는 연 작업 폴더 안 파일만 연다
    pages.mkdir(exist_ok=True)
    safe = "".join(c if c.isalnum() or c in "-_" else "-" for c in a.name)
    page = pages / f"{safe}-{time.strftime('%H%M%S')}.html"  # 같은 파일이면 옛 탭만 보이므로 매번 새 이름
    u = html.escape(a.url, quote=True)
    # 내장 브라우저는 내 파일 → 바깥 주소로 갈 때 새 탭을 연다 → 이 넘겨 주는 탭은 0.8초 뒤 스스로 닫힘
    page.write_text(
        f'<!doctype html><meta charset="utf-8"><title>{html.escape(a.name)}</title>\n'
        f'<script>location.replace({json.dumps(a.url)});setTimeout(function(){{window.close();}},800);</script>\n'
        f'<a href="{u}">{html.escape(a.name)}</a>\n',
        encoding="utf-8",
    )
    print(open_in_window(folder, page, keep_focus=not a.take_focus, watch_ms=4000))
    time.sleep(5)                       # 탭이 열리고 스스로 닫힐 때까지 기다린 뒤
    shutil.rmtree(pages, ignore_errors=True)  # 프로젝트에 아무것도 남기지 않는다
    print("OPENED", a.url, "in", folder.name)


if __name__ == "__main__":
    main()
