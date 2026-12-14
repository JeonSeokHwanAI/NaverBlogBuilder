# Guide the user to the terminal tab that needs an approval, then back. Never presses anything in a dialog (only Ctrl+PageUp to switch tabs).
# Started by peer_hook.py. Ends when the flag file is removed (hook events) or, for permission dialogs, when the dialog text disappears.
# - switches only if this VS Code window is in front and there was no keyboard/mouse input for 3 s (a stray Enter must not approve)
# - other window in front: sound + one Windows notification, focus is never stolen
# (ASCII only: Windows PowerShell 5.1)
param([string]$Flag, [string]$Self, [string]$HomeTab, [string]$Folder, [string]$Title, [string]$Kind = 'permission')
Add-Type -AssemblyName System.Windows.Forms,System.Drawing,UIAutomationClient,UIAutomationTypes
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class VG {
  [StructLayout(LayoutKind.Sequential)] public struct LI { public uint cb; public uint t; }
  [DllImport("user32.dll")] static extern bool GetLastInputInfo(ref LI i);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  public static string Front() { var s = new StringBuilder(512); GetWindowText(GetForegroundWindow(), s, 512); return s.ToString(); }
  public static double Idle() { var i = new LI(); i.cb = 8; GetLastInputInfo(ref i); return unchecked((uint)Environment.TickCount - i.t) / 1000.0; }
}
"@
$A = [System.Windows.Automation.AutomationElement]; $TS = [System.Windows.Automation.TreeScope]::Descendants
$cIn = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, 'xterm-helper-textarea')
$cTree = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, 'xterm-accessibility-tree')
$log = Join-Path (Split-Path $Flag) 'guide.log'
function Note($m) { try { Add-Content -LiteralPath $log -Value ("{0:HH:mm:ss} {1} {2}" -f (Get-Date), $Title, $m) -Encoding utf8 } catch {} }
function Test-Front { $t = [VG]::Front(); return ($t.StartsWith("$Folder - Visual Studio Code") -or $t.Contains(" - $Folder - Visual Studio Code")) }
function Get-Visible { try { return @($A::FromHandle([VG]::GetForegroundWindow()).FindAll($TS, $cIn) | Where-Object { -not $_.Current.IsOffscreen })[0] } catch { return $null } }
function Get-Name($v) { if ($v) { try { return ($v.Current.Name -split ',')[0].Trim() } catch {} }; return '' }
function Test-Focused { try { return $A::FocusedElement.Current.ClassName -eq 'xterm-helper-textarea' } catch { return $false } }
function Test-Pending { return (Test-Path -LiteralPath $Flag) }
# move to tab $to; $minIdle protects the very first key only (our own keys reset the idle clock)
function Move-Tab([string]$to) {
  for ($i = 0; $i -lt 14; $i++) {
    if (-not (Test-Front)) { return $false }
    $v = Get-Visible; $n = Get-Name $v
    if (-not $n) { Start-Sleep -Milliseconds 400; continue }
    if (-not (Test-Focused)) { try { $v.SetFocus() } catch {}; Start-Sleep -Milliseconds 250 }
    if ($n -eq $to) { return $true }
    if (Test-Focused) { [System.Windows.Forms.SendKeys]::SendWait('^{PGUP}') }
    Start-Sleep -Milliseconds 800
  }
  return $false
}
function Test-Dialog {   # $true / $false / $null = cannot read
  try {
    $t = $A::FromHandle([VG]::GetForegroundWindow()).FindFirst($TS, $cTree); if (-not $t) { return $null }
    $txt = (@($t.FindAll([System.Windows.Automation.TreeScope]::Children, [System.Windows.Automation.Condition]::TrueCondition) | ForEach-Object { $_.Current.Name }) -join "`n")
    if (-not $txt) { return $null }
    return ($txt -match 'Do you want|Esc to cancel')
  } catch { return $null }
}
Start-Sleep -Milliseconds 1200
# one guide at a time
$mx = New-Object System.Threading.Mutex($false, 'Local\vscode-peer-guide')
$got = $false; $end = (Get-Date).AddHours(2)
while (-not $got -and (Get-Date) -lt $end) {
  if (-not (Test-Pending)) { exit 0 }
  try { $got = $mx.WaitOne(1000) } catch [System.Threading.AbandonedMutexException] { $got = $true }
}
if (-not $got) { exit 0 }
try {
  $beeped = $false; $toast = $null
  [System.Media.SystemSounds]::Exclamation.Play()
  # phase 1: go. $first = the user was already on this tab when it started (then nothing to return from);
  # coming here by hand after the notice still counts as guided, so phase 3 returns.
  $first = $true
  while ($true) {
    if (-not (Test-Pending) -or (Get-Date) -gt $end) { Note 'resolved before switch'; return }
    if (Test-Front) {
      if ((Get-Name (Get-Visible)) -eq $Self) { $moved = -not $first; Note "on tab (guided=$moved)"; break }
      if ([VG]::Idle() -ge 3) {
        [System.Media.SystemSounds]::Asterisk.Play(); Start-Sleep -Milliseconds 800
        if ((Test-Front) -and [VG]::Idle() -ge 3.5 -and (Test-Pending)) {
          if (Move-Tab $Self) { $moved = $true; Note "moved to $Self"; break } else { Note 'move failed'; Start-Sleep 5 }
        }
      }
    } elseif (-not $toast) {
      $toast = New-Object System.Windows.Forms.NotifyIcon
      $toast.Icon = [System.Drawing.SystemIcons]::Information; $toast.Visible = $true
      $toast.ShowBalloonTip(10000, "Claude: $Title", 'Approval / answer needed', [System.Windows.Forms.ToolTipIcon]::Info)
      Note ('toast, front=' + $(if ([VG]::Front() -match 'Visual Studio Code') { 'other VS Code' } else { 'other app' }))
    }
    $first = $false
    Start-Sleep -Milliseconds 500
  }
  # phase 2: wait until resolved
  $seen = $false; $gone = 0
  while ($true) {
    if (-not (Test-Pending)) { break }
    if ((Get-Date) -gt $end) { return }
    if (Test-Front) {
      $n = Get-Name (Get-Visible)
      if ($n -and $n -ne $Self) { Note "user left to $n"; return }
      if ($Kind -eq 'permission' -and $n -eq $Self) {
        $d = Test-Dialog
        if ($d -eq $true) { $seen = $true; $gone = 0 } elseif ($d -eq $false -and $seen) { $gone++; if ($gone -ge 3) { Note 'dialog gone'; Remove-Item -LiteralPath $Flag -ErrorAction SilentlyContinue; break } }
      }
    }
    Start-Sleep -Milliseconds 500
  }
  # phase 3: back (only if we brought the user here, still on this tab, not typing)
  if (-not $moved) { return }
  $until = (Get-Date).AddSeconds(60)
  while ((Get-Date) -lt $until) {
    if (Test-Front) {
      $n = Get-Name (Get-Visible)
      if ($n -and $n -ne $Self) { Note "user left to $n"; return }
      if ([VG]::Idle() -ge 2) { $bk = Move-Tab $HomeTab; $ime = if (Test-Path (Join-Path $PSScriptRoot '..\..\vscode-tab\scripts\ime_reset.ps1')) { & (Join-Path $PSScriptRoot '..\..\vscode-tab\scripts\ime_reset.ps1') -Folder $Folder | Select-Object -Last 1 }; Note "back $bk $ime"; return }
    }
    Start-Sleep -Milliseconds 400
  }
  Note 'not returned (typing or other window)'
} finally { if ($toast) { $toast.Dispose() }; try { $mx.ReleaseMutex() } catch {} }
