param([string]$PathFile, [string]$TitleLike = "blob:*", [int]$WaitSec = 120)
# Windows "Save As" dialog opened by a download in the integrated browser
# (child #32770 of the VS Code window; its inner controls are not reachable by UIA).
# Bring it to front (verified), Alt+N, paste the full path, Enter. Refuses to overwrite.
# Korean path: write it to a UTF-8 file and pass -PathFile.
# Focus guard: types only while the dialog or its VS Code window is already in front; if the user is
# working in another window it waits up to -WaitSec, then exits 2 (dialog left open, nothing typed).
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Windows.Forms
$path = [System.IO.File]::ReadAllText($PathFile, [System.Text.Encoding]::UTF8).Trim()
$dir = Split-Path $path
if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
if (Test-Path -LiteralPath $path) { "EXISTS - not saving: $path"; exit 1 }
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class W {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern IntPtr GetAncestor(IntPtr h, uint f);
}
"@
# Title is "blob:..." or the plain Save As title; a plain title counts only when a VS Code window owns the dialog.
$plain = @([string]::new([char[]]@(0xB2E4,0xB978,0x0020,0xC774,0xB984,0xC73C,0xB85C,0x0020,0xC800,0xC7A5)), [string]::new([char[]]@(0xC800,0xC7A5)), "Save As", "Save")
$script:dlg = [IntPtr]::Zero
for ($i = 0; $i -lt 10 -and $script:dlg -eq [IntPtr]::Zero; $i++) {
  $cb = [W+EnumProc]{ param($h, $l)
    $c = New-Object System.Text.StringBuilder 64; [void][W]::GetClassName($h, $c, 64)
    $t = New-Object System.Text.StringBuilder 512; [void][W]::GetWindowText($h, $t, 512)
    if ($c.ToString() -ne "#32770") { return $true }
    $o = New-Object System.Text.StringBuilder 512; [void][W]::GetWindowText([W]::GetAncestor($h, 3), $o, 512)
    if ($t.ToString() -like $TitleLike -or ($plain -contains $t.ToString() -and $o.ToString() -like "*Visual Studio Code*")) { $script:dlg = $h; return $false }
    return $true }
  [void][W]::EnumWindows($cb, [IntPtr]::Zero)
  if ($script:dlg -eq [IntPtr]::Zero) { Start-Sleep -Milliseconds 500 }
}
if ($script:dlg -eq [IntPtr]::Zero) { "NO DIALOG"; exit 1 }
$owner = [W]::GetAncestor($script:dlg, 3)   # GA_ROOTOWNER = the VS Code window
$t0 = Get-Date; $said = $false
while ($true) {
  $fg = [W]::GetForegroundWindow()
  if ($fg -eq $script:dlg -or $fg -eq $owner) { break }
  if (-not $said) { "WAITING: user is working in another window - will not steal focus (up to ${WaitSec}s)"; $said = $true }
  if (((Get-Date) - $t0).TotalSeconds -ge $WaitSec) { "SKIPPED - window not in front (user busy elsewhere). Dialog left open."; exit 2 }
  Start-Sleep -Seconds 2
}
[void][W]::SetForegroundWindow($script:dlg)
Start-Sleep -Milliseconds 500
if ([W]::GetForegroundWindow() -ne $script:dlg) { "DIALOG NOT IN FRONT - not typing"; exit 1 }
$old = $null; try { $old = [System.Windows.Forms.Clipboard]::GetText() } catch {}
[System.Windows.Forms.Clipboard]::SetText($path)
[System.Windows.Forms.SendKeys]::SendWait("%n")
Start-Sleep -Milliseconds 200
[System.Windows.Forms.SendKeys]::SendWait("^a^v")
Start-Sleep -Milliseconds 300
if ([W]::GetForegroundWindow() -ne $script:dlg) { "LOST FRONT - not saving"; exit 1 }
[System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
Start-Sleep -Milliseconds 1500
if ($old) { [System.Windows.Forms.Clipboard]::SetText($old) }
if (Test-Path -LiteralPath $path) { "SAVED OK: $path" } else { "FILE NOT FOUND YET: $path" }
