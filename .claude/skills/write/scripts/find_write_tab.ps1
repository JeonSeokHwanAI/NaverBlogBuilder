# Bring an already open Naver blog WRITE tab to the front (by its address, not only its title).
# Other blog.naver.com tabs (reading a post) are not taken. No mouse, no keys. If none, the original tab is put back.
# Output: REUSED <url> [total N] (exit 0) | NONE (exit 2) | NO_WINDOW (exit 1)
param([string]$Folder = 'NaverBlogBuilder')
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\..\..\vscode-browser\scripts\wb_common.ps1"
$SI = [System.Windows.Automation.SelectionItemPattern]::Pattern
$VP = [System.Windows.Automation.ValuePattern]::Pattern

function Get-Url($win) {
  foreach ($e in (Find-WbElements $win 'Edit' '' $false)) {
    $p = $null
    try {
      if ($e.Current.BoundingRectangle.Y -lt $win.Current.BoundingRectangle.Y + 200 -and
          $e.TryGetCurrentPattern($VP, [ref]$p) -and $p.Current.Value -match '^https?://') { return $p.Current.Value }
    } catch {}
  }
  return ''
}
function Test-Write([string]$u) { $u -match '^https?://blog\.naver\.com/.*(Redirect=Write|GoBlogWrite|PostWriteForm|/postwrite)' }
function Select-Tab($t) { $p = $null; if ($t.TryGetCurrentPattern($SI, [ref]$p)) { $p.Select(); Start-Sleep -Milliseconds 700 } }

$win = Get-WbWindow $Folder
if (-not $win) { "NO_WINDOW $Folder"; exit 1 }
$tabs = @(Find-WbElements $win 'TabItem' '' $false | Where-Object { $_.Current.ClassName -like 'tab *' })
$orig = $null
foreach ($t in $tabs) { $p = $null; if ($t.TryGetCurrentPattern($SI, [ref]$p) -and $p.Current.IsSelected) { $orig = $t; break } }
[Console]::Out.WriteLine('LISTED'); [Console]::Out.Flush()
[void][Console]::In.ReadLine()   # wait until the caller has saved the focus
$cands = @($tabs | Where-Object { $_.Current.Name -like '*blog.naver.com*' })
if ($cands.Count -eq 0) { 'NONE'; exit 2 }

# the tab in front wins
if ($orig -and $orig.Current.Name -like '*blog.naver.com*') {
  $u = Get-Url $win
  if (Test-Write $u) { "REUSED $u [blog tabs $($cands.Count)]"; exit 0 }
}
for ($i = $cands.Count - 1; $i -ge 0; $i--) {
  Select-Tab $cands[$i]
  $u = Get-Url $win
  if (Test-Write $u) { "REUSED $u [blog tabs $($cands.Count)]"; exit 0 }
}
if ($orig) { Select-Tab $orig }
'NONE'; exit 2
