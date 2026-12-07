# Fix Korean double input (each syllable typed twice) in the Claude terminal after a tab open or a programmatic focus change (found 2026-12-01).
# Gives focus for a moment to our own invisible window that has a real text box, then back. (Task bar or plain window switching does not work.)
# Runs only if this VS Code window is in front; waits until the user stops typing, so no keystroke is lost.
# exit 0 IME_RESET_OK | 1 IME_RESET_FAIL | 2 IME_RESET_SKIPPED (other window in front, or user kept typing)
param([string]$Folder = '', [int]$Ms = 120, [int]$Tries = 3, [double]$IdleSec = 0.7, [double]$WaitSec = 8)
if (-not $Folder) { $Folder = Split-Path -Leaf (Get-Location) }
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class IR {
  [StructLayout(LayoutKind.Sequential)] public struct LI { public uint cb; public uint t; }
  [DllImport("user32.dll")] static extern bool GetLastInputInfo(ref LI i);
  public static double Idle() { var i = new LI(); i.cb = 8; GetLastInputInfo(ref i); return unchecked((uint)Environment.TickCount - i.t) / 1000.0; }
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, IntPtr p);
  [DllImport("kernel32.dll")] static extern uint GetCurrentThreadId();
  [DllImport("user32.dll")] static extern bool AttachThreadInput(uint a, uint b, bool f);
  [DllImport("user32.dll")] static extern bool BringWindowToTop(IntPtr h);
  // Windows refuses SetForegroundWindow from a background process (2026-12-07 IME_RESET_FAIL took=False) - borrow the front window's input thread
  public static bool Force(IntPtr h) {
    IntPtr fg = GetForegroundWindow(); uint me = GetCurrentThreadId(); uint other = GetWindowThreadProcessId(fg, IntPtr.Zero);
    bool att = other != 0 && other != me && AttachThreadInput(me, other, true);
    try { BringWindowToTop(h); return SetForegroundWindow(h); } finally { if (att) AttachThreadInput(me, other, false); }
  }
  public static string Title(IntPtr h) { var s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
}
"@
function Test-Ours($w) { $t = [IR]::Title($w); return ($t.StartsWith("$Folder - Visual Studio Code") -or $t.Contains(" - $Folder - Visual Studio Code")) }
$t0 = Get-Date
while ([IR]::Idle() -lt $IdleSec) { if (((Get-Date) - $t0).TotalSeconds -gt $WaitSec) { 'IME_RESET_SKIPPED typing'; exit 2 }; Start-Sleep -Milliseconds 80 }
$h = [IR]::GetForegroundWindow()
if (-not (Test-Ours $h)) { 'IME_RESET_SKIPPED other window'; exit 2 }
$f = New-Object System.Windows.Forms.Form
$f.FormBorderStyle = 'None'; $f.Opacity = 0; $f.ShowInTaskbar = $false; $f.TopMost = $true; $f.StartPosition = 'Manual'
$f.Location = New-Object System.Drawing.Point(0, 0); $f.Size = New-Object System.Drawing.Size(60, 24)
$tb = New-Object System.Windows.Forms.TextBox; $f.Controls.Add($tb)
$took = $false; $n = 0
try {
  $f.Show()
  for ($n = 1; $n -le $Tries -and -not $took; $n++) {
    if (-not ([IR]::GetForegroundWindow() -eq $f.Handle -or (Test-Ours ([IR]::GetForegroundWindow())))) { break }   # user went elsewhere
    [void][IR]::Force($f.Handle); $f.Activate(); [void]$tb.Focus()
    $e = (Get-Date).AddMilliseconds($Ms)
    while ((Get-Date) -lt $e) { [System.Windows.Forms.Application]::DoEvents(); if ([IR]::GetForegroundWindow() -eq $f.Handle) { $took = $true }; Start-Sleep -Milliseconds 10 }
  }
} finally {
  if ([IR]::GetForegroundWindow() -eq $f.Handle) { [void][IR]::Force($h) }   # if the user went elsewhere, leave them there
  $f.Close()
}
Start-Sleep -Milliseconds 60
if ($took -and [IR]::GetForegroundWindow() -ne $h) { [void][IR]::Force($h); Start-Sleep -Milliseconds 60 }
if ($took -and [IR]::GetForegroundWindow() -eq $h) { "IME_RESET_OK tries=$($n-1)"; exit 0 } else { "IME_RESET_FAIL took=$took tries=$($n-1)"; exit 1 }
