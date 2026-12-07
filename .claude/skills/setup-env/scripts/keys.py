# -*- coding: utf-8 -*-
"""API 키 넣기 — 「키 입력해」: Claude 가 키 파일을 작업창에 열고, 사용자가 빈칸("")에 키를 하나씩 붙여 넣고 저장한다.
그다음 「확인해」(또는 Claude 가 바로) check 로 어느 키가 되는지 본다. 키 값은 화면·대화에 내보내지 않는다(이름·결과만).

2026-12-07 사용자 「사용자는 naver_api_keys.json을 가지고 있지 않아. 그냥 api 키만 들고 있지」 ·
「키를 입력해 하면 너가 json 파일을 열어주고 하나씩 넣는게 좋을것 같은데」 · 「하나씩 넣는것은 사용자가 하고」.

  py -3 .claude/skills/setup-env/scripts/keys.py open    # 파일이 없으면 빈칸으로 만들고(있으면 빈 항목만 더함) VS Code 탭으로 엶
  py -3 .claude/skills/setup-env/scripts/keys.py check   # 채운 칸 / 빈칸 + 블로그 검색·데이터랩·월간 검색량·유튜브를 한 번씩 불러 봄
파일 = config/keyword_config.local.json (git 제외). 이미 있는 값은 건드리지 않는다.
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
FILE = ROOT / "config/keyword_config.local.json"
SK = ROOT / ".claude/skills"
FIELDS = [  # (이름, 어디서 받나) — 순서 = 파일에 보이는 순서
    ("NAVER_APIHUB_CLIENT_ID", "① 네이버 API HUB — 블로그 검색·데이터랩"),
    ("NAVER_APIHUB_CLIENT_SECRET", "① 네이버 API HUB"),
    ("NAVER_AD_API_KEY", "② 네이버 검색광고 — 월간 검색량 (액세스라이선스)"),
    ("NAVER_AD_SECRET_KEY", "② 네이버 검색광고 (비밀키)"),
    ("NAVER_AD_CUSTOMER_ID", "② 네이버 검색광고 (CUSTOMER_ID, 숫자만)"),
    ("YOUTUBE_API_KEY", "③ YouTube Data API v3"),
]
GUIDE = "docs/90.reference/97.guides/키워드API_발급가이드_20261123.pdf · 키워드API_발급프롬프트_20261202.md"


def load():
    if not FILE.exists():
        return {}
    return json.loads(FILE.read_text(encoding="utf-8-sig"))


def filled(v):
    return bool(v) and not str(v).startswith("YOUR_")


def cmd_open():
    try:
        d = load()
    except json.JSONDecodeError as e:
        sys.exit(f"KEYS_BAD_JSON {e.lineno}번째 줄 {e.colno}칸 — 따옴표·쉼표가 빠졌는지 보세요 (파일만 열어 둠)")
    added = [k for k, _ in FIELDS if k not in d]
    if added or not FILE.exists():
        out = {k: d.get(k, "") for k, _ in FIELDS}
        out.update({k: v for k, v in d.items() if k not in out})       # 다른 항목(레거시 등)도 그대로
        FILE.parent.mkdir(parents=True, exist_ok=True)
        FILE.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sys.path.insert(0, str(SK / "vscode-tab/scripts"))
    from _vscode import code_cmd
    subprocess.run([code_cmd(), "-r", str(FILE)], check=False)
    d = load()
    print(f"KEYS_OPEN {FILE.relative_to(ROOT).as_posix()}")
    for k, where in FIELDS:
        print(f"  {'✅ 들어 있음' if filled(d.get(k)) else '⬜ 빈칸':10} {k:28} {where}")
    print(f"발급 방법: {GUIDE}")


def cmd_check():
    try:
        d = load()
    except json.JSONDecodeError as e:
        print(f"KEYS_BAD_JSON {e.lineno}번째 줄 {e.colno}칸 — 키 앞뒤 따옴표(\"), 줄 끝 쉼표(,)를 보세요")
        return
    for k, _ in FIELDS:
        v = d.get(k)
        if isinstance(v, str) and v != v.strip():
            d[k] = v.strip()
            print(f"  (앞뒤 공백 지움: {k})")
    if any(isinstance(d.get(k), str) and d.get(k) != load().get(k) for k, _ in FIELDS):
        FILE.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sys.path.insert(0, str(SK / "keyword/scripts"))
    import keyword_cli as K
    import keyword_store as S
    rows = []

    def run(name, need, fn):
        if not all(filled(d.get(k)) for k in need):
            rows.append((name, "⬜ 키 없음", ", ".join(k for k in need if not filled(d.get(k)))))
            return
        try:
            r = fn()
            rows.append((name, "✅ 됨", r))
        except SystemExit as e:
            rows.append((name, "❌ 안 됨", str(e)[:160]))
        except Exception as e:
            rows.append((name, "❌ 안 됨", f"{type(e).__name__}: {str(e)[:160]}"))

    hub = ["NAVER_APIHUB_CLIENT_ID", "NAVER_APIHUB_CLIENT_SECRET"]

    def blog():
        n = K.blogcount("블로그")
        if n is None:
            raise RuntimeError("블로그 검색 실패 (API HUB 에서 「검색」 상품을 신청했는지·ID/SECRET 가 바뀌지 않았는지)")
        return f"「블로그」 문서 {n:,}개"

    def datalab():
        r = K.datalab_daily("블로그", days=7)
        if r is None:
            raise RuntimeError("키 없음")
        return f"최근 {len(r)}일 지수"

    def ad():
        c = str(d.get("NAVER_AD_CUSTOMER_ID", ""))
        if not c.isdigit():
            raise RuntimeError("CUSTOMER_ID 는 숫자만 (검색광고 화면 오른쪽 위 계정 번호, 주소창 번호 아님)")
        r = K.searchad(["블로그"])
        return f"연관 키워드 {len(r)}개"

    def yt():
        req = K._requests()
        r = req.get(f"{S.YT}/i18nRegions", params={"part": "snippet", "key": d["YOUTUBE_API_KEY"]}, timeout=15)
        if r.status_code != 200:
            msg = (r.json().get("error", {}) or {}).get("message", r.text[:120]) if r.headers.get("content-type", "").startswith("application/json") else r.text[:120]
            raise RuntimeError(f"{r.status_code} {msg} (Google Cloud 에서 YouTube Data API v3 를 「사용」으로 켰는지)")
        return "호출 됨"

    run("블로그 검색 (API HUB)", hub, blog)
    run("데이터랩 트렌드 (API HUB)", hub, datalab)
    run("월간 검색량 (검색광고)", ["NAVER_AD_API_KEY", "NAVER_AD_SECRET_KEY", "NAVER_AD_CUSTOMER_ID"], ad)
    run("유튜브 검색 (YouTube)", ["YOUTUBE_API_KEY"], yt)
    print("| 기능 | 결과 | 내용 |\n|---|---|---|")
    for r in rows:
        print(f"| {r[0]} | {r[1]} | {r[2]} |")
    ok = sum(r[1].startswith("✅") for r in rows)
    print(f"KEYS_CHECK {ok}/{len(rows)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"open": cmd_open, "check": cmd_check}.get((sys.argv[1:] or ["check"])[0], cmd_check)()
