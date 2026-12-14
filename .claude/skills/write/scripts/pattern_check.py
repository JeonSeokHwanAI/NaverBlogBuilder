"""쓴 글이 앞 화와 같은 꼴인지·놓친 것은 없는지 검수 (12-11 작성자 「글 쓰기전에 json 부터 확인하고
글을 쓰고 나서 앞화하고 패턴이 같은지 놓친건 없는지 검수하는게 정상아니니?」).

  py -3 -X utf8 .claude/skills/write/scripts/pattern_check.py "<글.md>" [--prev "<앞 화.md>"]

기준 = 활성 페르소나 JSON 의 skeleton·patterns·style.avoid. --prev 를 안 주면 같은 폴더에서
같은 시리즈(제목 끝 「| … N화」)의 바로 앞 화를 찾는다. 결과: 통과 / 확인 (확인이 0 이 될 때까지 고친다).
"""
import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
STATE = ROOT / "docs/20.working/22.state/.active_persona.json"


def body(md):
    s = md.read_text(encoding="utf-8")
    b = s.split("## 본문", 1)[1].split("\n---\n", 1)[0].strip("\n").split("\n")
    return s, b


def shape(lines):
    paras = [x for x in lines if x.strip()]
    heads = [x[2:] for x in paras if x.startswith("@ ")]
    imgs = [x for x in paras if x.startswith("[[IMG")]
    gifs = [x for x in imgs if ".gif" in x]
    txt = [x for x in paras if not x.startswith("[[") and not x.startswith("@ ")]
    return paras, heads, imgs, gifs, txt


def ep_no(s):
    m = re.search(r"솔플\s*(\d+)화", s.split("\n", 12)[1] if False else s[:600])
    return int(m[1]) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("--prev")
    a = ap.parse_args()
    md = pathlib.Path(a.md)
    s, lines = body(md)
    act = json.loads(STATE.read_text(encoding="utf-8"))["active"]
    p = json.loads((ROOT / "config/personas" / f"{act}.json").read_text(encoding="utf-8"))
    res = []
    add = lambda ok, what, why="": res.append(("통과" if ok else "확인", what, why))

    paras, heads, imgs, gifs, txt = shape(lines)
    # 1 첫 문단
    first = txt[0] if txt else ""
    add(first.startswith("지난 화 끝에"), "첫 문단 「지난 화 끝에 ~ 했잖아」", first[:50])
    add("이번 상대야" in first or "이번 화 상대" in first, "첫 문단 「몬스터헌터 와일즈 ○○, 이번 상대야」")
    # 5 다음 상대
    add(bool(heads) and heads[-1].startswith("다음 상대,"), "마지막 소제목 「다음 상대, ○○」", heads[-1] if heads else "")
    # 6 끝 링크: 참, … 들러 봐. / 빈 줄 / 이름 / LINK
    li = [k for k, x in enumerate(lines) if x.startswith("[[LINK:")]
    if li:
        k = li[-1]
        ok = k >= 3 and lines[k - 1].strip() and not lines[k - 2].strip() and "들러 봐" in lines[k - 3] and lines[k - 3].startswith("참,")
        add(ok, "끝 링크 「참, … 들러 봐.」→ 빈 줄 → 링크 이름 → 카드", " | ".join(x[:20] for x in lines[max(0, k - 3):k + 1]))
    else:
        add(False, "끝 링크 카드 없음", "앞 화 링크 한 장")
    # 분량
    add(5 <= len(heads) <= 7, f"소제목 {len(heads)}개 (5~7)")
    add(13 <= len(imgs) - len(gifs) + 1 <= 21, f"사진 {len(imgs) - len(gifs)}장 (썸네일 포함, 13~20)")
    add(5 <= len(gifs) <= 10, f"움짤 {len(gifs)}개 (5~10)")
    # 금지 말
    text = "\n".join(txt)
    bad = {
        r"처음 해 봤|처음 해봤": "부캐 — 「처음 해 봤어」 금지 (「때도 써먹었어」)",
        r"풀세트 그대로|갈아입지 않|안 갈아입": "방어구는 만든 것만",
        r"\d+분 \d+초": "숫자는 대충 (「거의 20분」)",
        r"물보라": "하얗게 튀는 것 = 류누",
        r"하늘의 왕자|이쑤시개|처음부터 이거였어|진짜로\.": "지어 붙인 꾸밈말",
    }
    for rx, why in bad.items():
        hit = re.findall(rf"[^.?!]*(?:{rx})[^.?!]*[.?!]?", text)
        add(not hit, f"금지 말: {why}", " / ".join(h.strip()[:40] for h in hit[:3]))
    # 앞 화와 나란히
    prev = pathlib.Path(a.prev) if a.prev else None
    n = ep_no(s)
    if not prev and n:
        for f in md.parent.glob("*.md"):
            t = f.read_text(encoding="utf-8")[:600]
            if ep_no(t) == n - 1:
                prev = f
                break
    if prev:
        _, pl = body(prev)
        _, ph, pi, pg, pt = shape(pl)
        print(f"앞 화: {prev.name[:60]}")
        print(f"  소제목  앞 {len(ph)} / 이번 {len(heads)}  | 사진 앞 {len(pi) - len(pg)} / 이번 {len(imgs) - len(gifs)}  | 움짤 앞 {len(pg)} / 이번 {len(gifs)}  | 문단 앞 {len(pt)} / 이번 {len(txt)}")
        print("  앞 화 소제목: " + " / ".join(ph))
        print("  이번 소제목:  " + " / ".join(heads))
        pe = [x for x in pt][-3:]
        print("  앞 화 끝: " + " | ".join(x[:40] for x in pe))
    else:
        print("앞 화: 못 찾음 (--prev 로 주기)")
    print()
    for r in res:
        print(f"[{r[0]}] {r[1]}" + (f"  — {r[2]}" if r[2] else ""))
    n_bad = sum(1 for r in res if r[0] == "확인")
    print(f"\n확인 {n_bad}개" + (" — 고친 뒤 다시 돌린다" if n_bad else " — 앞 화와 같은 꼴"))
    print("※ 스크립트가 못 보는 것 (눈으로): 사실만 적고 끝난 문장에 반응 한마디 · 맞았다/떨어뜨렸다는 화면 확인 · 작성자 말 그대로 옮기지 않기")


if __name__ == "__main__":
    main()
