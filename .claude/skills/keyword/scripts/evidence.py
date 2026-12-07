"""「해 본 일」의 증거 등급 — 어디서 나온 증거인지에 따라 세기가 다르다.

  4 작성자의 말   글 원고·빌드 로그의 「작성자 원본」에 있는 문구, 대화에서 직접 친 말(author_words.json)
  3 이미지        이미지 장부(image_index)에서 사람이 본 실패·전·후·결과·과정·화면 (소재는 증거가 아님)
  3 발행한 글     내 블로그 글 원고(31.posts)의 본문·저장 기록
  2 git 기록      커밋 번호
  1 빌드 로그     Claude 가 쓴 기록 — 이것만 있으면 약함

증거 = {"file","text"} | {"said": 대화에서 작성자가 친 말} | {"image": 번호} | {"git": "커밋번호"}   ·  who = 작성자 | 시킴(작성자가 시키고 Claude가 함) | Claude | 모름
기계는 「있다」까지만 본다. 그 일이 정말 그랬는지는 작성자에게 묻는다.
"""
import json
import os
import re
import subprocess

import keyword_cli as K

IMG = os.path.join(K.ROOT, "docs", "20.working", "21.scraped", "images", "index.json")
NAME = {4: "작성자의 말", 3: "이미지·발행 글", 2: "git 기록", 1: "빌드 로그(약함)", 0: "없음"}
WHO = ("작성자", "시킴", "Claude", "모름")
norm = lambda s: re.sub(r"\s+", "", s or "").lower()
_img = None


def image(n):
    global _img
    if _img is None:
        _img = json.load(open(IMG, encoding="utf-8"))["items"] if os.path.exists(IMG) else {}
    return _img.get(str(n))


def grade(e):
    """(등급, 설명)"""
    if "image" in e:
        v = image(e["image"])
        if not v or v.get("gone") or not v.get("what"):
            return 0, f"이미지 #{e['image']} 이 장부에 없거나 설명이 없음"
        if v["kind"] == "소재":
            return 0, f"이미지 #{e['image']} 은 소재라 증거가 아님"
        return 3, f"이미지 #{e['image']} {v['kind']} — {v['what']}"
    if "said" in e:
        w = norm(e["said"])
        p = os.path.join(K.ROOT, "docs", "20.working", "21.scraped", "author_words.json")
        with open(p, encoding="utf-8") as f:
            hit = next((x for x in json.load(f)["words"] if w in norm(x["text"])), None) if os.path.exists(p) and len(w) >= 6 else None
        return (4, f"작성자의 말 「{e['said'][:40]}」 (대화 {hit['at']})") if hit else (0, "대화 기록에 그 말이 없음")
    if "git" in e:
        r = subprocess.run(["git", "-C", K.ROOT, "log", "-1", "--format=%h %ad %s", "--date=short", e["git"]], capture_output=True, text=True, encoding="utf-8", errors="replace")
        return (2, "커밋 " + r.stdout.strip()[:70]) if r.returncode == 0 and r.stdout.strip() else (0, f"커밋 없음 {e['git']}")
    p = os.path.join(K.ROOT, e.get("file", ""))
    if not os.path.isfile(p):
        return 0, f"파일 없음 {e.get('file')}"
    with open(p, encoding="utf-8", errors="replace") as f:
        t = f.read()
    b, w = os.path.basename(p), norm(e.get("text"))
    if len(w) < 5 or w not in norm(t):
        return 0, f"{b} 에 그 문구가 없음"
    m = re.search(r"^## 작성자 원본\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if m and w in norm(m.group(1)):
        return 4, f"작성자의 말 「{e['text'][:40]}」 ({b})"
    if "31.posts" in e["file"].replace("\\", "/"):
        return 3, f"글 원고 {b} 「{e['text'][:40]}」"
    return 1, f"{b} 「{e['text'][:40]}」"


def judge(x):
    """(가장 센 등급, [(등급, 설명)], 누가)"""
    got = [grade(e) for e in x.get("evidence") or []]
    return max([g for g, _ in got], default=0), got, x.get("who") if x.get("who") in WHO else "모름"
