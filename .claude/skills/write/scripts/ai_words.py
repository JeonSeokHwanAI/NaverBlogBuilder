"""AI 티 나는 말 찾기 — 목록은 config/ai_words.json 하나. 제목 검증(title_check)과 글 점검(post_check)이 함께 쓴다."""
import json
import re
from pathlib import Path

F = Path(__file__).resolve().parents[4] / "config/ai_words.json"


def find(text, title=False, own=""):
    """[걸린 말]. own = 작성자 원본(거기 있는 말은 예외)"""
    d = json.loads(F.read_text(encoding="utf-8"))
    out = []
    for p in (d["제목"] if title else []) + d["제목과 본문"]:
        for m in re.finditer(p, text):
            if m.group(0) not in own and m.group(0) not in out:
                out.append(m.group(0))
    for name, p in (d.get("제목 꼴") or {}).items() if title else ():
        if re.search(p, text.strip()) and text.strip() not in own:
            out.append(name)
    return out
