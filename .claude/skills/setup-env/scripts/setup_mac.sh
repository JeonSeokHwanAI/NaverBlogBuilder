#!/usr/bin/env bash
# NaverBlogBuilder - new PC environment setup (macOS).
# Checks each item first, installs only what is missing, re-checks, and prints a RESULT table.
# No sudo / no Homebrew needed: Python comes from uv (installed in ~/.local/bin).
# Usage: bash .claude/skills/setup-env/scripts/setup_mac.sh [--check-only] [--no-reload]
set -u
CHECK_ONLY=0; NO_RELOAD=0
for a in "$@"; do case "$a" in --check-only) CHECK_ONLY=1;; --no-reload) NO_RELOAD=1;; esac; done
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
FOLDER="$(basename "$ROOT")"
REQ="$ROOT/.claude/skills/setup-env/requirements.txt"
VENV="$HOME/.venvs/naverblog"
LB="$HOME/.local/bin"
mkdir -p "$LB"; export PATH="$LB:$PATH"
RESULTS=(); MANUAL=(); NEED_RELOAD=0

res() { RESULTS+=("RESULT | $1 | $2 | ${3:-}"); echo "== $1 : $2 ${3:-}"; }
# step <item> <check_fn> <install_fn> ; check_fn echoes version on success
step() {
  local item="$1" chk="$2" ins="$3" v
  v="$($chk 2>/dev/null)"
  if [ -n "$v" ]; then res "$item" "OK (already)" "$v"; return 0; fi
  if [ "$CHECK_ONLY" = 1 ]; then res "$item" "MISSING"; return 1; fi
  echo "-- installing: $item"; $ins
  v="$($chk 2>/dev/null)"
  if [ -n "$v" ]; then res "$item" "INSTALLED" "$v"; return 0; fi
  res "$item" "FAILED"; return 1
}
add_path_rc() {  # make ~/.local/bin permanent for zsh/bash
  for rc in "$HOME/.zshrc" "$HOME/.bash_profile"; do
    grep -qs 'HOME/.local/bin' "$rc" || echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$rc"
  done
}

# 1. Git (Xcode Command Line Tools - opens an Apple install dialog, no password typing)
chk_git() { xcode-select -p >/dev/null 2>&1 && git --version; }
ins_git() {
  xcode-select --install 2>/dev/null
  echo "   click 'Install' in the Apple dialog... waiting up to 30 min"
  for i in $(seq 1 360); do xcode-select -p >/dev/null 2>&1 && break; sleep 5; done
}
step git chk_git ins_git

# 1-1. VS Code + 'code' command (download from Microsoft into /Applications, link code into ~/.local/bin)
CODE_APP="/Applications/Visual Studio Code.app"
CODE_IN_APP="$CODE_APP/Contents/Resources/app/bin/code"
chk_vsc() { command -v code >/dev/null 2>&1 && code --version 2>/dev/null | head -n 1; }
ins_vsc() {
  if [ ! -d "$CODE_APP" ]; then
    curl -fsSL -o "${TMPDIR:-/tmp}/vscode.zip" "https://update.code.visualstudio.com/latest/darwin-universal/stable" \
      && ditto -x -k "${TMPDIR:-/tmp}/vscode.zip" /Applications && rm -f "${TMPDIR:-/tmp}/vscode.zip"
  fi
  [ -x "$CODE_IN_APP" ] && ln -sf "$CODE_IN_APP" "$LB/code"
}
step "vscode (+code cmd)" chk_vsc ins_vsc

# 2. Python 3.12 via uv (+ a 'py' shim so skill commands like 'py -3.12 ...' work on Mac)
chk_uv() { command -v uv >/dev/null && uv --version; }
ins_uv() { curl -LsSf https://astral.sh/uv/install.sh | sh; add_path_rc; }
step uv chk_uv ins_uv
chk_py() { "$VENV/bin/python" --version 2>/dev/null | grep -q '3\.12' && [ -x "$LB/py" ] && "$VENV/bin/python" --version; }
ins_py() {
  uv python install 3.12
  uv venv --python 3.12 "$VENV"
  cat > "$LB/py" <<EOF
#!/usr/bin/env bash
# Windows 'py' launcher stand-in: drops a leading -3 / -3.x and runs the NaverBlogBuilder venv python.
case "\${1:-}" in -3|-3.*) shift;; esac
exec "$VENV/bin/python" "\$@"
EOF
  chmod +x "$LB/py"; add_path_rc
}
step "python3.12 (+py)" chk_py ins_py

# 3. Python packages
chk_pip() { "$VENV/bin/python" -c "import requests, bs4, playwright, selenium, webdriver_manager, pyperclip, pyautogui, frontmatter, PIL, fitz, numpy, cv2, yt_dlp" && echo requirements.txt; }
ins_pip() { uv pip install --python "$VENV/bin/python" -r "$REQ"; }
step "pip packages" chk_pip ins_pip

# 4. Playwright Chromium
chk_pw() { ls -d "$HOME/Library/Caches/ms-playwright"/chromium* 2>/dev/null | head -1 | xargs -n1 basename; }
ins_pw() { "$VENV/bin/python" -m playwright install chromium; }
step "playwright chromium" chk_pw ins_pw

# 5. Claude Code CLI
chk_claude() { [ -x "$LB/claude" ] && "$LB/claude" --version; }
ins_claude() { curl -fsSL https://claude.ai/install.sh | bash; }
step "claude cli (native)" chk_claude ins_claude
chk_rc() { grep -qs 'HOME/.local/bin' "$HOME/.zshrc" && grep -qs 'HOME/.local/bin' "$HOME/.bash_profile" && echo "zshrc + bash_profile"; }
step "claude on PATH (shell rc)" chk_rc add_path_rc
# Final proof: brand-new login shells (what a new VS Code / Terminal.app tab gets) must run 'claude --version'
for sh in zsh bash; do
  out="$(env -i HOME="$HOME" USER="$USER" TERM=xterm PATH=/usr/bin:/bin:/usr/sbin:/sbin "/bin/$sh" -lic 'claude --version' 2>&1 | tail -1)"
  case "$out" in *"Claude Code"*) res "claude in new $sh terminal" "OK" "$out";; *) res "claude in new $sh terminal" "FAILED" "$out";; esac
done

# 6. Project skills -> ~/.claude/skills (vscode-tab, vscode-browser, vscode-explorer)
for s in vscode-tab vscode-browser vscode-explorer; do
  SRC="$ROOT/.claude/skills/$s"; DST="$HOME/.claude/skills/$s"
  if [ -f "$DST/.installed.json" ]; then res "skill $s" "OK" "managed by claude-code-toolkit (not touched)"; continue; fi
  eval "chk_s() { [ -d '$DST' ] && diff -rq -x __pycache__ '$SRC' '$DST' >/dev/null && echo 'same as project'; }"
  eval "ins_s() { mkdir -p '$HOME/.claude/skills'; rm -rf '$DST'; cp -R '$SRC' '$DST'; }"
  step "skill $s" chk_s ins_s
done

# 6-1. Claude plugin: I'm not AI (humanize-korean) - THIS PROJECT ONLY (scope project, 2026-12-02)
chk_hk() { (cd "$ROOT" && "$LB/claude" plugin list 2>/dev/null) | tr '\n' ' ' | grep -oE 'humanize-korean@im-not-ai +Version: *[^ ]+ +Scope: *project' | sed -E 's/.*Version: *([^ ]+).*/v\1 project only/'; }
ins_hk() { (cd "$ROOT" && "$LB/claude" plugin marketplace add epoko77-ai/im-not-ai --scope project && "$LB/claude" plugin install humanize-korean@im-not-ai --scope project); }
step "plugin humanize-korean (project)" chk_hk ins_hk

# 7. VS Code extension local.vscode-tab
VER="$("$VENV/bin/python" -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$ROOT/.claude/skills/vscode-tab/extension/package.json" 2>/dev/null)"
EXT="$HOME/.vscode/extensions/local.vscode-tab-$VER"
chk_ext() { [ -n "$VER" ] && [ -f "$EXT/extension.js" ] && echo "$VER"; }
ins_ext() {
  find "$HOME/.vscode/extensions" -maxdepth 1 -name 'local.vscode-tab-*' ! -path "$EXT" -exec rm -rf {} + 2>/dev/null
  "$VENV/bin/python" "$ROOT/.claude/skills/vscode-tab/scripts/open_tab.py" --install; NEED_RELOAD=1
}
step "vscode-tab extension" chk_ext ins_ext

# 7-3. VS Code extensions the skills use: Office Viewer (explorer Excel/Word), Excalidraw (/sketch), simple-opener (/naversearch, vsix in project)
if command -v code >/dev/null 2>&1; then
  for id in cweijan.vscode-office pomdtr.excalidraw-editor ms-vscode.live-server; do
    eval "chk_x() { code --list-extensions 2>/dev/null | grep -qx '$id' && echo installed; }"
    eval "ins_x() { code --install-extension '$id' --force >/dev/null; NEED_RELOAD=1; }"
    step "ext $id" chk_x ins_x
  done
  VSIX="$ROOT/.claude/skills/naversearch/scripts/vscode-opener/nbb-simple-opener.vsix"
  chk_so() { code --list-extensions 2>/dev/null | grep -qx 'nbb.simple-opener' && echo "vsix in project"; }
  ins_so() { code --install-extension "$VSIX" --force >/dev/null; NEED_RELOAD=1; }
  step "ext nbb.simple-opener" chk_so ins_so
else
  res "vscode extensions" "SKIPPED (no code command)"
fi

# 7-2. Quiet browser (/vscode-quiet-browser, /naver-browser): extension + ~/.vscode-quiet-browser/core.js + plugins/naver.js.
#      Extension + localhost + CDP only (no UI Automation) -> same files as Windows (2026-12-07 "mac 은 조용한 브라우저 안 쓰나").
if command -v code >/dev/null 2>&1; then
  QB="$ROOT/.claude/skills/vscode-quiet-browser/scripts"; NB="$ROOT/.claude/skills/naver-browser/scripts"; QH="$HOME/.vscode-quiet-browser"
  QV="$("$VENV/bin/python" -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$QB/extension/package.json" 2>/dev/null)"
  chk_qb() {
    code --list-extensions --show-versions 2>/dev/null | grep -qx "local.vscode-quiet-browser@$QV" || return
    cmp -s "$QB/extension/core.js" "$QH/core.js" && cmp -s "$NB/page_naver.js" "$QH/plugins/naver.js" && echo "$QV"
  }
  ins_qb() { "$VENV/bin/python" -X utf8 "$QB/install.py"; "$VENV/bin/python" -X utf8 "$NB/install_page.py"; NEED_RELOAD=1; }
  step "quiet browser" chk_qb ins_qb
else
  res "quiet browser" "SKIPPED (no code command)"
fi

# 7-0. Working folders the scripts write into (a fresh copy has none: 2026-12-07 other PC ".typing missing").
MISS=0
for d in docs/20.working/21.scraped docs/20.working/22.state/.typing docs/20.working/23.drafts docs/30.output/31.posts docs/30.output/32.reviews docs/30.output/33.reports docs/10.input; do
  if [ ! -d "$ROOT/$d" ]; then MISS=$((MISS+1)); [ "$CHECK_ONLY" = 0 ] && mkdir -p "$ROOT/$d"; fi
done
if [ "$MISS" = 0 ]; then res "working folders" "OK"; elif [ "$CHECK_ONLY" = 0 ]; then res "working folders" "INSTALLED" "$MISS created"; else res "working folders" "MISSING" "$MISS"; fi

# 7-1. Start tabs (SessionStart hook: explorer -> chat log -> planner, 2026-12-07 "must work on window, mac").
#      Test the exact line the hook runs (sh .claude/hooks/py.sh ...). Needs extension >= 1.2.0 (focus-terminal) from step 7.
ST="$(sh "$ROOT/.claude/hooks/py.sh" "$ROOT/.claude/skills/start-tabs/scripts/start_tabs.py" --check 2>&1 | tail -n 1)"
case "$ST" in
  START_TABS_OK*) res "start tabs (hook)" "OK" "${ST#START_TABS_OK }" ;;
  *) res "start tabs (hook)" "FAILED" "${ST#START_TABS_FAIL }" ;;
esac

# 8. Reload VS Code window (needs Accessibility permission for the app running this script)
if [ "$NEED_RELOAD" = 1 ] && [ "$NO_RELOAD" = 0 ] && [ "$CHECK_ONLY" = 0 ]; then
  if osascript -e 'tell application "Visual Studio Code" to activate' \
       -e 'delay 0.7' -e 'tell application "System Events" to keystroke "p" using {command down, shift down}' \
       -e 'delay 0.8' -e 'tell application "System Events" to keystroke "Developer: Reload Window"' \
       -e 'delay 0.8' -e 'tell application "System Events" to key code 36' 2>/dev/null; then
    res "vscode reload" "SENT"; sleep 12
  else
    MANUAL+=("Allow Accessibility: System Settings > Privacy & Security > Accessibility > turn on Visual Studio Code, then run setup again (or run 'Developer: Reload Window' once)")
  fi
fi

# 9. Verify: open naver.com in a VS Code tab
if [ "$CHECK_ONLY" = 0 ] && [ -f "$EXT/extension.js" ]; then
  "$VENV/bin/python" "$ROOT/.claude/skills/vscode-tab/scripts/open_tab.py" "https://www.naver.com" --name naver --folder "$ROOT" && res "naver tab" "REQUESTED" "check screen"
fi

MANUAL+=("Log in once inside the VS Code integrated browser: Naver, ChatGPT, Gemini (quiet browser uses these logins; Claude never types passwords)")
MANUAL+=("Windows-only parts (UI Automation / PowerShell): vscode-browser wb_*.ps1, /write typing into the Naver tab, PhotoCraft, reels-ref")
MANUAL+=("Mac guide (what works / what to do instead): docs/90.reference/98.setup/Mac에서 쓸 때.md")
echo; echo "===== SUMMARY ====="; printf '%s\n' "${RESULTS[@]}"
echo "===== MANUAL (person) ====="; printf 'MANUAL | %s\n' "${MANUAL[@]}"
