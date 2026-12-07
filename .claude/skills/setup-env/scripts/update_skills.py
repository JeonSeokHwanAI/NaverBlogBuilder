# -*- coding: utf-8 -*-
"""setup-env 0단계: 스킬 업데이트 — GitHub 의 새 판에서 스킬(.claude/skills)을 받는다 (공개판을 git clone 한 폴더일 때만).

2026-12-07 작성자 「public을 가지고 있는 사람에게 업데이트를 해 주고 싶다」 · 「수정할것은 오로지 skill 외에선 업데이트 해주지 않는다」 ·
「별도로 하는게 아니고 setup-env를 하면 업데이트 할수 있도록」 → /setup-env 가 맨 먼저 이것을 돌리고, 그다음 (새) setup 스크립트를 돌린다.
- git 저장소가 아니거나 origin 이 없으면(작성자 원본·zip 으로 받은 폴더) 조용히 건너뜀: UPDATE_SKIP.
- 새 판은 .claude/skills/ 만 바뀐다 → 내 CLAUDE.md·설정·페르소나·글·대화창·플래너는 그대로.
- 내가 직접 고친 스킬 파일이 새 판과 겹치면: docs/20.working/22.state/update_backup/<시각>/ 에 먼저 복사해 두고 새 판으로 바꾼다.

쓰는 법: py -3 .claude/skills/setup-env/scripts/update_skills.py [--check]   (--check = 받을 것만 보고 바꾸지 않음)
"""
import argparse, datetime, pathlib, shutil, subprocess, sys

PROJ = pathlib.Path(__file__).resolve().parents[4]
SKILLS = ".claude/skills/"
CHANGELOG = ".claude/skills/setup-env/references/업데이트_기록.md"


def git(*x, ok=False):
    r = subprocess.run(["git", "-c", "core.quotepath=off", "-C", str(PROJ), *x], capture_output=True, text=True, encoding="utf-8")
    if r.returncode and not ok:
        sys.exit(f"UPDATE_FAIL git {' '.join(x)}: {(r.stderr or r.stdout).strip()}")
    return (r.stdout or "").rstrip()                  # 앞 공백은 남김 (status 줄 「 M 파일」)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if not (PROJ / ".git").exists() or not git("remote", ok=True).split():
        print("UPDATE_SKIP git clone 으로 받은 공개판이 아님 (업데이트 없이 설치만)")
        return
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if "origin" not in git("remote").split():
        print("UPDATE_SKIP origin 없음")
        return
    f = subprocess.run(["git", "-C", str(PROJ), "fetch", "origin", branch], capture_output=True, text=True, encoding="utf-8")
    if f.returncode:
        print("UPDATE_SKIP 새 판을 못 받음(인터넷?) — 지금 판으로 설치만: " + (f.stderr or "").strip()[:120])
        return
    remote = f"origin/{branch}"
    incoming = [f for f in git("diff", "--name-only", f"HEAD...{remote}").splitlines() if f]
    if not incoming:
        print("UPDATE_LATEST 이미 최신입니다")
        return
    outside = [f for f in incoming if not f.startswith(SKILLS)]
    mine = {l[3:].split(" -> ")[-1].strip('"') for l in git("status", "--porcelain", "-uall").splitlines() if l}
    clash = [f for f in incoming if f in mine]
    log_new = [l for l in git("diff", f"HEAD...{remote}", "--", CHANGELOG, ok=True).splitlines()
               if l.startswith("+") and not l.startswith("+++") and not l.startswith("+<!--")]
    print(f"받을 파일 {len(incoming)}개 (스킬 {len(incoming) - len(outside)} · 스킬 밖 {len(outside)})")
    if outside:
        print("  스킬 밖(작성자 쪽 실수일 수 있음):", outside[:5])
    if clash:
        print(f"  내가 고친 파일 중 새 판과 겹침 {len(clash)}개:", clash[:5])
    print("바뀐 것:\n" + ("\n".join(l[1:] for l in log_new) or "  (기록 없음)"))
    if a.check:
        print("UPDATE_CHECK 바꾸지 않음")
        return
    if clash:
        bk = PROJ / "docs/20.working/22.state/update_backup" / datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        for f in clash:
            s = PROJ / f
            if s.exists():
                (bk / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(s, bk / f)
        tracked = [f for f in clash if git("ls-files", "--", f)]
        if tracked:
            git("checkout", "--", *tracked)
        for f in clash:
            if f not in tracked and (PROJ / f).exists():
                (PROJ / f).unlink()                     # 새 판이 만드는 파일과 이름이 같은 내 새 파일 (백업함)
        print(f"  겹친 내 파일 백업: {bk}")
    r = subprocess.run(["git", "-c", "core.quotepath=off", "-C", str(PROJ), "merge", "--ff-only", remote], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit("UPDATE_FAIL 내 커밋이 있어 바로 받을 수 없음 — Claude 에게 「업데이트가 내 커밋과 겹쳐」라고 알려 주세요\n"
                 + (r.stderr or r.stdout).strip())
    print("UPDATE_OK " + git("log", "-1", "--format=%h %ad", "--date=short") + " — 이어서 setup 스크립트가 새 패키지·확장을 설치")


if __name__ == "__main__":
    main()
