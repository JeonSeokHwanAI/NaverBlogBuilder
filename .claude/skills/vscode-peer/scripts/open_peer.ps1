# Open another project with claude in a NEW PowerShell terminal tab of this VS Code window, then return to the original tab.
# Before every paste/Enter: (1) this VS Code window is in front, (2) focus is in the new terminal. Otherwise it stops.
# -Test : instead of claude, runs a command that closes itself after 8 s.
# exit 0 OPENED | 1 error | 2 SKIPPED (window not in front) | 3 STOPPED (new terminal not confirmed)
# (ASCII only on purpose: Windows PowerShell 5.1 misreads UTF-8 without BOM)
param([Parameter(Mandatory=$true)][string]$Dir, [string]$Title = '', [string]$Folder = '', [string]$Log = '', [switch]$Test, [switch]$AskTest)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
if (-not (Test-Path -LiteralPath $Dir -PathType Container)) { "FAIL no folder: $Dir"; exit 1 }
if (-not $Title) { $Title = Split-Path -Leaf $Dir }
if (-not $Folder) { $Folder = Split-Path -Leaf (Get-Location) }
Add-Type -AssemblyName System.Windows.Forms,UIAutomationClient,UIAutomationTypes
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class VP {
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  public static string Front() { var s = new StringBuilder(512); GetWindowText(GetForegroundWindow(), s, 512); return s.ToString(); }
}
"@
$A = [System.Windows.Automation.AutomationElement]
$C = [System.Windows.Forms.Clipboard]
function Test-Front { $t = [VP]::Front(); return ($t.StartsWith("$Folder - Visual Studio Code") -or $t.Contains(" - $Folder - Visual Studio Code")) }
# "Terminal 3" when focus is in a terminal input, else ''
function Get-FocusedTerminal {
  try { $f = $A::FocusedElement; if ($f.Current.ClassName -eq 'xterm-helper-textarea') { return ($f.Current.Name -split ',')[0].Trim() } } catch {}
  return ''
}
function Send-Key([string]$k) { [System.Windows.Forms.SendKeys]::SendWait($k) }
if (-not (Test-Front)) { "SKIPPED front = $([VP]::Front())"; exit 2 }
$h = [VP]::GetForegroundWindow()
$cond = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, 'xterm-helper-textarea')
$orig = Get-FocusedTerminal
for ($i = 0; -not $orig -and $i -lt 4; $i++) {   # the accessibility tree wakes up on the first query
  $x = @($A::FromHandle($h).FindAll([System.Windows.Automation.TreeScope]::Descendants, $cond) | Where-Object { -not $_.Current.IsOffscreen })
  if ($x.Count) { $orig = ($x[0].Current.Name -split ',')[0].Trim() } else { Start-Sleep -Milliseconds 700 }
}
# keep the clipboard
$script:kind = ''; $script:old = $null
try {
  if ($C::ContainsText()) { $script:old = $C::GetText(); $script:kind = 'text' }
  elseif ($C::ContainsFileDropList()) { $script:old = $C::GetFileDropList(); $script:kind = 'files' }
  elseif ($C::ContainsImage()) { $script:old = $C::GetImage(); $script:kind = 'image' }
} catch {}
function Restore-Clip {
  try {
    if ($script:kind -eq 'text') { $C::SetText($script:old) }
    elseif ($script:kind -eq 'files') { $C::SetFileDropList($script:old) }
    elseif ($script:kind -eq 'image') { $C::SetImage($script:old) }
  } catch {}
}
if (-not (Test-Front)) { "SKIPPED front = $([VP]::Front())"; exit 2 }
Send-Key '^+`'
$new = ''
for ($i = 0; $i -lt 16; $i++) {
  Start-Sleep -Milliseconds 500
  $n = Get-FocusedTerminal
  if ($n -and $n -ne $orig) { $new = $n; if ($i -ge 4) { break } }   # at least 2.5 s for the shell
}
if (-not $new -or -not (Test-Front) -or (Get-FocusedTerminal) -ne $new) { "STOPPED new terminal not confirmed (orig=$orig now=$(Get-FocusedTerminal) front=$([VP]::Front()))"; exit 3 }
# hooks only for this peer window (claude --settings); tells the hook which tab is which
$state = Join-Path $env:USERPROFILE '.claude\vscode-peer'
New-Item -ItemType Directory -Force -Path $state | Out-Null
$hook = @{ type = 'command'; command = 'py'; args = @('-3', '-B', '-X', 'utf8', (Join-Path $PSScriptRoot 'peer_hook.py')); timeout = 20 }
$ev = [ordered]@{}
foreach ($e in 'PermissionRequest', 'PostToolUse', 'PostToolUseFailure', 'PermissionDenied', 'UserPromptSubmit', 'Stop') { $ev[$e] = @(@{ hooks = @($hook) }) }
$ev['PreToolUse'] = @(@{ matcher = 'AskUserQuestion|ExitPlanMode'; hooks = @($hook) })
$ev['Notification'] = @(@{ matcher = 'permission_prompt'; hooks = @($hook) })
$cfg = Join-Path $state $(if ($AskTest) { 'peer_settings_asktest.json' } else { 'peer_settings.json' })
$set = @{ hooks = $ev }
if ($AskTest) { $set['permissions'] = @{ ask = @('Bash(echo peer-ask-test*)', 'PowerShell(echo peer-ask-test*)') } }   # -AskTest: only makes this one echo ask first
[IO.File]::WriteAllText($cfg, ($set | ConvertTo-Json -Depth 8), (New-Object Text.UTF8Encoding($false)))
function Q([string]$x) { return "'" + $x.Replace("'", "''") + "'" }
$run = if ($Test) { 'Start-Sleep 8; exit' } else { 'claude --settings ' + (Q $cfg) }
$cmd = '$Host.UI.RawUI.WindowTitle=' + (Q $Title) + '; $env:CLAUDE_CODE_DISABLE_TERMINAL_TITLE=' + "'1'; " + '$env:VSCODE_PEER_TITLE=' + (Q $Title) + '; $env:VSCODE_PEER_SELF=' + (Q $new) + '; $env:VSCODE_PEER_HOME=' + (Q $orig) + '; $env:VSCODE_PEER_FOLDER=' + (Q $Folder) + '; $env:VSCODE_PEER_LOG=' + (Q $Log) + '; Set-Location -LiteralPath ' + (Q $Dir) + '; ' + $run
$C::SetText($cmd)
Send-Key '^v'
Start-Sleep -Milliseconds 700
if (-not (Test-Front) -or (Get-FocusedTerminal) -ne $new) { Restore-Clip; "STOPPED focus moved after paste - Enter not pressed"; exit 3 }
Send-Key '{ENTER}'
Start-Sleep -Milliseconds 800
Restore-Clip
# back to the original tab: Ctrl+PageUp (previous terminal) one at a time. Judged by the VISIBLE terminal,
# because after a switch the focus may sit in the tab list instead of the input.
function Get-VisibleTerminal {
  try { return @($A::FromHandle($h).FindAll([System.Windows.Automation.TreeScope]::Descendants, $cond) | Where-Object { -not $_.Current.IsOffscreen })[0] } catch { return $null }
}
$back = 'BACK_FAIL'; $trace = @()
if ($orig) {
  for ($i = 0; $i -lt 16; $i++) {
    if (-not (Test-Front)) { $trace += 'front-lost'; break }
    $v = Get-VisibleTerminal
    $now = ''; if ($v) { try { $now = ($v.Current.Name -split ',')[0].Trim() } catch {} }
    $trace += $(if ($now) { $now -replace 'Terminal ', 'T' } else { '-' })
    if (-not $now) { Start-Sleep -Milliseconds 500; continue }
    if (-not (Get-FocusedTerminal)) { try { $v.SetFocus() } catch {}; Start-Sleep -Milliseconds 300 }
    if ($now -eq $orig) { $back = $(if (Get-FocusedTerminal) { 'BACK_OK' } else { 'BACK_NOFOCUS' }); break }
    if (Get-FocusedTerminal) { Send-Key '^{PGUP}' }
    Start-Sleep -Milliseconds 900
  }
}
$ime = if (Test-Path (Join-Path $PSScriptRoot '..\..\vscode-tab\scripts\ime_reset.ps1')) { & (Join-Path $PSScriptRoot '..\..\vscode-tab\scripts\ime_reset.ps1') -Folder $Folder | Select-Object -Last 1 } else { '' }
"OPENED $Title ($Dir) new=$new orig=$orig $back trace=$($trace -join '>') $ime"
exit 0
