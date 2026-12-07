"""글 발행 전 점검 — 제목·첫 문장·구조·경험·사진을 기계로 잴 수 있는 것만 본다 (판단은 LLM/사람).

기준 문서: docs/90.reference/93.context/네이버 노출 기준.md
사용:
    python -X utf8 .claude/skills/write/scripts/post_check.py "<글.md>" [--keyword 키워드] [--titles "상위 제목1|상위 제목2"]
결과: 통과 / 확인(고칠지 판단) / 고침(규칙 위반). 고침이 있으면 종료 코드 1.
"""
import argparse
import difflib
import re
import sys
from pathlib import Path

BANNED = {
    "당신": r"당신", "인사말 시작": r"^안녕하세요", "AI 상투 서두": r"결론부터 말씀|오늘은 .{0,30}알아보(겠|도록)",
    "정형 마무리": r"마무리하며|정리하면|오늘 딱 하나만", "공포 압박": r"안 하면 손해|뒤처지|뒤처진|모르면 손해|후회합니다|놓치면 안",
    "볼드·마크다운": r"\*\*|^#{1,6} |^[-*+] |^\d+\. ",
}
CLICKBAIT = r"충격|경악|논란|소름|미친|역대급|반전|폭로"
SUMMARY_END = r"(총정리|정리|현황|요약)\s*$"
EXP = r"제가|저는|저도|직접|해 ?봤|써 ?봤|만들어 ?봤|해 ?보니|써 ?보니|겪|막혔|막힌"
VAGUE = r"^(여러분|이건|이것은|요즘|최근|혹시)[ ,]"


def persona():
    """활성 페르소나 (이름, 쓰지 않는 것 목록 글)"""
    import json
    root = Path(__file__).resolve().parents[4]
    try:
        name = json.loads((root / "docs/20.working/22.state/.active_persona.json").read_text(encoding="utf-8-sig"))["active"]
        st = json.loads((root / f"config/personas/{name}.json").read_text(encoding="utf-8-sig")).get("style", {})
        return name, " ".join(st.get("avoid") or []) + " " + (st.get("reader_address") or "") + (" 인사말" if st.get("opening") == "" else "")
    except (OSError, ValueError, KeyError):
        return None, ""


def own_similarity(title):
    """내가 발행한 글 제목과 가장 비슷한 것 (자기 자신은 뺌). 재지 못하면 None"""
    import os
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "keyword" / "scripts"))
    here = os.getcwd()
    try:
        import title_sim
        name, _ = persona()
        for m in title_sim.closest(title, name, 3) if name and title else []:
            if title_sim.norm(m["title"]) != title_sim.norm(title):
                return m["ratio"], title_sim.grade(m["ratio"]), m["title"], m["date"]
    except (Exception, SystemExit) as ex:
        print(f"[경고] 내 글 유사를 재지 못함: {ex}", file=sys.stderr)
    finally:
        os.chdir(here)
    return None


def load(md):
    t = Path(md).read_text(encoding="utf-8").replace("\r\n", "\n")
    fm = dict(re.findall(r'^(\w+):\s*"?(.*?)"?\s*$', t.split("---")[1], re.M)) if t.startswith("---") else {}
    m = re.search(r"^## 본문\s*\n(.*?)(?=^---\s*$|^## 추천 제목)", t, re.M | re.S)
    body = (m.group(1) if m else t).strip()
    return fm.get("title", ""), fm.get("keyword", ""), body


def check(title, kw, body, rivals=()):
    out = []
    add = lambda lv, what, msg: out.append((lv, what, msg))
    norm = lambda s: re.sub(r"\s+", "", s).lower()
    lines = [x.strip() for x in body.split("\n") if x.strip()]
    imgs = [i for i, x in enumerate(lines) if x.startswith("[[IMG")]
    paras = [x for x in lines if not x.startswith("[[IMG")]
    text = "\n".join(paras)
    chars = len(re.sub(r"\s+", "", text))

    # 제목
    if kw:
        pos = norm(title).find(norm(kw))
        if pos < 0:
            words = [w for w in kw.split() if norm(w) not in norm(title)]
            lv = "통과" if not words else "확인" if len(words) < len(kw.split()) else "고침"
            add(lv, "제목 키워드", "낱말이 모두 들어 있음" if not words else f"빠진 낱말: {', '.join(words)}")
        else:
            add("통과" if pos <= 12 else "확인", "제목 키워드", f"앞에서 {pos + 1}번째 글자에 있음")
    add("통과" if 15 <= len(title) <= 40 else "확인", "제목 길이", f"{len(title)}자 (15~40자 권장, 모바일은 뒤가 잘림)")
    if re.search(CLICKBAIT, title):
        add("고침", "제목 낚시말", re.search(CLICKBAIT, title).group(0))
    if re.search(SUMMARY_END, title):
        add("확인", "제목 끝", "요약 낱말로 끝남 — 누를 이유(결과·숫자·뒤집은 전제)로 끝낼 수 있는지")
    # 제목의 약속을 앞 20% 안에서 갚는가 (키워드가 아닌 제목 낱말·숫자로 봄)
    kwn = norm(kw or "")
    promise = [w for w in dict.fromkeys(re.findall(r"\d[\d,.]*|[가-힣A-Za-z]{2,}", title)) if norm(w) not in kwn and not re.fullmatch(r"찾다가|후기|방법|정리|이유|만들어|해|본|보니|직접|제가|모집", w)][:8]
    cut, acc = [], 0
    for x in paras:
        cut.append(x)
        acc += len(re.sub(r"\s+", "", x))
        if acc >= chars * 0.2:
            break
    front = norm(" ".join(cut))
    stem = lambda w: norm(w)[:2] if len(w) > 2 and not w[0].isdigit() else norm(w)
    miss = [w for w in promise if stem(w) not in front]
    add("통과" if not miss or len(miss) < len(promise) / 2 else "확인", "제목 갚기", f"앞 20%에 없는 제목 낱말: {', '.join(miss) or '없음'} → 제목이 궁금하게 만든 답이 앞에 있는지 사람이 확인")
    for r in rivals:
        sim = difflib.SequenceMatcher(None, norm(title), norm(r)).ratio()
        if sim >= 0.6:
            add("확인", "제목 유사", f"{sim:.0%} — 상위 글 「{r[:30]}」과 비슷함")

    # 첫 문장 4가지 (지연·혼란·남의 얘기·무관심)
    first = re.split(r"(?<=[.!?])\s", paras[0])[0] if paras else ""
    f2 = " ".join(re.split(r"(?<=[.!?])\s", paras[0])[:2]) if paras else ""
    topic = [w for w in re.findall(r"[가-힣A-Za-z0-9]{2,}", kw or title) if len(w) >= 2]
    hit = [w for w in topic if norm(w) in norm(f2)]
    add("통과" if hit and not re.search(VAGUE, first) else "확인", "첫 문장 ① 지연", f"주제어 {hit or '없음'} — 첫 두 문장 안에 무슨 글인지 나와야 함")
    nums = re.findall(r"\d[\d,.]*", first)
    add("통과" if len(nums) <= 2 and len(first) <= 70 else "확인", "첫 문장 ② 혼란", f"{len(first)}자 · 숫자 {len(nums)}개 (70자·2개까지)")
    add("확인", "첫 문장 ③④", f"「{first[:60]}」 → 읽는 사람의 고민인가 / 이미 믿는 것과의 차이가 있는가 (사람이 판단)")

    if re.search(r"^(최근|요즘).{0,40}(화제|뜨겁|인기|관심)", first):
        add("확인", "첫 문장 화제 소개", "「최근 ~가 화제」로 시작 — 상황·답·더 읽을 이유로")
    if re.search(r"(^|\s)#[가-힣A-Za-z]", text):
        add("고침", "본문 해시태그", "본문에 두지 않고 발행 창 태그 칸에만")

    # 규칙
    _, avoid = persona()
    for name, rx in BANNED.items():
        if name in ("당신", "인사말 시작") and name[:2] not in avoid:  # 페르소나가 금한 것만
            continue
        m = re.search(rx, text, re.M)
        if m:
            add("고침", name, f"「{m.group(0)}」")

    # 구조: 소제목(짧은 한 줄) · 문단 길이 · 앞부분 답
    heads = [x for i, x in enumerate(paras) if 4 <= len(x) <= 28 and not re.search(r"[.!]$", x)]
    add("통과" if len(heads) >= 3 else "확인", "소제목", f"{len(heads)}개 {heads[:6]} — 소제목만 읽어도 흐름이 보여야 함 (3개 이상)")
    long_ = [x for x in paras if len(x) > 260]
    add("통과" if not long_ else "확인", "긴 문단", f"260자 넘는 문단 {len(long_)}개")
    add("통과" if 1200 <= chars <= 3000 else "확인", "분량", f"공백 제외 {chars:,}자 (참고 1,200~3,000, 채우기용으로 늘리지 않음)")

    # 글 덩어리 (사진·소제목 사이에 이어지는 글)
    run, runs = 0, []
    for x in lines:
        if x.startswith("[[") or x in heads:
            runs.append(run)
            run = 0
        else:
            run += len(re.sub(r"\s+", "", x))
    runs.append(run)
    big = [r for r in runs if r > 250]
    add("통과" if not big else "확인", "글 덩어리", f"가장 긴 덩어리 {max(runs)}자 · 250자 넘는 곳 {len(big)}개 (150자 안팎에서 사진·소제목으로 끊기)")

    # 첫머리: 내 숫자·증거 사진
    head3 = " ".join(paras[:3])
    early = any(i <= 4 for i in imgs[1:2]) or any(0 < i <= 4 for i in imgs)
    add("통과" if re.search(r"\d", head3) and early else "확인", "첫머리", f"첫 세 문단에 내 숫자 {'있음' if re.search(chr(92) + 'd', head3) else '없음'} · 초반 증거 사진 {'있음' if early else '없음'}")

    # 경험
    exp = [x for x in paras if re.search(EXP, x)]
    share = sum(len(x) for x in exp) / max(1, sum(len(x) for x in paras))
    add("통과" if share >= 0.3 else "고침", "경험 비중", f"경험 문장이 든 문단 {share:.0%} (30% 이상)")

    # 정보 문단이 이어지는가 (소제목 제외, 경험·질문이 없는 문단)
    plain = worst = 0
    for x in paras:
        if x in heads:
            continue
        plain = 0 if re.search(EXP + r"|저한테|제 |솔직히|\?", x) else plain + 1
        worst = max(worst, plain)
    add("통과" if worst <= 2 else "확인", "정보 문단 이어짐", f"내 반응 없이 이어진 문단 최대 {worst}개 (2개 뒤에는 반응·해석·질문)")

    # 사진
    add("통과" if len(imgs) >= 6 else "확인", "사진 수", f"{len(imgs)}장 (내 글 평균 4장대 → 설명에 필요한 만큼 6~8장)")
    bare = [lines[i] for i in imgs if not ((i + 1 < len(lines) and not lines[i + 1].startswith("[[IMG")) or (i > 0 and not lines[i - 1].startswith("[[IMG")))]
    add("통과" if not bare else "확인", "사진 설명", f"앞뒤에 설명 글이 없는 사진 {len(bare)}장")

    # 내 글로 이어지기
    tail = " ".join(lines[-6:])
    nq = sum(bool(re.search(r"(\?|까요|나요|신가요)[.]?$", x)) for x in lines[-6:])
    add("통과" if nq == 1 else "확인", "끝 질문", f"끝 6줄의 질문 {nq}개 (한 줄로 답할 수 있는 질문 하나)")
    add("통과" if re.search(r"blog\.naver\.com|\[\[LINK|지난 글|이전 글|앞 글", tail) else "확인", "이어 줄 글", "끝에 같은 주제 내 글 카드 1~3장(주소만 한 줄)이 있는가")

    # 키워드 과다
    if kw:
        n = norm(text).count(norm(kw))
        dens = n * len(norm(kw)) / max(1, chars)
        gone = [w for w in kw.split() if norm(w) not in norm(text)]
        if n == 0 and not gone:
            add("확인", "키워드 사용", "붙여 쓴 것은 0회, 낱말은 모두 있음 (한 번쯤 그대로 쓸 수 있는지)")
        else:
            add("고침" if n == 0 else "확인" if dens > 0.04 else "통과", "키워드 사용", f"{n}회 (글자의 {dens:.1%}, 4% 넘으면 억지)" + (f" · 없는 낱말 {', '.join(gone)}" if gone else ""))
    return out


def run(md, keyword="", title="", titles=""):
    """점검하고 출력. 고침 수를 돌려준다. write · write-photo · buildpost · blog-writer · autopost 가 모두 이것을 쓴다"""
    t, kw, body = load(md)
    title, kw = title or t, keyword or kw
    res = check(title, kw, body, [x for x in titles.split("|") if x.strip()])
    import ai_words
    raw = Path(md).read_text(encoding="utf-8")
    m = re.search(r"^## 작성자 원본\s*\n(.*?)(?=^## |\Z)", raw, re.M | re.S)
    own = m.group(1) if m else ""
    for w in ai_words.find(title, True, own):
        res.append(("확인", "AI 말(제목)", w + " — 작성자가 정한 제목이면 그대로"))
    for w in ai_words.find(body, False, own):
        res.append(("고침", "AI 말(본문)", w))
    sim = own_similarity(title)
    if sim:
        res.append(({"높음": "고침", "주의": "확인", "낮음": "통과"}[sim[1]], "내 글 유사", f"{sim[0]}% {sim[1]} — {sim[3]} 「{sim[2][:40]}」"))
    else:
        res.append(("확인", "내 글 유사", "재지 못함"))
    for lv in ("고침", "확인", "통과"):
        for x in (r for r in res if r[0] == lv):
            print(f"[{lv}] {x[1]}: {x[2]}")
    import pick_check  # 키워드 화면에서 고른 것이 반영됐는지
    pk, rows = pick_check.check(Path(md))
    if pk:
        print()
        res += [("고침", f"고른 {kind}", f"{w} — {msg}") for lv, kind, w, msg in rows if lv == "빠짐"]
        pick_check.show(rows, "글 파일")
    bad = sum(r[0] == "고침" for r in res)
    print(f"\n고침 {bad} · 확인 {sum(r[0] == '확인' for r in res)} · 통과 {sum(r[0] == '통과' for r in res)}")
    return bad


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("--keyword")
    ap.add_argument("--title")
    ap.add_argument("--titles", default="", help="상위 글 제목들 (| 로 구분)")
    a = ap.parse_args()
    sys.exit(1 if run(a.md, a.keyword, a.title, a.titles) else 0)


if __name__ == "__main__":
    main()
