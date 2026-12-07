# Shared helpers for vscode-browser scripts (dot-source this file).
# Never call SetFocus on web content: moving keyboard focus into the integrated browser
# makes Korean IME double the first syllable in the Claude input (first letter typed twice).
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$script:A = [System.Windows.Automation.AutomationElement]
$script:PCond = [System.Windows.Automation.PropertyCondition]
$script:CT = [System.Windows.Automation.ControlType]
$script:TS = [System.Windows.Automation.TreeScope]
$script:TC = [System.Windows.Automation.Condition]::TrueCondition

function Get-VsWindow([string]$Folder) {
  if (-not $Folder) { $Folder = Split-Path -Leaf (Get-Location) }
  $cond = New-Object $PCond($A::ClassNameProperty, "Chrome_WidgetWin_1")
  for ($i = 0; $i -lt 3; $i++) {
    foreach ($w in $A::RootElement.FindAll("Children", $cond)) {
      if ($w.Current.Name -like "*$Folder*Visual Studio Code*") { return $w }
    }
    Start-Sleep -Milliseconds 500
  }
  return $null
}

function Read-Utf8([string]$File) { [System.IO.File]::ReadAllText($File, [System.Text.Encoding]::UTF8).Trim() }

# Click without moving keyboard focus: Invoke, else Expand, else Toggle, else Select.
function Press($el) {
  $pats = $el.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName }
  if ($pats -match "^InvokePattern") { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke(); return "invoke" }
  if ($pats -match "^ExpandCollapsePattern") { $el.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand(); return "expand" }
  if ($pats -match "^TogglePattern") { $el.GetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern).Toggle(); return "toggle" }
  if ($pats -match "^SelectionItemPattern") { $el.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select(); return "select" }
  throw "no clickable pattern (" + ($pats -join ",") + ")"
}

# Focus guard: actions that move keyboard focus (SetValue into a page input, the Save As dialog)
# pull this VS Code window to the front and steal typing from whatever window the user is in
# (e.g. another project). Run them only while this window is ALREADY the foreground window.
Add-Type @"
using System; using System.Runtime.InteropServices;
public class FG { [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); }
"@
function Test-WinForeground($win) { return [FG]::GetForegroundWindow() -eq [IntPtr]$win.Current.NativeWindowHandle }
# Wait up to $Sec seconds for this window to be in front. Returns $true when it is; never brings it forward itself.
function Wait-WinForeground($win, [int]$Sec = 120) {
  if (Test-WinForeground $win) { return $true }
  "WAITING: user is working in another window - will not steal focus (up to ${Sec}s)"
  $t0 = Get-Date
  while (((Get-Date) - $t0).TotalSeconds -lt $Sec) { Start-Sleep -Seconds 2; if (Test-WinForeground $win) { return $true } }
  return $false
}

# True for the VS Code window's own title-bar buttons. Pressing Close there quits VS Code and kills the
# Claude session (2026-11-27 incident). A Close button inside the page (lower down) is not affected.
function Test-TitleBarButton($win, $el) {
  return ($el.Current.Name -match '^(Close|Minimize|Maximize|Restore)$') -and ($el.Current.BoundingRectangle.Y -lt $win.Current.BoundingRectangle.Y + 60)
}

# --- NaverBlogBuilder-compatible helpers (same names, arguments and return values as its wb_common.ps1) ---
function Get-WbWindow([string]$Folder) {
  if (-not $Folder) { $Folder = Split-Path -Leaf (Get-Location) }
  foreach ($w in $script:A::RootElement.FindAll($script:TS::Children, $script:TC)) {
    try { if ($w.Current.Name -like "*$Folder - Visual Studio Code*") { return $w } } catch {}
  }
  return $null
}
function Test-WbName([string]$n, [string]$Name, [bool]$Like) {
  if (-not $Name) { return $true }
  if (-not $n) { return $false }
  if ($Like) { return $n.StartsWith($Name, [StringComparison]::OrdinalIgnoreCase) }
  return ($n.Equals($Name, [StringComparison]::OrdinalIgnoreCase) -or $n.IndexOf($Name, [StringComparison]::OrdinalIgnoreCase) -ge 0)
}
# Tree order; exact-name matches come first when not -Like.
function Find-WbElements($win, [string]$Type, [string]$Name, [bool]$Like) {
  $cond = $script:TC
  if ($Type) {
    $ct = [System.Windows.Automation.ControlType]::$Type
    if (-not $ct) { throw "Unknown -Type $Type" }
    $cond = New-Object System.Windows.Automation.PropertyCondition($script:A::ControlTypeProperty, $ct)
  }
  $exact = @(); $part = @()
  foreach ($e in $win.FindAll($script:TS::Descendants, $cond)) {
    try { $n = $e.Current.Name } catch { continue }
    if (-not (Test-WbName $n $Name $Like)) { continue }
    if ($Name -and -not $Like -and -not $n.Equals($Name, [StringComparison]::OrdinalIgnoreCase)) { $part += $e } else { $exact += $e }
  }
  return @($exact + $part)
}
# Order differs from Press(), and returns $null instead of throwing.
function Invoke-WbElement($e) {
  $p = $null
  if ($e.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$p)) { $p.Invoke(); return 'INVOKE' }
  if ($e.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$p)) { $p.Select(); return 'SELECT' }
  if ($e.TryGetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern, [ref]$p)) { $p.Toggle(); return 'TOGGLE' }
  if ($e.TryGetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern, [ref]$p)) { $p.Expand(); return 'EXPAND' }
  return $null
}
