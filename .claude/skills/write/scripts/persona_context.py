"""
write 스킬용: 활성 페르소나 통합 컨텍스트 로더 (IO 전용)

활성 페르소나 → 페르소나 JSON → context_file → Naver Blog Writer 가이드를
한 번에 읽어 통합 출력한다. 창작은 하지 않는다 (본문/제목/이미지/태그는 LLM 담당).

사용법:
    python persona_context.py          # 사람이 읽기 좋은 통합 컨텍스트
    python persona_context.py --json   # 원본 데이터를 JSON으로
    python persona_context.py --type "글 형태"   # + 그 글 형태 파일 (페르소나 JSON post_types)
    python persona_context.py --type "글 형태" --series series-id   # + 시리즈 필수·기록 파일
"""

import os
import sys
import json
import argparse

# 이 스크립트는 .claude/skills/write/scripts/ 에 위치 → 4단계 상위가 프로젝트 루트
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
STATE = os.path.join(ROOT, "docs", "20.working", "22.state", ".active_persona.json")
PERSONA_DIR = os.path.join(ROOT, "config", "personas")
CONTEXT_DIR = os.path.join(ROOT, "docs", "90.reference", "93.context")
GUIDE = os.path.join(CONTEXT_DIR, "Naver Blog Writer.md")
# 제목·대표사진·첫 문장·구조 기준 (우선순위: 페르소나 > 이 문서 > Naver Blog Writer)
EXPOSURE = os.path.join(CONTEXT_DIR, "네이버 노출 기준.md")


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def resolve_context_file(stored):
    """persona JSON의 context_file 경로 해석 (옛 경로면 93.context로 폴백)"""
    if not stored:
        return None
    p = os.path.join(ROOT, stored)            # 1) ROOT 기준 그대로
    if os.path.exists(p):
        return p
    alt = os.path.join(CONTEXT_DIR, os.path.basename(stored))  # 2) 93.context 폴백
    if os.path.exists(alt):
        return alt
    return None


def load_bundle():
    if not os.path.exists(STATE):
        sys.exit("활성 페르소나가 없습니다. /persona use <이름> 으로 먼저 설정하세요.")
    active = read_json(STATE).get("active")
    if not active:
        sys.exit("활성 페르소나가 비어 있습니다.")

    persona_path = os.path.join(PERSONA_DIR, f"{active}.json")
    if not os.path.exists(persona_path):
        sys.exit(f"페르소나 파일을 찾을 수 없습니다: {persona_path}")
    persona = read_json(persona_path)

    ctx_path = resolve_context_file(persona.get("context_file"))
    return {
        "active_persona": active,
        "persona": persona,
        "context_file_path": ctx_path,
        "context_file_text": read_text(ctx_path) if ctx_path else "",
        "guide_path": GUIDE if os.path.exists(GUIDE) else None,
        "guide_text": read_text(GUIDE) if os.path.exists(GUIDE) else "",
        "exposure_text": read_text(EXPOSURE) if os.path.exists(EXPOSURE) else "",
    }


def type_block(persona, tname, series_id):
    """글 형태 파일(post_types) + 시리즈(config/series) 를 붙인다. 형태를 안 주면 목록만."""
    types = persona.get("post_types", [])
    if not types:
        return []
    if not tname:
        out = ["", "## 글 형태 — 쓰기 전에 하나 고른다 (--type 이름)"]
        out += [f"- {x['name']}: {x.get('when','')} → {x['file']}" for x in types]
        return out
    hit = [x for x in types if x["name"] == tname]
    if not hit:
        sys.exit(f"글 형태 '{tname}' 없음. 있는 것: {', '.join(x['name'] for x in types)}")
    t = hit[0]
    fp = os.path.join(ROOT, t["file"])
    out = ["", f"## 글 형태: {t['name']} ({t['file']})", read_text(fp) if os.path.exists(fp) else "(파일 없음!)"]
    sid = series_id or (t.get("series") or [None])[0]
    sp = os.path.join(ROOT, "config", "series", f"{persona.get('name','')}.json")
    if sid and os.path.exists(sp):
        for s in read_json(sp).get("series", []):
            if s.get("id") == sid:
                out += ["", f"## 시리즈: {s.get('title','')} — 꼭 넣을 것"]
                out += [f"- {m}" for m in s.get("must", [])] or ["- (없음)"]
                rf = s.get("record_file")
                if rf and os.path.exists(os.path.join(ROOT, rf)):
                    out += ["", f"## 시리즈 기록 ({rf})", read_text(os.path.join(ROOT, rf))]
    return out


def main():
    ap = argparse.ArgumentParser(description="활성 페르소나 통합 컨텍스트 로더")
    ap.add_argument("--json", action="store_true", help="원본 데이터를 JSON으로 출력")
    ap.add_argument("--type", help="글 형태 이름 (페르소나 JSON post_types)")
    ap.add_argument("--series", help="시리즈 id (없으면 글 형태의 첫 시리즈)")
    args = ap.parse_args()

    b = load_bundle()
    if args.json:
        print(json.dumps(b, ensure_ascii=False, indent=2))
        return

    p = b["persona"]
    style = p.get("style", {})
    prof = p.get("profile", {})
    out = [
        f"# 활성 페르소나: {b['active_persona']}",
        f"- 닉네임: {prof.get('nickname','')}",
        ("- 시작 문구: 없음 — 인사말(안녕하세요, …입니다)로 시작하지 않는다" if style.get("opening") == "" else
         f"- 시작 문구: {style.get('opening') or ('안녕하세요, ' + prof.get('nickname','') + '입니다.')}"),
        f"- 톤: {style.get('tone','')}",
        f"- 어투: {style.get('formality','')}",
        f"- 글쓰기 패턴: {', '.join(style.get('writing_patterns', []))}",
        f"- 자주 쓰는 표현: {', '.join(style.get('favorite_expressions', []))}",
        f"- 글 구조: {style.get('content_structure','')}",
        *( [f"- 독자 지칭: {style['reader_address']}"] if style.get("reader_address") else [] ),
        *( [f"- 독자 감정: {style['reader_emotion']}"] if style.get("reader_emotion") else [] ),
        *( [f"- 쓰지 않는 것: {', '.join(style['avoid'])}"] if style.get("avoid") else [] ),
        f"- 평균 길이: {style.get('average_length','')}",
        f"- 페르소나: {p.get('persona','')}",
        # 앞 화에서 굳어진 꼴(작성자가 고쳐 준 것) — 글 쓸 때 바로 적용 (12-11 「패턴이 있구나 하면 json에 넣어놔야지」)
        *( ["", f"## 글 뼈대 (skeleton, {p['skeleton'].get('근거','')})", *[f"- {x}" for x in p["skeleton"].get("순서", [])],
            f"- 분량: {p['skeleton'].get('분량','')}",
            "- 쓴 뒤 반드시: py -3 -X utf8 .claude/skills/write/scripts/pattern_check.py \"<글.md>\" → 앞 화와 같은 꼴인지·놓친 것 검수"] if p.get("skeleton") else [] ),
        *( ["", "## 굳어진 꼴 (patterns, 그대로 적용)", *[f"- {x}" for x in p["patterns"]]] if p.get("patterns") else [] ),
        "",
        f"## 페르소나 상세 문서 ({b['context_file_path'] or '없음'})",
        b["context_file_text"] or "(없음)",
        *type_block(p, args.type, args.series),
        "",
        "## 네이버 노출 기준 (아래 Naver Blog Writer 와 부딪히면 이 기준, 페르소나와 부딪히면 페르소나)",
        b["exposure_text"] or "(없음)",
        "",
        f"## Naver Blog Writer 가이드 ({b['guide_path'] or '없음'})",
        b["guide_text"] or "(없음)",
    ]
    print("\n".join(out))


if __name__ == "__main__":
    main()
