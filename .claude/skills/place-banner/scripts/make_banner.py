# -*- coding: utf-8 -*-
"""가게 예약 배너 그림 만들기 — 글 끝에 넣고 예약 링크를 거는 그림 (2026-12-07 사용자가 보여 준 영상의 모양).

모양: 위 = 영문/업종 작은 글 + 가게 이름 상자 · 큰 제목 3줄(한 줄은 강조색) · 서비스 알약 · 한 줄 소개
      가운데 = 카드 3개(제목 2줄 + 설명 2줄) · 아래 = 검은 띠 「예약 · 문의 / 네이버에서 예약하세요 / [N 가게 이름]」
글(copy.json)은 Claude 가 가게 정보·페르소나를 보고 쓴다. 없으면 가게 정보로 기본 글을 만든다.

쓰는 법: py -3 -X utf8 make_banner.py --info <place_info.py 가 알려 준 json> [--copy <copy.json>] --out <png>
copy.json: {"eyebrow": "GOOD SHOP", "headline": ["줄1","줄2","줄3"], "accent": 1, "tags": ["…"],
            "intro_bold": "동네 이름 + 가게 이름", "intro": ", 별점 · 리뷰 수 …", "cards": [{"title": "…\\n…", "sub": "…\\n…"}]×3,
            "cta_small": "예약 · 문의", "cta": "네이버에서 예약하세요", "color": "#e8541e"}
"""
import argparse, html, json, pathlib, re, subprocess, sys, tempfile

CHROME = [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
          "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
W, H = 860, 1060
ICONS = [  # 선 그림 아이콘 3개 (카드 순서대로)
    '<path d="M12 3l2.6 5.6 6 .6-4.5 4 1.3 6-5.4-3.2L6.6 19.2l1.3-6-4.5-4 6-.6z"/>',
    '<path d="M8 21c-2-2-2-4 0-6s2-4 0-6M12 21c-2-2-2-4 0-6s2-4 0-6M16 21c-2-2-2-4 0-6s2-4 0-6"/>',
    '<path d="M4 12l5 5L20 6"/>',
]


def short(s, n):
    s = re.sub(r"\s*\(.*?\)|\*[A-Z]+\*\s*", "", s).strip()
    return s if len(s) <= n else s[:n - 1] + "…"


def default_copy(info):
    items = info.get("items", [])
    cards = [{"title": short(t["name"], 12), "sub": (t.get("price") or "").replace("~", " ~ ")} for t in items[:3]]
    while len(cards) < 3:
        cards.append({"title": ["별점 " + info.get("rating", ""), "리뷰 " + info.get("reviews", "") + "개", "편하게 예약"][len(cards)], "sub": ""})
    return {
        "eyebrow": info.get("category", ""),
        "headline": [f"{info.get('name', '')}에서", "편하게 예약하고", "바로 방문하세요"], "accent": 1,
        "tags": [short(t["name"], 8) for t in items[:5]] or [info.get("category", "")],
        "intro_bold": " ".join(info.get("address", "").split()[1:3] + [info.get("name", "")]),
        "intro": f", 방문자 별점 {info.get('rating', '')} · 리뷰 {info.get('reviews', '')}개" if info.get("rating") else "",
        "cards": cards, "cta_small": "예약 · 문의", "cta": "네이버에서 예약하세요", "color": "#e8541e",
    }


def page(info, c):
    e = html.escape
    col = c.get("color", "#e8541e")
    head = "".join(f'<div class="h{" acc" if i == c.get("accent", 1) else ""}">{e(t)}</div>' for i, t in enumerate(c["headline"]))
    tags = "".join(f"<span>{e(t)}</span>" for t in c.get("tags", [])[:5])
    br = lambda s: e(s).replace("\\n", "<br>").replace("\n", "<br>")
    cards = "".join(f'<div class="card"><svg viewBox="0 0 24 24">{ICONS[i % 3]}</svg><b>{br(k["title"])}</b><p>{br(k.get("sub", ""))}</p></div>'
                    for i, k in enumerate(c["cards"][:3]))
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;font-family:'Pretendard','Malgun Gothic','Apple SD Gothic Neo',sans-serif;background:#f5f1ed;color:#1d1d1d;position:relative;overflow:hidden}}
.ring{{position:absolute;border:2px solid {col}22;border-radius:50%}}
.wrap{{position:relative;padding:64px 60px 0}}
.top{{display:flex;justify-content:space-between;align-items:flex-start}}
.eye{{color:{col};font-size:18px;font-weight:700;letter-spacing:6px;margin-top:22px}}
.logo{{background:{col};color:#fff;border-radius:14px;padding:22px 30px;font-size:30px;font-weight:900;box-shadow:0 6px 16px {col}44;max-width:330px;text-align:center;line-height:1.15}}
.bar{{width:34px;height:3px;background:{col};margin:36px 0 34px}}
.h{{font-size:58px;font-weight:900;line-height:1.3;letter-spacing:-1px}} .acc{{color:{col}}}
.tags{{margin:36px 0 30px;display:flex;flex-wrap:wrap;gap:12px}}
.tags span{{background:#fff;border:1px solid #e3ddd7;border-radius:30px;padding:9px 20px;font-size:19px;font-weight:700}}
.intro{{font-size:21px;color:#555;line-height:1.6}} .intro b{{color:#1d1d1d}}
.cards{{display:flex;gap:16px;margin-top:40px}}
.card{{flex:1;background:#fff;border-radius:16px;padding:26px 22px;min-height:190px;box-shadow:0 2px 8px #0000000d}}
.card svg{{width:30px;height:30px;fill:none;stroke:{col};stroke-width:1.8;stroke-linejoin:round;stroke-linecap:round}}
.card b{{display:block;font-size:22px;margin:14px 0 10px;line-height:1.35}} .card p{{font-size:16px;color:#888;line-height:1.5}}
.cta{{position:absolute;left:60px;right:60px;bottom:56px;background:#1c1c1c;border-radius:18px;padding:30px 34px;display:flex;justify-content:space-between;align-items:center}}
.cta small{{color:{col};font-size:17px;font-weight:700}} .cta div div{{color:#fff;font-size:30px;font-weight:800;margin-top:6px}}
.pill{{background:#fff;border-radius:40px;padding:14px 24px 14px 16px;display:flex;align-items:center;gap:12px;font-size:23px;font-weight:800}}
.pill i{{background:#03c75a;color:#fff;font-style:normal;width:34px;height:34px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:21px;font-weight:900}}
</style></head><body>
<div class="ring" style="width:620px;height:620px;right:-260px;top:-180px"></div><div class="ring" style="width:420px;height:420px;right:-160px;top:-80px"></div>
<div class="wrap"><div class="top"><div class="eye">{e(c.get("eyebrow", ""))}</div><div class="logo">{e(info["name"])}</div></div>
<div class="bar"></div>{head}<div class="tags">{tags}</div>
<div class="intro"><b>{e(c.get("intro_bold", ""))}</b>{e(c.get("intro", ""))}</div>
<div class="cards">{cards}</div></div>
<div class="cta"><div><small>{e(c.get("cta_small", "예약 · 문의"))}</small><div>{e(c.get("cta", "네이버에서 예약하세요"))}</div></div><div class="pill"><i>N</i>{e(info["name"])}</div></div>
</body></html>"""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--info", required=True); ap.add_argument("--copy"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    info = json.loads(pathlib.Path(a.info).read_text(encoding="utf-8"))
    c = default_copy(info)
    if a.copy:
        c.update(json.loads(pathlib.Path(a.copy).read_text(encoding="utf-8")))
    exe = next((x for x in CHROME if pathlib.Path(x).exists()), None)
    if not exe:
        sys.exit("STOP 크롬이 없음 (배너를 그릴 수 없음)")
    out = pathlib.Path(a.out).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        h = pathlib.Path(t) / "banner.html"; h.write_text(page(info, c), encoding="utf-8")
        flags = {"creationflags": 0x4000} if sys.platform == "win32" else {}   # 낮은 우선순위 (12-07 PC 멈춤)
        subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={t}/p", f"--window-size={W},{H}",
                        "--force-device-scale-factor=1", f"--screenshot={out}", h.as_uri()], capture_output=True, timeout=90, **flags)
    if not out.exists():
        sys.exit("STOP 배너 그림이 안 만들어짐")
    print(out)


if __name__ == "__main__":
    main()
