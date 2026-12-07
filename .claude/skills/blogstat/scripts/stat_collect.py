"""네이버 블로그 통계 자동 수집 (읽기 전용) — 내 블로그의 월간 통계를 JSON으로 저장.

공식 API가 없어 블로그 통계 화면(blog.stat.naver.com)이 쓰는 데이터 주소를 로그인 세션으로 읽는다.
비공식 방식이라 네이버가 화면을 바꾸면 깨질 수 있다. 설정 변경·글 수정 등은 하지 않는다.

로그인 세션은 /autopost와 같은 자동화 프로필·쿠키(~/.config/naverblog/session.json)를 쓴다.
세션이 만료되면 stat_login.py로 다시 로그인한다.

    py -3.12 -X utf8 .claude/skills/blogstat/scripts/stat_collect.py myblog            # 지난달
    py -3.12 -X utf8 .claude/skills/blogstat/scripts/stat_collect.py myblog --month 2026-10
저장: docs/20.working/21.scraped/{blog_id}/stat_{YYYYMM}.json
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import sys
import time
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "autopost", "scripts"))
import session as SS  # noqa: E402
from selenium import webdriver  # noqa: E402
from selenium.webdriver.chrome.service import Service  # noqa: E402
from webdriver_manager.chrome import ChromeDriverManager  # noqa: E402

BASE = "https://blog.stat.naver.com/api/blog/"
# 이름: (데이터 주소, 기간 단위)
ENDPOINTS = {
    "views": ("visit/cv", "MONTH"),               # 월별 조회수 (최근 13개월이 함께 옴)
    "visitors": ("visit/uv", "MONTH"),            # 순방문자
    "revisit": ("visit/revisit", "MONTH"),        # 재방문율
    "duration": ("visit/averageDuration", "MONTH"),  # 평균 사용 시간
    "referer": ("user/referer/total", "MONTH"),   # 유입 경로
    "search": ("user/referer/search", "MONTH"),   # 검색 유입어
    "demo": ("user/demoCv", "MONTH"),             # 성별·연령 (조회수 기준)
    "device": ("user/device/mobile", "MONTH"),    # 기기
    "rank_views": ("rank/cvContentPc", "MONTH"),  # 글별 조회수 순위
    "rank_likes": ("rank/likePc", "MONTH"),       # 공감 순위
    "rank_comments": ("rank/commentPc", "MONTH"), # 댓글 순위
    "average": ("average/upperGroup", "MONTH"),   # 블로그 평균 데이터
}
FETCH = ("const cb=arguments[arguments.length-1];"
         "fetch(arguments[0],{credentials:'include'}).then(r=>r.text()).then(cb).catch(e=>cb('ERR '+e));")


def last_month() -> str:
    first = date.today().replace(day=1)
    return (first - timedelta(days=1)).replace(day=1).strftime("%Y-%m")


def driver():
    o = webdriver.ChromeOptions()
    o.add_argument(f"--user-data-dir={SS._profile_dir()}")
    o.add_argument("--profile-directory=Default")
    o.add_argument("--headless=new")
    o.add_argument("--window-size=1400,1000")
    o.add_argument("--disable-blink-features=AutomationControlled")
    o.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    o.add_experimental_option("excludeSwitches", ["enable-automation"])
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=o)


def collect(blog_id: str, month: str) -> dict:
    d = driver()
    try:
        d.get("https://www.naver.com"); time.sleep(1)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            SS.load_cookies(d)
        d.get(f"https://blog.stat.naver.com/blog/visit/cv?blogId={blog_id}&isIE8=false"); time.sleep(3)
        if "nid.naver.com" in d.current_url:
            raise SystemExit("로그인 세션 만료 — `py -3.12 -X utf8 .claude/skills/blogstat/scripts/stat_login.py %s` 로 다시 로그인하세요." % blog_id)
        d.set_script_timeout(25)
        out = {"blog_id": blog_id, "month": month, "collected_at": time.strftime("%Y-%m-%d %H:%M"), "data": {}}
        for name, (path, unit) in ENDPOINTS.items():
            url = f"{BASE}{path}?timeDimension={unit}&startDate={month}-01&exclude="
            txt = d.execute_async_script(FETCH, url)
            try:
                j = json.loads(txt)
                out["data"][name] = {sd["dataId"]: sd.get("data") for sd in j["result"]["statDataList"]}
            except Exception:
                out["data"][name] = {"_error": txt[:200]}
            time.sleep(0.4)
        return out
    finally:
        d.quit()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blog_id")
    ap.add_argument("--month", default=last_month(), help="YYYY-MM (기본: 지난달)")
    a = ap.parse_args()
    res = collect(a.blog_id, a.month)
    path = os.path.join(ROOT, "docs", "20.working", "21.scraped", a.blog_id, f"stat_{a.month.replace('-', '')}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    ok = [k for k, v in res["data"].items() if "_error" not in v]
    bad = [k for k, v in res["data"].items() if "_error" in v]
    print(f"[stat] {a.blog_id} {a.month} 수집 {len(ok)}/{len(ENDPOINTS)} → {os.path.relpath(path, ROOT)}")
    if bad:
        print("[stat] 실패:", bad)


if __name__ == "__main__":
    main()
