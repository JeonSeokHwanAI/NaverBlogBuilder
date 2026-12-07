# Capture the VS Code window that has <Folder> open (any monitor) to a png, for checking.
# PrintWindow: captures only that window even when another window covers it (2026-11-27).
# Usage: powershell -File snap_window.ps1 -Folder <folder name> -Out <png path> [-Full]
# -Full = real pixel size (coordinates match the screen); default is half size.
param([string]$Folder, [string]$Out, [switch]$Full)
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class SW {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP p, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
"@
Add-Type -AssemblyName System.Drawing
if ($Full) { [void][SW]::SetProcessDPIAware() }
$script:hit = $null
[SW]::EnumWindows({ param($h, $l)
    if ([SW]::IsWindowVisible($h)) {
        $sb = New-Object Text.StringBuilder 512
        [void][SW]::GetWindowText($h, $sb, 512)
        if ($sb.ToString() -like "*- $Folder - Visual Studio Code*" -or $sb.ToString() -like "$Folder - Visual Studio Code*") { $script:hit = $h }
    }
    $true }, [IntPtr]::Zero) | Out-Null
if (-not $script:hit) { "NO WINDOW for $Folder"; exit 1 }
$r = New-Object SW+RECT
[void][SW]::GetWindowRect($script:hit, [ref]$r)
$w = $r.R - $r.L; $h = $r.B - $r.T
$bmp = New-Object Drawing.Bitmap $w, $h
$g=[Drawing.Graphics]::FromImage($bmp); $dc=$g.GetHdc(); [void][SW]::PrintWindow($script:hit,$dc,2); $g.ReleaseHdc($dc)
if ($Full) { $bmp.Save($Out, [Drawing.Imaging.ImageFormat]::Png) } else { (New-Object Drawing.Bitmap $bmp, ([int]($w / 2)), ([int]($h / 2))).Save($Out) }
"SAVED $Out"
