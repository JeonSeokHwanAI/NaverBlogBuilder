param([string]$NameFile, [string]$Name = "", [switch]$Gone, [int]$MaxSec = 240, [int]$AppearSec = 30, [int]$TimeoutSec = 0, [string]$Type = "", [switch]$Like, [string]$Folder = "")
# Wait for an element (by name, wildcard name*) to appear, or with -Gone to appear and then disappear.
# ChatGPT image: -Name "Creating image" -Gone  (waits up to -AppearSec for it to start first).
# -TimeoutSec N = one limit for everything: no -AppearSec cut-off, and -Gone also ends at once when it is not there
# (checked again after 2 s). Names always match from the start, so -Like is accepted and changes nothing. -Type = ControlType name.
. (Join-Path $PSScriptRoot "wb_common.ps1")
if ($NameFile) { $Name = Read-Utf8 $NameFile }
function Has { $w = Get-VsWindow $Folder; if (-not $w) { return $false }
  foreach ($e in $w.FindAll("Descendants", [System.Windows.Automation.Condition]::TrueCondition)) { if ($e.Current.Name -like "$Name*" -and (-not $Type -or $e.Current.ControlType.ProgrammaticName -eq "ControlType.$Type")) { return $true } }
  return $false }
$t0 = Get-Date
$seen = $false
if (-not $Name) { "NO NAME"; exit 1 }
if ($TimeoutSec -gt 0) {
  while (((Get-Date) - $t0).TotalSeconds -lt $TimeoutSec) {
    if (Has) { if (-not $Gone) { "APPEARED after " + [int]((Get-Date) - $t0).TotalSeconds + "s"; exit 0 } }
    elseif ($Gone -and (Get-VsWindow $Folder)) { Start-Sleep -Seconds 2; if (-not (Has)) { "GONE after " + [int]((Get-Date) - $t0).TotalSeconds + "s"; exit 0 } }
    Start-Sleep -Seconds 1
  }
  "TIMEOUT"; exit 1
}
while (((Get-Date) - $t0).TotalSeconds -lt $AppearSec) { if (Has) { $seen = $true; break }; Start-Sleep -Seconds 2 }
if (-not $Gone) { if ($seen) { "APPEARED after " + [int]((Get-Date) - $t0).TotalSeconds + "s"; exit 0 } else { "NOT APPEARED"; exit 1 } }
if (-not $seen) { "NEVER APPEARED (already finished, or not started)"; exit 0 }
while (((Get-Date) - $t0).TotalSeconds -lt $MaxSec) { if (-not (Has)) { "GONE after " + [int]((Get-Date) - $t0).TotalSeconds + "s"; exit 0 }; Start-Sleep -Seconds 5 }
"TIMEOUT"; exit 1
