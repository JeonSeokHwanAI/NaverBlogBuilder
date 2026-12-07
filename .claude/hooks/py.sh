#!/bin/sh
# 훅용 파이썬 실행기 — Windows(Git Bash: py -3) · Mac/Linux(python3) 를 같은 한 줄로 (2026-12-07 「window,mac 모두 작동」)
# 쓰는 법: sh "$CLAUDE_PROJECT_DIR/.claude/hooks/py.sh" <스크립트.py> [인자…]
export PYTHONUTF8=1
case "$(uname -s 2>/dev/null)" in
  MINGW*|MSYS*|CYGWIN*) command -v py >/dev/null 2>&1 && exec py -3 "$@" ;;
esac
# Mac: setup-env 가 만든 Python 3.12 가상환경(패키지 다 있음)을 먼저
[ -x "$HOME/.venvs/naverblog/bin/python" ] && exec "$HOME/.venvs/naverblog/bin/python" "$@"
for c in python3 python; do
  command -v "$c" >/dev/null 2>&1 && exec "$c" "$@"
done
echo "py.sh: python 3 를 못 찾음 ($1 건너뜀)" >&2
exit 0
