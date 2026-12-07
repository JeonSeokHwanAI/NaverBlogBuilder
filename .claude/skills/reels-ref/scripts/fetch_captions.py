"""모은 릴스마다 캡션 전체와 올린 사람의 해시태그를 읽어 reels.jsonl 에 넣는다 (영상은 찍지 않음). 이어서 하기 가능.

사용: py -3 -X utf8 -u fetch_captions.py [--only 맛집,음악] [--limit 0]
- 각 줄에 caption_full(전체 캡션), tags_author(올린 사람 해시태그 목록) 를 추가. 이미 caption_full 이 있으면 건너뜀
- 주소는 /reels/<id>/ 로 연다 (/reel/·/p/ 는 흰 화면)
- 화면 꺼짐·잠금 방지, 잠기면 풀릴 때까지 대기
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WB = HERE.parent.parent / "vscode-browser" / "scripts"
REELS = ROOT / "docs/90.reference/92.clips/reels"


def ps(script, *args, timeout=60):
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(script), *args],
                           capture_output=True, timeout=timeout)
        return r.stdout.decode("utf-8", "replace").strip()
    except subprocess.TimeoutExpired:
        return "TIMEOUT"


def locked():
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq LogonUI.exe", "/NH"], capture_output=True, text=True, errors="replace")
    return "LogonUI.exe" in r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001 | 0x00000002)
    only = set(filter(None, a.only.split(",")))
    done = ok = fail = 0
    for f in sorted(REELS.glob("*/reels.jsonl")):
        topic = f.parent.name.split("_", 1)[-1]
        if only and topic not in only:
            continue
        recs = [json.loads(l) for l in f.open(encoding="utf-8") if l.strip()]
        changed = False
        for r in recs:
            if "caption_full" in r:
                continue
            if a.limit and done >= a.limit:
                break
            while locked():
                time.sleep(20)
            rid = r["url"].rstrip("/").split("/")[-1]
            g = ps(WB / "wb_goto.ps1", "-Url", f"https://www.instagram.com/reels/{rid}/", "-WaitSec", "2")
            out = ps(HERE / "reel_caption.ps1") if "GOTO " in g else '{"error":"GOTO"}'
            done += 1
            try:
                j = json.loads(out.splitlines()[-1])
            except Exception:
                j = {"error": out[-80:]}
            if "error" in j:
                fail += 1
                print(f"[{topic}] {r['no']:02d} 실패 {j['error']}", flush=True)
                continue
            r["caption_full"] = j.get("caption", "")
            r["tags_author"] = j.get("tags") or []
            changed = True
            ok += 1
            print(f"[{topic}] {r['no']:02d} OK 태그 {len(r['tags_author'])}개", flush=True)
            if ok % 10 == 0:  # 중간 저장
                f.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in recs), encoding="utf-8")
        if changed:
            f.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in recs), encoding="utf-8")
        if a.limit and done >= a.limit:
            break
    print(f"DONE ok={ok} fail={fail}", flush=True)


if __name__ == "__main__":
    main()
