# Click a point in the VS Code window and type a UTF-8 text file char by char
# (SendInput KEYEVENTF_UNICODE: no clipboard, bypasses IME). Enter between lines.
# Tested 2026-11-27 on the Naver blog editor in the VS Code integrated browser tab.
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File type_in_tab.ps1 -X 486 -Y 366 -File title.txt [-Folder NaverBlogBuilder] [-DelayMs 25]
param([int]$X,[int]$Y,[string]$File,[string]$Folder='NaverBlogBuilder',[int]$DelayMs=25)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class K {
 [StructLayout(LayoutKind.Sequential)] public struct KI { public ushort vk; public ushort scan; public uint flags; public uint time; public IntPtr extra; }
 [StructLayout(LayoutKind.Sequential)] public struct MI { public int dx; public int dy; public uint data; public uint flags; public uint time; public IntPtr extra; }
 [StructLayout(LayoutKind.Explicit)] public struct IN { [FieldOffset(0)] public uint type; [FieldOffset(8)] public KI ki; [FieldOffset(8)] public MI mi; }
 [DllImport("user32.dll")] public static extern uint SendInput(uint n, IN[] i, int size);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 static void Send(IN x){ SendInput(1,new IN[]{x},Marshal.SizeOf(typeof(IN))); }
 public static void Click(int x,int y){ SetCursorPos(x,y); IN a=new IN(); a.type=0; a.mi.flags=2; Send(a); a.mi.flags=4; Send(a); }
 public static void Ch(char c){ IN a=new IN(); a.type=1; a.ki.scan=c; a.ki.flags=4; Send(a); a.ki.flags=6; Send(a); }
 public static void Vk(ushort v){ IN a=new IN(); a.type=1; a.ki.vk=v; Send(a); a.ki.flags=2; Send(a); }
}
"@
[K]::SetProcessDPIAware() | Out-Null
# VS Code 창이 여러 개면 Get-Process 는 대표 창 하나만 보여 준다 → 모든 창 제목에서 찾는다 (2026-12-03)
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
if ($script:codeH -eq [IntPtr]::Zero) { Write-Output "NO_WINDOW $Folder"; exit 1 }
[K]::SetForegroundWindow($script:codeH) | Out-Null
Start-Sleep -Milliseconds 400
if ($X -ge 0) { [K]::Click($X,$Y); Start-Sleep -Milliseconds 400 }
$lines = @(Get-Content $File -Encoding UTF8)
for ($i = 0; $i -lt $lines.Count; $i++) {
  foreach ($c in $lines[$i].ToCharArray()) { [K]::Ch($c); Start-Sleep -Milliseconds $DelayMs }
  if ($i -lt $lines.Count - 1) { [K]::Vk(0x0D); Start-Sleep -Milliseconds 150 }
}
Write-Output "TYPED $($lines.Count) lines"
