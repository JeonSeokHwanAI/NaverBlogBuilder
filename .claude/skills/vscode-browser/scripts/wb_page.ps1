# Dump one integrated-browser page (text + links, document order) via UI Automation. Read-only: no focus, keys or mouse.
# The tree also holds other open tabs, so the page is picked by its URL.
# Output TSV (UTF-8): kind<TAB>y<TAB>href<TAB>text   kind = L (link) | H (heading) | T (text)
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File wb_page.ps1 -Url "search\.naver\.com" -Out <tsv> [-Folder <folder name>]
param([string]$Url='.', [string]$Out='', [string]$Folder='', [int]$WaitSec=8)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\wb_common.ps1"
$win = Get-WbWindow $Folder
if (-not $win) { "NO_WINDOW $Folder"; exit 1 }
$VP = [System.Windows.Automation.ValuePattern]::Pattern
$doc = $null
for ($i = 0; $i -lt $WaitSec * 2 -and -not $doc; $i++) {
  foreach ($d in (Find-WbElements $win 'Document' '' $false)) {
    $p = $null
    try { if ($d.TryGetCurrentPattern($VP, [ref]$p) -and $p.Current.Value -match $Url) { $doc = $d; break } } catch {}
  }
  if (-not $doc) { Start-Sleep -Milliseconds 500 }
}
if (-not $doc) { "NO_PAGE $Url"; exit 2 }
$rows = New-Object System.Collections.Generic.List[string]
foreach ($e in $doc.FindAll($script:TS::Descendants, $script:TC)) {
  try {
    $c = $e.Current
    $t = $c.ControlType.ProgrammaticName
    $n = ("$($c.Name)" -replace '[\t\r\n]+', ' ').Trim()
    $y = [int]$c.BoundingRectangle.Y
    if ($t -eq 'ControlType.Hyperlink') {
      $p = $null; $h = ''
      if ($e.TryGetCurrentPattern($VP, [ref]$p)) { $h = $p.Current.Value }
      $rows.Add("L`t$y`t$h`t$n")
    } elseif ($t -eq 'ControlType.Text' -and $n) {
      $kind = 'T'; if ($c.LocalizedControlType -match 'head') { $kind = 'H' }
      $rows.Add("$kind`t$y`t`t$n")
    }
  } catch {}
}
if ($Out) { [IO.File]::WriteAllLines($Out, $rows, (New-Object Text.UTF8Encoding $false)) } else { $rows }
"PAGE $($rows.Count) rows"
