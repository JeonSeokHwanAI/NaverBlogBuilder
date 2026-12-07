# Remember keyboard focus now, then give it back after a tab open has taken it.
# Protocol: prints READY once saved; a line on stdin triggers the restore; prints the result; exits.
# Only undoes a move into the VS Code window - if the user moved to some other app meanwhile, leaves them there.
# Stops at once if the user clicks the mouse (they chose where to be).
# -WaitMs: how long to wait for the tab to take focus; -WatchMs: how long to keep watching after giving it back (slow pages).
param([string]$Folder = '', [int]$WaitMs = 2500, [int]$WatchMs = 1000)
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class FK {
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int k);
  public static bool Clicked() { return GetAsyncKeyState(1) != 0 || GetAsyncKeyState(2) != 0; }
  public static string Title(IntPtr h) { var s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
}
"@
if (-not $Folder) { $Folder = Split-Path -Leaf (Get-Location) }
$A = [System.Windows.Automation.AutomationElement]
function Get-Focus { try { $A::FocusedElement } catch { $null } }
function Get-Rid($e) { try { $e.GetRuntimeId() -join '.' } catch { '' } }

$win = [FK]::GetForegroundWindow(); $el = Get-Focus; $rid = Get-Rid $el
# Focus sits in an editor tab: the new tab will cover it, so there is nothing to go back to -> use the terminal input instead.
if ([FK]::Title($win) -like "*$Folder*Visual Studio Code*") {
  $walker = [System.Windows.Automation.TreeWalker]::RawViewWalker
  $inTerm = $false
  try { $inTerm = $el.Current.ClassName -like '*xterm*' } catch {}
  $inEditor = $false; $e = $el
  for ($i = 0; $i -lt 60 -and $e -and -not $inTerm; $i++) {
    try { if ($e.Current.ClassName -match '(^| )(part editor|editor-group-container|editor-container|browser-container|image-viewer)( |$)' -or ($e.Current.ClassName -eq 'View' -and $i -eq 0)) { $inEditor = $true; break } } catch {}
    $e = $walker.GetParent($e)
  }
  if ($inEditor) {
    $cond = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, 'xterm-helper-textarea')
    $xt = @($A::FromHandle($win).FindAll([System.Windows.Automation.TreeScope]::Descendants, $cond) | Where-Object { -not $_.Current.IsOffscreen })
    if ($xt.Count -gt 0) { $el = $xt[0]; $rid = Get-Rid $el }
  }
}
[Console]::Out.WriteLine('READY'); [Console]::Out.Flush()
if ($null -eq [Console]::In.ReadLine()) { exit 0 }

$n = 0; $sw = [Diagnostics.Stopwatch]::StartNew(); $limit = $WaitMs; $clicked = $false
[void][FK]::Clicked()   # clear clicks made before the tab opened
while ($sw.ElapsedMilliseconds -lt $limit -and $n -lt 4) {
  Start-Sleep -Milliseconds 50
  if ([FK]::Clicked()) { $clicked = $true; break }
  $fg = [FK]::GetForegroundWindow()
  if ($fg -eq $win -and (Get-Rid (Get-Focus)) -eq $rid) { continue }
  $t = [FK]::Title($fg)
  if (-not ($t -like "*$Folder*" -and $t -like '*Visual Studio Code*')) { continue }
  if ($fg -ne $win) { [void][FK]::SetForegroundWindow($win) }
  try { if ($el -and -not $el.Current.IsOffscreen) { $el.SetFocus() } } catch {}
  $n++
  $limit = $sw.ElapsedMilliseconds + $WatchMs   # watch a bit longer: page load can take it again
}
$ime = ''   # after giving focus back, Korean syllables are typed twice -> reset
if ($n -gt 0 -and -not $clicked) { $ime = ' ' + (& (Join-Path $PSScriptRoot 'ime_reset.ps1') -Folder $Folder | Select-Object -Last 1) }
if ($clicked) { "FOCUS_USER_CLICKED restored=$n" }
elseif ([FK]::GetForegroundWindow() -eq $win -and (Get-Rid (Get-Focus)) -eq $rid) { "FOCUS_OK restored=$n$ime" } else { "FOCUS_MOVED restored=$n$ime" }
