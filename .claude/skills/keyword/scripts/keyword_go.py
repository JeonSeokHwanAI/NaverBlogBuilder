"""「키워드 ○○」 = API 조사 → 저장 → 키워드 탭 열기. 이 하나뿐이다 (2026-11-30 사용자: 「하나로 통일해라」)

  조사는 NAVER API와 YouTube API로만 한다. 조사가 60초를 넘으면 까닭을 적고 스스로 끝난다.
사용: py -3.12 -X utf8 keyword_go.py "키워드1,키워드2"   (키워드 1개면 상세 탭, 여러 개면 목록 탭)
  오늘 이미 조사한 키워드는 다시 조사하지 않는다(다시 하려면 --again). 같은 탭이 열려 있으면 새로 열지 않고 앞으로만 가져온다.
"""
import os
import subprocess
import sys
import threading
import time
import traceback

LIMIT = 60


def _stop():
    print(f"\n중단: 조사 {LIMIT}초 초과. 멈춘 곳:")
    for tid, fr in sys._current_frames().items():
        if tid != threading.get_ident():
            s = traceback.extract_stack(fr)
            own = [x for x in s if "keyword" in x.filename] or s[-1:]
            print(f"  {os.path.basename(own[-1].filename)}:{own[-1].lineno} {own[-1].line}")
    sys.stdout.flush()
    os._exit(2)


def main():
    t0 = time.time()
    again = "--again" in sys.argv
    kws = [k.strip() for k in ",".join(a for a in sys.argv[1:] if a != "--again").split(",") if k.strip()]
    if not kws:
        sys.exit("키워드를 적어 주세요")
    timer = threading.Timer(LIMIT * len(kws), _stop)
    timer.daemon = True
    timer.start()
    import keyword_cli as K
    import keyword_store as S
    S.use_persona(None)
    fresh = False
    for kw in kws:
        old = [x for x in S.history_for(kw) if x[0]["date"] == time.strftime("%Y-%m-%d")]
        if old and not again:
            rec, fn = old[0]
            print("오늘 조사한 기록을 씁니다")
        else:
            rec, fn = S.track(kw)
            fresh = True
        g, s = S.golden(rec)
        print(f"- {kw}: {rec['summary']} · 30일 새 글 {rec['recent_posts']:,}{'(상한)' if rec['recent_capped_since'] else ''} · 새 글÷검색 {s}")
        h = rec.get("home")
        print("  홈판: " + (f"{h['at']} 기록 · 그대로 {h['levels'][0]} · 낱말 모두 {h['levels'][1]} · 이어지는 말 {h['levels'][2]}" if h else "기록 없음"))
    timer.cancel()
    print(f"조사 {time.time() - t0:.1f}초")
    sys.stdout.flush()
    page = os.path.join(S.DETAIL_DIR, fn + ".html") if len(kws) == 1 else os.path.join(S.OUT_DIR, "키워드목록.html")
    rel = os.path.relpath(page, K.ROOT).replace("\\", "/")
    print("화면:", rel)
    sys.stdout.flush()
    if not fresh and len(kws) == 1:
        ps = ["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File"]
        sd = os.path.join(K.ROOT, ".claude", "skills", "vscode-browser", "scripts")
        try:
            got = subprocess.run(ps + [os.path.join(sd, "wb_find.ps1"), "-Type", "TabItem"], cwd=K.ROOT, timeout=15,
                                 capture_output=True, stdin=subprocess.DEVNULL).stdout
            title = f"{kws[0]} · 키워드 기록"
            if any(title in got.decode(c, "ignore") for c in ("utf-8", "cp949")):
                r = subprocess.run(ps + [os.path.join(sd, "wb_press.ps1"), "-Name", title, "-Type", "TabItem", "-Like", "-Last"],
                                   cwd=K.ROOT, timeout=15, capture_output=True, stdin=subprocess.DEVNULL)
                if r.returncode == 0:
                    print("열려 있던 탭을 앞으로 가져옴")
                    next_step(kws)
                    return
        except subprocess.SubprocessError:
            pass  # 못 찾으면 새로 연다
    cmd = [sys.executable, "-X", "utf8", os.path.join(K.ROOT, ".claude", "skills", "vscode-tab", "scripts", "open_page.py"), rel]
    try:
        subprocess.run(cmd, cwd=K.ROOT, timeout=40, check=True, stdin=subprocess.DEVNULL)
    except subprocess.SubprocessError as e:
        sys.exit(f"탭 열기 실패: {type(e).__name__}")
    next_step(kws)


def next_step(kws):
    # 2026-12-07 사용자 「키워드 검색하면 제목5개 추천해야하잖아. 왜 안하지?」 — 조사만 하고 끝내지 않게 출력에 다음 일을 박는다
    print(f"\n다음: 추천 제목 5개 — {', '.join(kws)} (keyword SKILL.md 2번 advise: 상세 데이터로 제목 5개 만들고 저장 → 답에 결과 한 줄 + 제목 5개. 묻지 말고 바로)")
    sys.stdout.flush()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
