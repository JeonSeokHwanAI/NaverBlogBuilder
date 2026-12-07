# -*- coding: utf-8 -*-
"""공개판 만들기 — 이 프로젝트에서 작성자 정보를 모두 빼고 「기능만」 남긴 복사본을 옆 폴더에 만든다.

2026-12-07 사용자 「나는 이 프로젝트를 다른 사람에게 넘겨줄거야 … 그 사람은 내 G드라이브를 접속할수가 없어」 ·
「나의 정보를 모두 빼고 기능만 남겨놔야지」 · 「github는 공개로 한다. 다만 수정할것은 오로지 skill 외에선 업데이트 해주지 않는다」.

두 가지 판
  · 처음 판 (대상에 .git 이 없을 때): 아래 「넣는 것」 전체를 만든다 → 공개 GitHub 저장소의 첫 커밋.
  · 업데이트 판 (대상이 git 저장소일 때): **.claude/skills/ 만** 원본으로 바꾼다. CLAUDE.md·settings·훅·config·docs 는
    손대지 않는다(받는 사람이 고친 것과 부딪히지 않게). 받는 사람은 /setup-env 로 받는다(0단계 스킬 업데이트).
넣는 것(처음 판): CLAUDE.md · .claude/(스킬·훅·에이전트·설정) · .gitignore · config 템플릿(키 자리표시) · 샘플 페르소나 ·
             참조 가이드(93.context 공통 가이드 · 97.guides · 98.setup) · docs 빈 폴더 틀 · 새 대화창(머리 표만)
빼는 것: 99.private · API 키(*.local.json) · 실제 페르소나·연재 계획 · 모은 자료·쓴 글·리뷰·리포트·대화창·플래너 ·
         빌드 로그 · 클리핑 · 보관 문서(91.archive) · git 기록 · 캐시 · settings.local.json
바꾸는 것: 남는 글·코드 속 작성자 식별 정보 — 이 스크립트에 적어 두지 않고 실행할 때 읽는다
  · 실제 페르소나(config/personas, 샘플 빼고)의 이름 · 블로그 ID · 블로그 이름 · 닉네임
  · 네이버 로그인 기억 폴더(~/.config/naverblog/chrome-profile-<계정>)의 계정 이름 · 이 PC 사용자 이름 · git 사용자 이름
  · 더 뺄 말: docs/90.reference/99.private/public_scrub.json  {"terms": {"찾을 말": "바꿀 말", ...}}  (공개판에 안 감)
업데이트 기록: .claude/skills/setup-env/references/업데이트_기록.md 맨 위에 지난 판 이후 원본 커밋 제목(작성자 말 바꿈).
끝에 공개판 전체를 다시 훑어 작성자 말이 하나라도 남으면 알린다(0 이어야 함).

쓰는 법: py -3 .claude/skills/make-public/scripts/make_public.py [--dest <폴더>] [--force]
  기본 대상 = 이 폴더 옆 <폴더이름>_public. git 저장소가 아닌 폴더가 이미 있으면 --force 일 때만 지우고 새로 만든다.
"""
import argparse, datetime, json, pathlib, re, shutil, subprocess, sys

SRC = pathlib.Path(__file__).resolve().parents[4]
TEXT = {".md", ".py", ".json", ".jsonl", ".ps1", ".sh", ".js", ".html", ".htm", ".txt", ".css", ".yml", ".yaml",
        ".csv", ".svg", ".excalidraw", ".bat", ".cmd", ".toml", ".ini"}
SAMPLE = "샘플페르소나"
SKIP_PARTS = {"__pycache__", ".git", "node_modules", "_workspace", ".vscode-tab", "worktrees"}
SKIP_NAMES = {"settings.local.json", ".installed.json", "Thumbs.db", ".DS_Store"}
DOC_DIRS = ["docs/10.input", "docs/20.working/21.scraped", "docs/20.working/22.state", "docs/20.working/23.drafts",
            "docs/30.output/31.posts", "docs/30.output/32.reviews", "docs/30.output/33.reports", "docs/30.output/플래너",
            "docs/40.buildlog", "docs/90.reference/91.archive", "docs/90.reference/92.clips",
            "docs/90.reference/93.context", "docs/90.reference/97.guides", "docs/90.reference/98.setup",
            "docs/90.reference/99.private", "config/series"]
KEEP_CONTEXT = ["Naver Blog Writer.md", "네이버 노출 기준.md", "페르소나 만들기 - Claude 프롬프트.md"]
SKILLS = ".claude/skills"
CHANGELOG = ".claude/skills/setup-env/references/업데이트_기록.md"


def load_json(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def git(*x):
    r = subprocess.run(["git", "-C", str(SRC), *x], capture_output=True, text=True, encoding="utf-8")
    return (r.stdout or "").strip()


def scrub_map():
    """작성자 식별 정보 → 바꿀 말 (긴 말부터). 실행할 때 이 PC·이 프로젝트에서 읽는다."""
    m = {}
    personas = sorted(p for p in (SRC / "config/personas").glob("*.json") if p.stem != SAMPLE)
    # 첫 실제 페르소나 = 샘플페르소나 (기본값이 그 이름이어도 공개판에서 돌게), 나머지 = 페르소나2, 3 …
    base_names = []
    for p in personas:
        b = p.stem.split("_")[0]
        if b not in base_names:
            base_names.append(b)
    alias = {b: (SAMPLE if i == 0 else f"페르소나{i + 1}") for i, b in enumerate(base_names)}
    ids = []
    for p in personas:
        b = p.stem.split("_")[0]
        m[p.stem] = p.stem.replace(b, alias[b], 1)
        m[b] = alias[b]
        try:
            d = load_json(p)
        except Exception:
            continue
        for v in (d.get("blog_id"), (d.get("account") or {}).get("naver_id"), (d.get("account") or {}).get("blog_id")):
            if v and v not in ids:
                ids.append(v)
        if d.get("blog_name"):
            m[d["blog_name"]] = "내 블로그"
        nick = (d.get("profile") or {}).get("nickname")
        if nick and nick != b:
            m[nick] = "블로그 작가"
    for i, v in enumerate(ids):
        m[v] = "myblog" if i == 0 else f"myblog{i + 1}"
    prof = pathlib.Path.home() / ".config/naverblog"
    acc = [p.name[len("chrome-profile-"):] for p in prof.glob("chrome-profile-*") if p.is_dir()]
    for i, a in enumerate(x for x in sorted(acc) if x not in m):
        m[a] = f"account{i + 1}"
    home = pathlib.Path.home().name
    if len(home) >= 3:
        m[home] = "user"
    g = git("config", "user.name")
    if g:
        m[g] = "author"
    extra = SRC / "docs/90.reference/99.private/public_scrub.json"
    if extra.exists():
        m.update(load_json(extra).get("terms", {}))
    return dict(sorted(m.items(), key=lambda kv: -len(kv[0])))


def scrub(text, m):
    for a, b in m.items():
        text = text.replace(a, b)
    return text


def copy_file(src, dst, m):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() in TEXT:
        raw = src.read_bytes()
        bom = raw.startswith(b"\xef\xbb\xbf")
        try:
            t = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            shutil.copy2(src, dst)
            return
        dst.write_bytes((b"\xef\xbb\xbf" if bom else b"") + scrub(t, m).encode("utf-8"))
    else:
        shutil.copy2(src, dst)


def walk(base):
    for p in sorted(base.rglob("*")):
        if p.is_file() and not (set(p.relative_to(SRC).parts) & SKIP_PARTS) and p.name not in SKIP_NAMES:
            yield p


def copy_skills(dest, m):
    n = 0
    for p in walk(SRC / SKILLS):
        copy_file(p, dest / p.relative_to(SRC), m)
        n += 1
    return n


def write_changelog(dest, old, m):
    """지난 판(<!-- src: 해시 -->) 이후 원본 커밋 제목을 맨 위에 더한다."""
    head_sha = git("rev-parse", "HEAD")
    last = re.search(r"<!-- src: ([0-9a-f]{7,40}) -->", old)
    dirty = bool(git("status", "--porcelain", "--untracked-files=no", "--", SKILLS))
    entry = ""
    if not (last and last.group(1) == head_sha and not dirty):
        rng = [f"{last.group(1)}..HEAD"] if last else ["-1"]
        subj = [l for l in git("log", "--format=%ad %s", "--date=short", *rng, "--", SKILLS).splitlines() if l]
        lines = [f"- {scrub(l, m)}" for l in subj]
        if dirty:
            lines.append("- (원본에서 커밋 전 고친 스킬 포함)")
        entry = (f"## {datetime.date.today().isoformat()}\n<!-- src: {head_sha} -->\n"
                 + "\n".join(lines or ["- 첫 판"]) + "\n\n")
    body = old.split("\n\n", 1)[1] if old.startswith("# ") and "\n\n" in old else old
    p = dest / CHANGELOG
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("# 업데이트 기록 (새 것이 위) — /setup-env 0단계가 받을 때 여기서 바뀐 것을 보여 준다\n\n" + entry + body,
                 encoding="utf-8")
    return entry


def full_build(dest, m):
    n = 0
    for f in ("CLAUDE.md", ".gitignore", ".gitattributes"):
        copy_file(SRC / f, dest / f, m); n += 1
    for p in walk(SRC / ".claude"):
        copy_file(p, dest / p.relative_to(SRC), m); n += 1
    for f in ("ai_words.json", "naver_topics.json", "keyword_config.json", "trend_config.json", f"personas/{SAMPLE}.json"):
        if (SRC / "config" / f).exists():
            copy_file(SRC / "config" / f, dest / "config" / f, m); n += 1
    blogs = load_json(SRC / "config/blogs.json")
    keep = {k: v for k, v in blogs.items() if k.startswith("sample")} if isinstance(blogs, dict) else []
    (dest / "config").mkdir(parents=True, exist_ok=True)
    (dest / "config/blogs.json").write_text(json.dumps(keep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for f in KEEP_CONTEXT:
        s = SRC / "docs/90.reference/93.context" / f
        if s.exists():
            copy_file(s, dest / s.relative_to(SRC), m); n += 1
    for d in ("docs/90.reference/97.guides", "docs/90.reference/98.setup"):
        for p in walk(SRC / d):
            copy_file(p, dest / p.relative_to(SRC), m); n += 1
    for d in DOC_DIRS:
        (dest / d).mkdir(parents=True, exist_ok=True)
        if not any((dest / d).iterdir()):
            (dest / d / ".gitkeep").write_text("", encoding="utf-8")
    chat = (SRC / "docs/30.output/대화창.md").read_text(encoding="utf-8")
    head = re.split(r"^(## #|### 💬 )", chat, maxsplit=1, flags=re.M)[0]
    (dest / "docs/30.output/대화창.md").write_text(head.rstrip() + "\n\n", encoding="utf-8")
    return n


def leftovers(dest, m):
    left = {}
    for p in dest.rglob("*"):
        if ".git" in p.relative_to(dest).parts:
            continue
        if p.is_file() and p.suffix.lower() in TEXT:
            t = p.read_text(encoding="utf-8-sig", errors="ignore")
            for k in m:
                if k in t:
                    left.setdefault(k, []).append(str(p.relative_to(dest)))
        for k in m:
            if k in p.name:
                left.setdefault(k, []).append("(이름) " + str(p.relative_to(dest)))
    return left


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=str(SRC.parent / f"{SRC.name}_public"))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    dest = pathlib.Path(a.dest).resolve()
    if dest == SRC or SRC in dest.parents:
        sys.exit("대상이 이 프로젝트 안입니다 — 옆 폴더로 주세요")
    m = scrub_map()
    update = (dest / ".git").is_dir()
    old = (dest / CHANGELOG).read_text(encoding="utf-8") if (dest / CHANGELOG).exists() else ""
    if update:                                   # 업데이트 판 — 스킬만 바꿈
        shutil.rmtree(dest / SKILLS, ignore_errors=True)
        n = copy_skills(dest, m)
        kind = "업데이트 판 (.claude/skills 만 바꿈)"
    else:
        if dest.exists():
            if not a.force:
                sys.exit(f"이미 있음: {dest} (git 저장소가 아님 — 새로 만들려면 --force)")
            shutil.rmtree(dest)
        n = full_build(dest, m)
        kind = "처음 판 (전체)"
    entry = write_changelog(dest, old, m)
    left = leftovers(dest, m)
    print(f"공개판: {dest}\n{kind} · 파일 {n}개 · 바꾼 말 {len(m)}가지")
    print("이번 기록:\n" + (entry.strip() or "(지난 판과 같음)"))
    if left:
        print("남은 작성자 말:")
        for k, fs in left.items():
            print(f"  {k!r}: {len(fs)}곳 — {fs[:3]}")
        sys.exit(1)
    print("남은 작성자 말: 0")


if __name__ == "__main__":
    main()
