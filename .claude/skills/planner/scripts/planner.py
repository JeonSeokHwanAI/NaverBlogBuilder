# -*- coding: utf-8 -*-
"""블로그 플래너 — 페르소나마다 주간 한 쪽 (프랭클린 방식 + 블로그 콘텐츠 캘린더)

본부(Automation_hub) 플래너 양식(A·B·C 순위, ☐●✓→×ⓖ, ⟲n 넘김, md 원본 → 보기.html)을 블로그용으로.
- 주간 (12-07 작성자 「일일말고 주간으로」)
- 페르소나마다 따로, 섞지 않음 (12-07 작성자 「페르소나 별로 플래너가 다르게… 두개를 섞는건 아닌거 같아」)
  홈판 수집·대화창·커밋 점검은 페르소나와 상관없어 보기 맨 위 「공통」 띠에만.
웹에서 가져온 것 (2026-12-07 조사, 방식만):
  - 글 파이프라인: 글 한 편 = 한 줄, 단계(글감→키워드→초안→이미지→임시저장→예약→발행) — Teamwork·Taskade·Trello 편집 캘린더
  - 글감 은행은 계획과 따로 — DEV 「Editorial Calendar System」
  - 주간 발행 목표 대비 실제 · 주말 돌아보기 — 블로그 플래너 템플릿들

데이터 (md 가 원본 — 표는 손으로 고치지 않고 명령으로)
  docs/30.output/플래너/{페르소나}/YYYY-Www.md       주간 쪽
  docs/30.output/플래너/{페르소나}/반복일정.md       요일마다 되풀이 (🔁)
  docs/30.output/플래너/{페르소나}/다가오는일정.md   아직 쪽이 없는 주 일정
보기
  docs/30.output/플래너/보기.html   페르소나 고르기 → A 이번 주 · B 글 파이프라인 · C 연재판 · 맨 위 공통 점검 + ⚙ 색상

명령 (--p 페르소나 · 없으면 활성 페르소나)
  new  [YYYY-MM-DD]
  goal <발행 목표 수> [이번 주 큰 일]
  add  <구분> <순위|-> <할 일> [메모] [--day MM-DD]
  set  <할 일 일부> <☐|●|✓|→|×|ⓖ>
  post <글 일부 또는 새 글> <단계> [--day MM-DD] [--memo 글]
  plan <YYYY-MM-DD> <HH:MM|미정> <일정>
  note 아이디어|메모|돌아보기 <글>
  view · open · list(페르소나 목록)
"""
import datetime as dt
import glob
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PLAN = ROOT / "docs" / "30.output" / "플래너"
BACKUP = ROOT / "docs" / "20.working" / "22.state" / "planner_bak"
STYLE = HERE / "planner_style.css"
SERIES = ROOT / "config" / "series"
PERSONAS = ROOT / "config" / "personas"
ACTIVE = ROOT / "docs" / "20.working" / "22.state" / ".active_persona.json"
CANDS = ROOT / "docs" / "20.working" / "22.state" / ".keyword_candidates.json"
HOMEPAN = ROOT / "docs" / "90.reference" / "99.private" / "홈판"
CHATLOG = ROOT / "docs" / "30.output" / "대화창.md"
HOMEPAN_SLOTS = ["08:30", "12:30", "18:30"]
WEEK = "월화수목금토일"

STATUS = {"☐": "할 일", "●": "진행 중", "✓": "완료", "→": "넘김", "×": "삭제", "ⓖ": "위임"}
OPEN = {"☐", "●", "ⓖ"}
ORDER = ["●", "☐", "ⓖ", "✓", "→", "×"]
CARRY = re.compile(r"\s*⟲(\d+)")
ROLES = ["글쓰기", "키워드", "이미지", "이웃", "분석", "빌더"]
STAGES = ["글감", "키워드", "초안", "이미지", "임시저장", "예약", "발행"]
STAGE_IC = {"글감": "💡", "키워드": "🔎", "초안": "✏️", "이미지": "🖼", "임시저장": "💾", "예약": "⏰", "발행": "✅"}

T_COLS = ["상태", "순위", "구분", "할 일", "날짜", "메모"]
P_COLS = ["단계", "글", "발행일", "메모"]
T_TASK, T_DAY, T_MEMO = 3, 4, 5
P_TITLE, P_DAY, P_MEMO = 1, 2, 3
TASKS_H, PIPE_H = "## 📌 할 일", "## ✍ 글 파이프라인"
LEGEND = ("> ☐ 할 일 · ● 진행 중 · ✓ 완료 · → 넘김(날짜) · × 삭제 · ⓖ 위임 · ⟲n = n번 넘어온 일  \n"
          "> **A** 이번 주 꼭 · **B** 하면 좋음 · **C** 할 수 있으면 — 같은 글자 안은 번호 순  \n"
          "> 글 단계: " + " → ".join(f"{STAGE_IC[s]}{s}" for s in STAGES))


def monday(d):
    return d - dt.timedelta(days=d.weekday())


def wkey(d):
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def active_persona():
    try:
        return json.loads(ACTIVE.read_text(encoding="utf-8")).get("active")
    except Exception:
        return None


def persona_blog(p):
    try:
        return json.loads((PERSONAS / f"{p}.json").read_text(encoding="utf-8")).get("blog_id", "")
    except Exception:
        return ""


def personas():
    """플래너 쪽이 있는 페르소나 (활성 페르소나 먼저)"""
    have = sorted(x.name for x in PLAN.iterdir() if x.is_dir()) if PLAN.exists() else []
    a = active_persona()
    return sorted(have, key=lambda x: (x != a, x))


def auto_tags(k):
    return f"<!-- auto:{k} 시작 — 스크립트가 다시 씀, 고치지 마세요 -->", f"<!-- auto:{k} 끝 -->"


def head(cols):
    return "| " + " | ".join(cols) + " |\n|" + "|".join("------" if c in ("할 일", "메모", "글") else ":--:" for c in cols) + "|"


def template(P, d, prev=None):
    m = monday(d)
    y, w, _ = d.isocalendar()
    g = section_list(prev, "## 🎯") if prev else []
    goal = next((x for x in g if x.startswith("발행 목표")), "발행 목표: 0")
    blocks = {k: "\n".join(auto_tags(k)) for k in ("series", "keywords", "bank", "review")}
    blog = persona_blog(P)
    return (f"# 📝 {P} · {y}년 {w}주  ({m:%m-%d} ~ {m + dt.timedelta(6):%m-%d}){(' · ' + blog) if blog else ''}\n\n{LEGEND}\n\n"
            f"## 🎯 이번 주 목표\n\n- {goal}\n- 큰 일: \n\n"
            f"{PIPE_H}  (글 한 편 = 한 줄 · 발행일 MM-DD 면 달력에도 보임)\n\n{head(P_COLS)}\n\n"
            f"{TASKS_H}  ({' · '.join(ROLES)})  — 날짜 칸에 MM-DD 를 넣으면 그 요일 칸에도 보임\n\n{head(T_COLS)}\n\n"
            "## 🕘 일정\n\n| 날짜 | 시간 | 일정 |\n|:--:|:--:|------|\n\n"
            f"## 📚 연재 다음 화 (자동 · config/series/{P}.json)\n\n{blocks['series']}\n\n"
            f"## 🔎 키워드 분석 (자동 · /keyword 로 잰 것 — 안 쓴 것 · 판정 좋은 순)\n\n{blocks['keywords']}\n\n"
            f"## 🗂 글감 은행 (자동 · 키워드 후보함 {P} — 아직 안 잰 말)\n\n{blocks['bank']}\n\n"
            f"## 🔁 돌아보기 (주말 — 발행 수는 자동, 잘된 것 · 다음 주 고칠 것은 note 돌아보기)\n\n{blocks['review']}\n\n"
            "## 💡 아이디어 (새것 · 개선 · 번뜩임만)\n\n"
            "## 📝 메모 (📌 정한 것 · 짧게)\n\n"
            "## 🖼 그림 (작게 — ![설명](경로))\n\n")


# ── 표 ────────────────────────────────────────────────────
def find_table(ls, title):
    h = next(i for i, l in enumerate(ls) if l.startswith(title))
    s = next(i for i in range(h, len(ls)) if ls[i].startswith("|"))
    e = s + 2
    while e < len(ls) and ls[e].startswith("|"):
        e += 1
    return s, e


def split_row(l, n):
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    return (c + [""] * n)[:n]


def rewrite(text, title, n, fn, key):
    ls = text.splitlines()
    s, e = find_table(ls, title)
    rows = sorted(fn([split_row(l, n) for l in ls[s + 2:e]]), key=key)
    ls[s + 2:e] = ["| " + " | ".join(c) + " |" for c in rows]
    return "\n".join(ls) + "\n"


def t_key(c):
    p = c[1].strip().upper()
    return (ORDER.index(c[0]) if c[0] in ORDER else 9, p[:1] or "Z", int(p[1:]) if p[1:].isdigit() else 99)


def p_key(c):
    return (STAGES.index(c[0]) if c[0] in STAGES else -1, c[P_DAY] or "99")


def rw_tasks(text, fn):
    return rewrite(text, TASKS_H, len(T_COLS), fn, t_key)


def rw_pipe(text, fn):
    return rewrite(text, PIPE_H, len(P_COLS), fn, p_key)


def rows_of(text, which):
    out = []
    if text:
        (rw_tasks if which == "t" else rw_pipe)(text, lambda r: out.extend(r) or r)
    return out


def section_lines(text, title):
    ls = (text or "").splitlines()
    i = next((k for k, l in enumerate(ls) if l.startswith(title)), None)
    if i is None:
        return []
    out = []
    for l in ls[i + 1:]:
        if l.startswith("## "):
            break
        out.append(l)
    return out


def section_list(text, title):
    return [l[2:].strip() for l in section_lines(text, title) if l.startswith("- ")]


def section_table(text, title):
    rows = [[x.strip() for x in l.strip().strip("|").split("|")]
            for l in section_lines(text, title) if l.startswith("|") and not re.match(r"^\|\s*:?-", l)]
    return rows[1:]


def set_section_list(text, title, items):
    ls = text.splitlines()
    i = next(k for k, l in enumerate(ls) if l.startswith(title))
    j = i + 1
    while j < len(ls) and not ls[j].startswith("## "):
        j += 1
    ls[i + 1:j] = [""] + [f"- {x}" for x in items] + [""]
    return "\n".join(ls) + "\n"


def add_to_section(text, title, line):
    return set_section_list(text, title, section_list(text, title) + [line])


# ── 파일 ──────────────────────────────────────────────────
def folder(P):
    return PLAN / P


def page(P, d):
    return folder(P) / f"{wkey(d)}.md"


def read(p):
    return p.read_text(encoding="utf-8") if p.exists() else ""


def save(p, text):
    if p.exists():
        BACKUP.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, BACKUP / f"{p.parent.name}_{p.stem}_{dt.datetime.now():%H%M%S}.md")
        for o in sorted(BACKUP.glob(f"{p.parent.name}_{p.stem}_*.md"))[:-5]:
            o.unlink()
    p.write_text(text, encoding="utf-8")


# ── 자동 칸 (페르소나별) ───────────────────────────────────
def load_series(P):
    f = SERIES / f"{P}.json"
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return []
    return [(s.get("title", s.get("id", "")), s.get("episodes", [])) for s in data.get("series", [])]


def series_next(P):
    return [(t, [(str(e.get("no", "")), e.get("status", "계획"), e.get("angle", "")) for e in eps if e.get("status", "계획") != "씀"][:3])
            for t, eps in load_series(P) if any(e.get("status", "계획") != "씀" for e in eps)]


def bank(P):
    try:
        items = json.loads(CANDS.read_text(encoding="utf-8")).get("items", [])
    except Exception:
        items = []
    return [c.get("keyword", "") for c in items if c.get("persona") == P]


KEYWORDS = ROOT / "docs" / "20.working" / "21.scraped" / "keywords"
POSTS = ROOT / "docs" / "30.output" / "31.posts"
KW_REPORTS = ROOT / "docs" / "30.output" / "33.reports" / "keywords"  # 상세 화면 · 키워드목록 (보기.html 에서 ../33.reports/...)
KW_STALE = 30  # 잰 지 이 날수가 넘으면 「다시 재기」 (최신성 원칙)
VERDICT_ORDER = {"지금": 0, "언제든": 1, "시즌 전": 2, "시즌": 2, "피하기": 9}


def norm(s):
    return re.sub(r"[\s_·\-]", "", s or "").lower()


TITLE_LOGS = ROOT / "docs" / "20.working" / "21.scraped" / "titles"


def written_titles():
    """글 제목 앞머리(정규화) 목록 — 「그 키워드로 쓴 글」은 제목이 그 키워드로 시작한다 (중간에 들어간 말은 안 셈)"""
    out = []
    for f in POSTS.glob("*.md"):
        out.append(norm(f.stem))
        try:
            x = re.search(r'^title:\s*"?(.+?)"?\s*$', f.read_text(encoding="utf-8")[:600], re.M)
            if x:
                out.append(norm(x.group(1)))
        except Exception:
            pass
    return out


def title_log_keywords(P):
    """제목 근거 파일(titles/{페르소나}/{YYYYMMDD}_{키워드}.md)이 있는 키워드"""
    return {norm(f.stem[9:]) for f in (TITLE_LOGS / P).glob("*.md")}


def keyword_records(P, today=None):
    """그 페르소나가 /keyword 로 잰 기록 — 키워드마다 가장 새 것. (키워드, 날짜, 월검색, 판정, 유형, 피크달, 추세, 골든, 씀?, 묵은 날)"""
    today = today or dt.date.today()
    latest = {}
    for f in sorted((KEYWORDS / P).glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        k = d.get("keyword") or ""
        latest[norm(k)] = (f, d)
    titles = written_titles()
    logs = title_log_keywords(P)
    out = []
    for nk, (f, d) in latest.items():
        c = d.get("classify") or {}
        try:
            day = dt.date.fromisoformat(str(d.get("date", ""))[:10])
        except ValueError:
            day = dt.date(int(f.name[:4]), int(f.name[4:6]), int(f.name[6:8]))
        g = re.search(r"골든 ([^·]+)", str(d.get("summary", "")))
        detail = KW_REPORTS / P / "상세" / f"{f.stem}.html"
        out.append({"kw": d.get("keyword", ""), "date": day,
                    "link": f"../33.reports/keywords/{P}/상세/{f.stem}.html" if detail.exists() else "", "vol": (d.get("volume") or {}).get("total") or 0,
                    "verdict": c.get("verdict", ""), "kind": c.get("kind", ""), "peak": c.get("peak_month"),
                    "trend": c.get("trend", ""), "golden": g.group(1).strip() if g else "",
                    "written": nk in logs or any(t.startswith(nk) for t in titles), "age": (today - day).days})
    out.sort(key=lambda r: (r["written"], VERDICT_ORDER.get(r["verdict"], 5), -r["vol"]))
    return out


def season_soon(r, today):
    """피크 달이 있는 키워드(시즌형)면 그 달 1일까지 6주 안쪽일 때 알림"""
    try:
        pk = int(r["peak"])
    except (TypeError, ValueError):
        return False
    y = today.year if pk >= today.month else today.year + 1
    left = (dt.date(y, pk, 1) - today).days
    return 0 <= left <= 42


def kw_line(r, today):
    bits = [f"월 {r['vol']:,}", r["verdict"], r["kind"] + (f"({r['peak']}월)" if r["peak"] else ""), f"추세 {r['trend']}", f"골든 {r['golden']}"]
    tags = ["✍씀" if r["written"] else "안 씀"]
    if season_soon(r, today):
        tags.append("⏰시즌 다가옴")
    if r["age"] > KW_STALE:
        tags.append(f"🔁다시 재기({r['age']}일 전)")
    return f"- **{r['kw']}** — " + " · ".join(b for b in bits if b and not b.endswith(" ")) + f" · 잰 날 {r['date']:%m-%d} · " + " · ".join(tags)


def goal_n(text):
    for g in section_list(text, "## 🎯"):
        x = re.match(r"발행 목표\s*:\s*(\d+)", g)
        if x:
            return int(x.group(1))
    return 0


def fill(text, tag, body):
    s, e = auto_tags(tag)
    return re.sub(re.escape(s) + ".*?" + re.escape(e), lambda _: "\n".join([s, *body, e]), text, flags=re.S)


def set_auto(P, text):
    text = fill(text, "series", [f"- **{t}** — " + " / ".join(f"{no}화 [{st}] {ang[:40]}" for no, st, ang in eps)
                                 for t, eps in series_next(P)] or ["- (연재 계획 없음 — /series 로 만듦)"])
    today = dt.date.today()
    recs = keyword_records(P, today)
    if "auto:keywords" not in text:  # 옛 쪽에 칸 넣기
        s, e = auto_tags("keywords")
        text = text.replace("## 🗂 글감 은행", f"## 🔎 키워드 분석 (자동 · /keyword 로 잰 것 — 안 쓴 것 · 판정 좋은 순)\n\n{s}\n{e}\n\n## 🗂 글감 은행", 1)
    text = fill(text, "keywords", [kw_line(r, today) for r in recs] or ["- (잰 키워드 없음 — /keyword)"])
    ks = bank(P)
    text = fill(text, "bank", [f"- ({len(ks)}) " + " · ".join(ks[:15]) + (" …" if len(ks) > 15 else "")] if ks
                else ["- (후보함 비어 있음 — /keyword 에서 cand 로 넣음)"])
    pipe = rows_of(text, "p")
    dn = sum(1 for c in pipe if c[0] == "발행")
    sc = sum(1 for c in pipe if c[0] == "예약")
    g = goal_n(text)
    text = fill(text, "review", [f"- 발행 {dn} / 목표 {g}" + (f" · 예약 {sc}" if sc else "") + (" ✅" if g and dn >= g else "")])
    return text


# ── 공통 점검 (페르소나와 상관없음 — 보기 맨 위 띠에만) ─────────
def homepan_gaps(m, upto):
    have = set()
    for f in glob.glob(str(HOMEPAN / "*_guest.json")):
        x = re.match(r"(\d{8})_(\d{4})", Path(f).name)
        if x:
            have.add((x.group(1), x.group(2)))
    now = dt.datetime.now()
    gaps = []
    for i in range(7):
        x = m + dt.timedelta(i)
        if x > upto:
            break
        got = [hm for k, hm in have if k == x.strftime("%Y%m%d")]
        for slot in HOMEPAN_SLOTS:
            t = dt.datetime.combine(x, dt.time.fromisoformat(slot))
            if t + dt.timedelta(minutes=20) > now:
                continue
            sm = int(slot[:2]) * 60 + int(slot[3:])
            if not any(0 <= int(hm[:2]) * 60 + int(hm[2:]) - sm <= 90 for hm in got):
                gaps.append(f"{x:%m-%d}({WEEK[i]}) {slot}")
    return gaps, max(have, default=None)


def chatlog_open(m):
    text = read(CHATLOG)
    days = {(m + dt.timedelta(i)).isoformat() for i in range(7)}
    out, on = [], False
    for l in text.splitlines():
        if l.startswith("## #"):
            on = any(x in l for x in days)
            continue
        if on:
            x = re.match(r"^- \*\*\[(\d+-\d+)\]\*\*\s*(🙋|👀|🖐|⏸|❓|🔐|📎|💰)\S*\s*(.*)", l)
            if x:
                out.append((x.group(1), x.group(2), re.sub(r"\s+", " ", x.group(3))[:80]))
    return out, len(text.splitlines())


def git_dirty():
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"], capture_output=True, text=True,
                           encoding="utf-8", timeout=60)
        return len([l for l in r.stdout.splitlines() if l.strip()])
    except Exception:
        return None


def common_html(d):
    m = monday(d)
    gaps, last = homepan_gaps(m, d)
    todo, lines = chatlog_open(m)
    dirty = git_dirty()
    hp = (f'<span class="warn">빠짐 {len(gaps)}</span> {E(", ".join(gaps))}' if gaps else '<span class="ok">이번 주 빠짐 없음</span>')
    if last:
        hp += f' <span class="memo">· 마지막 {last[0][4:6]}-{last[0][6:]} {last[1][:2]}:{last[1][2:]}</span>'
    cl = f"{lines}줄" + (' <span class="warn">1000줄 넘음 — 정리 물어보기</span>' if lines >= 1000 else "")
    td = "".join(f'<div class="cl">[{E(n)}] {ic} {E(t)}</div>' for n, ic, t in todo)
    return (f'<details class="common"><summary>🛰 공통 점검 — 홈판 {"빠짐 " + str(len(gaps)) if gaps else "OK"} · '
            f'대화창 남은 것 {len(todo)} · 커밋 안 한 파일 {dirty if dirty is not None else "?"}</summary>'
            f'<table class="chk"><tr><td class="k">홈판 수집</td><td>{hp}</td></tr>'
            f'<tr><td class="k">대화창</td><td>{cl}{td}</td></tr>'
            f'<tr><td class="k">커밋</td><td>안 한 파일 {dirty if dirty is not None else "?"}개</td></tr></table></details>')


# ── 일정 ──────────────────────────────────────────────────
def upcoming(P):
    return [r for r in section_table(read(folder(P) / "다가오는일정.md"), "## 일정") if len(r) >= 3]


def write_upcoming(P, rows):
    body = "\n".join(f"| {a} | {b} | {w} |" for a, b, w in sorted(rows))
    (folder(P) / "다가오는일정.md").write_text(
        f"# {P} · 다가오는 일정\n\n> 아직 쪽이 없는 주의 일정. 그 주 쪽을 만들 때 스크립트가 옮기고 여기서 지움.\n\n"
        f"## 일정\n\n| 날짜 | 시간 | 일정 |\n|:--:|:--:|------|\n{body}\n", encoding="utf-8")


def recurring(P):
    f = folder(P) / "반복일정.md"
    if not f.exists():
        f.write_text(f"# {P} · 반복 일정\n\n> 매주 되풀이. 주간 쪽을 만들 때 그 요일 것을 일정에 넣는다(🔁). 요일은 월~일 한 글자.\n\n"
                     "## 반복\n\n| 요일 | 시간 | 일정 |\n|:--:|:--:|------|\n", encoding="utf-8")
    return [r[:3] for r in section_table(read(f), "## 반복") if len(r) >= 3 and r[0] in WEEK]


def add_appt(text, date, hm, what):
    ls = text.splitlines()
    s, e = find_table(ls, "## 🕘")
    ls[s + 2:e] = sorted(ls[s + 2:e] + [f"| {date:%m-%d} | {hm} | {what} |"])
    return "\n".join(ls) + "\n"


# ── 명령 ──────────────────────────────────────────────────
def carry_memo(c_memo):
    k = CARRY.search(c_memo)
    memo = re.sub(r"\s*·?\s*→ \d\d-\d\d$", "", CARRY.sub("", c_memo)).strip(" ·")
    return memo, f"⟲{int(k.group(1)) + 1 if k else 1}"


def cmd_new(P, d, quiet=False):
    folder(P).mkdir(parents=True, exist_ok=True)
    p = page(P, d)
    if p.exists():
        if not quiet:
            print(f"[{P}] 있음: {p.name}")
        return
    m = monday(d)
    prevs = sorted(x for x in folder(P).glob("????-W??.md") if x.stem < wkey(d))
    mt, mp, prev = [], [], None
    if prevs:
        to = m.strftime("%m-%d")
        prev = read(prevs[-1])

        def mark_t(rows):
            for c in rows:
                if c[0] in OPEN:
                    memo, tag = carry_memo(c[T_MEMO])
                    mt.append([c[0], c[1], c[2], c[3], "", (memo + " · " if memo else "") + tag])
                    c[0] = "ⓖ" if c[0] == "ⓖ" else "→"
                    c[T_MEMO] = (memo + " · " if memo else "") + f"→ {to}"
            return rows

        def mark_p(rows):
            for c in rows:
                if c[0] != "발행":
                    memo, tag = carry_memo(c[P_MEMO])
                    mp.append([c[0], c[1], c[P_DAY] if c[0] == "예약" else "", (memo + " · " if memo else "") + tag])
                    c[P_MEMO] = (memo + " · " if memo else "") + f"→ {to}"
            return rows

        new_old = rw_pipe(rw_tasks(prev, mark_t), mark_p)
        if mt or mp:
            save(prevs[-1], new_old)
    text = rw_pipe(rw_tasks(template(P, d, prev), lambda r: r + mt), lambda r: r + mp)
    keep = []
    for r in upcoming(P):
        rd = dt.date.fromisoformat(r[0])
        if wkey(rd) == wkey(d):
            text = add_appt(text, rd, r[1], r[2])
        else:
            keep.append(r)
    if len(keep) != len(upcoming(P)):
        write_upcoming(P, keep)
    for i in range(7):
        for wd, hm, w in recurring(P):
            if WEEK.index(wd) == i:
                text = add_appt(text, m + dt.timedelta(i), hm, w + " 🔁")
    save(p, set_auto(P, text))
    print(f"[{P}] 만듦: {p.name} · 넘겨 온 일 {len(mt)} · 글 {len(mp)}" + (f" (from {prevs[-1].stem})" if prevs else ""))


def ensure(P, d):
    if not page(P, d).exists():
        cmd_new(P, d, quiet=True)
    return page(P, d)


def cmd_goal(P, n, big, d):
    p = ensure(P, d)
    text = read(p)
    items = [x for x in section_list(text, "## 🎯") if not x.startswith("발행 목표")]
    if big is not None:
        items = [x for x in items if not x.startswith("큰 일")] + [f"큰 일: {big}"]
    save(p, set_auto(P, set_section_list(text, "## 🎯", [f"발행 목표: {int(n)}"] + items)))
    print(f"[{P}] 목표: 발행 {n}" + (f" · {big}" if big else ""))


def cmd_add(P, role, pri, task, memo, day, d):
    p = ensure(P, d)
    pri = "" if pri.strip() in ("-", "") else pri.strip().upper()
    save(p, set_auto(P, rw_tasks(read(p), lambda r: r + [["☐", pri, role, task, day or "", memo]])))
    print(f"[{P}] 추가: {pri} {role} · {task}")


def cmd_set(P, part, sym, d):
    p = ensure(P, d)
    hit = []

    def f(rows):
        for c in rows:
            if part in c[T_TASK]:
                c[0] = sym
                hit.append(c[T_TASK])
        return rows

    text = rw_tasks(read(p), f)
    if len(hit) != 1:
        print(f"맞는 일이 {len(hit)}개 — 바꾸지 않음: {hit}")
        return False
    save(p, set_auto(P, text))
    print(f"[{P}] {sym} {STATUS[sym]}: {hit[0]}")
    return True


def cmd_post(P, part, stage, day, memo, d):
    if stage not in STAGES:
        print(f"단계는 {' · '.join(STAGES)} 중 하나")
        return False
    p = ensure(P, d)
    hit = []

    def f(rows):
        hit.extend(c for c in rows if part in c[P_TITLE])
        if len(hit) == 1:
            c = hit[0]
            c[0] = stage
            if day:
                c[P_DAY] = day
            if memo:
                c[P_MEMO] = (c[P_MEMO] + " · " if c[P_MEMO] else "") + memo
        elif not hit:
            rows.append([stage, part, day or "", memo or ""])
        return rows

    text = rw_pipe(read(p), f)
    if len(hit) > 1:
        print(f"맞는 글이 {len(hit)}개 — 바꾸지 않음: {[c[P_TITLE] for c in hit]}")
        return False
    save(p, set_auto(P, text))
    print(f"[{P}] {STAGE_IC[stage]} {stage}: {hit[0][P_TITLE] if hit else part}" + ("" if hit else " (새 글)"))
    return True


def cmd_plan(P, date, hm, what):
    folder(P).mkdir(parents=True, exist_ok=True)
    p = page(P, date)
    if p.exists():
        save(p, add_appt(read(p), date, hm, what))
        print(f"[{P}] 일정 넣음: {date:%m-%d} {hm} {what}")
    else:
        write_upcoming(P, upcoming(P) + [[date.isoformat(), hm, what]])
        print(f"[{P}] 다가오는 일정에 둠: {date:%m-%d} {hm} {what} (그 주 쪽을 만들 때 옮김)")


def cmd_note(P, kind, txt, d):
    p = ensure(P, d)
    text = read(p)
    if kind == "돌아보기":
        ls = text.splitlines()
        _, e = auto_tags("review")
        i = next(k for k, l in enumerate(ls) if l == e)
        ls[i + 1:i + 1] = [f"- {txt}"]
        text = "\n".join(ls) + "\n"
    else:
        text = add_to_section(text, {"아이디어": "## 💡", "메모": "## 📝"}[kind], txt)
    save(p, set_auto(P, text))
    print(f"[{P}] {kind} 적음: {txt}")


def cmd_open(P, d):
    p = page(P, d)
    if not p.exists():
        print(f"[{P}] 쪽 없음: {p.name}")
        return
    text = read(p)
    print(f"[{P}] 발행 목표 {goal_n(text)}")
    for c in rows_of(text, "p"):
        if c[0] != "발행":
            print(f"  글 {STAGE_IC.get(c[0], '')}{c[0]} {c[P_TITLE]} {c[P_DAY]}  {c[P_MEMO]}")
    for c in rows_of(text, "t"):
        if c[0] in OPEN:
            print(f"  [{c[2]}] {c[0]} {c[1]} {c[T_TASK]} {c[T_DAY]}  {c[T_MEMO]}")


# ── 보기.html ──────────────────────────────────────────────
E = html.escape
SYM_VIEW = {"☐": "", "●": "●", "✓": "✓", "→": "→", "×": "×", "ⓖ": "ⓖ"}
COLOR_KEYS = [("--bg", "바깥 배경"), ("--paper", "종이"), ("--head", "머리띠"), ("--gbg", "제목띠 1"),
              ("--wbg", "제목띠 2"), ("--ybg", "오늘 강조"), ("--bbg", "일정"), ("--ink", "글자"),
              ("--green", "큰 글자색"), ("--a", "A 순위"), ("--b", "B 순위"), ("--c", "C 순위")]
ST_CLASS = {"씀": "s-done", "쓰는중": "s-doing", "계획": "s-plan", "보류": "s-hold", "찍을 것": "s-shoot"}


def legend():
    return ('<div class="legend">☐ 할 일 · ● 진행 중 · ✓ 완료 · → 넘김 · × 삭제 · ⓖ 위임 &nbsp;|&nbsp; '
            '<span class="pA">A</span> 이번 주 꼭 · <span class="pB">B</span> 하면 좋음 · <span class="pC">C</span> 할 수 있으면<br>'
            + " → ".join(f"{STAGE_IC[s]}{s}" for s in STAGES) + '</div>')


def task_tr(c):
    done = ' class="done"' if c[0] in ("✓", "×", "→") else ""
    tag = f'<span class="tag">{E(c[2])}</span>' if c[2] else ""
    day = f'<span class="memo">{E(c[T_DAY])}</span> ' if c[T_DAY] else ""
    memo = f' <span class="memo">{E(c[T_MEMO])}</span>' if c[T_MEMO] else ""
    p = c[1].strip()
    return (f'<tr{done}><td class="st">{SYM_VIEW.get(c[0], "")}</td><td class="pr p{p[:1]}">{E(p)}</td>'
            f'<td><span class="t">{tag}{day}{E(c[T_TASK])}</span>{memo}</td></tr>')


def pipe_tr(c, kws=None):
    st = c[0]
    r = (kws or {}).get(norm(c[P_TITLE]))
    title = kw_a(r) if r else E(c[P_TITLE])
    g = STAGES.index(st) if st in STAGES else 0
    return (f'<tr class="{"done" if st == "발행" else ""}"><td class="stg"><span class="chip g{g}">{STAGE_IC.get(st, "")}{E(st)}</span></td>'
            f'<td>{title}{(" <span class=memo>" + E(c[P_MEMO]) + "</span>") if c[P_MEMO] else ""}</td><td class="memo">{E(c[P_DAY])}</td></tr>')


IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def gallery(text, P):
    out = []
    for s in section_list(text, "## 🖼"):
        x = IMG_RE.search(s)
        if x:
            cap, src = x.group(1), x.group(2)
            src = src if re.match(r"^(https?:|/)", src) else f"{P}/{src}"
            out.append(f'<figure class="gal"><a href="{E(src)}" target="_blank"><img src="{E(src)}" alt="{E(cap)}"></a><figcaption>{E(cap)}</figcaption></figure>')
    return f'<h3 class="wine">🖼 그림</h3><div class="gals">{"".join(out)}</div>' if out else ""


def lis(xs):
    return "".join(f"<tr><td>{E(s)}</td></tr>" for s in xs) or "<tr><td>—</td></tr>"


def auto_list(text, tag):
    s, e = auto_tags(tag)
    x = re.search(re.escape(s) + "(.*?)" + re.escape(e), text or "", re.S)
    return [l for l in (x.group(1).strip().splitlines() if x else []) if l.strip()]


def md_inline(s):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", E(s))


def view_week(P, m, d):
    text = read(page(P, m))
    y, w, _ = m.isocalendar()
    if not text:
        return f'<div class="one"><div class="ph"><span class="big">{w}주</span><span class="small">{m:%m-%d} ~ {m + dt.timedelta(6):%m-%d} · {E(P)} · 쪽 없음</span></div>—</div>'
    tasks, pipe = rows_of(text, "t"), rows_of(text, "p")
    appts = section_table(text, "## 🕘")
    dn = sum(1 for c in pipe if c[0] == "발행")
    sc = sum(1 for c in pipe if c[0] == "예약")
    g = goal_n(text)
    big = next((x.split(":", 1)[1].strip() for x in section_list(text, "## 🎯") if x.startswith("큰 일")), "")
    days = []
    for i in range(7):
        x = m + dt.timedelta(i)
        md = x.strftime("%m-%d")
        its = "".join(f'<div class="ev pe"><b>{E(a[1])}</b> {E(a[2])}</div>' for a in appts if len(a) > 2 and a[0] == md)
        its += "".join(f'<div class="ev post">{STAGE_IC.get(c[0], "")} {E(c[P_TITLE])}</div>' for c in pipe if c[P_DAY] == md)
        its += "".join(f'<div class="it{" t" if c[0] in ("✓", "×", "→") else ""}"><b>{SYM_VIEW.get(c[0], "") or "☐"}</b> '
                       f'<b class="p{c[1][:1]}">{E(c[1])}</b> {E(c[T_TASK])}</div>' for c in tasks if c[T_DAY] == md)
        cls = "day" + (" today" if x == d else "") + (" wkend" if i >= 5 else "")
        days.append(f'<div class="{cls}"><div class="dh">{WEEK[i]} {md}{" ◀" if x == d else ""}</div>{its}</div>')
    series = "".join(f'<div class="cl">{md_inline(l.lstrip("- "))}</div>' for l in auto_list(text, "series"))
    kwmap = {norm(r["kw"]): r for r in keyword_records(P, d)}
    kw_top = "".join(f'<div class="cl">{kw_a(r)} 월 {r["vol"]:,} · {E(r["verdict"])} · 추세 {E(r["trend"])} · 골든 {E(r["golden"])}{" · ⏰시즌" if season_soon(r, d) else ""}{" · 🔁다시 재기" if r["age"] > KW_STALE else ""}</div>'
                     for r in [x for x in keyword_records(P, d) if not x["written"] and x["verdict"] != "피하기"][:6])
    bank_h = "".join(f'<div class="cl">{md_inline(l.lstrip("- "))}</div>' for l in auto_list(text, "bank"))
    ideas = [s.lstrip("💡").strip() for s in section_list(text, "## 💡")]
    blog = persona_blog(P)
    return f'''
  <div class="spread">
    <div class="page left">
      <div class="ph"><span class="big">{w}주</span><span class="small">{y} · {m:%m-%d} ~ {m + dt.timedelta(6):%m-%d} · {E(P)}{(" · " + E(blog)) if blog else ""}</span></div>
      <h3>🎯 이번 주 목표</h3>
      <div class="goal"><span class="gn">발행 {dn} / {g}</span>{(" <span class=memo>예약 " + str(sc) + "</span>") if sc else ""}{("<div>" + E(big) + "</div>") if big else ""}</div>
      <h3>✍ 글 파이프라인</h3><table>{"".join(pipe_tr(c, kwmap) for c in pipe) or "<tr><td>—</td></tr>"}</table>
      <h3 class="wine">✅ 할 일</h3><table>{"".join(task_tr(c) for c in tasks) or "<tr><td>—</td></tr>"}</table>
      <h3>🔎 쓸 키워드 (분석했는데 안 쓴 것)</h3>{kw_top or "—"}
      <h3>📚 연재 다음 화</h3>{series or "—"}
      {legend()}
    </div>
    <div class="page right">
      <div class="ph"><span class="big">{m.month}월</span><span class="small">일정 · 발행 · 할 일</span></div>
      <div class="week7">{"".join(days)}</div>
      <h3>🗂 글감 은행</h3>{bank_h or "—"}
      <h3 class="wine">🔁 돌아보기</h3><table>{lis(section_list(text, "## 🔁"))}</table>
      <h3 class="wine">💡 아이디어</h3><table>{lis(ideas)}</table>
      <h3 class="wine">📝 메모</h3><table>{lis(section_list(text, "## 📝"))}</table>
      {gallery(text, P)}
    </div>
  </div>'''


def view_board(P, m):
    pipe = rows_of(read(page(P, m)), "p")
    cols = []
    for i, st in enumerate(STAGES):
        cards = "".join(f'<div class="card">{E(c[P_TITLE])}'
                        f'{("<div class=memo>" + E(c[P_DAY]) + " " + E(c[P_MEMO]) + "</div>") if (c[P_DAY] or c[P_MEMO]) else ""}</div>'
                        for c in pipe if c[0] == st)
        cols.append(f'<div class="col g{i}"><div class="dh">{STAGE_IC[st]} {st} <span class="memo">{sum(1 for c in pipe if c[0] == st)}</span></div>{cards}</div>')
    y, w, _ = m.isocalendar()
    return f'<div class="one"><div class="ph"><span class="big">{w}주 글 파이프라인</span><span class="small">{E(P)} · 글 한 편 = 카드 · 단계 바꾸기 = post</span></div><div class="board">{"".join(cols)}</div></div>'


def kw_a(r):
    """키워드 이름 → 상세 화면 링크 (새 탭)"""
    return (f'<a class="kwl" href="{E(r["link"])}" target="_blank"><b>{E(r["kw"])}</b> ↗</a>' if r.get("link") else f'<b>{E(r["kw"])}</b>')


def kw_tr(r, today):
    tags = ('<span class="chip s-done">✍씀</span>' if r["written"] else '<span class="chip s-doing">안 씀</span>')
    if season_soon(r, today):
        tags += ' <span class="chip s-hold">⏰시즌</span>'
    if r["age"] > KW_STALE:
        tags += f' <span class="chip s-shoot">🔁다시 재기</span>'
    vc = {"피하기": "s-hold", "언제든": "s-done", "지금": "s-doing"}.get(r["verdict"], "s-plan")
    return (f'<tr class="{"done" if r["written"] else ""}"><td>{kw_a(r)}</td><td class="num">{r["vol"]:,}</td>'
            f'<td><span class="chip {vc}">{E(r["verdict"])}</span></td><td class="memo">{E(r["kind"])}{("(" + str(r["peak"]) + "월)") if r["peak"] else ""} · {E(r["trend"])}</td>'
            f'<td class="memo">{E(r["golden"])}</td><td class="memo">{r["date"]:%m-%d}</td><td>{tags}</td></tr>')


def view_keywords(P):
    today = dt.date.today()
    recs = keyword_records(P, today)
    lst = KW_REPORTS / P / "키워드목록.html"
    lst_a = f' · <a class="kwl" href="../33.reports/keywords/{E(P)}/키워드목록.html" target="_blank">키워드목록 ↗</a>' if lst.exists() else ""
    head_ = "<tr><th>키워드</th><th>월 검색</th><th>판정</th><th>유형 · 추세</th><th>골든</th><th>잰 날</th><th>상태</th></tr>"
    return (f'<div class="one"><div class="ph"><span class="big">키워드 분석</span><span class="small">{E(P)} · /keyword 로 잰 것 {len(recs)}개 · 안 쓴 것 {sum(1 for r in recs if not r["written"])} · 안 쓴 것·판정 좋은 순{lst_a}</span></div>'
            f'<table class="kw">{head_}{"".join(kw_tr(r, today) for r in recs) or "<tr><td>잰 키워드 없음</td></tr>"}</table>'
            f'<div class="legend">✍씀 = 글 제목·파일 이름에 이 키워드가 있음 · ⏰시즌 = 피크 달 6주 안 · 🔁다시 재기 = 잰 지 {KW_STALE}일 넘음</div></div>')


def view_series(P):
    blocks = []
    for title, eps in load_series(P):
        cnt = {}
        for e in eps:
            cnt[e.get("status", "계획")] = cnt.get(e.get("status", "계획"), 0) + 1
        rows = "".join(f'<tr><td class="no">{E(str(e.get("no", "")))}</td><td><span class="chip {ST_CLASS.get(e.get("status", "계획"), "s-plan")}">{E(e.get("status", "계획"))}</span></td>'
                       f'<td>{E(e.get("angle", ""))}<div class="memo">{E(e.get("opponent", ""))}{" · " + E(Path(e["post"]).stem[:50]) if e.get("post") else ""}</div></td></tr>'
                       for e in eps)
        blocks.append(f'<h3>📚 {E(title)} <span class="memo">({" · ".join(f"{k} {v}" for k, v in cnt.items())})</span></h3><table class="ser">{rows}</table>')
    return (f'<div class="one"><div class="ph"><span class="big">연재판</span><span class="small">{E(P)} · config/series/{E(P)}.json · 고칠 때는 series_cli.py</span></div>'
            f'{"".join(blocks) or "연재 계획 없음 — /series 로 만듦"}</div>')


EXTRA_CSS = """
  .settings{display:none;position:fixed;top:56px;right:16px;z-index:9;background:var(--paper);border:1px solid var(--line);
    border-radius:6px;padding:12px 14px;box-shadow:0 4px 14px rgba(0,0,0,.15);font-size:13px;width:260px}
  .settings.on{display:block}
  .settings label{display:flex;justify-content:space-between;align-items:center;margin:4px 0}
  .settings input{width:46px;height:24px;border:1px solid var(--line);padding:0;background:none}
  .settings .btns{display:flex;gap:6px;margin-top:8px}
  .settings button{flex:1;border:1px solid var(--line);background:var(--ybg);border-radius:4px;padding:4px;cursor:pointer}
  .updated{font-size:11px;color:var(--muted)}
  .pchips{display:flex;gap:6px;margin-right:10px}
  .pchip{border:2px solid var(--line);background:var(--paper);border-radius:16px;padding:5px 14px;cursor:pointer;font-size:14px;color:var(--ink)}
  .pchip.sel{background:var(--wbg);border-color:#c99aa5;font-weight:bold}
  .pv{display:none}.pv.on{display:block}
  .common{max-width:1180px;margin:10px auto 0;background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:6px 12px;font-size:13px}
  .common summary{cursor:pointer;color:var(--muted)}
  .goal{font-size:13px;padding:4px 6px}.goal .gn{font-size:20px;font-weight:bold;color:var(--green)}
  .chip{display:inline-block;font-size:11px;padding:0 7px;border-radius:9px;white-space:nowrap}
  td.stg{width:84px}
  .s-done{background:#d3e3db;color:#3f6b5e}.s-doing{background:var(--ybg);color:#8a6d1f}.s-plan{background:#e2ddd2;color:#6d675c}
  .s-hold{background:#e9d6da;color:#8d5462}.s-shoot{background:var(--bbg);color:#46607f}
  .g0{background:#ece2c4}.g1{background:#e6e0d0}.g2{background:#e9d6da}.g3{background:#ddd8e8}.g4{background:#d5dfeb}.g5{background:#f0dcc0}.g6{background:#d3e3db}
  .cl{font-size:12px;margin:3px 0;line-height:1.45}
  .chk td{font-size:12px}.chk td.k{width:70px;color:var(--muted)}
  .warn{color:#b04a4a;font-weight:bold}.ok{color:var(--green)}
  .ev.post{background:#f0dcc0}
  .week7 .day{min-height:180px;font-size:11px;padding:3px 4px}
  .week7 .it.t{text-decoration:line-through;color:#9a9483}
  .ser td.no{width:46px;font-weight:bold;color:var(--green)}
  .ser td:nth-child(2){width:70px}
  .board{display:grid;grid-template-columns:repeat(7,1fr);gap:8px}
  .board .col{border-radius:6px;padding:6px;min-height:420px}
  .board .dh{font-weight:bold;font-size:13px;margin-bottom:6px}
  .card{background:var(--paper);border:1px solid var(--line);border-radius:5px;padding:6px;margin-bottom:6px;font-size:12px;line-height:1.4}
  .wv{display:none}.wv.on{display:block}
  a.kwl{color:var(--ink);text-decoration:none;border-bottom:1px dotted var(--muted)}a.kwl:hover{background:var(--ybg)}
  .kw th{font-size:11px}.kw td.num{text-align:right;width:70px}.kw td{font-size:12px}
"""


def cmd_view(d):
    PLAN.mkdir(parents=True, exist_ok=True)
    ps = personas()
    this = monday(d)
    weeks = [this + dt.timedelta(weeks=k) for k in range(-4, 5)]
    nav = "".join(f'<button class="wchip{" now sel" if x == this else ""}" data-w="{i}">{x.isocalendar()[1]}주<small>{x:%m/%d}</small></button>'
                  for i, x in enumerate(weeks))
    pchips = "".join(f'<button class="pchip" data-p="{E(P)}">{E(P)}</button>' for P in ps)
    sec = {"A": [], "B": [], "C": [], "D": []}
    for P in ps:
        sec["A"].append(f'<div class="pv" data-p="{E(P)}">' + "".join(f'<div class="wv{" on" if x == this else ""}" data-w="{i}">{view_week(P, x, d)}</div>' for i, x in enumerate(weeks)) + "</div>")
        sec["B"].append(f'<div class="pv" data-p="{E(P)}">' + "".join(f'<div class="wv{" on" if x == this else ""}" data-w="{i}">{view_board(P, x)}</div>' for i, x in enumerate(weeks)) + "</div>")
        sec["C"].append(f'<div class="pv" data-p="{E(P)}">{view_series(P)}</div>')
        sec["D"].append(f'<div class="pv" data-p="{E(P)}">{view_keywords(P)}</div>')
    css = (STYLE.read_text(encoding="utf-8") if STYLE.exists() else "") + EXTRA_CSS
    keys = json.dumps([k for k, _ in COLOR_KEYS])
    labels = "".join(f'<label>{lab}<input type="color" data-v="{k}"></label>' for k, lab in COLOR_KEYS)
    first = json.dumps(ps[0] if ps else "")
    out = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><title>블로그 플래너 — {wkey(d)}</title>
<style>{css}</style></head>
<body>
<header>
  <b>📝 블로그 플래너</b>
  <span class="pchips">{pchips}</span>
  <button data-k="A">A · 이번 주</button>
  <button data-k="B">B · 글 파이프라인</button>
  <button data-k="C">C · 연재판</button>
  <button data-k="D">D · 키워드</button>
  <span class="note">⟳ 1분마다 새로 읽음 · <span class="updated">만든 시각 {dt.datetime.now():%m-%d %H:%M}</span></span>
  <button id="setbtn">⚙ 색상</button>
</header>
<div class="settings" id="settings"><b>색상 바꾸기</b> <span class="memo">(이 브라우저에 저장)</span>{labels}
  <div class="btns"><button id="reset">처음 색으로</button><button id="close">닫기</button></div></div>
{common_html(d)}
<div class="wchips" id="wnav">{nav}</div>
<section class="design" id="A">{"".join(sec["A"])}</section>
<section class="design" id="B">{"".join(sec["B"])}</section>
<section class="design" id="C">{"".join(sec["C"])}</section>
<section class="design" id="D">{"".join(sec["D"])}</section>
<script>
const KEYS={keys}, root=document.documentElement, LS="blog-planner-colors";
const base=Object.fromEntries(KEYS.map(k=>[k,getComputedStyle(root).getPropertyValue(k).trim()]));
let saved=JSON.parse(localStorage.getItem(LS)||"{{}}");
function apply(){{KEYS.forEach(k=>root.style.setProperty(k,saved[k]||base[k]));
  document.querySelectorAll('[data-v]').forEach(i=>i.value=(saved[i.dataset.v]||base[i.dataset.v]))}}
document.querySelectorAll('[data-v]').forEach(i=>i.oninput=()=>{{saved[i.dataset.v]=i.value;localStorage.setItem(LS,JSON.stringify(saved));apply()}});
const $=id=>document.getElementById(id);
$('reset').onclick=()=>{{saved={{}};localStorage.removeItem(LS);apply()}};
$('setbtn').onclick=()=>$('settings').classList.toggle('on'); $('close').onclick=()=>$('settings').classList.remove('on');
function show(k){{localStorage.setItem('blog-planner-tab',k);
  document.querySelectorAll('header button[data-k]').forEach(x=>x.classList.toggle('on',x.dataset.k===k));
  document.querySelectorAll('.design').forEach(s=>s.classList.toggle('on',s.id===k));
  $('wnav').style.display=(k==='C'||k==='D')?'none':'flex'}}
document.querySelectorAll('header button[data-k]').forEach(b=>b.onclick=()=>show(b.dataset.k));
function pshow(p){{localStorage.setItem('blog-planner-persona',p);
  document.querySelectorAll('.pchip').forEach(b=>b.classList.toggle('sel',b.dataset.p===p));
  document.querySelectorAll('.pv').forEach(v=>v.classList.toggle('on',v.dataset.p===p))}}
document.querySelectorAll('.pchip').forEach(b=>b.onclick=()=>pshow(b.dataset.p));
function wshow(i){{sessionStorage.setItem('bp-week',i);
  document.querySelectorAll('.wchip').forEach(b=>b.classList.toggle('sel',b.dataset.w===String(i)));
  document.querySelectorAll('.wv').forEach(v=>v.classList.toggle('on',v.dataset.w===String(i)))}}
document.querySelectorAll('.wchip').forEach(b=>b.onclick=()=>wshow(b.dataset.w));
const sp=localStorage.getItem('blog-planner-persona');
pshow(sp&&document.querySelector('.pchip[data-p="'+sp+'"]')?sp:{first});
show(location.hash.slice(1)||localStorage.getItem('blog-planner-tab')||'A'); apply();
wshow(sessionStorage.getItem('bp-week')||4);
setTimeout(()=>location.reload(),60000);
</script></body></html>'''
    (PLAN / "보기.html").write_text(out, encoding="utf-8")
    print(f"보기: {PLAN / '보기.html'}")


def take(a, flag):
    if flag in a:
        i = a.index(flag)
        v = a[i + 1]
        del a[i:i + 2]
        return v
    return None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:] or ["open"]
    P = take(a, "--p") or active_persona()
    day, memo = take(a, "--day"), take(a, "--memo")
    cmd = a[0]
    if cmd == "list":
        print("\n".join(personas()) or "(없음)")
        sys.exit(0)
    if not P:
        sys.exit("페르소나 없음 — --p 이름 또는 /persona use")
    date_arg = None
    if cmd != "plan":
        date_arg = next((x for x in a[1:] if re.match(r"\d{4}-\d\d-\d\d$", x)), None)
        a = [x for x in a if x != date_arg]
    d = dt.date.fromisoformat(date_arg) if date_arg else dt.date.today()
    r = a[1:]
    ok = True
    if cmd == "new":
        for Q in (personas() or [active_persona()]) if P == "모두" else [P]:  # 모두 = 쪽이 있는 페르소나 다 (시작 탭이 씀)
            cmd_new(Q, d)
    elif cmd == "goal":
        cmd_goal(P, r[0], r[1] if len(r) > 1 else None, d)
    elif cmd == "add":
        cmd_add(P, r[0], r[1], r[2], r[3] if len(r) > 3 else "", day, d)
    elif cmd == "set":
        ok = cmd_set(P, r[0], r[1], d)
    elif cmd == "post":
        ok = cmd_post(P, r[0], r[1], day, memo, d)
    elif cmd == "plan":
        cmd_plan(P, dt.date.fromisoformat(r[0]), r[1], r[2])
    elif cmd == "note":
        cmd_note(P, r[0], r[1], d)
    elif cmd == "view":
        for Q in personas():
            p = page(Q, dt.date.today())
            if p.exists():
                save(p, set_auto(Q, read(p)))
    else:
        cmd_open(P, d)
        sys.exit(0)
    cmd_view(dt.date.today())
    sys.exit(0 if ok else 1)
