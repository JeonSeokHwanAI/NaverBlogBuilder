# Move/resize the PhotoCraft window and keep it always on top, so it does not cover the Claude chat panel.
# Default = left part of the primary screen (Claude Code panel sits on the right of the VS Code window).
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File place_window.ps1 [-X 0 -Y 0 -W 1410 -H 1040] [-NoTop]
param([int]$X=0,[int]$Y=0,[int]$W=1410,[int]$H=1040,[switch]$NoTop,[int]$WaitSec=20)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class Wn {
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int w, int hgt, uint f);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
"@
[Wn]::SetProcessDPIAware() | Out-Null
$p = $null
for ($i = 0; $i -lt $WaitSec * 2; $i++) {
  $p = Get-Process photocraft -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
  if ($p) { break }
  Start-Sleep -Milliseconds 500
}
if (-not $p) { Write-Output "NO_PHOTOCRAFT_WINDOW"; exit 1 }
$hwnd = $p.MainWindowHandle
[Wn]::ShowWindow($hwnd, 9) | Out-Null   # SW_RESTORE (un-maximize so the size applies)
$after = if ($NoTop) { [IntPtr](-2) } else { [IntPtr](-1) }   # HWND_NOTOPMOST / HWND_TOPMOST
[Wn]::SetWindowPos($hwnd, $after, $X, $Y, $W, $H, 0x0040) | Out-Null   # SWP_SHOWWINDOW
Write-Output ("PLACED photocraft at {0},{1} {2}x{3} topmost={4}" -f $X, $Y, $W, $H, (-not $NoTop))
