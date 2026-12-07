"""작성자의 말 장부 — Claude Code 대화 기록에서 작성자가 직접 친 말만 시각과 함께 모은다 (해 본 일의 가장 센 증거).

  scan               이 PC의 이 프로젝트 대화에서 새로 모음 (다른 PC 대화는 그 PC에서)
  find "낱말 낱말"   찾기 (시각은 한국 시간)

붙여 넣은 글·시스템 글·요약·도구 결과는 뺀다. 장부: docs/20.working/21.scraped/author_words.json (git 제외)
글에 그대로 옮기지 않는다 — 감정 섞인 말·남의 이름이 있을 수 있으니 쓰기 전에 작성자에게 묻는다.
"""
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DB = ROOT / "docs/20.working/21.scraped/author_words.json"
LOGS = Path.home() / ".claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))


def load():
    return json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else {"sizes": {}, "words": []}


def scan():
    d = load()
    have = {(w["at"], w["text"]) for w in d["words"]}
    for f in sorted(LOGS.glob("*.jsonl")):
        if d["sizes"].get(f.name) == f.stat().st_size:
            continue
        with open(f, encoding="utf-8", errors="replace") as h:
            for line in h:
                if '"user"' not in line and '"enqueue"' not in line:
                    continue
                try:
                    x = json.loads(line)
                except ValueError:
                    continue
                if x.get("type") == "queue-operation" and x.get("operation") == "enqueue" and isinstance(x.get("content"), str):
                    c = x["content"]  # 작업 중간에 보낸 말 (2026-12-04 — 이걸 못 모아 3화 「구르기 신공」이 증거로 안 잡힘)
                elif x.get("type") != "user" or x.get("isSidechain") or x.get("isMeta") or x.get("isCompactSummary"):
                    continue
                else:
                    c = x.get("message", {}).get("content")
                parts = [c] if isinstance(c, str) else [p.get("text", "") for p in c or [] if isinstance(p, dict) and p.get("type") == "text"]
                for t in (p.strip() for p in parts):
                    if not t or len(t) > 1500 or t[0] in "<[" or "<pasted_content" in t or t.startswith(("This session is being continued", "Base directory for this skill", "Caveat:")):
                        continue
                    at = datetime.fromisoformat(x["timestamp"].replace("Z", "+00:00")).replace(tzinfo=None) + timedelta(hours=9)
                    k = (f"{at:%Y-%m-%d %H:%M}", t)
                    if k not in have:
                        have.add(k)
                        d["words"].append({"at": k[0], "text": t, "session": f.stem})
        d["sizes"][f.name] = f.stat().st_size
    d["words"].sort(key=lambda w: w["at"])
    DB.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["find"]:
        ws = " ".join(sys.argv[2:]).lower().split()
        for w in load()["words"]:
            if any(x in w["text"].lower() for x in ws):
                print(w["at"], w["text"][:200].replace("\n", " "))
    else:
        print("작성자의 말", len(scan()["words"]), "개")
