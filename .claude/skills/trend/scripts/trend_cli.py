"""
trend 스킬용: 설정/데이터랩 API (IO 전용)

config 상태 확인·setup 저장·네이버 데이터랩 API 호출 등 결정적 작업만 처리한다.
트렌드 종합·골든키워드 판정·콘텐츠 아이디어는 LLM(opus)이 담당한다.
(WebSearch 기반 분석도 LLM 영역)

사용법:
    python trend_cli.py config                                  # API 설정 상태
    python trend_cli.py setup --client-id X --client-secret Y [--source both] [--category IT] [--period week]
    python trend_cli.py datalab "키워드1,키워드2" [--start 2026-01-01] [--end 2026-05-20] [--unit week]
"""

import os
import sys
import json
import argparse
from datetime import datetime, timedelta

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
CFG = os.path.join(ROOT, "config", "trend_config.json")              # git 추적 템플릿 (키 넣지 않음)
CFG_LOCAL = os.path.join(ROOT, "config", "trend_config.local.json")  # 실제 키 (gitignore)
KW_LOCAL = os.path.join(ROOT, "config", "keyword_config.local.json") # 검색 API 키 공유용


def _load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    return {}


def _ok(v):
    return bool(v) and not str(v).startswith("YOUR_")


def read_cfg():
    """키 우선순위: 환경변수 NAVER_DATALAB_CLIENT_ID/SECRET > trend_config.local.json
    > keyword_config.local.json의 NAVER_BLOG_CLIENT_* (developers.naver.com 앱 하나로 검색·데이터랩 공용)
    > trend_config.json(템플릿)"""
    cfg = _load(CFG)
    local = _load(CFG_LOCAL)
    nd = dict(cfg.get("naver_datalab", {}))
    for k, v in local.items():
        if k == "naver_datalab":
            nd.update({kk: vv for kk, vv in v.items() if vv})
        else:
            cfg[k] = v
    if not (_ok(nd.get("client_id")) and _ok(nd.get("client_secret"))):
        kw = _load(KW_LOCAL)
        if _ok(kw.get("NAVER_BLOG_CLIENT_ID")) and _ok(kw.get("NAVER_BLOG_CLIENT_SECRET")):
            nd = {"client_id": kw["NAVER_BLOG_CLIENT_ID"], "client_secret": kw["NAVER_BLOG_CLIENT_SECRET"]}
    if os.environ.get("NAVER_DATALAB_CLIENT_ID"):
        nd["client_id"] = os.environ["NAVER_DATALAB_CLIENT_ID"]
    if os.environ.get("NAVER_DATALAB_CLIENT_SECRET"):
        nd["client_secret"] = os.environ["NAVER_DATALAB_CLIENT_SECRET"]
    if not (_ok(nd.get("client_id")) and _ok(nd.get("client_secret"))):
        nd = {}
    cfg["naver_datalab"] = nd
    return cfg


def cmd_config():
    c = read_cfg()
    if not c:
        print("trend_config.json 없음 — `/trend setup` 필요 (WebSearch만 사용 가능)")
        return
    ep = datalab_endpoint()
    kind = "미설정" if not ep else ("설정됨 — API HUB" if "apigw" in ep[0] else "설정됨 — 개발자센터(레거시)")
    print(f"네이버 데이터랩 API: {kind}")
    print(f"source: {c.get('source', 'both')}")
    print(f"default_category: {c.get('default_category', '')}")
    print(f"period: {c.get('period', '')}")


def cmd_setup(args):
    # 키는 gitignore된 local 파일에만 저장한다 (trend_config.json은 템플릿)
    cfg = {
        "naver_datalab": {"client_id": args.client_id, "client_secret": args.client_secret},
        "source": args.source,
        "default_category": args.category,
        "period": args.period,
    }
    os.makedirs(os.path.dirname(CFG_LOCAL), exist_ok=True)
    with open(CFG_LOCAL, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    print(f"저장 완료: config/trend_config.local.json (source={args.source})")


APIHUB_DATALAB = "https://naverapihub.apigw.ntruss.com/search-trend/v1/search"


def datalab_endpoint():
    """NAVER API HUB 키(keyword_config.local.json의 NAVER_APIHUB_*) 우선, 없으면 레거시 개발자센터 키."""
    kw = _load(KW_LOCAL)
    hid = os.environ.get("NAVER_APIHUB_CLIENT_ID") or kw.get("NAVER_APIHUB_CLIENT_ID")
    hsec = os.environ.get("NAVER_APIHUB_CLIENT_SECRET") or kw.get("NAVER_APIHUB_CLIENT_SECRET")
    if _ok(hid) and _ok(hsec):
        return APIHUB_DATALAB, {"X-NCP-APIGW-API-KEY-ID": hid, "X-NCP-APIGW-API-KEY": hsec}
    nd = read_cfg().get("naver_datalab", {})
    if nd.get("client_id") and nd.get("client_secret"):
        return ("https://openapi.naver.com/v1/datalab/search",
                {"X-Naver-Client-Id": nd["client_id"], "X-Naver-Client-Secret": nd["client_secret"]})
    return None


def cmd_datalab(args):
    ep = datalab_endpoint()
    if not ep:
        sys.exit("데이터랩 API 키가 없습니다 — NAVER API HUB 키를 config/keyword_config.local.json에 넣으세요. (WebSearch로 대체)")
    url, auth = ep
    try:
        import requests
    except ImportError:
        sys.exit("requests 미설치")

    end = args.end or datetime.now().strftime("%Y-%m-%d")
    start = args.start or (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")
    keywords = [k.strip() for k in args.keywords.split(",") if k.strip()]
    groups = [{"groupName": k, "keywords": [k]} for k in keywords[:5]]
    body = {"startDate": start, "endDate": end, "timeUnit": args.unit, "keywordGroups": groups}

    try:
        r = requests.post(url, headers={**auth, "Content-Type": "application/json"},
                          json=body, timeout=10)
        r.raise_for_status()
    except Exception as e:
        sys.exit(f"데이터랩 API 호출 실패: {e}")

    data = r.json()
    print(f"## 데이터랩 검색어 트렌드 ({start} ~ {end}, {args.unit})\n")
    for res in data.get("results", []):
        pts = res.get("data", [])
        last = pts[-1]["ratio"] if pts else 0
        peak = max((p["ratio"] for p in pts), default=0)
        print(f"- {res.get('title')}: 최근 지수 {last:.1f} / 최고 {peak:.1f} (n={len(pts)})")


def main():
    ap = argparse.ArgumentParser(description="trend 설정/데이터랩 (IO 전용)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("config")
    sp = sub.add_parser("setup")
    sp.add_argument("--client-id", required=True)
    sp.add_argument("--client-secret", required=True)
    sp.add_argument("--source", default="both", choices=["api", "web", "both"])
    sp.add_argument("--category", default="IT")
    sp.add_argument("--period", default="week")
    sp = sub.add_parser("datalab")
    sp.add_argument("keywords")
    sp.add_argument("--start"); sp.add_argument("--end"); sp.add_argument("--unit", default="week")
    args = ap.parse_args()

    if args.cmd == "config": cmd_config()
    elif args.cmd == "setup": cmd_setup(args)
    elif args.cmd == "datalab": cmd_datalab(args)


if __name__ == "__main__":
    main()
