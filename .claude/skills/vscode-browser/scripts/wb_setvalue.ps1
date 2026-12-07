param([string]$NameFile, [string]$Name = "", [Parameter(Mandatory=$true)][string]$TextFile, [switch]$Last, [string]$Folder = "", [int]$WaitSec = 120)
# Put text into a page input WITHOUT keystrokes, via UI Automation ValuePattern.SetValue.
# SetValue moves keyboard focus into the page -> pulls this window to the front. So it runs ONLY while this
# VS Code window is already in front (waits up to -WaitSec, then exits 2 without doing anything).
# Prints the focused element before/after so we can see whether keyboard focus moved.
# Korean: pass the field name with -NameFile and the text with -TextFile (UTF-8 files).
. (Join-Path $PSScriptRoot "wb_common.ps1")
if ($NameFile) { $Name = Read-Utf8 $NameFile }
$text = Read-Utf8 $TextFile
$win = Get-VsWindow $Folder; if (-not $win) { "NO WINDOW"; exit 1 }
$cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Edit)
$hits = @()
for ($i = 0; $i -lt 3 -and $hits.Count -eq 0; $i++) {
  foreach ($e in $win.FindAll("Descendants", $cond)) { if ($e.Current.Name -eq $Name) { $hits += $e } }
  if ($hits.Count -eq 0) { Start-Sleep -Milliseconds 700 }
}
"found: " + $hits.Count
if ($hits.Count -eq 0) { "NOT FOUND"; exit 1 }
if ($hits.Count -gt 1 -and -not $Last) { "MORE THAN ONE - use -Last"; exit 1 }
$el = $hits[$hits.Count - 1]
$ok = Wait-WinForeground $win $WaitSec
if ($ok -is [array]) { $ok[0]; $ok = $ok[-1] }
if (-not $ok) { "SKIPPED - window not in front (user busy elsewhere). Nothing typed."; exit 2 }
$f0 = [System.Windows.Automation.AutomationElement]::FocusedElement
"focus before: " + $f0.Current.ControlType.ProgrammaticName + " '" + $f0.Current.Name + "'"
"patterns: " + (($el.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName }) -join ", ")
$vp = $null
if ($el.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$vp)) {
  $vp.SetValue($text)
  Start-Sleep -Milliseconds 500
  "SET (value): now='" + $vp.Current.Value.Substring(0, [Math]::Min(40, $vp.Current.Value.Length)) + "'"
} else { "NO VALUE PATTERN"; exit 1 }
$f1 = [System.Windows.Automation.AutomationElement]::FocusedElement
"focus after: " + $f1.Current.ControlType.ProgrammaticName + " '" + $f1.Current.Name + "'"
