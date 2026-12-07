"""모든 수집 폴더의 릴스를 카드 한 장씩 모아 갤러리 한 화면(reels/index.html)으로 만든다.

사용: py -3 reels_gallery.py [reels 루트]   (기본: docs/90.reference/92.clips/reels)
- reels/*/reels.jsonl 을 모두 읽는다. 같은 릴스(URL id)는 한 번만, dup_of 가 있으면 숨김.
- 릴스 1개 = 카드 1장 (첫 장면 + 훅 문구 + 계정·길이·컷·반응·틀)
- 검색: 훅 문구·캡션·계정·틀·주제·수집 폴더 (띄어쓰기로 여러 단어 = 모두 포함)
- 필터: 수집 폴더 / 틀 / 만들 수 있나 · 정렬: 최근 수집, 댓글, 좋아요, 공유, 길이, 컷 수
- 카드를 누르면 그 릴스의 컷 전체(초 표시)를 크게 보기, ←/→ 컷 넘김, Esc 닫기
- 각 수집 폴더의 기준표.md 는 상단 '기준표' 목록에서 펼쳐 본다
레코드 필드(reels.jsonl): no url account caption likes comments reposts shares duration observed_sec cuts_detected shots
                         + 선택: hook(첫 장면 제목) form(틀) make(◎◎/◎/○/△) topic dup_of duration_est
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def num(s):
    """'12.1K' → 12100, '1,544' → 1544"""
    if not s:
        return 0
    s = str(s).replace(",", "").strip()
    m = re.match(r"([\d.]+)([KM]?)", s)
    if not m:
        return 0
    return int(float(m.group(1)) * {"": 1, "K": 1_000, "M": 1_000_000}[m.group(2)])


def main():
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/90.reference/92.clips/reels"
    items, seen, memos = [], set(), []
    if (base / "분야별_종합.md").exists():  # 맨 위에 종합 기준표
        memos.append(("★ 분야별 종합", (base / "분야별_종합.md").read_text(encoding="utf-8")))
    for d in sorted((p for p in base.iterdir() if (p / "reels.jsonl").exists()), reverse=True):
        if (d / "기준표.md").exists():
            memos.append((d.name, (d / "기준표.md").read_text(encoding="utf-8")))
        tmeta = json.loads((d / "topic.json").read_text(encoding="utf-8")) if (d / "topic.json").exists() else {}
        vtags = json.loads((d / "tags_visual.json").read_text(encoding="utf-8")) if (d / "tags_visual.json").exists() else {}
        for line in (d / "reels.jsonl").open(encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            rid = re.search(r"/(?:reel|p)/([^/?#]+)", r["url"])
            rid = rid.group(1) if rid else r["url"]
            # 만들 수 있나 표시(◎◎·◎·○·△)가 없는 릴스는 갤러리에 넣지 않는다 (분석하지 않은 연예 분야 2차분 등). 파일·번호는 그대로
            if rid in seen or r.get("dup_of") or not r.get("make"):
                continue
            seen.add(rid)
            dur = r.get("duration") or r.get("duration_est") or r.get("observed_sec") or 0
            items.append({
                "id": rid, "col": d.name, "no": r["no"], "url": r["url"],
                "account": r.get("account", ""), "hook": r.get("hook", ""), "caption": (r.get("caption_full") or r.get("caption") or "").strip(), "tags": list(dict.fromkeys((r.get("tags_author") or []) + vtags.get(str(r["no"]), []))), "tagsA": r.get("tags_author") or [],
                "form": r.get("form", ""), "make": r.get("make", ""), "topic": r.get("topic") or tmeta.get("topic", ""), "group": r.get("group") or tmeta.get("group", ""), "nk": bool(r.get("non_korean")) or not re.search(r"[가-힣]", r.get("caption") or ""),
                "dur": round(float(dur), 1), "durApprox": not r.get("duration"), "cuts": r.get("cuts_detected", len(r["shots"])),
                "likes": r.get("likes", ""), "comments": r.get("comments", ""), "shares": r.get("shares", ""),
                "nLikes": num(r.get("likes")), "nComments": num(r.get("comments")), "nShares": num(r.get("shares")),
                "shots": [{"t": s["t"], "src": f'{d.name}/{s["file"]}'} for s in r["shots"]],
            })
    # 릴스 고유 번호: 한 번 붙이면 바뀌지 않는다 (사용자와 "릴스 40번"으로 대화하기 위함). 새 릴스는 다음 번호.
    numf = base / "_numbers.json"
    nums = json.loads(numf.read_text(encoding="utf-8")) if numf.exists() else {}
    nxt = max(nums.values(), default=0) + 1
    for it in sorted(items, key=lambda x: (x["col"], x["no"])):
        if it["id"] not in nums:
            nums[it["id"]] = nxt
            nxt += 1
        it["num"] = nums[it["id"]]
    numf.write_text(json.dumps(nums, ensure_ascii=False, indent=0), encoding="utf-8")
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    e = html.escape
    memo_html = "".join(f'<details><summary>{e(n)}</summary><pre>{e(t)}</pre></details>' for n, t in memos)
    order = json.loads((ROOT / "config/naver_topics.json").read_text(encoding="utf-8"))
    page = TEMPLATE.replace("/*ORDER*/{}", json.dumps(order, ensure_ascii=False)).replace("/*DATA*/[]", data).replace("<!--MEMOS-->", memo_html).replace("{{N}}", str(len(items)))
    (base / "index.html").write_text(page, encoding="utf-8")
    print("WROTE", base / "index.html", len(items), "reels")


TEMPLATE = (Path(__file__).resolve().parent.parent / "references/gallery_template.html").read_text(encoding="utf-8")

if __name__ == "__main__":
    main()
