"""화면 녹화 — 화면 원본 크기 그대로 60프레임, 편집용 고화질 (유튜브·릴스 소재). 소리는 담지 않는다.

  start <out.mp4> [--max 초]   백그라운드로 실행한다. <out.mp4>.stop 파일이 생기면 끝낸다
  stop  <out.mp4>              끝내고 파일이 닫힐 때까지 기다린 뒤 규격을 출력

로컬 디스크에 찍고(구글 드라이브에 바로 쓰면 프레임이 빠질 수 있음) 끝난 뒤 옮긴다.
개인정보가 보이지 않게 깨끗한 크롬 프로필·최대화 창으로 찍고, 찍은 뒤 프레임을 눈으로 확인한다.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path


def start(out, limit, mon=0):
    out = Path(out)
    flag = Path(str(out) + ".stop")
    flag.unlink(missing_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "warning", "-y", "-filter_complex", f"ddagrab=output_idx={mon}:framerate=60:draw_mouse=1,hwdownload,format=bgra",
                          "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p", "-t", str(limit), str(out)],
                         stdin=subprocess.PIPE, stderr=open(str(out) + ".log", "wb"), creationflags=0x08000000)
    print("REC", p.pid, flush=True)
    while p.poll() is None and not flag.exists():
        time.sleep(0.2)
    if p.poll() is None:
        p.communicate(b"q", timeout=60)
    flag.unlink(missing_ok=True)
    Path(str(out) + ".done").write_text(str(p.returncode))
    print("END", p.returncode)


def stop(out):
    done = Path(str(out) + ".done")
    Path(str(out) + ".stop").write_text("1")
    for _ in range(150):
        if done.exists():
            break
        time.sleep(0.4)
    done.unlink(missing_ok=True)
    print(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=width,height,r_frame_rate,avg_frame_rate,bit_rate,nb_read_packets:format=duration,size", "-of", "compact=p=0", str(out)], capture_output=True, text=True).stdout)
    print(Path(str(out) + ".log").read_text(errors="replace")[-600:])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["start", "stop"])
    ap.add_argument("out")
    ap.add_argument("--max", type=int, default=900)
    ap.add_argument("--monitor", type=int, default=0, help="찍을 모니터 하나 (0 = 주 모니터). 전체를 찍으면 흐려진다")
    a = ap.parse_args()
    start(a.out, a.max, a.monitor) if a.cmd == "start" else stop(a.out)
