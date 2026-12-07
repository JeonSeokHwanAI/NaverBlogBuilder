param([string]$Item = "", [int]$Times = 1, [string]$Folder = "")
# Integrated-browser toolbar "More Actions..." menu of the ACTIVE browser tab.
# No -Item: list menu items. -Item "Zoom Out" -Times 2: press that item N times.
# Items seen (VS Code 1.148): New Tab, Zoom In, Zoom Out, Reset Zoom, Find in Page,
# Open in External Browser, History, Site Permissions.
. (Join-Path $PSScriptRoot "wb_common.ps1")
$win = Get-VsWindow $Folder; if (-not $win) { "NO WINDOW"; exit 1 }
function Open-Menu {
  # the browser's own toolbar = the "More Actions..." button on the same row as the Address box
  $addr = $win.FindFirst("Descendants", (New-Object $PCond($A::ClassNameProperty, "browser-url-display")))
  if (-not $addr) { return $null }
  $ay = $addr.Current.BoundingRectangle.Y + $addr.Current.BoundingRectangle.Height / 2
  $btn = $null
  foreach ($b in $win.FindAll("Descendants", (New-Object $PCond($A::NameProperty, "More Actions...")))) {
    $r = $b.Current.BoundingRectangle
    if ([Math]::Abs(($r.Y + $r.Height / 2) - $ay) -lt 15) { $btn = $b }
  }
  if (-not $btn) { return $null }
  $script:menuBtn = $btn
  [void](Press $btn); Start-Sleep -Milliseconds 700
  return $win.FindAll("Descendants", (New-Object $PCond($A::ControlTypeProperty, $CT::MenuItem)))
}
$items = Open-Menu
if ($null -eq $items) { "NO BROWSER TAB ACTIVE (no address bar / menu button)"; exit 1 }
if (-not $Item) {
  foreach ($m in $items) { if ($m.Current.Name -notmatch "^(File|Edit|Selection|View|Go|Run|Terminal|Help)$") { "item: " + $m.Current.Name } }
  try { $script:menuBtn.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Collapse() } catch {}
  exit 0 }
for ($n = 1; $n -le $Times; $n++) {
  if ($n -gt 1) { $items = Open-Menu; Start-Sleep -Milliseconds 200 }
  $hit = $null; foreach ($m in $items) { if ($m.Current.Name -like "$Item*") { $hit = $m } }
  if (-not $hit) { "NO ITEM: $Item"; exit 1 }
  [void](Press $hit); "PRESSED $n/$Times : " + $hit.Current.Name
  Start-Sleep -Milliseconds 600
}
