# Scroll one integrated-browser page down by bringing links matching -Link into view (UI Automation ScrollItemPattern).
# No focus, keys or mouse. Collects matching links after every step (a virtual list drops earlier cards).
# Output TSV (UTF-8): round<TAB>left<TAB>top<TAB>width<TAB>height<TAB>href<TAB>text
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File wb_scroll.ps1 -Url "m\.naver\.com" -Link "blog\.naver|cafe\.naver" -Out <tsv> [-Rounds 8] [-End 'services\.html']  (-End = footer link to scroll to, loads an endless feed)
param([string]$Url='.', [string]$Link='.', [string]$Out='', [int]$Rounds=8, [string]$End='', [string]$Press='', [int]$PauseMs=1800, [string]$Folder='')
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\wb_common.ps1"
$win = Get-WbWindow $Folder
if (-not $win) { "NO_WINDOW $Folder"; exit 1 }
$VP = [System.Windows.Automation.ValuePattern]::Pattern
$SI = [System.Windows.Automation.ScrollItemPattern]::Pattern
$LC = New-Object System.Windows.Automation.PropertyCondition($script:A::ControlTypeProperty, [System.Windows.Automation.ControlType]::Hyperlink)
function Get-Page {
  foreach ($d in (Find-WbElements $win 'Document' '' $false)) {
    $p = $null
    try { if ($d.TryGetCurrentPattern($VP, [ref]$p) -and $p.Current.Value -match $Url) { return $d } } catch {}
  }
}
$rows = New-Object System.Collections.Generic.List[string]
$seen = @{}
$doc = Get-Page
if (-not $doc) { "NO_PAGE $Url"; exit 2 }
if ($Press) {
  foreach ($e in $doc.FindAll($script:TS::Descendants, $LC)) {
    $p = $null
    if ($e.TryGetCurrentPattern($VP, [ref]$p) -and $p.Current.Value -match $Press) { "PRESS $(Invoke-WbElement $e)"; Start-Sleep 5; $doc = Get-Page; break }
  }
}
$stale = 0
for ($r = 0; $r -lt $Rounds -and $stale -lt 3; $r++) {
  $last = $null; $new = 0
  foreach ($e in $doc.FindAll($script:TS::Descendants, $LC)) {
    try {
      $p = $null; $h = ''
      if ($e.TryGetCurrentPattern($VP, [ref]$p)) { $h = $p.Current.Value }
      if ($End -and -not $last -and $h -match $End) { $last = $e }
      if ($h -notmatch $Link) { continue }
      if (-not $End) { $last = $e }
      $key = ($h -replace '\?.*$', '')
      if ($h -match 'mediaId=([A-F0-9]+)') { $key = $Matches[1] }
      if ($seen.ContainsKey($key)) { continue }
      $seen[$key] = 1; $new++
      $b = $e.Current.BoundingRectangle
      $n = ("$($e.Current.Name)" -replace '[\t\r\n]+', ' ').Trim()
      $rows.Add("$r`t$([int]$b.X)`t$([int]$b.Y)`t$([int]$b.Width)`t$([int]$b.Height)`t$h`t$n")
    } catch {}
  }
  if ($new -eq 0) { $stale++ } else { $stale = 0 }
  if ($last) { $p = $null; try { if ($last.TryGetCurrentPattern($SI, [ref]$p)) { $p.ScrollIntoView() } else { "NO_SCROLL_PATTERN" } } catch { "SCROLL_ERR $_" } }
  Start-Sleep -Milliseconds $PauseMs
}
if ($Out) { [IO.File]::WriteAllLines($Out, $rows, (New-Object Text.UTF8Encoding $false)) } else { $rows }
"LINKS $($rows.Count) rounds $r"
