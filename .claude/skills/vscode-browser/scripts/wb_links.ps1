# List hyperlinks (text + href) of the page in the front integrated-browser tab via UI Automation (ValuePattern = href).
# No focus change, no keys. Output: one "href<TAB>name" per line, de-duplicated; -Match filters href (regex).
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File wb_links.ps1 [-Match "/reel/"] [-Folder <folder name>] [-Out <utf8 tsv>]
param([string]$Match='',[string]$Folder='',[string]$Out='')
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\wb_common.ps1"
$win = Get-WbWindow $Folder
if (-not $win) { "NO_WINDOW $Folder"; exit 1 }
$seen = @{}; $lines = New-Object System.Collections.Generic.List[string]
for ($try = 0; $try -lt 2; $try++) {   # UIA tree can be lazy on the first query
  foreach ($e in (Find-WbElements $win 'Hyperlink' '' $false)) {
    $p = $null; $href = ''
    try { if ($e.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$p)) { $href = $p.Current.Value } } catch {}
    if (-not $href -or $seen.ContainsKey($href)) { continue }
    if ($Match -and $href -notmatch $Match) { continue }
    $seen[$href] = 1
    $lines.Add("$href`t$($e.Current.Name -replace '\s+',' ')")
  }
  if ($lines.Count) { break }; Start-Sleep -Milliseconds 800
}
if ($Out) { [IO.File]::WriteAllLines($Out, $lines, (New-Object Text.UTF8Encoding $false)) }
$lines
"LINKS $($lines.Count)"
