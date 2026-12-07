# Navigate the active integrated-browser tab to a URL.
# Puts the URL into the address bar with UI Automation (ValuePattern.SetValue — no typed characters, so a Korean IME
# or the user typing elsewhere can't mangle it), presses Enter, then checks the bar shows the target and retries.
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File wb_goto.ps1 -Url <https://...> [-Folder NaverBlogBuilder] [-WaitSec 4]
param([string]$Url,[string]$Folder='NaverBlogBuilder',[int]$WaitSec=4)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\wb_common.ps1"
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class GW { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); }
"@
$win = Get-WbWindow $Folder
if (-not $win) { "NO_WINDOW $Folder"; exit 1 }
# returns the address bar's ValuePattern (Edit near the top whose value is a URL)
function Get-BarPattern {
  foreach ($e in (Find-WbElements $win 'Edit' '' $false)) {
    $p = $null
    try {
      if ($e.Current.BoundingRectangle.Y -lt $win.Current.BoundingRectangle.Y + 200 -and
          $e.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$p) -and
          $p.Current.Value -match '^(https?://|[\w.-]+\.\w+/)') { return ,@($e, $p) }
    } catch {}
  }
  return $null
}
# success key = last path segment of the target (reel id, encoded tag ...); sites may redirect the rest
$key = ([uri]$Url).AbsolutePath.Trim('/').Split('/')[-1].ToLower()
$hostKey = ([uri]$Url).Host -replace '^www\.',''
for ($try = 1; $try -le 3; $try++) {
  $bp = $null
  for ($w = 0; $w -lt 10 -and -not $bp; $w++) { $bp = Get-BarPattern; if (-not $bp) { Start-Sleep -Milliseconds 500 } }
  if (-not $bp) { "NO_ADDRESS_BAR"; exit 2 }
  $bar, $vp = $bp
  [GW]::SetForegroundWindow([IntPtr]$win.Current.NativeWindowHandle) | Out-Null
  try { $bar.SetFocus() } catch {}
  Start-Sleep -Milliseconds 150
  try { $vp.SetValue($Url) } catch { Start-Sleep -Milliseconds 500; continue }
  Start-Sleep -Milliseconds 150
  if ($vp.Current.Value -ne $Url) { Start-Sleep -Milliseconds 300; continue }
  # Enter can be refused ("Access is denied") when the PC is locked / secure desktop is up —
  # then the bar shows the new URL but the page never changes, so treat it as a failure.
  try { [System.Windows.Forms.SendKeys]::SendWait('{ENTER}') } catch { "ENTER_BLOCKED (locked screen?) $($_.Exception.Message)"; Start-Sleep -Seconds 2; continue }
  Start-Sleep -Seconds $WaitSec
  $bp2 = Get-BarPattern
  $now = if ($bp2) { $bp2[1].Current.Value } else { '' }
  if ($now.ToLower().Contains($hostKey) -and (-not $key -or $now.ToLower().Contains($key))) { "GOTO $Url"; exit 0 }
  "RETRY $try (bar shows: $now)"
}
"GOTO_FAILED $Url"; exit 3
