# Give keyboard focus back to the Claude terminal input (xterm) of the VS Code window. Run it right before asking the user something.
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File focus_terminal.ps1 [-Folder <folder name>] [-WaitSec 0]
#   exit 0 FOCUS_TERMINAL_OK | 1 FOCUS_TERMINAL_FAIL | 2 FOCUS_TERMINAL_SKIPPED (user is in another window - focus is never stolen)
# Windows are enumerated one by one: all VS Code windows share ONE process, so Get-Process MainWindowTitle sees only one of them.
param([string]$Folder = '', [int]$WaitSec = 0)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
if (-not $Folder) { $Folder = Split-Path -Leaf (Get-Location) }
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class FT {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EP p, IntPtr l);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  public static IntPtr Find(string folder) {
    IntPtr hit = IntPtr.Zero;
    EnumWindows((h, l) => {
      if (!IsWindowVisible(h)) return true;
      var s = new StringBuilder(512); GetWindowText(h, s, 512); var t = s.ToString();
      if (t.StartsWith(folder + " - Visual Studio Code") || t.Contains(" - " + folder + " - Visual Studio Code")) { hit = h; return false; }
      return true; }, IntPtr.Zero);
    return hit;
  }
}
"@
$h = [FT]::Find($Folder)
if ($h -eq [IntPtr]::Zero) { "FOCUS_TERMINAL_FAIL no window for $Folder"; exit 1 }
$t0 = Get-Date
while ([FT]::GetForegroundWindow() -ne $h) {
  if (((Get-Date) - $t0).TotalSeconds -ge $WaitSec) { 'FOCUS_TERMINAL_SKIPPED user is in another window'; exit 2 }
  Start-Sleep -Milliseconds 500
}
$A = [System.Windows.Automation.AutomationElement]
$c = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, 'xterm-helper-textarea')
for ($i = 0; $i -lt 4; $i++) {
  if ([FT]::GetForegroundWindow() -ne $h) { 'FOCUS_TERMINAL_SKIPPED user moved to another window'; exit 2 }
  $x = @($A::FromHandle($h).FindAll([System.Windows.Automation.TreeScope]::Descendants, $c) | Where-Object { -not $_.Current.IsOffscreen })
  if ($x.Count) { try { $x[0].SetFocus() } catch {} }
  Start-Sleep -Milliseconds 400
  try { $f = $A::FocusedElement; if ($f.Current.ClassName -like '*xterm*' -and [FT]::GetForegroundWindow() -eq $h) { $ime = & (Join-Path $PSScriptRoot 'ime_reset.ps1') -Folder $Folder | Select-Object -Last 1; "FOCUS_TERMINAL_OK [$i] terminals=$($x.Count) $ime"; exit 0 } } catch {}
}
"FOCUS_TERMINAL_FAIL terminals=$($x.Count)"; exit 1
