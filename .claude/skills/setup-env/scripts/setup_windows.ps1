# NaverBlogBuilder - new PC environment setup (Windows).
# Checks each item first, installs only what is missing, re-checks, and prints a RESULT table.
# ASCII only on purpose: Windows PowerShell 5.1 reads BOM-less UTF-8 .ps1 files as ANSI.
# Usage (from anywhere):
#   powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/setup-env/scripts/setup_windows.ps1 [-CheckOnly] [-NoReload]
param([switch]$CheckOnly, [switch]$NoReload)
$ErrorActionPreference = 'Continue'
$Root = (Resolve-Path "$PSScriptRoot\..\..\..\..").Path
$Req  = Join-Path $Root '.claude\skills\setup-env\requirements.txt'
$Folder = Split-Path $Root -Leaf
$results = New-Object System.Collections.Generic.List[string]
$manual  = New-Object System.Collections.Generic.List[string]
$script:needReload = $false

function Add-Result($item, $status, $ver) { $results.Add("RESULT | $item | $status | $ver"); Write-Output "== $item : $status $ver" }
function Update-PathEnv {
  $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
  $lb = Join-Path $env:USERPROFILE '.local\bin'
  if ((Test-Path $lb) -and ($env:Path -notlike "*$lb*")) { $env:Path += ";$lb" }
}
function Invoke-Winget($id) {
  if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { $manual.Add("winget missing: install 'App Installer' from Microsoft Store, then run setup again"); return }
  winget install --id $id -e --silent --accept-source-agreements --accept-package-agreements
  Update-PathEnv
}
# Step: check -> (install -> check). $check returns version string or $null.
function Step($item, [scriptblock]$check, [scriptblock]$install) {
  $v = & $check
  if ($v) { Add-Result $item 'OK (already)' $v; return $true }
  if ($CheckOnly) { Add-Result $item 'MISSING' ''; return $false }
  Write-Output "-- installing: $item"
  & $install
  $v = & $check
  if ($v) { Add-Result $item 'INSTALLED' $v; return $true }
  Add-Result $item 'FAILED' ''; return $false
}
Update-PathEnv

# 1. Git
Step 'git' { try { (git --version 2>$null) } catch { $null } } { Invoke-Winget 'Git.Git' } | Out-Null

# 1-1. VS Code (Claude runs in its terminal; explorer / chat log / planner tabs open inside it)
function Get-CodeCmd {
  $c = Get-Command code -ErrorAction SilentlyContinue
  if ($c) { return $c.Source }
  foreach ($p in @((Join-Path $env:LOCALAPPDATA 'Programs\Microsoft VS Code\bin\code.cmd'), 'C:\Program Files\Microsoft VS Code\bin\code.cmd')) { if (Test-Path $p) { return $p } }
  $null
}
Step 'vscode' { $c = Get-CodeCmd; if ($c) { (& $c --version 2>$null | Select-Object -First 1) } } { Invoke-Winget 'Microsoft.VisualStudioCode' } | Out-Null

# 2. Python 3.12 (+ py launcher)
$pyOk = Step 'python3.12' { try { $o = (py -3.12 --version 2>$null); if ($LASTEXITCODE -eq 0) { $o } } catch { $null } } { Invoke-Winget 'Python.Python.3.12' }

# 3. Python packages (requirements.txt)
if ($pyOk) {
  Step 'pip packages' {
    py -3.12 -c "import requests, bs4, playwright, selenium, webdriver_manager, pyperclip, pyautogui, frontmatter, PIL, fitz, numpy, cv2, yt_dlp, pywinauto" 2>$null
    if ($LASTEXITCODE -eq 0) { 'requirements.txt' }
  } { py -3.12 -m pip install --upgrade pip; py -3.12 -m pip install -r "$Req" } | Out-Null

  # 4. Playwright Chromium
  Step 'playwright chromium' {
    $d = Get-ChildItem (Join-Path $env:LOCALAPPDATA 'ms-playwright') -Directory -Filter 'chromium*' -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($d) { $d.Name }
  } { py -3.12 -m playwright install chromium } | Out-Null
} else { Add-Result 'pip packages' 'SKIPPED (no python)' ''; Add-Result 'playwright chromium' 'SKIPPED (no python)' '' }

# 5. Claude Code CLI - terminal 'claude' must work in EVERY new terminal (VS Code, Windows Terminal, PS 5.1 and PS 7).
#    Three layers: (a) native install in ~/.local/bin  (b) User PATH  (c) PowerShell profile fallback function
#    (c) covers the case where VS Code was started before PATH changed (its terminals keep the old PATH until a full restart).
$claudeExe = Join-Path $env:USERPROFILE '.local\bin\claude.exe'
Step 'claude cli (native)' { if (Test-Path $claudeExe) { (& $claudeExe --version 2>$null) } } {
  Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression
} | Out-Null
Step 'claude on User PATH' {
  $up = [Environment]::GetEnvironmentVariable('Path','User')
  if ($up -like "*$env:USERPROFILE\.local\bin*") { '.local\bin' }
} {
  $up = [Environment]::GetEnvironmentVariable('Path','User'); if (-not $up) { $up = '' }
  [Environment]::SetEnvironmentVariable('Path', ($up.TrimEnd(';') + ";$env:USERPROFILE\.local\bin"), 'User')
  Update-PathEnv
} | Out-Null
Step 'powershell execution policy' {
  # what a NORMAL terminal gets: first defined of MachinePolicy > UserPolicy > CurrentUser > LocalMachine (ignore this
  # script's own -ExecutionPolicy Bypass process scope). All Undefined = Restricted on Windows client = profiles blocked.
  $eff = 'Restricted'
  foreach ($sc in 'MachinePolicy','UserPolicy','CurrentUser','LocalMachine') { $v = Get-ExecutionPolicy -Scope $sc; if ($v -ne 'Undefined') { $eff = "$v"; $src = $sc; break } }
  if ($eff -in 'RemoteSigned','Unrestricted','Bypass') { "$src=$eff" }
} { Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force } | Out-Null
$docs = [Environment]::GetFolderPath('MyDocuments')     # OneDrive-redirected Documents handled
$profiles = @((Join-Path $docs 'WindowsPowerShell\profile.ps1'), (Join-Path $docs 'PowerShell\profile.ps1'))   # PS 5.1, PS 7 (all hosts)
$marker = '# >>> NaverBlogBuilder claude >>>'
$block = @'
# >>> NaverBlogBuilder claude >>>
# Fallback so 'claude' works even when this terminal's PATH is stale (added by setup-env/setup_windows.ps1).
if (-not (Get-Command claude -CommandType Application -ErrorAction SilentlyContinue)) {
  function global:claude {
    $c = Join-Path $env:USERPROFILE '.local\bin\claude.exe'
    if (-not (Test-Path $c)) {
      $c = (Get-ChildItem "$env:USERPROFILE\.vscode\extensions\anthropic.claude-code-*\resources\native-binary\claude.exe" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1).FullName
    }
    if ($c) { & $c @args } else { Write-Error 'claude.exe not found - run .claude/skills/setup-env/scripts/setup_windows.ps1' }
  }
}
# <<< NaverBlogBuilder claude <<<
'@
Step 'claude profile fallback' {
  $ok = $true; foreach ($pf in $profiles) { if (-not ((Test-Path $pf) -and (Select-String -Path $pf -SimpleMatch $marker -Quiet))) { $ok = $false } }
  if ($ok) { 'PS5.1 + PS7 profiles' }
} {
  foreach ($pf in $profiles) {
    New-Item -ItemType Directory -Force (Split-Path $pf) | Out-Null
    if (-not ((Test-Path $pf) -and (Select-String -Path $pf -SimpleMatch $marker -Quiet))) { Add-Content -Path $pf -Value "`r`n$block" -Encoding ASCII }
  }
} | Out-Null
# Final proof: a NEW PowerShell process (loads profile, like a new terminal) must run 'claude --version'.
# Run it with PATH rebuilt from the registry (what a freshly started terminal gets) and with a stale PATH that has
# NO claude at all (strips every dir holding claude.exe/.cmd, e.g. .local\bin, npm) -> must still work via the profile.
# -ExecutionPolicy is NOT passed, so the real policy applies (profile blocked if Restricted).
$freshPath = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
$stalePath = ($freshPath -split ';' | Where-Object { $_ -and -not (Test-Path (Join-Path $_ 'claude.exe')) -and -not (Test-Path (Join-Path $_ 'claude.cmd')) -and -not (Test-Path (Join-Path $_ 'claude.ps1')) }) -join ';'
$psExe = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
foreach ($case in @(@('new terminal', $freshPath), @('stale-PATH terminal', $stalePath))) {
  $save = $env:Path; $env:Path = $case[1]
  $out = (& $psExe -NoLogo -Command "claude --version" 2>&1 | Out-String).Trim()
  $env:Path = $save
  if ($out -match 'Claude Code') { Add-Result "claude in $($case[0])" 'OK' $out } else { Add-Result "claude in $($case[0])" 'FAILED' $out }
}

# 6. Project skills -> user skills folder (vscode-tab, vscode-browser, vscode-explorer)
$userSkills = Join-Path $env:USERPROFILE '.claude\skills'
foreach ($s in 'vscode-tab','vscode-browser','vscode-explorer') {
  $src = Join-Path $Root ".claude\skills\$s"; $dst = Join-Path $userSkills $s
  Step "skill $s" {
    if (-not (Test-Path $dst)) { return $null }
    if (Test-Path (Join-Path $dst '.installed.json')) { return 'managed by claude-code-toolkit (not touched)' }
    $a = Get-ChildItem $src -Recurse -File | Where-Object { $_.FullName -notmatch '__pycache__' } | ForEach-Object { $_.FullName.Substring($src.Length) + ':' + (Get-FileHash $_.FullName).Hash }
    $b = Get-ChildItem $dst -Recurse -File | Where-Object { $_.FullName -notmatch '__pycache__' } | ForEach-Object { $_.FullName.Substring($dst.Length) + ':' + (Get-FileHash $_.FullName).Hash }
    if (-not (Compare-Object @($a) @($b))) { 'same as project' }
  } {
    New-Item -ItemType Directory -Force $userSkills | Out-Null
    if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
    Copy-Item -Recurse $src $userSkills
  } | Out-Null
}

# 6-1. Claude plugin: I'm not AI (humanize-korean) - THIS PROJECT ONLY (scope project, 2026-12-02)
#      .claude/settings.json already names it, but a new PC has no plugin cache until it is installed.
Step 'plugin humanize-korean (project)' {
  Push-Location $Root; $o = (claude plugin list 2>$null | Out-String); Pop-Location
  if ($o -match 'humanize-korean@im-not-ai\s+Version:\s*(\S+)\s+Scope:\s*project') { "v$($Matches[1]) project only" }
} {
  Push-Location $Root
  claude plugin marketplace add epoko77-ai/im-not-ai --scope project
  claude plugin install humanize-korean@im-not-ai --scope project
  Pop-Location
} | Out-Null

# 7. vscode-tab opens tabs without an extension on Windows
$openTab = Join-Path $Root '.claude\skills\vscode-tab\scripts\open_tab.py'
Add-Result 'vscode-tab' 'OK' 'no extension needed on Windows'

# 7-1. quiet browser: VS Code extension + core.js + Naver page helper (project is the source)
if ($pyOk) {
  $qb = Join-Path $Root '.claude\skills\vscode-quiet-browser\scripts'
  $nb = Join-Path $Root '.claude\skills\naver-browser\scripts'
  $qbHome = Join-Path $env:USERPROFILE '.vscode-quiet-browser'
  $script:qbUpgrade = $false
  Step 'quiet browser' {
    if (-not (Get-Command code -ErrorAction SilentlyContinue)) { return $null }
    $want = (Get-Content (Join-Path $qb 'extension\package.json') -Raw -Encoding UTF8 | ConvertFrom-Json).version
    $have = (& code --list-extensions --show-versions 2>$null) | Where-Object { $_ -like 'local.vscode-quiet-browser@*' }
    if ($have -ne "local.vscode-quiet-browser@$want") { $script:qbUpgrade = [bool]$have; return $null }
    foreach ($pair in @(@((Join-Path $qb 'extension\core.js'), (Join-Path $qbHome 'core.js')), @((Join-Path $nb 'page_naver.js'), (Join-Path $qbHome 'plugins\naver.js')))) {
      if (-not (Test-Path $pair[1]) -or (Get-FileHash $pair[0]).Hash -ne (Get-FileHash $pair[1]).Hash) { return $null }
    }
    $have
  } { py -3.12 -X utf8 (Join-Path $qb 'install.py'); py -3.12 -X utf8 (Join-Path $nb 'install_page.py') } | Out-Null
  if ($script:qbUpgrade -and -not $CheckOnly) { $manual.Add('quiet browser extension was upgraded: run Reload Window once in VS Code') }
  if (-not (Get-Command code -ErrorAction SilentlyContinue)) { $manual.Add("'code' command missing: VS Code > Command Palette > Shell Command, then run setup again (quiet browser)") }
} else { Add-Result 'quiet browser' 'SKIPPED (no python)' '' }

# 7-3. VS Code extensions the skills use: Office Viewer (explorer Excel/Word), Excalidraw (/sketch), Live Preview (2026-12-07), simple-opener (/naversearch, vsix in project)
$codeC = Get-CodeCmd
if ($codeC) {
  foreach ($e in @(@('cweijan.vscode-office', 'explorer Excel/Word view'), @('pomdtr.excalidraw-editor', '/sketch'), @('ms-vscode.live-server', 'Live Preview (HTML live view)'))) {
    $extId = $e[0]; $extUse = $e[1]
    Step "ext $extId" { if (@(& $codeC --list-extensions 2>$null) -contains $extId) { $extUse } } { & $codeC --install-extension $extId --force | Out-Null; $script:needReload = $true } | Out-Null
  }
  $vsix = Join-Path $Root '.claude\skills\naversearch\scripts\vscode-opener\nbb-simple-opener.vsix'
  Step 'ext nbb.simple-opener' { if (@(& $codeC --list-extensions 2>$null) -contains 'nbb.simple-opener') { '/naversearch (vsix in project)' } } { & $codeC --install-extension $vsix --force | Out-Null; $script:needReload = $true } | Out-Null
} else { Add-Result 'vscode extensions' 'SKIPPED (no code command)' '' }

# 7-1b. Working folders the scripts write into (a fresh copy has none: 2026-12-07 other PC ".typing missing").
$wd = @('docs/20.working/21.scraped', 'docs/20.working/22.state/.typing', 'docs/20.working/23.drafts', 'docs/30.output/31.posts', 'docs/30.output/32.reviews', 'docs/30.output/33.reports', 'docs/10.input')
$miss = @($wd | Where-Object { -not (Test-Path (Join-Path $Root $_)) })
if ($miss.Count -eq 0) { Add-Result 'working folders' 'OK' '' }
elseif ($CheckOnly) { Add-Result 'working folders' 'MISSING' ($miss -join ', ') }
else { $miss | ForEach-Object { New-Item -ItemType Directory -Force (Join-Path $Root $_) | Out-Null }; Add-Result 'working folders' 'INSTALLED' "$($miss.Count) created" }

# 7-2. Start tabs (SessionStart hook: explorer -> chat log -> planner, 2026-12-07 "must work on window, mac").
#      Claude Code runs hooks with Git Bash, so test the exact line the hook runs: sh .claude/hooks/py.sh ...
$sh = $env:CLAUDE_CODE_GIT_BASH_PATH
if (-not $sh -or -not (Test-Path $sh)) {
  $git = Get-Command git -ErrorAction SilentlyContinue
  if ($git) { $sh = Join-Path (Split-Path (Split-Path $git.Source)) 'bin\sh.exe' }
}
if ($sh -and (Test-Path $sh)) {
  $st = "$(& $sh (Join-Path $Root '.claude\hooks\py.sh') (Join-Path $Root '.claude\skills\start-tabs\scripts\start_tabs.py') --check | Select-Object -Last 1)"
  if ($st -like 'START_TABS_OK*') { Add-Result 'start tabs (hook)' 'OK' ($st -replace '^START_TABS_OK ', '') }
  else { Add-Result 'start tabs (hook)' 'FAILED' ($st -replace '^START_TABS_FAIL ', '') }
} else { Add-Result 'start tabs (hook)' 'FAILED' 'Git Bash sh.exe not found (Claude Code runs hooks with it)' }

# 8. Reload VS Code window (only if extension was just installed)
if ($script:needReload -and -not $NoReload -and -not $CheckOnly) {
  $p = Get-Process Code -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like "*$Folder*" } | Select-Object -First 1
  if ($p) {
    Add-Type -AssemblyName Microsoft.VisualBasic
    $ws = New-Object -ComObject WScript.Shell
    [Microsoft.VisualBasic.Interaction]::AppActivate($p.Id); Start-Sleep -Milliseconds 700
    $ws.SendKeys('^+p'); Start-Sleep -Milliseconds 800
    $ws.SendKeys('Developer: Reload Window'); Start-Sleep -Milliseconds 800
    $ws.SendKeys('{ENTER}')
    Add-Result 'vscode reload' 'SENT' ''
    Start-Sleep -Seconds 12
  } else { $manual.Add("VS Code window for '$Folder' not found: run 'Developer: Reload Window' once") }
}

# 9. Verify: open naver.com in a VS Code tab (integrated browser)
if (-not $CheckOnly) {
  py -3.12 "$openTab" "https://www.naver.com" --name naver --folder "$Root"
  Start-Sleep -Seconds 5
  $t = (Get-Process Code -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like '*naver*' } | Select-Object -First 1).MainWindowTitle
  if ($t) { Add-Result 'naver tab' 'OK' $t } else { Add-Result 'naver tab' 'CHECK SCREEN' '' }
}

# PhotoCraft (separate program, only for /photocraft)
if (Test-Path 'C:\Program Files\ArtCraft\PhotoCraft') { Add-Result 'PhotoCraft' 'OK (already)' '' } else { Add-Result 'PhotoCraft' 'NOT INSTALLED' 'only needed for /photocraft'; $manual.Add('PhotoCraft 0.23.1: install it yourself to C:\Program Files\ArtCraft\PhotoCraft (only for /photocraft)') }

$manual.Add('Log in once inside the VS Code integrated browser: Naver, ChatGPT (Claude never types passwords)')
$manual.Add('Gemini: run .claude/skills/autopost/scripts/launch_debug_chrome.ps1 once and log in (for Gemini images)')
Write-Output ''
Write-Output '===== SUMMARY ====='
$results | ForEach-Object { Write-Output $_ }
Write-Output '===== MANUAL (person) ====='
$manual | ForEach-Object { Write-Output "MANUAL | $_" }
