"""UserPromptSubmit 훅: 메시지마다 대화창 기록을 알린다 (2026-12-06 작성자 「기록을 해라고」)."""
import json, re, sys, os
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(root, "docs", "30.output", "대화창.md")
top = ""
try:
    for line in open(p, encoding="utf-8"):
        if line.startswith("## #"):
            top = line.strip(); break
except Exception:
    pass
msg = ("[대화창 기록 필수] 답하기 전에 docs/30.output/대화창.md 맨 위 칸"
       + (f"({top})" if top else "") +
       "의 가장 위 번호 바로 위에 이 메시지(작성자 말 그대로 + 한 일/할 일)를 적는다. "
       "다른 일이면 새 ## #번호 칸을 맨 위에 만든다. 중간 칸에 끼워 넣지 않는다.")
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": msg}}, ensure_ascii=False))
