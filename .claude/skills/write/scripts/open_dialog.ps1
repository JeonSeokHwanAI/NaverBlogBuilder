# Fill a Windows "Open" file dialog (opened by the Naver editor's photo button in the VS Code tab)
# with a file path and press Enter. Types the path with SendInput unicode keys (no clipboard).
# Korean path: write it to a UTF-8 file and pass -PathFile.
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File open_dialog.ps1 -PathFile <utf8 txt> [-WaitSec 15]
param([string]$PathFile,[int]$WaitSec=15)
$path = [System.IO.File]::ReadAllText($PathFile, [System.Text.Encoding]::UTF8).Trim()
if (-not (Test-Path -LiteralPath $path)) { "NO_FILE: $path"; exit 1 }
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class OD {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [StructLayout(LayoutKind.Sequential)] public struct KI { public ushort vk; public ushort scan; public uint flags; public uint time; public IntPtr extra; }
  [StructLayout(LayoutKind.Explicit)] public struct IN { [FieldOffset(0)] public uint type; [FieldOffset(8)] public KI ki; [FieldOffset(32)] public long pad; }
  [DllImport("user32.dll")] public static extern uint SendInput(uint n, IN[] i, int size);
  static void Send(IN x){ SendInput(1,new IN[]{x},Marshal.SizeOf(typeof(IN))); }
  public static void Ch(char c){ IN a=new IN(); a.type=1; a.ki.scan=c; a.ki.flags=4; Send(a); a.ki.flags=6; Send(a); }
  public static void Vk(ushort v, bool up){ IN a=new IN(); a.type=1; a.ki.vk=v; a.ki.flags = up ? 2u : 0u; Send(a); }
}
"@
$openKo = [string]::new([char[]]@(0xC5F4,0xAE30))   # "열기"
$script:dlg = [IntPtr]::Zero
for ($i = 0; $i -lt $WaitSec * 2 -and $script:dlg -eq [IntPtr]::Zero; $i++) {
  $cb = [OD+EnumProc]{ param($h, $l)
    $c = New-Object System.Text.StringBuilder 64; [void][OD]::GetClassName($h, $c, 64)
    $t = New-Object System.Text.StringBuilder 256; [void][OD]::GetWindowText($h, $t, 256)
    if ($c.ToString() -eq "#32770" -and [OD]::IsWindowVisible($h) -and ($t.ToString() -eq $openKo -or $t.ToString() -eq "Open")) { $script:dlg = $h; return $false }
    return $true }
  [void][OD]::EnumWindows($cb, [IntPtr]::Zero)
  if ($script:dlg -eq [IntPtr]::Zero) { Start-Sleep -Milliseconds 500 }
}
if ($script:dlg -eq [IntPtr]::Zero) { "NO_DIALOG"; exit 1 }
[void][OD]::SetForegroundWindow($script:dlg); Start-Sleep -Milliseconds 500
if ([OD]::GetForegroundWindow() -ne $script:dlg) { "DIALOG_NOT_IN_FRONT - not typing"; exit 1 }
# Alt+N = file name box, select all, type path, Enter
[OD]::Vk(0x12,$false); [OD]::Vk(0x4E,$false); [OD]::Vk(0x4E,$true); [OD]::Vk(0x12,$true); Start-Sleep -Milliseconds 200
[OD]::Vk(0x11,$false); [OD]::Vk(0x41,$false); [OD]::Vk(0x41,$true); [OD]::Vk(0x11,$true); Start-Sleep -Milliseconds 100
foreach ($c in $path.ToCharArray()) { [OD]::Ch($c); Start-Sleep -Milliseconds 8 }
Start-Sleep -Milliseconds 200
if ([OD]::GetForegroundWindow() -ne $script:dlg) { "LOST_FRONT - not opening"; exit 1 }
[OD]::Vk(0x0D,$false); [OD]::Vk(0x0D,$true)
"OPENED_IN_DIALOG: $path"
