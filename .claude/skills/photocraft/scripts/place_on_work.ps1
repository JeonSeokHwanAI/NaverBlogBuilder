# Put the PhotoCraft window right on top of the user's VS Code work area (editor part), always on top,
# WITHOUT covering the Claude conversation (terminal panel). Works on whichever monitor VS Code is on.
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File place_on_work.ps1 [-Folder NaverBlogBuilder] [-ProcId n] [-Hwnd n] [-NoTop]
#   -> PLACED x,y wxh  (right edge is left of the terminal) ; newest PhotoCraft window is used when -ProcId is not given
param([string]$Folder='NaverBlogBuilder',[int]$ProcId=0,[long]$Hwnd=0,[switch]$NoTop)
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Add-Type @"
using System; using System.Runtime.InteropServices;
public class PW {
 [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr v);
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int t, uint f);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
 public struct R { public int L, T, Rt, B; }
}
"@
[void][PW]::SetProcessDpiAwarenessContext([IntPtr](-4))
$A=[System.Windows.Automation.AutomationElement]; $D=[System.Windows.Automation.TreeScope]::Descendants
# VS Code windows share one process: MainWindowTitle shows only one of them (12-03: it showed another project) -> enumerate all top windows
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class EW { public delegate bool P(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] public static extern bool EnumWindows(P p, IntPtr l);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h); }
"@
$script:codeH = [IntPtr]::Zero
[EW]::EnumWindows({ param($h,$l) if ($script:codeH -eq [IntPtr]::Zero -and [EW]::IsWindowVisible($h)) { $sb = New-Object Text.StringBuilder 512; [void][EW]::GetWindowText($h,$sb,512); if ($sb.ToString() -like "*$Folder*Visual Studio Code*") { $script:codeH = $h } }; $true }, [IntPtr]::Zero) | Out-Null
if ($script:codeH -eq [IntPtr]::Zero) { 'FAIL no VS Code window'; exit 1 }
$codeH = $script:codeH
$root = $A::FromHandle($codeH)
function Rect($cls) {
  $c = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, $cls)
  foreach ($e in $root.FindAll($D, $c)) { $b=$e.Current.BoundingRectangle; if (-not $e.Current.IsOffscreen -and $b.Width -gt 50) { return $b } }
}
$w = New-Object PW+R; [void][PW]::GetWindowRect($codeH, [ref]$w)
$term = $null
foreach ($e in $root.FindAll($D, [System.Windows.Automation.Condition]::TrueCondition)) {
  $n = $e.Current.ClassName
  if ($n -match '(^| )(xterm|terminal-wrapper|part panel)( |$)' ) { $b=$e.Current.BoundingRectangle; if ($b.Width -gt 50 -and $b.Width -lt 1e6 -and ($null -eq $term -or $b.Left -lt $term.Left)) { $term=$b } }
  if ($n -match '(^| )part editor( |$)') { $ed=$e.Current.BoundingRectangle }
}
if (-not $term) { 'FAIL terminal not found'; exit 1 }
$x = if ($ed) { [int]$ed.Left } else { $w.L + 70 }
$y = if ($ed) { [int]$ed.Top + 42 } else { $w.T + 90 }          # keep the tab row visible
$right = [int]$term.Left - 8
$bottom = if ($ed) { [int]$ed.Bottom } else { $w.B - 60 }
if ($Hwnd -eq 0) {
  $p = if ($ProcId) { Get-Process -Id $ProcId } else { Get-Process photocraft -EA SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Sort-Object StartTime -Descending | Select-Object -First 1 }
  if (-not $p) { 'FAIL no PhotoCraft window'; exit 1 }
  $Hwnd = [long]$p.MainWindowHandle
}
$h=[IntPtr]$Hwnd; [void][PW]::ShowWindow($h,9)
$after = if ($NoTop) { [IntPtr](-2) } else { [IntPtr](-1) }
for ($i=0; $i -lt 2; $i++) { [void][PW]::SetWindowPos($h,$after,$x,$y,$right-$x,$bottom-$y,0x0050); Start-Sleep -Milliseconds 400 }  # twice: DPI change between monitors
$r = New-Object PW+R; [void][PW]::GetWindowRect($h,[ref]$r)
"PLACED $($r.L),$($r.T) $($r.Rt-$r.L)x$($r.B-$r.T)  terminal left=$([int]$term.Left)  overlap=$($r.Rt -gt $term.Left)"
