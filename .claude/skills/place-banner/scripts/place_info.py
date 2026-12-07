# -*- coding: utf-8 -*-
"""네이버 플레이스 링크 하나로 가게 정보 읽기 (2026-12-07 사용자 「받는것은 주소링크만 받고 니가 알아서 하는거다」).

받는 링크: naver.me/… · map.naver.com/…/place/<ID>… · (m.|pcmap.)place.naver.com/…/<ID>… · 예약 링크(m.booking.naver.com) 는 안 됨(플레이스 ID 가 없음)
하는 일: 조용한 브라우저(place-read 탭)로 pcmap 플레이스 홈을 열어 글을 읽고 → 이름·업종·별점·리뷰·주소·전화·예약 상품(이름·가격)·예약 링크
저장: 이 PC 임시 폴더 <temp>/place-banner/<ID>.json  (출력 마지막 줄 = 그 경로)
      배포용 — 가게 정보는 그림 한 장 만들 때만 쓰고 버린다(프로젝트에 쌓지 않음, 가격은 바뀌니 쓸 때마다 다시 읽음)

쓰는 법: py -3 -X utf8 place_info.py <링크>
"""
import json, pathlib, re, sys, tempfile, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".claude/skills/vscode-quiet-browser/scripts"))
sys.dont_write_bytecode = True
import qb  # noqa: E402

OUT = pathlib.Path(tempfile.gettempdir()) / "place-banner"


def place_id(link):
    m = re.search(r"/place/(\d{5,})|[?&](?:id|placeId)=(\d{5,})|/(?:restaurant|hairshop|hospital|accommodation|[a-z]+)/(\d{5,})", link)
    if m:
        return next(g for g in m.groups() if g)
    if "naver.me" in link:   # 짧은 링크 → 따라가서 ID 찾기
        r = urllib.request.urlopen(urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0"}), timeout=15)
        return place_id(r.geturl())
    sys.exit(f"STOP 플레이스 ID 를 못 찾음: {link} (가게 플레이스 링크를 주세요)")


def after(lines, key, n=1):
    for i, x in enumerate(lines):
        if x == key and i + n < len(lines):
            return lines[i + n]
    return ""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pid = place_id(sys.argv[1].strip())
    br = qb.Browser("place-read")
    br.open(f"https://pcmap.place.naver.com/place/{pid}/home")
    if not br.wait(text="전화번호", sec=20)["found"] and not br.wait(text="주소", sec=5)["found"]:
        sys.exit(f"STOP 플레이스 페이지를 못 읽음 (ID {pid}) — 링크가 맞는지 확인")
    time.sleep(1)
    L = [x.strip() for x in br.do("text")["text"].splitlines() if x.strip()]
    name = L[1] if len(L) > 1 else ""
    i = [k for k, x in enumerate(L) if x == name]
    category = L[i[1] + 1] if len(i) > 1 and i[1] + 1 < len(L) else ""
    rv = after(L, "별점")
    m = re.match(r"([\d.]+)리뷰\s*([\d,]+)", rv)
    items = []
    for e in br.query(sel="a[data-nlog-area='map_tic.click'], a.AdYoz", max=10)["items"]:
        nm = re.sub(r"\s*예약$", "", e["name"]).strip()
        price = ""
        for k, x in enumerate(L):
            if x == nm:
                price = next((y for y in L[k + 1:k + 4] if re.search(r"\d원", y)), "")
                break
        if nm and nm not in [t["name"] for t in items]:
            items.append({"name": nm, "price": price})
    info = {
        "id": pid, "name": name, "category": category,
        "rating": m[1] if m else "", "reviews": m[2] if m else "",
        "address": after(L, "주소"), "phone": after(L, "전화번호"),
        "conveniences": after(L, "편의"), "items": items,
        "booking_link": f"https://map.naver.com/p/entry/place/{pid}?placePath=%2Fbooking",
        "place_link": f"https://map.naver.com/p/entry/place/{pid}",
        "read_at": time.strftime("%Y-%m-%d %H:%M"),
    }
    br.do("close")
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"{pid}.json"
    f.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))
    print(f)


if __name__ == "__main__":
    main()
