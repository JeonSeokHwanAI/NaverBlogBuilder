"""사용자가 키워드 화면에서 고른 것(제목·검색어·소제목 재료)이 글에 반영됐는지 점검한다.

  save                         read_picks.ps1 결과(.keyword_pick.json)를 키워드별로 보관 → 22.state/picks/{키워드}.json
  attach <글.md>               보관한 것을 글 파일의 「## 고른 것」 구역에 적는다 (기준은 이 구역)
  check <글.md>                본문 초안 점검
  check <글.md> --editor       네이버 작성창에 실제로 들어간 글 점검 (read_editor.ps1 로 새로 읽음) ← 발행해도 되는지 판단하는 점검

결과: 반영 / 확인(뜻을 사람이 봐야 함) / 못 넣음(까닭 적힘) / 빠짐. 빠짐이 하나라도 있으면 종료 코드 1.
「## 고른 것」에 `- 넣지 않음: 낱말 — 까닭` 을 적으면 못 넣음으로 본다 (작성자에게 알리고 동의를 받은 것만 적는다).
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
STATE = ROOT / "docs" / "20.working" / "22.state"
PICK, KEEP = STATE / ".keyword_pick.json", STATE / "picks"
EDITOR = STATE / ".typing" / "editor_read.md"
SEC = "## 고른 것"
JOSA = ("은 는 이 가 을 를 에 의 도 만 로 과 와 나 랑 요 들 이나 이랑 에서 에게 으로 까지 부터 처럼 보다 하고 이라 이란 라는 이라는 라고 이라고 에도 에는 에만 에서는 에서도 로는 로도 으로는 "
        "으로도 과는 와는 이고 이며 이다 입니다 이에요 예요 였습니다 이었습니다 인데 인지 들이 들을 들은 들도 들과 별 별로 마다 조차 밖에 뿐 째 안 안에 속 속에 하는 하기 하면 해서 하고 할 한 했습니다 합니다 했는데 하니 하려면 하지 된 되는 됩니다").split()
norm = lambda s: re.sub(r"\s+", "", s or "").lower()
bare = lambda t: re.sub(r"\s*\((실제 사례로 작성)\)\s*$", "", t or "").strip()
safe = lambda s: re.sub(r'[\\/:*?"<>|\s]+', "_", s).strip("_")


def save():
    d = json.loads(PICK.read_text(encoding="utf-8-sig"))
    if not d.get("title"):
        sys.exit("제목을 고르지 않았습니다")
    KEEP.mkdir(parents=True, exist_ok=True)
    f = KEEP / f"{safe(d['keyword'])}.json"
    d = {"keyword": d["keyword"], "title": bare(d["title"]), "words": list(dict.fromkeys(d.get("words") or [])),
         "angles": list(dict.fromkeys(d.get("angles") or [])), "read_at": d.get("read_at")}
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"보관: {f.relative_to(ROOT)}\n  제목: {d['title']}\n  검색어 {len(d['words'])}개: {', '.join(d['words']) or '없음'}\n  소제목 재료 {len(d['angles'])}개: {', '.join(d['angles']) or '없음'}")


def section(d):
    li = lambda xs: "\n".join(f"- [ ] {x}" for x in xs) or "- (고르지 않음)"
    return (f"{SEC}\n\n> 키워드 화면에서 작성자가 고른 것. 글에 반영됐는지 `pick_check.py`가 이 목록으로 점검한다. (네이버에 올리지 않음)\n> 읽은 때: {d.get('read_at')}\n\n"
            f"**키워드:** {d['keyword']}\n\n**제목:** {d['title']}\n\n**검색어:**\n{li(d['words'])}\n\n**소제목 재료:**\n{li(d['angles'])}\n\n**넣지 않은 것:**\n\n---\n\n")


def attach(md):
    t = md.read_text(encoding="utf-8").replace("\r\n", "\n")
    kw = (re.search(r'^keyword:\s*"?(.*?)"?\s*$', t, re.M) or [None, ""])[1]
    f = KEEP / f"{safe(kw)}.json"
    if not f.exists():
        print(f"보관한 선택이 없습니다 ({kw or '키워드 없음'})")
        return
    if SEC in t:
        print("이미 「고른 것」 구역이 있습니다 — 그대로 둡니다")
        return
    d = json.loads(f.read_text(encoding="utf-8"))
    i = t.find("## 리서치")
    i = i if i >= 0 else t.index("## 본문")
    md.write_text(t[:i] + section(d) + t[i:], encoding="utf-8")
    print(f"기록: {md.name} ← 제목·검색어 {len(d['words'])}·소제목 재료 {len(d['angles'])}")


def picks(t):
    m = re.search(rf"^{SEC}\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not m:
        return None
    s = m.group(1)
    one = lambda k: (re.search(rf"^\*\*{k}:\*\*\s*(.+)$", s, re.M) or [None, ""])[1].strip()

    def many(k):
        b = re.search(rf"^\*\*{k}:\*\*\s*\n(.*?)(?=^\*\*|^---|\Z)", s, re.M | re.S)
        return [x.strip() for x in re.findall(r"^- \[.\] (.+)$", b.group(1), re.M)] if b else []
    skip = {norm(a): b.strip() for a, b in re.findall(r"^- 넣지 않음:\s*(.+?)\s*[—-]\s*(.+)$", s, re.M)}
    return {"keyword": one("키워드"), "title": one("제목"), "words": many("검색어"), "angles": many("소제목 재료"), "skip": skip}


def lines_of(body):
    return [x.strip() for x in body.split("\n") if x.strip() and not re.match(r"\[\[|\[이미지|---$", x.strip())]


def is_head(x):
    return 4 <= len(x) <= 30 and not re.search(r"[.!]$", x)


def find(word, lines):
    """[(문장, 정확히 쓰였나, 소제목인가)] — 띄어쓰기는 무시, 더 긴 다른 낱말 속에 든 것은 정확하지 않음으로"""
    out = []
    pat = r"\s*".join(re.escape(c) for c in re.sub(r"\s+", "", word))
    for ln in lines:
        for s in re.split(r"(?<=[.!?])\s+", ln):
            for m in re.finditer(pat, s, re.I):
                after = re.match(r"[가-힣A-Za-z0-9]*", s[m.end():]).group(0)
                before = re.search(r"[가-힣A-Za-z0-9]*$", s[:m.start()]).group(0)
                out.append((s, (not after or after in JOSA) and not before, is_head(ln)))
    return out


def check(md, editor=False):
    t = md.read_text(encoding="utf-8").replace("\r\n", "\n")
    p = picks(t)
    if not p:
        return None, []
    if editor:
        e = EDITOR.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        title = (re.search(r"^# 제목\n(.*)$", e, re.M) or [None, ""])[1].strip()
        body = e.split("# 본문", 1)[1] if "# 본문" in e else ""
    else:
        title = (re.search(r'^title:\s*"?(.*?)"?\s*$', t, re.M) or [None, ""])[1]
        m = re.search(r"^## 본문\s*\n(.*?)(?=^## )", t, re.M | re.S)
        body = m.group(1) if m else ""
    lines, rows = lines_of(body), []
    if not lines:
        rows.append(("빠짐", "본문", "본문", "본문을 읽지 못함"))
    same = norm(title) == norm(p["title"])
    rows.append(("반영" if same else "확인", "제목", p["title"], "고른 제목 그대로" if same else f"지금 제목: {title or '(비어 있음)'}"))
    if not title:
        rows[-1] = ("빠짐", "제목", p["title"], "제목이 비어 있음")
    for kind, xs in (("키워드", [p["keyword"]]), ("검색어", p["words"]), ("소제목 재료", p["angles"])):
        for w in xs:
            hit = find(w, lines)
            good = [h for h in hit if h[1]]
            if norm(w) in p["skip"] and not good:
                rows.append(("못 넣음", kind, w, p["skip"][norm(w)]))
            elif good:
                hd = sum(h[2] for h in good)
                rows.append(("반영", kind, w, f"{len(good)}회{f' (소제목 {hd})' if hd else ''} 「{good[0][0][:60]}」"))
            elif hit:
                rows.append(("확인", kind, w, f"다른 낱말 속에만 있음 「{hit[0][0][:60]}」"))
            else:
                parts = [x for x in w.split() if len(x) >= 2]
                part = [x for x in parts if any(h[1] for h in find(x, lines))]
                if kind != "검색어" and len(parts) > 1 and len(part) == len(parts):
                    rows.append(("확인", kind, w, "낱말은 다 있으나 떨어져 있음"))
                else:
                    rows.append(("빠짐", kind, w, f"본문에 없음{' (있는 낱말: ' + ', '.join(part) + ')' if part else ''}"))
    return p, rows


def show(rows, where):
    n = lambda k: sum(r[0] == k for r in rows)
    print(f"## 고른 것 점검 ({where}) — 반영 {n('반영')} · 확인 {n('확인')} · 못 넣음 {n('못 넣음')} · 빠짐 {n('빠짐')}")
    print("| 결과 | 종류 | 고른 것 | 글에서 |\n|---|---|---|---|")
    for lv in ("빠짐", "확인", "못 넣음", "반영"):
        for r in rows:
            if r[0] == lv:
                print("| " + " | ".join(x.replace("|", "/") for x in r) + " |")
    print("→ 발행 확인: " + ("안 됨 — 빠진 것을 넣거나, 못 넣는 까닭을 작성자에게 알린 뒤 다시 점검" if n("빠짐") else
                          f"확인할 것 {n('확인')}개를 작성자가 본 뒤" if n("확인") else f"넣지 않은 {n('못 넣음')}개의 까닭을 작성자가 본 뒤" if n("못 넣음") else "고른 것이 모두 반영됨"))
    return n("빠짐")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["save", "attach", "check"])
    ap.add_argument("md", nargs="?")
    ap.add_argument("--editor", action="store_true")
    a = ap.parse_args()
    if a.cmd == "save":
        return save()
    md = Path(a.md)
    if a.cmd == "attach":
        return attach(md)
    if a.editor:
        before = EDITOR.stat().st_mtime if EDITOR.exists() else 0
        r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(Path(__file__).with_name("read_editor.ps1"))],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode or not EDITOR.exists() or EDITOR.stat().st_mtime <= before:
            sys.exit("작성창을 읽지 못했습니다 — 글쓰기 탭을 앞에 두고 다시. 점검하지 못했으니 발행해도 된다고 말하지 않는다. " + r.stdout.strip()[:120])
    p, rows = check(md, a.editor)
    if p is None:
        print("고른 것 기록이 없는 글입니다 (키워드 화면에서 고르지 않음)")
        return
    if show(rows, "네이버 작성창" if a.editor else "글 파일"):
        sys.exit(1)
    if a.editor:
        t = md.read_text(encoding="utf-8")
        line = f'picks_checked: "{datetime.now():%Y-%m-%d %H:%M} 작성창"'
        t = re.sub(r"^picks_checked:.*$", line, t, flags=re.M) if re.search(r"^picks_checked:", t, re.M) else t.replace("\n---", f"\n{line}\n---", 1)
        md.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    main()
