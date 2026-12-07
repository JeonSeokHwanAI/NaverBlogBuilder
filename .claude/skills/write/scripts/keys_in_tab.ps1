# Click a point in the VS Code window (optional) and send key combos via SendInput.
# -Seq "HOME,CTRL+SHIFT+END,DELETE" (names: CTRL SHIFT ALT ENTER DELETE BACK HOME END TAB ESC UP DOWN LEFT RIGHT PGUP PGDN, A-Z, 0-9)
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File keys_in_tab.ps1 [-X 600 -Y 500] -Seq "..." [-Folder NaverBlogBuilder]
param([int]$X=-1,[int]$Y=-1,[string]$Seq,[string]$Folder='NaverBlogBuilder')
Add-Type @"
using System; using System.Runtime.InteropServices;
public class KK {
 [StructLayout(LayoutKind.Sequential)] public struct KI { public ushort vk; public ushort scan; public uint flags; public uint time; public IntPtr extra; }
 [StructLayout(LayoutKind.Sequential)] public struct MI { public int dx; public int dy; public uint data; public uint flags; public uint time; public IntPtr extra; }
 [StructLayout(LayoutKind.Explicit)] public struct IN { [FieldOffset(0)] public uint type; [FieldOffset(8)] public KI ki; [FieldOffset(8)] public MI mi; }
 [DllImport("user32.dll")] public static extern uint SendInput(uint n, IN[] i, int size);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 static void Send(IN x){ SendInput(1,new IN[]{x},Marshal.SizeOf(typeof(IN))); }
 public static void Click(int x,int y){ SetCursorPos(x,y); IN a=new IN(); a.type=0; a.mi.flags=2; Send(a); a.mi.flags=4; Send(a); }
 public static void Key(ushort v, bool up){ IN a=new IN(); a.type=1; a.ki.vk=v; a.ki.flags= up ? 2u : 0u; if (v==0x23||v==0x24||v==0x2E||(v>=0x21&&v<=0x28)) a.ki.flags |= 1u; Send(a); }
}
"@
[KK]::SetProcessDPIAware() | Out-Null
$map = @{CTRL=0x11;SHIFT=0x10;ALT=0x12;ENTER=0x0D;DELETE=0x2E;BACK=0x08;HOME=0x24;END=0x23;TAB=0x09;ESC=0x1B;UP=0x26;DOWN=0x28;LEFT=0x25;RIGHT=0x27;PGUP=0x21;PGDN=0x22}
# VS Code 창이 여러 개여도 찾도록 모든 창 제목에서 찾음 (2026-12-03)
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
if ($script:codeH -eq [IntPtr]::Zero) { "NO_WINDOW"; exit 1 }
[KK]::SetForegroundWindow($script:codeH) | Out-Null; Start-Sleep -Milliseconds 300
if ($X -ge 0) { [KK]::Click($X,$Y); Start-Sleep -Milliseconds 300 }
foreach ($combo in $Seq.Split(',')) {
  $keys = @()
  foreach ($k in $combo.Trim().ToUpper().Split('+')) { if ($map.ContainsKey($k)) { $keys += [uint16]$map[$k] } elseif ($k.Length -eq 1) { $keys += [uint16][char]$k } }
  foreach ($v in $keys) { [KK]::Key($v,$false) }
  [array]::Reverse($keys); foreach ($v in $keys) { [KK]::Key($v,$true) }
  Start-Sleep -Milliseconds 200
}
"SENT $Seq"
