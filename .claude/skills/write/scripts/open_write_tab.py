"""네이버 글쓰기 탭을 앞에 둔다: 이미 열려 있으면 그 탭을 쓰고, 없을 때만 새로 연다. 포커스는 뒤에서 원래 자리로 돌린다.

사용: py -3 .claude/skills/write/scripts/open_write_tab.py
출력 첫 줄: REUSED <주소> (있던 탭) | NEW (새로 엶)
"""
import subprocess
import sys
import time
from pathlib import Path

T0 = time.time()
ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
TAB = ROOT / ".claude" / "skills" / "vscode-tab" / "scripts"
sys.path.insert(0, str(TAB))
sys.dont_write_bytecode = True
from open_tab import KeepFocus  # noqa: E402

URL = "https://blog.naver.com/GoBlogWrite.naver"


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    opener = [sys.executable, str(TAB / "open_tab.py"), URL, "--name", "blogwrite", "--folder", str(ROOT)]
    if sys.platform != "win32":
        print("NEW")
        subprocess.run(opener, check=True)
        return

    # 포커스 기억과 탭 찾기를 동시에 켠다 (PowerShell 켜는 시간을 겹친다)
    keep = KeepFocus(ROOT.name, 8000, 4000, defer=True)
    find = subprocess.Popen(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File",
                             str(HERE / "find_write_tab.ps1"), "-Folder", ROOT.name],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            text=True, encoding="utf-8", errors="replace",
                            creationflags=subprocess.CREATE_NO_WINDOW)
    keep.ready()
    out = find.communicate("go\n", timeout=30)[0].replace("LISTED", "").strip()

    if find.returncode == 0:
        print(out)
    else:
        print("NEW")
        subprocess.run(opener, check=True)
    print(keep.restore_in_background())
    print(f"{time.time() - T0:.1f}초")


if __name__ == "__main__":
    main()
