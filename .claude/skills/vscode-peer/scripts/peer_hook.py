# -*- coding: utf-8 -*-
"""vscode-peer 로 연 창에만 붙는 훅 (open_peer.ps1 이 claude --settings 로 붙임). 승인을 대신하지 않는다 — 출력 없음.

PermissionRequest · Notification(permission_prompt) · PreToolUse(AskUserQuestion, ExitPlanMode)
· SendMessage 첫 줄이 [확인 필요] · [승인 필요]  → 표시 파일을 만들고 guide.ps1 로 그 터미널 탭에 안내
PostToolUse · PostToolUseFailure · PermissionDenied · UserPromptSubmit · Stop → 표시 파일을 지움(= 끝남, guide.ps1 이 원래 탭으로)
창 사이에 오간 말과 승인 기록은 VSCODE_PEER_LOG 파일에 적는다(최신이 위).
"""
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE = Path(os.environ.get("VSCODE_PEER_STATE") or Path.home() / ".claude" / "vscode-peer")
TITLE = os.environ.get("VSCODE_PEER_TITLE", "")
SELF = os.environ.get("VSCODE_PEER_SELF", "")
HOME_T = os.environ.get("VSCODE_PEER_HOME", "")
FOLDER = os.environ.get("VSCODE_PEER_FOLDER", "")
LOG = os.environ.get("VSCODE_PEER_LOG", "")
NEED = re.compile(r"^\s*\[(확인|승인) 필요\]")
HEAD = "# 창 대화\n> 이 창과 다른 프로젝트 창이 주고받은 말, 승인 기록. 훅이 자동으로 적는다. 최신이 맨 위.\n"


def locked(name: str, wait: float = 5.0):
    """폴더를 자물쇠로 쓴다. 60초 넘은 것은 죽은 자물쇠로 보고 치운다."""
    d = STATE / (name + ".lock")
    end = time.time() + wait
    while True:
        try:
            d.mkdir(parents=True)
            return d
        except FileExistsError:
            try:
                if time.time() - d.stat().st_mtime > 60:
                    d.rmdir()
                    continue
            except OSError:
                pass
            if time.time() > end:
                return None
            time.sleep(0.1)


def log(icon: str, who: str, body: str) -> None:
    if not LOG:
        return
    p = Path(LOG)
    lk = locked("log")
    try:
        old = p.read_text(encoding="utf-8") if p.exists() else HEAD
        head, sep, rest = old.partition("\n## ")
        quoted = "\n".join("> " + x if x else ">" for x in body.strip().splitlines())
        new = f"## {icon} {datetime.now():%Y-%m-%d %H:%M:%S} · {who}\n\n{quoted}\n"
        tmp = p.with_suffix(".tmp")
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(head.rstrip() + "\n\n" + new + ("\n## " + rest if sep else ""), encoding="utf-8")
        os.replace(tmp, p)
    finally:
        if lk:
            lk.rmdir()


def flag(sid: str) -> Path:
    return STATE / ("need-" + re.sub(r"\W", "", sid or "x") + ".json")


def need(sid: str, kind: str, what: str) -> None:
    f = flag(sid)
    if f.exists():
        return
    STATE.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"kind": kind, "what": what, "title": TITLE, "at": time.time()}, ensure_ascii=False), encoding="utf-8")
    log("🔔", f"{TITLE} — {'승인' if kind == 'permission' else '확인'} 필요", what)
    if SELF and HOME_T and FOLDER and not os.environ.get("VSCODE_PEER_NOGUIDE"):
        subprocess.Popen(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "guide.ps1"),
                          "-Flag", str(f), "-Self", SELF, "-HomeTab", HOME_T, "-Folder", FOLDER, "-Title", TITLE, "-Kind", kind],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=0x08000000)   # 창 없이


def done(sid: str, how: str) -> None:
    f = flag(sid)
    try:
        f.unlink()
    except OSError:
        return
    log("✅", f"{TITLE} — 끝남", how)


def brief(tool: str, ti: dict) -> str:
    s = ti.get("command") or ti.get("file_path") or ti.get("url") or json.dumps(ti, ensure_ascii=False)
    return f"{tool}: {str(s)[:600]}"


def main() -> None:
    d = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    ev, sid, tool, ti = d.get("hook_event_name"), d.get("session_id", ""), d.get("tool_name", ""), d.get("tool_input") or {}
    if ev == "PermissionRequest":
        need(sid, "permission", brief(tool, ti))
    elif ev == "Notification":
        if d.get("notification_type") == "permission_prompt":
            need(sid, "permission", d.get("message", ""))
    elif ev == "PreToolUse":
        need(sid, "question", brief(tool, ti))
    elif ev in ("PostToolUse", "PostToolUseFailure"):
        done(sid, f"{tool} {'실행됨' if ev == 'PostToolUse' else '실패 또는 중단'}")
        if tool == "SendMessage" and ev == "PostToolUse" and ti.get("message"):
            log("🔁", f"{TITLE} → {'제어하는 창' if str(ti.get('to', '')).startswith('uds:') else ti.get('to', '')}", ti["message"])
            if NEED.match(ti["message"]):
                need(sid, "question", ti["message"].splitlines()[0])
    elif ev == "PermissionDenied":
        done(sid, "자동 검사가 거부")
        log("⛔", f"{TITLE} — 자동 검사가 거부", brief(tool, ti) + "\n" + str(d.get("reason", "")))
    elif ev == "UserPromptSubmit":
        pr = d.get("prompt", "")
        m = re.search(r"<cross-session-message\b([^>]*)>(.*?)</cross-session-message>", pr, re.S)
        if m:
            who = re.search(r'from-name="([^"]*)"', m.group(1))
            log("🔁", f"{who.group(1) if who else '다른 창'} → {TITLE}", m.group(2))
        elif re.search(r"<agent-message\b|<task-notification\b|\[SYSTEM NOTIFICATION|\[Cross-session", pr[:600]):
            pass   # 하위 작업 보고 · 자동 알림은 사용자의 답이 아니다
        else:   # 사용자가 그 탭에서 직접 답함
            log("🙋", f"사용자 → {TITLE}", pr)
            done(sid, "사용자가 답함")
    elif ev == "Stop":
        f = flag(sid)
        try:   # 글로 물은 것은 답할 때까지 남긴다
            if json.loads(f.read_text(encoding="utf-8"))["kind"] == "permission":
                done(sid, "차례가 끝남")
        except (OSError, ValueError, KeyError):
            pass


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa — 훅 오류가 그 창의 일을 막지 않게 한다
        try:
            STATE.mkdir(parents=True, exist_ok=True)
            with open(STATE / "hook-error.log", "a", encoding="utf-8") as fh:
                fh.write(f"{datetime.now():%F %T} {type(e).__name__}: {e}\n")
        except OSError:
            pass
    sys.exit(0)
