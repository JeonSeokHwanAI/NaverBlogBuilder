"""Type a /write post body into the Naver editor tab: text sections + images at [[IMG:file]] markers.

Usage: python -X utf8 fill_editor.py <post.md> --img-dir <dir> [--img-dir <dir2>] [--skip-first-image]
Assumes the blog write tab is in front and the cursor is in the (empty) body.
Text: type_in_tab.ps1 (SendInput unicode, no clipboard). Images: 「사진 추가」 via wb_press.ps1 + open_dialog.ps1.
"""
import argparse, pathlib, re, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TYPING = ROOT / "docs" / "20.working" / "22.state" / ".typing"
TYPING.mkdir(parents=True, exist_ok=True)  # 새 PC 엔 이 폴더가 없음 (2026-12-07 다른 PC 「.typing 이 없어서 문제」)
WB = HERE.parents[1] / "vscode-browser" / "scripts"   # 프로젝트 안 .claude/skills/vscode-browser (git 추적)


def ps(script, *args):
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(script), *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout + r.stderr).strip()
    print("  ", out.splitlines()[-1] if out else f"(rc={r.returncode})")
    return r.returncode


def open_dialogs():
    """VS Code 파일 선택 창(제목 「열기」)이 아직 떠 있나 — 경로 글자가 빠지면 경고 창과 함께 남는다"""
    import ctypes
    u, got = ctypes.windll.user32, []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def cb(h, _):
        h = ctypes.c_void_p(h)
        c, t = ctypes.create_unicode_buffer(40), ctypes.create_unicode_buffer(40)
        u.GetClassNameW(h, c, 40)
        u.GetWindowTextW(h, t, 40)
        if c.value == "#32770" and t.value == "열기" and u.IsWindowVisible(h):
            got.append(h)
        return True
    u.EnumWindows(cb, 0)
    return got


def close_dialogs():
    import ctypes
    for _ in range(4):
        for h in open_dialogs():
            ctypes.windll.user32.PostMessageW(h, 0x0111, 2, 0)   # 취소
            ctypes.windll.user32.PostMessageW(h, 0x0010, 0, 0)   # 닫기
        time.sleep(0.6)
        if not open_dialogs():
            return True
    return False


def insert_image(path):
    for n in range(3):
        rc = insert_once(path)
        if not open_dialogs():
            return rc
        print("   경로가 잘못 들어가 다시 넣음")
        if not close_dialogs():
            sys.exit("STOP: 파일 선택 창이 닫히지 않음")
    sys.exit("STOP: 이미지 넣기 실패")


def set_path(dlg, path):
    """파일 선택 창의 「파일 이름」 칸에 경로를 바로 넣고 열기를 누른다. 타자를 치지 않아 글자가 빠지지 않고 포커스도 필요 없다."""
    import ctypes
    u = ctypes.windll.user32
    u.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_wchar_p]
    u.GetDlgItem.restype = u.FindWindowExW.restype = ctypes.c_void_p
    c = u.GetDlgItem(dlg, 1148)                                             # ComboBoxEx32
    cb = u.FindWindowExW(ctypes.c_void_p(c), None, "ComboBox", None) or c
    ed = u.FindWindowExW(ctypes.c_void_p(cb), None, "Edit", None) or cb
    u.SendMessageW(ed, 0x000C, None, str(path))                              # WM_SETTEXT
    time.sleep(0.3)
    u.PostMessageW(dlg, 0x0111, 1, 0)                                        # 열기(IDOK)


def insert_once(path):
    btn = TYPING / "_btn.txt"
    btn.write_text("사진 추가", encoding="utf-8")
    path = pathlib.Path(path).resolve()
    ps(WB / "wb_press.ps1", "-NameFile", btn, "-Type", "Button", "-Like", "-Index", "0", "-WaitSec", "10", "-Folder", "NaverBlogBuilder")
    for _ in range(40):
        d = open_dialogs()
        if d:
            break
        time.sleep(0.25)
    else:
        print("   NO_DIALOG")
        return 1
    time.sleep(0.8)
    set_path(d[0], path)
    for _ in range(12):
        time.sleep(0.4)
        if not open_dialogs():
            break
    time.sleep(max(3.0, path.stat().st_size / 1e6 * 1.3))   # 업로드가 끝난 뒤 다음을 친다 (큰 GIF)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md"); ap.add_argument("--img-dir", action="append", default=[])
    ap.add_argument("--skip-first-image", action="store_true")
    ap.add_argument("--upto", type=int, default=999, help="앞에서 몇 조각까지만 (시험용)")
    a = ap.parse_args()
    text = pathlib.Path(a.md).read_text(encoding="utf-8")
    body = re.search(r"^## 본문\s*\n(.*?)(?=^## )", text, re.S | re.M).group(1)
    parts = re.split(r"^\[\[IMG:(.+?)\]\]\s*$", body, flags=re.M)
    # parts = [text0, img1, text1, img2, text2, ...]
    TYPING.mkdir(parents=True, exist_ok=True)
    first_img = True
    for i, chunk in enumerate(parts):
        if i >= a.upto: break
        if i % 2 == 1:
            if first_img and a.skip_first_image:
                first_img = False; continue
            first_img = False
            path = next((pathlib.Path(d) / chunk for d in a.img_dir if (pathlib.Path(d) / chunk).exists()), None)
            print(f"[IMG] {chunk}")
            if not path:
                print("   NOT FOUND - skipped"); continue
            insert_image(path)
        else:
            lines = [l.strip() for l in chunk.strip("\n").splitlines() if l.strip() != "---"]
            # 문단 규칙을 치면서 바로 지킨다(나중에 normalize_spacing 으로 고치지 않는다, 2026-11-30 사용자):
            # 문단 사이 빈 줄 없음 · 소제목(마침표 없는 한 줄) 앞만 한 칸 · 이미지 다음 한 칸 · 이미지 앞은 안 띄움
            lines = [l for l in lines if l]
            # 소제목은 작성자가 지시했을 때만. md에서 "@ 소제목"으로 적은 줄 앞에만 한 칸 띄운다
            lines = [q for n, l in enumerate(lines) for q in (["", l[2:]] if n and l.startswith("@ ") else [l])]
            if i > 0 and lines:
                lines = [""] + lines          # 이미지 다음 한 칸
            if not lines:
                continue
            print(f"[TEXT] {len(lines)} lines, {sum(map(len, lines))} chars")
            if ps(HERE / "focus_check.ps1") != 0:
                sys.exit("STOP: focus is not in the Naver editor - nothing typed")
            # 주소만 있는 줄은 따로 친다: Enter 뒤 링크 카드가 만들어질 때까지 기다린다 (바로 이어 치면 주소에 붙는다)
            runs = []
            for l in lines:
                if runs and not l.startswith("http") and not runs[-1][0].startswith("http"):
                    runs[-1].append(l)
                else:
                    runs.append([l])
            for n, ls in enumerate(runs):
                seg = TYPING / f"_seg_{i:02d}_{n}.txt"
                seg.write_text("\n".join(ls), encoding="utf-8")
                ps(HERE / "type_in_tab.ps1", "-X", -1, "-Y", -1, "-File", seg, "-DelayMs", 6)
                if n < len(runs) - 1:
                    ps(HERE / "keys_in_tab.ps1", "-Seq", "ENTER")
                    if ls[0].startswith("http"):
                        time.sleep(6)


if __name__ == "__main__":
    main()
