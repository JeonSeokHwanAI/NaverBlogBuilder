# Block-select ONE paragraph in the Naver editor (VS Code integrated browser tab) by its text.
# Finds the Text element (UIA) whose text starts with the given text, scrolls it into view,
# then triple-clicks on its first line (selects that paragraph only). Nothing else is touched.
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File select_para.ps1 -TextFile <utf8 txt> [-Folder NaverBlogBuilder] [-ClickOnly]
#   -ClickOnly : single click at the END of the paragraph's last line instead (to insert after it)
#   -ClickStart: single click at the START of the paragraph's first line (then HOME,ENTER inserts a blank line above it)
param([string]$TextFile,[string]$Folder='NaverBlogBuilder',[switch]$ClickOnly,[switch]$ClickStart)
$want = [System.IO.File]::ReadAllText($TextFile, [System.Text.Encoding]::UTF8).Trim()
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Add-Type @"
using System; using System.Runtime.InteropServices;
public class SP {
 [StructLayout(LayoutKind.Sequential)] public struct MI { public int dx; public int dy; public uint data; public uint flags; public uint time; public IntPtr extra; }
 [StructLayout(LayoutKind.Explicit)] public struct IN { [FieldOffset(0)] public uint type; [FieldOffset(8)] public MI mi; [FieldOffset(32)] public long pad; }
 [DllImport("user32.dll")] public static extern uint SendInput(uint n, IN[] i, int size);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 static void Send(IN x){ SendInput(1,new IN[]{x},Marshal.SizeOf(typeof(IN))); }
 public static void Click(int x,int y){ SetCursorPos(x,y); IN a=new IN(); a.type=0; a.mi.flags=2; Send(a); a.mi.flags=4; Send(a); }
}
"@
[SP]::SetProcessDPIAware() | Out-Null
$A = [System.Windows.Automation.AutomationElement]; $TS = [System.Windows.Automation.TreeScope]; $T = [System.Windows.Automation.Condition]::TrueCondition
$win = $null
foreach ($x in $A::RootElement.FindAll($TS::Children, $T)) { if ($x.Current.Name -like "*$Folder - Visual Studio Code*") { $win = $x; break } }
if (-not $win) { "NO_WINDOW"; exit 1 }
$wrap = $null
foreach ($e in $win.FindAll($TS::Descendants, $T)) { if ($e.Current.ClassName -eq 'se-components-wrap') { $wrap = $e; break } }
if (-not $wrap) { "NO_EDITOR"; exit 2 }
$hits = @()
foreach ($e in $wrap.FindAll($TS::Descendants, $T)) {
  if ($e.Current.ControlType.ProgrammaticName -eq 'ControlType.Text' -and $e.Current.Name -and $e.Current.Name.StartsWith($want)) { $hits += $e }
}
if ($hits.Count -ne 1) { "MATCHES=$($hits.Count) - need exactly 1 (give more text)"; exit 3 }
$el = $hits[0]
$sp = $null
if ($el.TryGetCurrentPattern([System.Windows.Automation.ScrollItemPattern]::Pattern, [ref]$sp)) { $sp.ScrollIntoView(); Start-Sleep -Milliseconds 600 }
$r = $el.Current.BoundingRectangle
if ($r.IsEmpty -or $r.Height -le 0) { "NO_RECT"; exit 4 }
# VS Code 창이 여러 개여도 찾도록 (2026-12-03)
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class EW2 {
 public delegate bool P(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] public static extern bool EnumWindows(P p, IntPtr l);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
}
"@
$script:codeH = [IntPtr]::Zero
[EW2]::EnumWindows({ param($h,$l) if ($script:codeH -eq [IntPtr]::Zero -and [EW2]::IsWindowVisible($h)) { $sb = New-Object Text.StringBuilder 512; [void][EW2]::GetWindowText($h,$sb,512); if ($sb.ToString() -like "*$Folder - Visual Studio Code*") { $script:codeH = $h } }; $true }, [IntPtr]::Zero) | Out-Null
[SP]::SetForegroundWindow($script:codeH) | Out-Null; Start-Sleep -Milliseconds 300
if ($ClickStart) {
  $x = [int]($r.Left + 2); $y = [int]($r.Top + 10)
  [SP]::Click($x, $y)
  "CLICKED_START at $x,$y rect=$r"
} elseif ($ClickOnly) {
  $x = [int]($r.Right - 3); $y = [int]($r.Bottom - 8)
  [SP]::Click($x, $y)
  "CLICKED_END at $x,$y rect=$r"
} else {
  $x = [int]($r.Left + 20); $y = [int]($r.Top + 10)
  [SP]::Click($x, $y); Start-Sleep -Milliseconds 60; [SP]::Click($x, $y); Start-Sleep -Milliseconds 60; [SP]::Click($x, $y)
  "SELECTED at $x,$y rect=$r"
}
