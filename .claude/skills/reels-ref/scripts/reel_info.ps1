# Read the currently shown Instagram reel (VS Code integrated browser tab) via UI Automation:
# video rect, account, caption, likes, comments, reposts, shares. Prints one JSON line.
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File reel_info.ps1 [-Folder NaverBlogBuilder] [-WaitSec 10]
param([string]$Folder='NaverBlogBuilder',[int]$WaitSec=10)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\..\..\vscode-browser\scripts\wb_common.ps1"
$win = Get-WbWindow $Folder
if (-not $win) { '{"error":"NO_WINDOW"}'; exit 1 }
$wr = $win.Current.BoundingRectangle
$player = $null
for ($i = 0; $i -lt $WaitSec * 2 -and -not $player; $i++) {
  foreach ($e in (Find-WbElements $win 'Group' 'Video player' $false)) {
    $r = $e.Current.BoundingRectangle
    if (-not $r.IsEmpty -and $r.Y -ge $wr.Y + 100 -and $r.Bottom -le $wr.Bottom + 5) { $player = $e; break }
  }
  if (-not $player) { Start-Sleep -Milliseconds 500 }
}
if (-not $player) { '{"error":"NO_PLAYER"}'; exit 2 }
$pr = $player.Current.BoundingRectangle
$o = [ordered]@{ x=[int]$pr.X; y=[int]$pr.Y; w=[int]$pr.Width; h=[int]$pr.Height; account=''; caption=''; likes=''; comments=''; reposts=''; shares='' }
# elements inside the player's column (same vertical band, player + action bar to its right)
$all = $win.FindAll($TS::Descendants, $TC)
$band = @()
foreach ($e in $all) {
  try { $c = $e.Current } catch { continue }
  $r = $c.BoundingRectangle
  if ($r.IsEmpty -or $r.Y -lt $pr.Y - 5 -or $r.Bottom -gt $pr.Bottom + 5 -or $r.X -lt $pr.X - 5 -or $r.X -gt $pr.Right + 160) { continue }
  $band += ,@($c.ControlType.ProgrammaticName, $c.Name, $r)
}
for ($k = 0; $k -lt $band.Count; $k++) {
  $t, $n, $r = $band[$k]
  if (-not $o.account -and $t -eq 'ControlType.Hyperlink' -and $n -match '^(\S+) reels$') { $o.account = $Matches[1] }
  if (-not $o.caption -and $t -eq 'ControlType.Button' -and $r.Width -gt 200 -and $r.Width -lt $pr.Width -and $n -and $n -notmatch '^(Follow|See translation)$') { $o.caption = $n }
  $nx = if ($k + 1 -lt $band.Count) { $band[$k + 1][1] } else { '' }
  if ($t -eq 'ControlType.Button' -and $n -eq 'Like'   -and -not $o.likes)   { $j=$k+1; while ($j -lt $band.Count -and $band[$j][1] -eq 'Like') { $j++ }; if ($band[$j][1] -match '^[\d,.]+[KM]?$') { $o.likes = $band[$j][1] } }
  if ($t -eq 'ControlType.Button' -and $n -match '^Comment ([\d,.]+[KM]?)$' -and -not $o.comments) { $o.comments = $Matches[1] }
  if ($t -eq 'ControlType.Button' -and $n -eq 'Repost' -and -not $o.reposts) { $j=$k+1; while ($j -lt $band.Count -and $band[$j][1] -eq 'Repost') { $j++ }; if ($band[$j][1] -match '^[\d,.]+[KM]?$') { $o.reposts = $band[$j][1] } }
  if ($t -eq 'ControlType.Button' -and $n -eq 'Share'  -and -not $o.shares)  { $j=$k+1; while ($j -lt $band.Count -and $band[$j][1] -eq 'Share') { $j++ }; if ($band[$j][1] -match '^[\d,.]+[KM]?$') { $o.shares = $band[$j][1] } }
}
$o | ConvertTo-Json -Compress
