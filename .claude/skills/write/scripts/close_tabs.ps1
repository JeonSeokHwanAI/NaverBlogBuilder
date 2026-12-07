# Close VS Code editor tabs whose name contains -Match (e.g. "(chatgpt.com)") by invoking each tab's own
# "Close (Ctrl+F4)" button via UI Automation (no focus change, no keys).
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File close_tabs.ps1 -Match "(chatgpt.com)" [-Folder NaverBlogBuilder]
param([string]$Match,[string]$Folder='NaverBlogBuilder')
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$A = [System.Windows.Automation.AutomationElement]
$TS = [System.Windows.Automation.TreeScope]
$True_ = [System.Windows.Automation.Condition]::TrueCondition
$win = $null
foreach ($w in $A::RootElement.FindAll($TS::Children, $True_)) { if ($w.Current.Name -like "*$Folder - Visual Studio Code*") { $win = $w; break } }
if (-not $win) { Write-Output "NO_WINDOW $Folder"; exit 1 }
$tabCond = New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::TabItem)
$closed = 0
for ($round = 0; $round -lt 10; $round++) {
  $hit = $false
  foreach ($t in $win.FindAll($TS::Descendants, $tabCond)) {
    try { $n = $t.Current.Name } catch { continue }
    if (-not $n -or -not $n.Contains($Match)) { continue }
    foreach ($b in $t.FindAll($TS::Descendants, $True_)) {
      if ($b.Current.ControlType.ProgrammaticName -eq 'ControlType.Button' -and $b.Current.Name -like 'Close*') {
        $ip = $null
        if ($b.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$ip)) { $ip.Invoke(); $closed++; $hit = $true; Start-Sleep -Milliseconds 400 }
        break
      }
    }
    if ($hit) { break }
  }
  if (-not $hit) { break }
}
Write-Output "CLOSED $closed tab(s) matching $Match"
