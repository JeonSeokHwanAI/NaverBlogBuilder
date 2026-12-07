# Read the radio/checkbox picks from a keyword detail page open in the VS Code integrated browser tab.
# Uses UI Automation only (SelectionItem / Toggle patterns) - does NOT move keyboard focus.
# Output: UTF-8 JSON to -Out (default docs/20.working/22.state/.keyword_pick.json) + echo.
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File read_picks.ps1 [-Folder <project folder name>] [-Out <json>]
param([string]$Folder='',[string]$Out='')
# default = this project's folder name (works after the folder is copied/renamed, e.g. NaverBlogBuilder_public)
if (-not $Folder) { $Folder = Split-Path -Leaf (Resolve-Path "$PSScriptRoot\..\..\..\..").Path }
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$A = [System.Windows.Automation.AutomationElement]
$TS = [System.Windows.Automation.TreeScope]
$root = $A::RootElement
$win = $null
foreach ($w in $root.FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition)) {
  if ($w.Current.Name -like "*$Folder - Visual Studio Code*") { $win = $w; break }
}
if (-not $win) { Write-Output "NO_WINDOW $Folder"; exit 1 }

$docSuffix = [string]::new([char[]]@(0x00B7,0x0020,0xD0A4,0xC6CC,0xB4DC,0x0020,0xAE30,0xB85D))  # "· 키워드 기록"
$pTitle = [string]::new([char[]]@(0xC81C,0xBAA9,0x003A,0x0020))      # "제목: "
$pWord  = [string]::new([char[]]@(0xAC80,0xC0C9,0xC5B4,0x003A,0x0020)) # "검색어: "
$pAngle = [string]::new([char[]]@(0xC18C,0xC81C,0xBAA9,0x003A,0x0020)) # "소제목: "

$active = [uri]::UnescapeDataString(((& "$PSScriptRoot/../../vscode-browser/scripts/wb_url.ps1" -Folder $Folder | Select-Object -Last 1) + '').Trim())
$result = $null
for ($try = 0; $try -lt 3 -and -not $result; $try++) {
  $all = $win.FindAll($TS::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
  $doc = $null
  foreach ($e in $all) {
    if ($e.Current.ControlType.ProgrammaticName -eq 'ControlType.Document' -and $e.Current.Name.EndsWith($docSuffix)) {
      # hidden tabs also report IsOffscreen=False, so the page must be the one in the active tab's address bar
      $vp = $null
      if ($e.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$vp) -and [uri]::UnescapeDataString($vp.Current.Value) -eq $active) { $doc = $e; break }
    }
  }
  if (-not $doc) { Start-Sleep -Milliseconds 700; continue }
  $kw = $doc.Current.Name.Substring(0, $doc.Current.Name.Length - $docSuffix.Length).Trim()
  $title = $null; $words = @(); $angles = @()
  foreach ($e in $doc.FindAll($TS::Descendants, [System.Windows.Automation.Condition]::TrueCondition)) {
    $n = $e.Current.Name; $t = $e.Current.ControlType.ProgrammaticName
    if ($t -eq 'ControlType.RadioButton' -and $n.StartsWith($pTitle)) {
      $sp = $null
      if ($e.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$sp) -and $sp.Current.IsSelected) { $title = $n.Substring($pTitle.Length) }
    } elseif ($t -eq 'ControlType.CheckBox') {
      $tp = $null
      if ($e.TryGetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern, [ref]$tp) -and $tp.Current.ToggleState -eq 'On') {
        if ($n.StartsWith($pWord)) { $words += $n.Substring($pWord.Length) }
        elseif ($n.StartsWith($pAngle)) { $angles += $n.Substring($pAngle.Length) }
      }
    }
  }
  $result = [ordered]@{ keyword = $kw; title = $title; words = @($words); angles = @($angles); read_at = (Get-Date -Format 'yyyy-MM-ddTHH:mm:ss') }
}
if (-not $result) { Write-Output "NO_DETAIL_TAB (keyword detail page not visible)"; exit 2 }

if (-not $Out) { $Out = Join-Path (Resolve-Path "$PSScriptRoot/../../../..") 'docs/20.working/22.state/.keyword_pick.json' }
$json = $result | ConvertTo-Json -Depth 3
[System.IO.File]::WriteAllText($Out, $json, (New-Object System.Text.UTF8Encoding $false))
Write-Output "SAVED $Out"
