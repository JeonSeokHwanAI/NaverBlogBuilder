"""Apply ONLY the changed paragraphs of a target body to the Naver editor tab (no full rewrite).

Usage: python -X utf8 edit_editor.py <target body md>   (lines; images as [[IMG:file]]; blank lines ignored)
Reads the editor (read_editor.ps1 -Raw), diffs non-empty paragraphs, and from the bottom up:
  replace -> select first old paragraph (select_para.ps1), type new paragraph(s); delete the rest
  delete  -> select paragraph, DELETE,DELETE
  insert  -> click end of previous paragraph, END,ENTER,ENTER, type
Images must stay the same (anchors). Stops on any image change or ambiguous match.
"""
import difflib, pathlib, re, subprocess, sys, time

W = pathlib.Path(__file__).resolve().parent
ROOT = W.parents[3]
TY = ROOT / "docs" / "20.working" / "22.state" / ".typing"
TY.mkdir(parents=True, exist_ok=True)  # 새 PC 엔 이 폴더가 없음 (2026-12-07 다른 PC 「.typing 이 없어서 문제」)


def ps(script, *a):
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(script), *map(str, a)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout + r.stderr).strip().splitlines()
    print("    ", out[-1] if out else r.returncode)
    return r.returncode


def editor_paras():
    ps(W / "read_editor.ps1", "-Raw")
    ed = (TY / "editor_read.md").read_text(encoding="utf-8")
    return [l.strip() for l in ed.split("# 본문\n", 1)[1].split("\n") if l.strip()]


def key(p):
    return p[:40]


def select(p, click_only=False):
    (TY / "_sel.txt").write_text(key(p), encoding="utf-8")
    args = ["-TextFile", TY / "_sel.txt"] + (["-ClickOnly"] if click_only else [])
    if ps(W / "select_para.ps1", *args) != 0:
        sys.exit(f"STOP: cannot select '{key(p)}'")
    time.sleep(0.3)
    if ps(W / "focus_check.ps1") != 0:
        sys.exit("STOP: focus not in editor")


def typ(lines):
    (TY / "_new.txt").write_text("\n\n".join(lines), encoding="utf-8")
    ps(W / "type_in_tab.ps1", "-X", -1, "-Y", -1, "-File", TY / "_new.txt", "-DelayMs", 12)


def main():
    tgt = []
    for l in pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
        if not l.strip():
            continue
        m = re.match(r"\[\[IMG:(.+?)\]\]", l.strip())
        tgt.append(f"[이미지: {m.group(1)}]" if m else l.strip())
    cur = editor_paras()
    ops = [o for o in difflib.SequenceMatcher(None, cur, tgt, autojunk=False).get_opcodes() if o[0] != "equal"]
    for tag, i1, i2, j1, j2 in ops:
        if any(x.startswith("[이미지") for x in cur[i1:i2] + tgt[j1:j2]):
            sys.exit(f"STOP: image change in {tag} {cur[i1:i2]} -> {tgt[j1:j2]} (handle by hand)")
    print(f"{len(ops)} changes")
    for tag, i1, i2, j1, j2 in reversed(ops):
        old, new = cur[i1:i2], tgt[j1:j2]
        print(f"[{tag}] {[key(x)[:20] for x in old]} -> {[key(x)[:20] for x in new]}")
        if tag == "replace":
            for p in reversed(old[1:]):
                select(p); ps(W / "keys_in_tab.ps1", "-Seq", "DELETE,DELETE")
            select(old[0]); typ(new)
        elif tag == "delete":
            for p in reversed(old):
                select(p); ps(W / "keys_in_tab.ps1", "-Seq", "DELETE,DELETE")
        elif tag == "insert":
            prev = cur[i1 - 1]
            if prev.startswith("[이미지"):
                sys.exit("STOP: insert right after an image (handle by hand)")
            select(prev, click_only=True); ps(W / "keys_in_tab.ps1", "-Seq", "END,ENTER,ENTER"); typ(new)
        time.sleep(0.4)
    after = editor_paras()
    bad = [o for o in difflib.SequenceMatcher(None, after, tgt, autojunk=False).get_opcodes() if o[0] != "equal"]
    print("VERIFY:", "OK" if not bad else f"{len(bad)} differences left")


if __name__ == "__main__":
    main()
