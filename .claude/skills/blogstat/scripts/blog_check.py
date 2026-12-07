"""블로그 점검표 — 최근 20개 글을 '인용될 만한가·한 방향인가'로 본다 (조회수 성적표와 짝).

근거: docs/90.reference/93.context/네이버 노출 기준.md (영상 5편 분석 + 2026-11-29 실측)
사용: python -X utf8 .claude/skills/blogstat/scripts/blog_check.py myblog [--limit 20] [--persona 샘플페르소나]
데이터: docs/20.working/21.scraped/{blog_id}/{blog_id}_점검표_{YYYYMMDD}.json
화면:   docs/90.reference/99.private/블로그통계/{blog_id}_점검표_{YYYYMMDD}.html
"""
import argparse
import html as H
import json
import os
import re
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "keyword", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "photocraft", "scripts"))
import report_card as R  # noqa: E402
import serp_check as C  # noqa: E402
from thumb_check import og_image  # noqa: E402

K, S = R.K, R.S
PROMO = re.compile(r"모집|신청|오픈|할인|이벤트|기수|수강")
HOWTO = re.compile(r"방법|하는 ?법|사용법|정리|가이드|팁|비교|후기|써 ?보니|해 ?보니|직접|만들")


def topics(persona):
    try:
        with open(os.path.join(K.ROOT, "config", "personas", f"{persona}.json"), encoding="utf-8") as f:
            return [w for t in json.load(f)["profile"]["topics"] for w in [t]]
    except Exception:
        return []


def build(blog_id, limit, persona):
    words = topics(persona) + ["클로드", "챗GPT", "ChatGPT", "Claude", "제미나이", "Gemini", "프롬프트", "자동화", "글쓰기", "에이전트", "포토샵", "썸네일"]
    norm = lambda s: re.sub(r"\s+", "", s).lower()
    rows = []
    for p in R.rss_posts(blog_id, limit):
        link = f"https://blog.naver.com/{blog_id}/{p['logNo']}"
        try:
            st = C.post_structure(link) or {}
        except Exception as ex:
            print(f"[경고] 글 읽기 실패 {link}: {ex}", file=sys.stderr)
            st = {}
        try:
            o = og_image(link)
            ratio = round(o.size[0] / o.size[1], 2) if o else None
        except Exception:
            ratio = None
        rows.append({**p, **st, "ratio": ratio, "exp": st.get("exp", 0), "promo": bool(PROMO.search(p["title"])),
                     "howto": bool(HOWTO.search(p["title"])),
                     "topic": [w for w in words if norm(w) in norm(p["title"])][:3]})
        time.sleep(0.2)
    return rows


def items(rows, old_top):
    n = len(rows) or 1
    med = lambda k: sorted(r.get(k) or 0 for r in rows)[len(rows) // 2] if rows else 0
    cnt = lambda f: sum(1 for r in rows if f(r))
    gaps = []
    ds = sorted(r["date"] for r in rows)
    for a, b in zip(ds, ds[1:]):
        gaps.append((datetime.strptime(b, "%Y-%m-%d") - datetime.strptime(a, "%Y-%m-%d")).days)
    recent = cnt(lambda r: (datetime.now() - datetime.strptime(r["date"], "%Y-%m-%d")).days <= 90)
    t, h, e, sq, hw = cnt(lambda r: r["topic"]), cnt(lambda r: (r.get("heads") or 0) >= 3), cnt(lambda r: r["exp"] >= 3), \
        cnt(lambda r: r["ratio"] and abs(r["ratio"] - 1) <= 0.03), cnt(lambda r: r["howto"] and not r["promo"])
    tall = cnt(lambda r: r["ratio"] and r["ratio"] < 0.8)
    tb = cnt(lambda r: r.get("tables"))
    L = lambda ok, mid: "ok" if ok else "mid" if mid else "low"
    return [
        ("주제가 한 방향인가", L(t / n >= .8, t / n >= .6), f"제목에 내 주제어가 있는 글 {t}/{n}", "제목만 보고 '무엇의 전문가인지' 보이게. 소재(영화·게임)는 본문 비유로."),
        ("검색 질문에 답하는 제목인가", L(hw / n >= .6, hw / n >= .35), f"방법·비교·후기형 제목 {hw}/{n} · 모집 {cnt(lambda r: r['promo'])}", "감상형 제목에 '무엇을 어떻게 했는지'를 넣는다."),
        ("직접 경험이 있는가", L(e / n >= .8, e / n >= .5), f"1인칭 경험 표현 3회 이상 {e}/{n}", "막힌 점·바꾼 점·결과 숫자를 한 문단 이상."),
        ("소제목으로 흐름이 보이는가", L(h / n >= .8, h / n >= .5), f"소제목 3개 이상 {h}/{n} · 가운데값 {med('heads')}", "짧은 질문형 소제목 3~6개, 바로 아래 한두 문장으로 답."),
        ("비교·정리가 있는가", L(tb / n >= .4, tb / n >= .15), f"표가 있는 글 {tb}/{n}", "비교할 것이 있을 때만 네이버 표 1개 (AI 브리핑에 인용된 글 44개 중 21개에 표)."),
        ("사진이 설명을 돕는가", L(med("photos") >= 6, med("photos") >= 4), f"사진 가운데값 {med('photos')}장", "개수보다 '왜 이 사진인지' 설명. 과정 글은 6~8장."),
        ("대표사진이 안 잘리는가", L(sq / n >= .7, sq / n >= .3), f"정사각 {sq}/{n} · 세로형(얼굴·글자 잘림 위험) {tall}/{n}", "1080 정사각 썸네일을 만들고, 편집기에서 '대표'로 지정했는지 확인."),
        ("다 읽은 사람이 갈 곳이 있는가", L(cnt(lambda r: r.get("cards") and not r["promo"]) / n >= .7, cnt(lambda r: r.get("cards") and not r["promo"]) / n >= .3),
         f"링크 카드가 있는 글 {cnt(lambda r: r.get('cards') and not r['promo'])}/{n} (모집 글 제외) · 끝에서 묻는 글 {cnt(lambda r: r.get('tail_q'))}/{n}",
         "끝에 답하기 쉬운 질문 하나와 같은 주제 내 글 카드 1~3장."),
        ("꾸준한가", L(recent >= 12, recent >= 6), f"최근 90일 {recent}개 · 평균 간격 {sum(gaps) / len(gaps):.0f}일" if gaps else f"최근 90일 {recent}개", "매일 여러 개가 아니라 주 1~2개를 끊기지 않게."),
        ("오래된 효자 글을 손보는가", L(not old_top, len(old_top) <= 2), f"1년 넘은 효자 글 {len(old_top)}개", "바뀐 버전·화면만 갱신하고 새 글로 이어지는 링크를 넣는다."),
    ]


def render(blog_id, rows, its, old_top, out):
    e = H.escape
    name = {"ok": ("잘됨", "p-now"), "mid": ("보통", "p-later"), "low": ("약함", "p-skip")}
    tr = "".join(f'<tr><td><span class="pill {name[l][1]}">{name[l][0]}</span></td><td><b>{e(t)}</b><div class="muted small">{e(v)}</div></td><td>{e(d)}</td></tr>' for t, l, v, d in its)
    pr = "".join(f'<tr><td class="num">{r["date"][5:]}</td><td><a href="{e(r["link"])}" target="_blank" rel="noopener">{e(r["title"])}</a></td>'
                 f'<td>{e(", ".join(r["topic"]) or "-")}</td><td class="num">{r.get("chars", "-")}</td><td class="num">{r.get("photos", "-")}</td>'
                 f'<td class="num">{r.get("heads", "-")}</td><td class="num">{r.get("tables", "-")}</td><td class="num">{r["ratio"] or "-"}</td></tr>' for r in rows)
    ot = "".join(f'<li>{e(p["title"])} <span class="muted">({e(p["createDate"][:10])} · 조회 {p["cv"]})</span></li>' for p in old_top) or "<li>없음</li>"
    bad = sum(1 for x in its if x[1] == "low")
    page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(blog_id)} 점검표</title><style>{S.CSS}.small{{font-size:13px}}</style></head><body><div class="wrap">
<header><div class="eyebrow">NaverBlogBuilder · 블로그 점검표 · {datetime.now():%Y-%m-%d %H:%M}</div><h1>{e(blog_id)} 점검표</h1>
<div class="muted">최근 글 {len(rows)}개 · 약함 {bad}개 {"— 3개 이상이면 운영 방향부터 다시 잡는 편이 좋습니다" if bad >= 3 else ""}</div></header>
<section class="panel"><h2>점검 {len(its)}가지</h2><div class="tablebox"><table><thead><tr><th>상태</th><th>항목</th><th>고칠 방향</th></tr></thead><tbody>{tr}</tbody></table></div></section>
<section class="panel"><h2>손볼 만한 오래된 효자 글</h2><ul class="reasons">{ot}</ul></section>
<section class="panel"><h2>글별</h2><div class="tablebox"><table><thead><tr><th>날짜</th><th>글</th><th>주제어</th><th>글자</th><th>사진</th><th>소제목</th><th>표</th><th>대표사진 가로/세로</th></tr></thead><tbody>{pr}</tbody></table></div>
<p class="note">소제목 = 인용구·소제목·굵은 한 줄 · 대표사진 = og:image 비율(1.0 정사각, 0.8 미만 세로형) · 공개 화면 기준(비공식). 주제어는 제목 글자 맞춤이라 놓칠 수 있습니다.</p></section></div></body></html>"""
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("blog_id")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--persona", default="샘플페르소나")
    a = ap.parse_args()
    rows = build(a.blog_id, a.limit, a.persona)
    st = R.load_stat(a.blog_id)
    old = []
    for p in (R._rows(st["data"]["rank_views"].get("rankCv"))[:10] if st else []):
        try:
            if (datetime.now() - datetime.strptime(p["createDate"][:10], "%Y.%m.%d")).days > 365:
                old.append({"title": p["title"], "createDate": p["createDate"], "cv": p["cv"], "uri": p["uri"]})
        except ValueError:
            pass
    its = items(rows, old)
    day = f"{datetime.now():%Y%m%d}"
    data = os.path.join(K.ROOT, "docs", "20.working", "21.scraped", a.blog_id, f"{a.blog_id}_점검표_{day}.json")
    with open(data, "w", encoding="utf-8") as f:
        json.dump({"blog_id": a.blog_id, "date": day, "items": its, "posts": rows, "old_top": old}, f, ensure_ascii=False, indent=1)
    out = os.path.join(K.ROOT, "docs", "90.reference", "99.private", "블로그통계", f"{a.blog_id}_점검표_{day}.html")
    render(a.blog_id, rows, its, old, out)
    for t, l, v, d in its:
        print(f"[{ {'ok': '잘됨', 'mid': '보통', 'low': '약함'}[l] }] {t}: {v}")
    print("화면:", os.path.relpath(out, K.ROOT))


if __name__ == "__main__":
    main()
