#!/usr/bin/env python3
"""PhotoCraft 명령 목록을 다시 뽑아 references/commands.json + commands_index.md 갱신 (앱 업데이트 후 실행).
사용: python -X utf8 gen_index.py"""
import os, json, subprocess, collections
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "references")
CLI = os.environ.get("PHOTOCRAFT_CLI", r"C:\Program Files\ArtCraft\PhotoCraft\photocraft-cli.exe")

ver = subprocess.run([CLI, "--version"], capture_output=True).stdout.decode("utf-8", "replace").strip()
raw = subprocess.run([CLI, "commands", "--json"], capture_output=True).stdout
cmds = json.loads(raw.decode("utf-8"))
open(os.path.join(REF, "commands.json"), "w", encoding="utf-8").write(json.dumps(cmds, ensure_ascii=False, indent=0))

g = collections.defaultdict(list)
for c in cmds:
    g[c["id"].split(".")[0]].append(c)
lines = [f"# PhotoCraft 명령 색인 ({ver}, {len(cmds)}개)", "",
         "`grep -n '키워드' commands_index.md` 로 찾고, 전체 파라미터는 `pcraft.py find <키워드>`.",
         "파라미터는 200자에서 자름. ⛔ = 데스크톱 제어 채널에서 거부(경로를 직접 읽고 쓰는 file.* 등).", ""]
for grp in sorted(g, key=lambda k: -len(g[k])):
    lines += [f"## {grp} ({len(g[grp])})", ""]
    for c in sorted(g[grp], key=lambda c: c["id"]):
        menu = " › ".join(c.get("menu") or [])
        bad = " ⛔" if c["id"].startswith("file.") and c["id"] not in ("file.new", "file.close", "file.closeAll", "file.closeOthers") else ""
        p = c["params"].replace("\n", " ")
        lines.append(f"- `{c['id']}`{bad} — {c.get('label') or ''}{(' (' + menu + ')') if menu else ''}  \n  `{p[:200]}{'…' if len(p) > 200 else ''}`")
    lines.append("")
open(os.path.join(REF, "commands_index.md"), "w", encoding="utf-8").write("\n".join(lines))
print(f"{ver}: {len(cmds)}개 → references/commands.json, commands_index.md")
