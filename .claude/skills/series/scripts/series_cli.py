"""연재 계획 (config/series/{페르소나}.json) 보기·점검·고치기.

python -X utf8 .claude/skills/series/scripts/series_cli.py show [페르소나]
                                                     check [페르소나]
                                                     next [시리즈] [--persona 이름]
                                                     set <시리즈> <화> 칸=값 ... [--persona 이름]
                                                     add <시리즈> 칸=값 ... [--persona 이름]
                                                     done <시리즈> <화> <글.md> [--persona 이름]
                                                     load <json> [--persona 이름]
시리즈 = id 또는 제목 일부. 칸 materials 는 「|」로 여러 개.
"""
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DIR = ROOT / "config" / "series"
BAK = ROOT / "docs" / "20.working" / "22.state" / "series_bak"
ACTIVE = ROOT / "docs" / "20.working" / "22.state" / ".active_persona.json"
KINDS = ("검색", "공유", "둘다", "실험")
MIX = {"검색": 60, "공유": 30, "실험": 10}
FIELDS = ("title", "opponent", "set", "angle", "angle_type", "me_piece", "materials",
          "search", "kind", "info_gain", "status", "post", "memo")


def die(msg):
    print(f"STOP: {msg}")
    sys.exit(1)


def active_persona():
    try:
        return json.loads(ACTIVE.read_text(encoding="utf8"))["active"]
    except (OSError, ValueError, KeyError):
        die("활성 페르소나가 없음 → /persona use <이름>")


def path_of(persona):
    return DIR / f"{persona}.json"


def load(persona):
    p = path_of(persona)
    if not p.exists():
        die(f"계획 없음: {p.relative_to(ROOT)} → /series 로 처음 잡기")
    return json.loads(p.read_text(encoding="utf8"))


def save(persona, data):
    p = path_of(persona)
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        BAK.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, BAK / f"{persona}_{datetime.now():%Y%m%d_%H%M%S}.json")
    data["updated_at"] = datetime.now().isoformat(timespec="seconds")
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(f"저장: {p.relative_to(ROOT)}")


def find_series(data, key):
    hits = [s for s in data.get("series", []) if key in (s.get("id", ""), s.get("title", "")) or key in s.get("title", "")]
    if len(hits) != 1:
        die(f"시리즈 「{key}」 {len(hits)}개 일치 — " + ", ".join(s.get("id", "") for s in data.get("series", [])))
    return hits[0]


def find_ep(series, no):
    for e in series.get("episodes", []):
        if str(e.get("no")) == str(no):
            return e
    die(f"{series.get('title')} {no}화 없음")


def apply_kv(ep, pairs):
    for kv in pairs:
        if "=" not in kv:
            die(f"칸=값 꼴이 아님: {kv}")
        k, v = kv.split("=", 1)
        if k not in FIELDS:
            die(f"모르는 칸: {k} (가능: {', '.join(FIELDS)})")
        if k == "kind" and v and v not in KINDS:
            die(f"kind 는 {'/'.join(KINDS)}")
        ep[k] = [x.strip() for x in v.split("|") if x.strip()] if k == "materials" else v


def cut(s, n=28):
    s = str(s or "")
    return s if len(s) <= n else s[: n - 1] + "…"


def show(data):
    print(f"# 연재 계획 — {data.get('persona')} ({data.get('blog_id', '')})  갱신 {data.get('updated_at', '')}")
    pillars = data.get("pillars", [])
    if pillars:
        print("\n## 기둥")
        for p in pillars:
            print(f"- {p.get('name')} [{p.get('status', '')}] {p.get('why', '')}")
    mix = data.get("mix")
    if mix:
        print(f"\n비율 목표: {mix}")
    for s in data.get("series", []):
        print(f"\n## {s.get('title')} ({s.get('id')}) — 기둥: {s.get('pillar', '')} · 상태: {s.get('status', '')}")
        print(f"핵심 한 줄: {s.get('core_line', '')}")
        fx = s.get("fixed", {})
        if fx:
            print("고정 틀: " + " · ".join(f"{k}={v}" for k, v in fx.items()))
        print("\n| 화 | 상대·소재 | 세트 | 각도 | 나의 한 조각 | 종류 | 검색어 | 상태 |")
        print("|---|---|---|---|---|---|---|---|")
        for e in s.get("episodes", []):
            print(f"| {e.get('no')} | {cut(e.get('opponent'), 20)} | {e.get('set', '')} | {cut(e.get('angle'))} | "
                  f"{cut(e.get('me_piece'))} | {e.get('kind', '')} | {cut(e.get('search'), 16)} | {e.get('status', '')} |")


def check(data):
    out = []
    count = {k: 0 for k in KINDS}
    total = 0
    for s in data.get("series", []):
        eps = s.get("episodes", [])
        pieces = {}
        for i, e in enumerate(eps):
            t = e.get("angle_type", "")
            if i and t and t == eps[i - 1].get("angle_type"):
                out.append(f"고침 · {s['title']} {e['no']}화: 앞 화와 같은 각도({t}) — 같은 구조 반복")
            mp = e.get("me_piece", "")
            if mp:
                if mp in pieces:
                    out.append(f"확인 · {s['title']} {e['no']}화: 나의 한 조각이 {pieces[mp]}화와 같음")
                pieces.setdefault(mp, e["no"])
            if not e.get("materials"):
                out.append(f"확인 · {s['title']} {e['no']}화: 재료 없음")
            k = e.get("kind", "")
            if not k:
                out.append(f"확인 · {s['title']} {e['no']}화: 종류(검색/공유) 없음")
            else:
                count[k] += 1
                total += 1
            if k in ("검색", "둘다") and not e.get("search"):
                out.append(f"확인 · {s['title']} {e['no']}화: 검색형인데 검색어 없음")
            if e.get("status") == "쓰는중" and k in ("검색", "둘다") and not e.get("info_gain"):
                out.append(f"고침 · {s['title']} {e['no']}화: 정보 이득 한 문장 없음 — 못 쓰면 소재·검색어를 바꾼다")
    print("## 점검")
    print("\n".join(out) if out else "고칠 것 없음")
    if total:
        searchy = count["검색"] + count["둘다"]
        sharey = count["공유"] + count["둘다"]
        print(f"\n## 비율 (출발점 검색 {MIX['검색']} · 공유 {MIX['공유']} · 실험 {MIX['실험']}, 강제 아님)")
        print(f"검색이 걸린 화 {searchy}/{total} ({searchy * 100 // total}%) · 공유가 걸린 화 {sharey}/{total} ({sharey * 100 // total}%) · 실험 {count['실험']}")
        if searchy * 100 // total < 30:
            print("확인 · 검색으로 들어올 길이 적음 — 새 블로그면 소재를 고를 때 찾는 말을 더 보자")


def card(s, e):
    print(f"# 다음 화 — {s['title']} {e['no']}화")
    print(f"핵심 한 줄: {s.get('core_line', '')}")
    for k, label in (("opponent", "상대·소재"), ("set", "세트"), ("angle", "각도"), ("angle_type", "각도 종류"),
                     ("me_piece", "나의 한 조각"), ("kind", "종류"), ("search", "검색어"), ("info_gain", "정보 이득"), ("memo", "메모")):
        print(f"- {label}: {e.get(k, '') or '(비어 있음)'}")
    if s.get("must"):
        print("- 꼭 넣을 것 (시리즈 필수):")
        for m in s["must"]:
            print(f"  - {m}")
    fx = s.get("fixed", {})
    if fx:
        print("- 고정 틀: " + " · ".join(f"{k}={v}" for k, v in fx.items()))
    print("- 재료:")
    for m in e.get("materials", []):
        p = Path(m)
        print(f"  - {m}{'' if p.exists() else '  (없음!)'}")


def main(argv):
    persona = None
    if "--persona" in argv:
        i = argv.index("--persona")
        persona = argv[i + 1]
        del argv[i:i + 2]
    if not argv:
        print(__doc__)
        return
    cmd, args = argv[0], argv[1:]
    if cmd in ("show", "check") and args:
        persona = args[0]
    persona = persona or active_persona()
    if cmd == "load":
        if not args:
            die("load <json>")
        data = json.loads(Path(args[0]).read_text(encoding="utf8"))
        data["persona"] = persona
        save(persona, data)
        show(data)
        return
    data = load(persona)
    if cmd == "show":
        show(data)
    elif cmd == "check":
        check(data)
    elif cmd == "next":
        sers = [find_series(data, args[0])] if args else data.get("series", [])
        for s in sers:
            for e in s.get("episodes", []):
                if e.get("status", "계획") in ("계획", "쓰는중"):
                    card(s, e)
                    return
        print("남은 화 없음 — 다음 화를 더하자 (add)")
    elif cmd == "set":
        if len(args) < 3:
            die("set <시리즈> <화> 칸=값 ...")
        s = find_series(data, args[0])
        apply_kv(find_ep(s, args[1]), args[2:])
        save(persona, data)
        check(data)
    elif cmd == "add":
        if len(args) < 2:
            die("add <시리즈> 칸=값 ...")
        s = find_series(data, args[0])
        eps = s.setdefault("episodes", [])
        ep = {"no": (max([int(e["no"]) for e in eps if str(e["no"]).isdigit()]) + 1) if eps else 1, "status": "계획"}
        apply_kv(ep, args[1:])
        eps.append(ep)
        save(persona, data)
        check(data)
    elif cmd == "done":
        if len(args) < 3:
            die("done <시리즈> <화> <글.md>")
        s = find_series(data, args[0])
        e = find_ep(s, args[1])
        e["status"], e["post"] = "씀", args[2]
        e["done_at"] = datetime.now().isoformat(timespec="seconds")
        save(persona, data)
        check(data)
    else:
        die(f"모르는 명령: {cmd}")


if __name__ == "__main__":
    main(sys.argv[1:])
