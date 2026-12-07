param([string]$NameFile, [string]$Name = "", [string]$Type = "", [switch]$Like, [switch]$Last, [int]$Index = -1, [int]$WaitSec = 2, [string]$Folder = "")
# Press (click) an element by its accessible name WITHOUT moving keyboard focus.
# Korean names: write the name to a UTF-8 file and pass -NameFile (command-line Korean breaks).
# -Like = wildcard match (name*), -Last = take the last match when several, else must be exactly one.
# -Index N = Nth match (0-based). -WaitSec = keep looking this long. The window title-bar Close/Minimize/Maximize/Restore are never pressed.
. (Join-Path $PSScriptRoot "wb_common.ps1")
if ($NameFile) { $Name = Read-Utf8 $NameFile }
if (-not $Name) { "NO NAME"; exit 1 }
$win = Get-VsWindow $Folder; if (-not $win) { "NO WINDOW"; exit 1 }
$hits = @()
$t0 = Get-Date
while ($true) {
  foreach ($e in $win.FindAll("Descendants", [System.Windows.Automation.Condition]::TrueCondition)) {
    $c = $e.Current
    $nameOk = if ($Like) { $c.Name -like "$Name*" } else { $c.Name -eq $Name }
    if ($nameOk -and (-not $Type -or $c.ControlType.ProgrammaticName -eq "ControlType.$Type") -and -not (Test-TitleBarButton $win $e)) { $hits += $e }
  }
  if ($hits.Count -gt 0 -or ((Get-Date) - $t0).TotalSeconds -ge $WaitSec) { break }
  Start-Sleep -Milliseconds 700
}
"found: " + $hits.Count
if ($hits.Count -eq 0) { "NOT FOUND"; exit 1 }
if ($Index -ge $hits.Count) { "INDEX OUT OF RANGE $Index / $($hits.Count)"; exit 1 }
if ($hits.Count -gt 1 -and -not $Last -and $Index -lt 0) { $hits | ForEach-Object { "  - " + $_.Current.Name + " " + $_.Current.BoundingRectangle }; "MORE THAN ONE - use -Last or a more exact name"; exit 1 }
$el = if ($Index -ge 0) { $hits[$Index] } else { $hits[$hits.Count - 1] }
"PRESSED (" + (Press $el) + "): " + $el.Current.Name
