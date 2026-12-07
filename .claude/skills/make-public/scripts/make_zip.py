# -*- coding: utf-8 -*-
"""공유자료 zip 만들기 — 공개판(<폴더>_public, .git 포함) + 견본 모음을 한 파일로.

2026-12-07 사용자 「압축파일은 이게 제일 중요한데 … 포토샵하고 모션, 인스타 모은거 하나도 없단 말이가?」
- 공개판 전체(.git 포함 → 받은 사람도 /setup-env 로 업데이트) +
- 견본 모음(공개 GitHub 에는 안 올림 — 남의 블로그·인스타 이미지라서, zip 으로만 나눔):
    docs/90.reference/92.clips/thumbnails/   썸네일 견본 (블로그 대표 사진 모음)
    docs/90.reference/92.clips/reels/        인스타 릴스 참고 모음 (갤러리 index.html)
  포토샵(포토크래프트 견본·기법)·모션 견본은 공개판에 이미 들어 있다 (97.guides · photocraft/references).
- 넣기 전에 견본 모음의 글 파일에 작성자 말(make_public 의 바꿀 말 목록)이 있으면 바꿔 넣는다.
- 끝에 zip 안에 네 가지 견본이 다 있는지 확인하고 표로 보여 준다.

쓰는 법: py -3 .claude/skills/make-public/scripts/make_zip.py [--out <zip>]
  기본 = G:/내 드라이브/공유자료/<폴더>_<YYYYMMDD>.zip 이 아니라, 이 폴더 두 단계 위의 「공유자료」 폴더 (없으면 --out 필수)
"""
import argparse, datetime, filecmp, os, time, pathlib, shutil, subprocess, sys, tempfile, zipfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_public as MP  # noqa: E402

SRC = MP.SRC
PUB = SRC.parent / f"{SRC.name}_public"
EXTRAS = ["docs/90.reference/92.clips/thumbnails", "docs/90.reference/92.clips/reels",
          "docs/90.reference/97.guides/설치매뉴얼"]   # 설치 매뉴얼(PDF) — 공개판 업데이트는 스킬만 바꿔서 여기서 넣음 (12-07)
CHECK = {  # 받은 사람이 「○○ 견본 열어」로 여는 것 — zip 안에 있어야 함
    "포토샵 (포토크래프트 견본)": "docs/90.reference/97.guides/포토크래프트_견본.html",
    "모션 견본": "docs/90.reference/97.guides/motion/motion.html",
    "인스타 릴스 모음": "docs/90.reference/92.clips/reels/index.html",
    "썸네일 견본": "docs/90.reference/92.clips/thumbnails/",
    "설치 매뉴얼 (PDF)": "docs/90.reference/97.guides/설치매뉴얼/NaverBlogBuilder_설치매뉴얼.pdf",
}
TOP = "NaverBlogBuilder"
T0 = time.time()


def lap(msg):
    print(f"[{time.time() - T0:5.0f}초] {msg}", flush=True)


def go_quiet():
    """PC 가 뻗지 않게(12-07 「압축하는데 쓸데없는 리소스」) — CPU·디스크 순서를 뒤로 미룬다. robocopy 도 따라 낮아짐."""
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x00100000)    # 백그라운드 모드: 디스크·메모리 우선순위도 낮춤
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)        # BELOW_NORMAL — 순서 바꾸면 Normal 로 보임(12-07)
    else:
        os.nice(10)


def zinfo(arc, src):
    """글 파일도 원본 시각으로 넣는다 — 내용이 같으면 zip 도 똑같이 나와서 드라이브에 다시 올리지 않게."""
    i = zipfile.ZipInfo(arc, time.localtime(max(src.stat().st_mtime, 315532800))[:6])
    i.compress_type = zipfile.ZIP_DEFLATED
    return i
LAST = pathlib.Path(tempfile.gettempdir()) / f"{SRC.name}_zip_last.zip"   # 지난번 드라이브에 올린 것과 같은 판 — 같으면 복사 안 함
CACHE = pathlib.Path(tempfile.gettempdir()) / f"{SRC.name}_zip_extras"   # 견본을 이 PC 에 모아 두는 곳 (다음엔 바뀐 것만)
PACKED = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".mp4", ".zip", ".pdf", ".psd"}   # 이미 압축된 것 — 다시 압축 안 함(빠름)


def stage():
    """구글 드라이브에서 하나씩 읽으면 분당 4MB(12-07) → robocopy 로 이 PC 에 먼저 모은다. 바뀐 것만 복사.
    32개 동시(/MT:32)는 드라이브 받기·디스크를 꽉 채워 PC 가 멈춤(12-07) → 4개."""
    for e in EXTRAS:
        src, dst = SRC / e, CACHE / e
        dst.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            r = subprocess.run(["robocopy", str(src), str(dst), "/MIR", "/MT:4", "/R:2", "/W:1", "/NFL", "/NDL", "/NJH", "/NJS", "/NP"],
                               capture_output=True, creationflags=0x4000)   # robocopy 도 BELOW_NORMAL — 물려받지 않음(12-07)
            if r.returncode >= 8:
                sys.exit(f"견본 복사 실패 {e}: robocopy {r.returncode}")
        else:
            shutil.copytree(src, dst, dirs_exist_ok=True)
        lap(f"견본 모음 준비: {e}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args()
    out = pathlib.Path(a.out) if a.out else SRC.parents[1] / "공유자료" / f"{SRC.name}_{datetime.date.today():%Y%m%d}.zip"
    if not out.parent.is_dir():
        sys.exit(f"폴더 없음: {out.parent} (--out 으로 주세요)")
    if not (PUB / ".git").is_dir():
        sys.exit(f"공개판이 없음: {PUB} — 먼저 make_public.py")
    m = MP.scrub_map()
    go_quiet()
    stage()
    n = {"공개판": 0, "견본": 0}
    # 구글 드라이브 폴더에 큰 zip 을 바로 쓰면 seek 오류(Errno 22, 12-07) → 이 PC 임시 폴더에서 만든 뒤 한 번에 복사
    #   (같은 파일에 내용만 덮어써 드라이브 공유 링크는 그대로)
    tmp = pathlib.Path(tempfile.gettempdir()) / f"{SRC.name}_zip_build.zip"
    if tmp.exists():
        tmp.unlink()
    if True:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for p in sorted(PUB.rglob("*")):
                if "__pycache__" in p.parts:
                    continue
                arc = f"{TOP}/{p.relative_to(PUB).as_posix()}"
                if p.is_dir():
                    if not any(p.iterdir()):
                        z.writestr(zinfo(arc + "/", p), "")
                    continue
                z.write(p, arc); n["공개판"] += 1
            lap(f"공개판 넣음 {n['공개판']}개")
            for e in EXTRAS:
                for p in sorted((CACHE / e).rglob("*")):
                    if not p.is_file() or "__pycache__" in p.parts:
                        continue
                    arc = f"{TOP}/{p.relative_to(CACHE).as_posix()}"
                    if p.suffix.lower() in MP.TEXT:
                        t = p.read_bytes().decode("utf-8", "ignore")
                        z.writestr(zinfo(arc, p), MP.scrub(t, m).encode("utf-8"))
                    else:
                        z.write(p, arc, zipfile.ZIP_STORED if p.suffix.lower() in PACKED else None)
                    n["견본"] += 1
                lap(f"견본 넣음: {e}")
    # 검사는 모두 이 PC 임시 zip 에서 — 드라이브에 올린 102MB 를 다시 내려받아 읽던 것(12-07 PC 멈춤) 뺌
    left = []
    with zipfile.ZipFile(tmp) as z:
        names = z.namelist()
        bad = z.testzip()
        for i in names:
            if pathlib.PurePosixPath(i).suffix.lower() in MP.TEXT and "/.git/" not in i:
                t = z.read(i).decode("utf-8", "ignore")
                left += [(k, i) for k in m if k in t]
    lap("임시 zip 검사 끝")
    if left or bad:
        print(f"남은 작성자 말: {len(left)} — {left[:5]} · 검사 {bad or 'OK'} → 드라이브에 올리지 않음")
        sys.exit(1)
    if out.exists() and LAST.exists() and out.stat().st_size == tmp.stat().st_size and filecmp.cmp(tmp, LAST, shallow=False):
        lap("지난번과 내용이 같음 → 드라이브 복사 건너뜀 (다시 올리기 없음)")
        tmp.unlink()
    else:
        shutil.copyfile(tmp, out)
        for _ in range(15):   # 구글 드라이브는 쓴 직후 크기를 늦게 알려 줌(12-07 같은 크기인데 멈춤) → 기다렸다 다시 잼
            if out.stat().st_size == tmp.stat().st_size:
                break
            time.sleep(2)
        else:
            sys.exit("드라이브 복사 크기가 다름 — 다시 실행")
        tmp.replace(LAST)
        lap("드라이브로 복사 끝")
    print(f"zip: {out}  ({out.stat().st_size / 1048576:.1f} MB · 공개판 {n['공개판']}개 + 견본 {n['견본']}개 · 검사 {bad or 'OK'})")
    print("| 견본 | zip 안 |\n|---|---|")
    for k, v in CHECK.items():
        cnt = sum(x.startswith(f"{TOP}/{v}") for x in names)
        print(f"| {k} | {'✅ ' + str(cnt) + '개' if cnt else '❌ 없음'} |")
    print(f"남은 작성자 말: {len(left)}" + (f" — {left[:5]}" if left else ""))
    if left or bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
