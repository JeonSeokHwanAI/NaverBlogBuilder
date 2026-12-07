"""Stop 훅 — Claude 의 답 전체를 대화창.md 맨 위(아이콘 표 아래)에 그대로 적는다.

2026-12-02 사용자: 터미널 답이 빨리 지나가 못 보니, 답 전체를 대화창에 그대로 적는다(「답 전체를 그대로 적기」).
- 한 턴의 사용자 말(첫 줄) + Claude 가 그 턴에 쓴 글 전부(도구 호출 사이 글 포함)를 적는다.
- 같은 답을 두 번 적지 않게 마지막으로 적은 메시지 id 를 기록한다.
- 실패해도 대화는 막지 않는다(항상 끝 코드 0).
"""
import json
import os
import re
import sys
from datetime import datetime

STATE = os.path.join(os.path.expanduser("~"), ".claude", "chat-log", "full_reply_state.json")


def find_log(cwd):
    """프로젝트 폴더(CLAUDE_PROJECT_DIR) 먼저, 없으면 cwd 에서 위로 올라가며 찾는다.
    2026-12-03: 셸이 하위 폴더(docs/20_working/…)에 있으면 cwd 로는 못 찾아 답이 빠졌다."""
    cands = []
    if os.environ.get("CLAUDE_PROJECT_DIR"):
        cands.append(os.environ["CLAUDE_PROJECT_DIR"])
    d = os.path.abspath(cwd)
    while True:
        cands.append(d)
        up = os.path.dirname(d)
        if up == d:
            break
        d = up
    for base in cands:
        for sub in ("docs/30_output/대화창.md", "docs/30.output/대화창.md"):
            p = os.path.join(base, sub)
            if os.path.exists(p):
                return p
    return None


def user_text(msg):
    c = msg.get("message", {}).get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
            return None
        t = [b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text"]
        return "\n".join(t) if t else None
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    tp = data.get("transcript_path")
    cwd = data.get("cwd") or os.getcwd()
    log = find_log(cwd)
    if not tp or not log or not os.path.exists(tp):
        return
    rows = []
    with open(tp, encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except Exception:
                pass
    # 마지막 진짜 사용자 말(시스템 알림·도구 결과 제외) 이후의 Claude 글
    start, prompt = None, ""
    for i in range(len(rows) - 1, -1, -1):
        r = rows[i]
        if r.get("type") == "user":
            t = user_text(r)
            if r.get("isMeta"):
                if t and "Another Claude session sent a message" in t:
                    start, prompt = i, "(다른 창 메시지) " + t.split("from-name=")[-1][:60]
                    break
                continue
            if t is not None and not t.lstrip().startswith("<"):
                start, prompt = i, t
                break
            if t is not None and "<cross-session-message" in t:
                start, prompt = i, "(다른 창 메시지)"
                break
    if start is None:
        return
    texts, last_id = [], None
    for r in rows[start + 1:]:
        if r.get("type") != "assistant":
            continue
        for b in r.get("message", {}).get("content", []) or []:
            if isinstance(b, dict) and b.get("type") == "text" and b.get("text", "").strip():
                texts.append(b["text"].strip())
                last_id = r.get("uuid")
    if not texts or not last_id:
        return
    try:
        st = json.load(open(STATE, encoding="utf-8"))
    except Exception:
        st = {}
    if st.get("last") == last_id:
        return
    p1 = re.sub(r"\s+", " ", prompt).strip()
    if len(p1) > 200:
        p1 = p1[:200] + "…"
    block = (f"### 💬 {datetime.now():%m-%d %H:%M}\n\n> 사용자: {p1}\n\n"
             + "\n\n".join(texts) + "\n\n---\n\n")
    body = open(log, encoding="utf-8").read()
    # 2026-12-03 사용자 「그냥 계속 기록해」: 새 답은 언제나 아이콘 표 바로 아래(맨 위)에 쌓는다. 옮기거나 재배치하지 않는다.
    m = re.search(r"^(## #|### 💬 )", body, re.M)
    pos = m.start() if m else len(body)
    open(log, "w", encoding="utf-8").write(body[:pos] + block + body[pos:])
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump({"last": last_id}, open(STATE, "w", encoding="utf-8"))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
