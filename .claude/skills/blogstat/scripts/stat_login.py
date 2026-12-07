"""블로그 통계 자동 수집용 로그인 — 사용자가 직접 로그인하고, 스크립트는 기다렸다가 세션만 저장한다.

비밀번호를 입력하지 않는다. 자동화 전용 크롬 프로필(/autopost와 공유)을 화면에 띄워
admin.blog.naver.com 통계 화면에 도착하면 쿠키를 저장하고 닫는다.

    py -3.12 -X utf8 .claude/skills/blogstat/scripts/stat_login.py myblog
"""
from __future__ import annotations

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "autopost", "scripts"))
import session as SS  # noqa: E402


def main():
    blog_id = sys.argv[1] if len(sys.argv) > 1 else "myblog"
    target = f"https://admin.blog.naver.com/{blog_id}/stat/today"
    d = SS.build_driver(headless=False)
    try:
        d.get(target)
        print("[stat_login] 열린 크롬 창에서 직접 로그인해 주세요. 통계 화면이 뜨면 자동으로 저장합니다. (최대 5분)")
        for _ in range(150):
            if d.current_url.startswith(f"https://admin.blog.naver.com/{blog_id}/stat"):
                time.sleep(2)
                SS.save_cookies(d)
                print("[stat_login] 로그인 확인 · 세션 저장 완료")
                return
            time.sleep(2)
        print("[stat_login] 시간 초과 — 로그인이 확인되지 않았습니다.")
    finally:
        d.quit()


if __name__ == "__main__":
    main()
