"""이미지 장부 — 프로젝트 안 이미지를 한 번만 보고 「무엇을 보여 주나·글감이 되나」를 적어 둔다. 새 이미지만 다시 본다.

  scan                       새 이미지를 장부에 올림 (내용이 같은 파일은 하나로)
  sheet [--base 폴더글자] [--max 30] --out <폴더>   아직 설명이 없는 이미지를 번호 시트로 만든다 → Claude 가 눈으로 보고 설명을 쓴다
  note <설명.json>           {번호: {"what","kind","proves","topics":[..],"score":1~5,"private":bool}} 저장
  find "낱말 낱말" [--min 3]  글감 이미지 찾기
  status

kind: 전 | 후 | 실패 | 결과 | 소재 | 화면 | 과정   ·  score: 글감으로 얼마나 좋은가 (5 = 이 사진 하나로 글이 시작됨)
private: 얼굴·이름·전화·계정이 보임 → 쓰기 전에 작성자에게 묻는다
장부: docs/20.working/21.scraped/images/index.json (git 제외). 이미지는 옮기거나 고치지 않는다.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DB = ROOT / "docs/20.working/21.scraped/images/index.json"
BASES = ("docs/10.input", "docs/30.output/31.posts/images", "docs/40.buildlog/images")
EXT = {".png", ".jpg", ".jpeg", ".webp"}


def load():
    return json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else {"next": 1, "items": {}}


def save(d):
    DB.parent.mkdir(parents=True, exist_ok=True)
    DB.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def scan(d):
    by_hash = {v["sha"]: k for k, v in d["items"].items()}
    by_path = {p: k for k, v in d["items"].items() for p in v["paths"]}
    new, same, gone = 0, 0, 0
    here = set()
    for b in BASES:
        for f in sorted((ROOT / b).rglob("*")):
            if f.suffix.lower() not in EXT or not f.is_file():
                continue
            p = f.relative_to(ROOT).as_posix()
            here.add(p)
            st = f.stat()
            if p in by_path and d["items"][by_path[p]].get("size") == st.st_size:
                continue
            h = hashlib.sha1(f.read_bytes()).hexdigest()
            if h in by_hash:
                v = d["items"][by_hash[h]]
                if p not in v["paths"]:
                    v["paths"].append(p)
                    same += 1
                continue
            k = str(d["next"])
            d["next"] += 1
            m = re.search(r"(20\d{6})", p)
            d["items"][k] = {"sha": h, "paths": [p], "size": st.st_size, "date": m[1] if m else datetime.fromtimestamp(st.st_mtime).strftime("%Y%m%d"),
                             "src": "받은 것" if p.startswith("docs/10.input") else "만든 것" if "31.posts" in p else "작업 화면"}
            by_hash[h] = k
            new += 1
    for v in d["items"].values():
        keep = [p for p in v["paths"] if p in here]
        if v["paths"] and not keep:
            v["gone"] = True
            gone += 1
        else:
            v["paths"] = keep
            v.pop("gone", None)
    return new, same, gone


def sheet(d, out, base, n):
    import cv2
    import numpy as np
    todo = [k for k, v in d["items"].items() if not v.get("what") and not v.get("gone") and (not base or any(base in p for p in v["paths"]))][:n]
    if not todo:
        print("볼 이미지가 없습니다")
        return
    cols, w, h = 6, 320, 270
    rows = -(-len(todo) // cols)
    S = np.full((rows * h, cols * w, 3), 255, np.uint8)
    for i, k in enumerate(todo):
        im = cv2.imdecode(np.fromfile(ROOT / d["items"][k]["paths"][0], np.uint8), cv2.IMREAD_COLOR)
        if im is None:
            continue
        s = min((w - 8) / im.shape[1], (h - 34) / im.shape[0])
        im = cv2.resize(im, (max(1, int(im.shape[1] * s)), max(1, int(im.shape[0] * s))), interpolation=cv2.INTER_AREA)
        y, x = i // cols * h, i % cols * w
        S[y + 30:y + 30 + im.shape[0], x + 4:x + 4 + im.shape[1]] = im
        cv2.putText(S, "#" + k, (x + 6, y + 24), 0, 0.8, (0, 0, 220), 2)
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"sheet_{todo[0]}_{todo[-1]}.jpg"
    cv2.imencode(".jpg", S, [1, 85])[1].tofile(f)
    print("시트:", f)
    for k in todo:
        print(f"#{k} {d['items'][k]['paths'][0]}")


def find(words, lo=1):
    d = load()
    ws = [w.lower() for w in words.split()]
    out = []
    for k, v in d["items"].items():
        if v.get("gone") or not v.get("what") or (v.get("score") or 0) < lo:
            continue
        t = " ".join([v["what"], v.get("proves", ""), " ".join(v.get("topics", []))]).lower()
        hit = sum(w in t for w in ws)
        if hit:
            out.append((hit, v["score"], k, v))
    return sorted(out, key=lambda x: (-x[0], -x[1]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["scan", "sheet", "note", "find", "status"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--base", default="")
    ap.add_argument("--max", type=int, default=30)
    ap.add_argument("--min", type=int, default=1)
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    d = load()
    if a.cmd == "scan":
        n, s, g = scan(d)
        save(d)
        print(f"새 이미지 {n} · 같은 내용 {s} · 없어진 것 {g} · 전체 {len(d['items'])}")
    elif a.cmd == "sheet":
        sheet(d, Path(a.out), a.base, a.max)
    elif a.cmd == "note":
        x = json.loads(Path(a.arg).read_text(encoding="utf-8-sig"))
        for k, v in x.items():
            d["items"][k].update(v, seen_at=f"{datetime.now():%Y-%m-%d}")
        save(d)
        print(f"설명 {len(x)}개 저장")
    elif a.cmd == "find":
        for hit, sc, k, v in find(a.arg or "", a.min)[:20]:
            print(f"#{k} ★{sc} [{v['src']}·{v['kind']}]{' [개인정보 확인]' if v.get('private') else ''} {v['what']} → {v.get('proves', '')} | {v['paths'][0]}")
    if a.cmd in ("scan", "note", "status"):
        it = [v for v in d["items"].values() if not v.get("gone")]
        print(f"장부 {len(it)}개 · 설명 있음 {sum(bool(v.get('what')) for v in it)} · 글감 4점 이상 {sum((v.get('score') or 0) >= 4 for v in it)}")


if __name__ == "__main__":
    main()
