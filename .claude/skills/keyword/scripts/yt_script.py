"""유튜브 영상 대본 뽑기 (자료 조사용) — 자막이 있으면 자막, 없으면 음성을 받아 위스퍼로 받아쓴다.

사용:
    py -3 -X utf8 .claude/skills/keyword/scripts/yt_script.py "<주소1>" "<주소2>" --out <스크래치 폴더> [--whisper]
결과: {영상ID}.txt ([분:초] 글) + index.json (제목·채널·날짜·조회수·길이·챕터·자막 종류)
필요: yt-dlp (`py -3 -m pip install yt-dlp`). 위스퍼가 필요할 때만 faster-whisper + ffmpeg.

⚠️ 여러 영상에서 공통점·의견이 갈리는 점·확인할 사실을 뽑는 용도다. 남의 문장과 구성을 글에 옮기지 않는다.
   결과는 스크래치에 두고 프로젝트(git)에 대본 전문을 넣지 않는다.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def ytdlp(args):
    return subprocess.run([sys.executable, "-m", "yt_dlp", "-q", "--no-warnings", *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def vid(url):
    m = re.search(r"(?:youtu\.be/|v=|shorts/|live/)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else None


def stamp(sec):
    return f"[{int(sec) // 60:02d}:{int(sec) % 60:02d}]"


def from_json3(path):
    out, cur, st = [], "", None
    for e in json.loads(path.read_text(encoding="utf-8")).get("events", []):
        t = "".join(s.get("utf8", "") for s in e.get("segs", [])).replace("\n", " ").strip()
        if not t:
            continue
        if st is None:
            st = e["tStartMs"] / 1000
        cur += " " + t
        if e["tStartMs"] / 1000 - st > 20:
            out.append(stamp(st) + cur)
            cur, st = "", None
    if cur:
        out.append(stamp(st) + cur)
    return "\n".join(out)


def whisper(url, out, v):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None, "faster-whisper 없음 (py -3 -m pip install faster-whisper)"
    r = ytdlp(["-f", "ba", "-x", "--audio-format", "mp3", "-o", str(out / "%(id)s.%(ext)s"), "--", url])
    audio = out / f"{v}.mp3"
    if not audio.exists():
        return None, f"음성 받기 실패: {r.stderr.strip()[-200:]}"
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(str(audio), vad_filter=True)
    text = "\n".join(f"{stamp(s.start)} {s.text.strip()}" for s in segs)
    audio.unlink()
    return text, None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--whisper", action="store_true", help="자막이 있어도 위스퍼로 받아쓴다")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    index, done = [], set()
    for url in a.urls:
        v = vid(url)
        if not v or v in done:
            print(f"건너뜀 ({'중복' if v else '주소 아님'}): {url}")
            continue
        done.add(v)
        link = f"https://www.youtube.com/watch?v={v}"
        r = ytdlp(["--skip-download", "--write-info-json", "--write-subs", "--write-auto-subs", "--sub-langs", "ko,ko-orig",
                   "--sub-format", "json3", "-o", str(out / "%(id)s.%(ext)s"), "--", link])
        info = out / f"{v}.info.json"
        if not info.exists():
            print(f"실패 {v}: {r.stderr.strip()[-200:]}")
            continue
        d = json.loads(info.read_text(encoding="utf-8"))
        info.unlink()
        manual = "ko" in (d.get("subtitles") or {})
        sub = next((p for p in (out / f"{v}.ko.json3", out / f"{v}.ko-orig.json3") if p.exists()), None)
        text, kind, err = None, None, None
        if sub and not a.whisper:
            text, kind = from_json3(sub), "자막(사람)" if manual else "자막(자동 — 이름·숫자 오인식 주의)"
        else:
            text, err = whisper(link, out, v)
            kind = "위스퍼"
        for p in out.glob(f"{v}.*.json3"):
            p.unlink()
        if not text:
            print(f"대본 없음 {v}: {err}")
            continue
        (out / f"{v}.txt").write_text(text, encoding="utf-8")
        index.append({"id": v, "title": d.get("title"), "channel": d.get("channel"), "date": d.get("upload_date"), "views": d.get("view_count"),
                      "sec": d.get("duration"), "chapters": [(int(c["start_time"]), c["title"]) for c in d.get("chapters") or []], "kind": kind})
        print(f"{v} | {d.get('title')} | {d.get('channel')} | {d.get('duration')}초 | {kind} | {len(text):,}자")
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
