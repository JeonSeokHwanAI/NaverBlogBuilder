# Read what is written in the Naver blog editor (SmartEditor ONE) open in the VS Code integrated browser tab.
# UI Automation only (no focus change, no keys). Title, images (file names) and text paragraphs in order.
# Output: UTF-8 markdown to -Out (default docs/20.working/22.state/.typing/editor_read.md) + echo.
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File read_editor.ps1 [-Folder NaverBlogBuilder] [-Out <md>]
param([string]$Folder='NaverBlogBuilder',[string]$Out='',[switch]$Raw)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$A = [System.Windows.Automation.AutomationElement]; $TS = [System.Windows.Automation.TreeScope]
$T = [System.Windows.Automation.Condition]::TrueCondition
$win = $null
foreach ($x in $A::RootElement.FindAll($TS::Children, $T)) { if ($x.Current.Name -like "*$Folder - Visual Studio Code*") { $win = $x; break } }
if (-not $win) { "NO_WINDOW $Folder"; exit 1 }
$wrap = $null
for ($try = 0; $try -lt 3 -and -not $wrap; $try++) {
  foreach ($e in $win.FindAll($TS::Descendants, $T)) { if ($e.Current.ClassName -eq 'se-components-wrap') { $wrap = $e; break } }
  if (-not $wrap) { Start-Sleep -Milliseconds 700 }
}
if (-not $wrap) { "NO_EDITOR (blog write tab not in front?)"; exit 2 }
$walker = [System.Windows.Automation.TreeWalker]::RawViewWalker
$zw = [string][char]0x200B
$script:lines = New-Object System.Collections.Generic.List[string]
$script:title = ''
function TextOf($el) {
  $s = ''
  $ch = $walker.GetFirstChild($el)
  while ($ch) {
    if ($ch.Current.ControlType.ProgrammaticName -eq 'ControlType.Text') { $s += $ch.Current.Name } else { $s += (TextOf $ch) }
    $ch = $walker.GetNextSibling($ch)
  }
  return $s
}
function Walk($el, $inTitle) {
  $c = $el.Current
  if ($c.ClassName -like '*se-documentTitle*') { $inTitle = $true }
  if ($c.ControlType.ProgrammaticName -eq 'ControlType.Image' -and $c.ClassName -like '*se-image-resource*') { $script:lines.Add("[이미지: $($c.Name)]"); return }
  if ($c.ClassName -like 'se-text-paragraph*') {
    $t = (TextOf $el).Replace($zw, '').TrimEnd()
    if ($inTitle) { $script:title += $t } else { $script:lines.Add($t) }
    return
  }
  $ch = $walker.GetFirstChild($el)
  while ($ch) { Walk $ch $inTitle; $ch = $walker.GetNextSibling($ch) }
}
Walk $wrap $false
$body = ($script:lines -join "`n") -replace "(\n\s*){3,}", "`n`n"
if ($Raw) { $md = "# 제목`n$($script:title)`n`n# 본문`n$body`n" } else { $md = "# 제목`n$($script:title)`n`n# 본문`n$($body.Trim())`n" }
if (-not $Out) { $Out = Join-Path (Resolve-Path "$PSScriptRoot/../../../..") 'docs/20.working/22.state/.typing/editor_read.md' }
New-Item -ItemType Directory -Force (Split-Path $Out) | Out-Null
[System.IO.File]::WriteAllText($Out, $md, (New-Object System.Text.UTF8Encoding $false))
$md
"SAVED $Out"
