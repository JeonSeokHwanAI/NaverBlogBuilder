# Print the current URL in the integrated browser's address bar (read-only, no keys, no focus change).
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File wb_url.ps1 [-Folder <folder name>]
param([string]$Folder='')
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\wb_common.ps1"
$win = Get-WbWindow $Folder
if (-not $win) { "NO_WINDOW"; exit 1 }
foreach ($e in (Find-WbElements $win 'Edit' '' $false)) {
  $p = $null
  try {
    if ($e.Current.BoundingRectangle.Y -lt $win.Current.BoundingRectangle.Y + 200 -and
        $e.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$p) -and
        $p.Current.Value -match '^https?://') { $p.Current.Value; exit 0 }
  } catch {}
}
"NO_ADDRESS_BAR"; exit 2
