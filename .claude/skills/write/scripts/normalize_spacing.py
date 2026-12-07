"""Normalize paragraph spacing in the Naver editor tab (user rules 2026-11-27):
  1) remove ALL empty paragraphs (everything attached)
  2) after every image: exactly one blank line
  - description text right above an image: no blank line (comes out of step 1)
  - paragraphs: single Enter, never a blank line between them (step 1)
Works from what the editor actually shows (read_editor.ps1 -Raw), re-reading after every edit.
Usage: python -X utf8 normalize_spacing.py
"""
import pathlib, subprocess, sys, time

W = pathlib.Path(__file__).resolve().parent
ROOT = W.parents[3]
TY = ROOT / "docs" / "20.working" / "22.state" / ".typing"
TY.mkdir(parents=True, exist_ok=True)  # 새 PC 엔 이 폴더가 없음 (2026-12-07 다른 PC 「.typing 이 없어서 문제」)


def ps(script, *a):
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(script), *map(str, a)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def lines():
    ps(W / "read_editor.ps1", "-Raw")
    t = (TY / "editor_read.md").read_text(encoding="utf-8").split("# 본문\n", 1)[1].split("\n")
    while t and t[-1] == "":
        t.pop()
    return t


def is_img(l):
    return l.startswith("[이미지")


def act(text, mode, seq):
    (TY / "_sel.txt").write_text(text[:40], encoding="utf-8")
    rc, out = ps(W / "select_para.ps1", "-TextFile", TY / "_sel.txt", "-ClickStart" if mode == "start" else "-ClickOnly")
    if rc != 0:
        sys.exit(f"STOP select: {text[:30]} ({out.splitlines()[-1] if out else rc})")
    time.sleep(0.3)
    if ps(W / "focus_check.ps1")[0] != 0:
        sys.exit("STOP: focus not in editor")
    ps(W / "keys_in_tab.ps1", "-Seq", seq)
    time.sleep(0.4)


def main():
    # pass 1: remove every empty paragraph
    for _ in range(80):
        t = lines()
        idx = next((i for i, l in enumerate(t) if l == ""), None)
        if idx is None:
            break
        prev = t[idx - 1] if idx > 0 else None
        nxt = next((l for l in t[idx + 1:] if l != ""), None)
        if prev and not is_img(prev):
            print(f"- blank after text: {prev[:25]}"); act(prev, "end", "END,DELETE")
        elif nxt and not is_img(nxt):
            print(f"- blank before text: {nxt[:25]}"); act(nxt, "start", "HOME,BACK")
        else:
            sys.exit(f"STOP: blank between two images at line {idx} (handle by hand)")
    else:
        sys.exit("STOP: too many iterations in pass 1")
    # pass 2: one blank line after each image
    t = lines()
    targets = [t[i + 1] for i, l in enumerate(t[:-1]) if is_img(l) and not is_img(t[i + 1])]
    for text in reversed(targets):
        print(f"+ blank after image, before: {text[:25]}"); act(text, "start", "HOME,ENTER")
    t = lines()
    ok = all((t[i + 1] == "") == is_img(t[i]) for i in range(len(t) - 1) if t[i] != "")
    print("RESULT:", "OK" if ok else "CHECK"); [print(i, repr(l[:30])) for i, l in enumerate(t)]


if __name__ == "__main__":
    main()
