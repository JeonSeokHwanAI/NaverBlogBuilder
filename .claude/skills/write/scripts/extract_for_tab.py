"""Extract title + body text from a /write post md for typing into the VS Code Naver tab.

Usage: python -X utf8 extract_for_tab.py <post.md>
Writes docs/20.working/22.state/.typing/title.txt and body.txt (UTF-8) and prints their paths.
Body = the '## 본문' section only, without [[IMG]] markers; runs of blank lines collapse to one.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT = ROOT / "docs" / "20.working" / "22.state" / ".typing"


def main():
    md = pathlib.Path(sys.argv[1])
    text = md.read_text(encoding="utf-8")

    title = ""
    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if fm:
        m = re.search(r"^title:\s*['\"]?(.*?)['\"]?\s*$", fm.group(1), re.M)
        if m:
            title = m.group(1).strip()
    if not title:
        m = re.search(r"^# (.+)$", text, re.M)
        title = m.group(1).strip() if m else md.stem

    m = re.search(r"^## 본문\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        sys.exit("본문 섹션(## 본문)을 찾지 못함")
    lines = []
    for ln in m.group(1).splitlines():
        s = ln.strip()
        if s in ("[[IMG]]", "---"):
            continue
        if not s and (not lines or not lines[-1]):
            continue
        lines.append(s)
    while lines and not lines[-1]:
        lines.pop()

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "title.txt").write_text(title, encoding="utf-8")
    (OUT / "body.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"TITLE {OUT / 'title.txt'}")
    print(f"BODY {OUT / 'body.txt'} ({sum(1 for l in lines if l)} paragraphs, {len(lines)} lines)")


if __name__ == "__main__":
    main()
