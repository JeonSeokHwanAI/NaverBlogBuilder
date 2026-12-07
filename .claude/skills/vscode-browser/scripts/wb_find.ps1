param([string]$Folder = "", [string]$Match = "", [string]$Type = "", [string]$Name = "", [string]$NameFile = "", [switch]$Like, [int]$Max = 0)
# List elements of the VS Code window (incl. integrated-browser page content).
# -Match = regex on name, -Type = ControlType name (Button, Edit, TabItem, MenuItem, Hyperlink ...).
# -Name / -NameFile = part of the name (case-insensitive), -Like = from the start. -Max N = stop after N.
# With none of them, lists Edit/Document elements only.
. (Join-Path $PSScriptRoot "wb_common.ps1")
if ($NameFile) { $Name = Read-Utf8 $NameFile }
$shown = 0
$win = Get-VsWindow $Folder; if (-not $win) { "NO WINDOW"; exit 1 }
"WIN: " + $win.Current.Name
$all = $win.FindAll("Descendants", [System.Windows.Automation.Condition]::TrueCondition)
if ($all.Count -lt 50) { Start-Sleep -Milliseconds 800; $all = $win.FindAll("Descendants", [System.Windows.Automation.Condition]::TrueCondition) }
"COUNT: " + $all.Count
foreach ($e in $all) {
  $c = $e.Current; $t = $c.ControlType.ProgrammaticName -replace "^ControlType\.", ""
  $ok = if ($Match -or $Type -or $Name) { (-not $Match -or $c.Name -match $Match) -and (-not $Type -or $t -eq $Type) -and (Test-WbName $c.Name $Name $Like) } else { $t -match "Edit|Document" }
  if ($ok -and $c.ClassName -notmatch "xterm|terminal") {
    "{0} | name='{1}' | class='{2}' | rect={3}" -f $t, $c.Name, $c.ClassName, $c.BoundingRectangle
    if ($Max -gt 0 -and ++$shown -ge $Max) { "... (max $Max)"; break }
  }
}
