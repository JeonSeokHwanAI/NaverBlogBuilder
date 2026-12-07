"""UserPromptSubmit 훅: 새로 켠 뒤 첫 메시지에서 작업창 점검부터 (2026-12-07 사용자 「작업창도 확인해보자. 시작하면 이것부터 처리를 해라. 이 공정도 넣어라」).

start_tabs.py 가 남긴 docs/20.working/22.state/.start_tabs_status.json 을 읽어
- 한글 풀기가 실패였으면 여기서 ime_reset.ps1 을 다시 돌린다 (사용자가 막 입력을 끝낸 때 = VS Code 가 앞)
- 결과를 Claude 에게 알리고, 답하기 전에 작업창(탭 3개·글자 두 번 입력)부터 확인하게 한다
한 번 보면 checked=true 로 바꿔 다음 메시지부터는 조용하다.
"""
import json, os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
st_path = os.path.join(root, "docs", "20.working", "22.state", ".start_tabs_status.json")
try:
    st = json.load(open(st_path, encoding="utf-8"))
except Exception:
    sys.exit(0)
if st.get("checked"):
    sys.exit(0)
ime = "OK (시작 때 풀림)"
win = sys.platform == "win32"
if not win:
    ime = "해당 없음 (Mac — 한글 두 번 입력은 Windows 문제)"
elif not st.get("ime_ok"):
    ps = os.path.join(root, ".claude", "skills", "vscode-tab", "scripts", "ime_reset.ps1")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", ps,
                            "-Folder", os.path.basename(root)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=12, creationflags=0x08000000)
        res = (r.stdout.strip().splitlines() or [""])[-1]
    except Exception as e:
        res = f"IME_RESET_FAIL {e}"
    ime = f"시작 때 실패({st.get('focus')}) → 지금 다시: {res}"
st["checked"] = True
json.dump(st, open(st_path, "w", encoding="utf-8"), ensure_ascii=False)
msg = (f"[작업창 점검 먼저] 시작 탭 {st.get('time')} · 포커스 {st.get('focus')} · 한글 풀기 {ime}. "
       "답하기 전에 탭 3개(탐색기 → 대화창 → 플래너)가 떴는지 기록(임시 폴더 start_tabs_naverblogbuilder.log)으로 확인하고, 결과는 한 줄로 알린다.") if not win else (
       f"[작업창 점검 먼저] 시작 탭 {st.get('time')} · 한글 풀기 {ime}. "
       "답하기 전에 이것부터 처리한다: 사용자 메시지 글자가 두 번씩 쳐져 있거나(예: 「작작업업」) 위 결과가 OK 가 아니면 "
       f"`powershell -NoProfile -STA -ExecutionPolicy Bypass -File .claude/skills/vscode-tab/scripts/ime_reset.ps1 -Folder {os.path.basename(root)}` 를 "
       "IME_RESET_OK 가 나올 때까지 돌리고, 두 번 쳐진 말은 한 글자씩으로 읽어 답한다. 결과는 한 줄로 알린다.")
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": msg}}, ensure_ascii=False))
