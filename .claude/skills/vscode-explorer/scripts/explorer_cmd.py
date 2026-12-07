# -*- coding: utf-8 -*-
"""vscode-explorer — 탐색기 화면에서 체크한 것을 Claude 가 처리하는 명령.

py -3 explorer_cmd.py show            # 체크한 목록 보기
py -3 explorer_cmd.py copy            # 체크한 것 → 복사 대상(--copy-to, 보통 docs/10_input)
py -3 explorer_cmd.py copy-delete     # 복사 후, 복사에 성공한 것만 휴지통으로
py -3 explorer_cmd.py delete          # 체크한 것 휴지통으로

삭제(delete, copy-delete)는 사용자가 「삭제해」라고 분명히 말했을 때만 쓴다.
"""
import argparse
import json
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")


def call(port, path, body=None):
    url = f"http://127.0.0.1:{port}{path}"
    if body is None:
        req = urllib.request.Request(url)
    else:
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json", "X-Explorer": "1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["show", "copy", "copy-delete", "delete"])
    ap.add_argument("--port", type=int, default=8800)
    a = ap.parse_args()

    sel = call(a.port, "/api/selection")
    paths = sel["paths"]
    print("폴더: " + ", ".join(f"{k}={v}" for k, v in sel["roots"].items()))
    print(f"체크한 것 {len(paths)}개:" + "".join(f"\n  - {p}" for p in paths))
    if not paths or a.action == "show":
        return 0 if paths or a.action == "show" else 1

    to_delete = paths
    if a.action in ("copy", "copy-delete"):
        r = call(a.port, "/api/copy", {"paths": paths})
        print(f"복사 → {r['to']}: 완료 {len(r['done'])}개 {r['done']}")
        if r["skipped"]:
            print(f"  같은 이름이 있어 건너뜀: {r['skipped']}")
        if r["failed"]:
            print(f"  실패: {r['failed']}")
        if a.action == "copy":
            return 0
        # 복사에 성공한 것만 지운다 (건너뜀·실패한 원본은 남김)
        done = set(r["done_paths"])   # 이름이 아니라 경로로 — 다른 폴더의 같은 이름 파일을 잘못 지우지 않게
        to_delete = [p for p in paths if p in done]
        kept = [p for p in paths if p not in to_delete]
        if kept:
            print(f"  복사 안 된 것은 지우지 않고 남김: {kept}")
    if not to_delete:
        print("지울 것 없음")
        return 0
    r = call(a.port, "/api/delete", {"paths": to_delete})
    print(f"휴지통으로: {len(r['done'])}개 {r['done']}")
    if r["failed"]:
        print(f"  실패: {r['failed']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
