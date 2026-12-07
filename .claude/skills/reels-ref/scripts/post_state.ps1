# Instagram post page (/p/<id>) in the VS Code integrated browser: visible slide rect, Next available, account, caption, likes.
# Prints one JSON line. Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File post_state.ps1 [-Folder NaverBlogBuilder]
param([string]$Folder='NaverBlogBuilder')
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\..\..\vscode-browser\scripts\wb_common.ps1"
$win = Get-WbWindow $Folder
if (-not $win) { '{"error":"NO_WINDOW"}'; exit 1 }
$wr = $win.Current.BoundingRectangle
$o = [ordered]@{ x=0; y=0; w=0; h=0; next=$false; account=''; caption=''; likes=''; comments=''; reposts='' }
$all = @($win.FindAll($TS::Descendants, $TC))
$list = @()
foreach ($e in $all) { try { $c = $e.Current } catch { continue }; $list += ,@($c.ControlType.ProgrammaticName, $c.Name, $c.BoundingRectangle) }
# media = biggest Image (>= 300px wide) fully inside the window horizontally and starting in the page area
$best = $null
foreach ($it in $list) {
  $t, $n, $r = $it
  if ($t -ne 'ControlType.Image' -or $r.IsEmpty -or $r.Width -lt 300) { continue }
  if ($r.X -lt $wr.X + 60 -or $r.Right -gt $wr.Right - 300 -or $r.Y -lt $wr.Y + 120) { continue }
  if (-not $best -or ($r.Width * $r.Height) -gt ($best.Width * $best.Height)) { $best = $r }
}
if ($best) { $o.x=[int]$best.X; $o.y=[int]$best.Y; $o.w=[int]$best.Width; $o.h=[int]([Math]::Min($best.Bottom, $wr.Bottom - 60) - $best.Y) }
for ($k = 0; $k -lt $list.Count; $k++) {
  $t, $n, $r = $list[$k]
  if ($t -eq 'ControlType.Button' -and $n -eq 'Next' -and -not $r.IsEmpty -and $r.Y -gt $wr.Y + 150) { $o.next = $true }
  if (-not $o.account -and $t -eq 'ControlType.Hyperlink' -and $n -match '^(\S+)''s profile picture$') { $o.account = $Matches[1] }
  if ($t -eq 'ControlType.Text' -and $n -and $r.X -gt $o.x + $o.w - 5 -and $o.caption.Length -lt 1500) { $o.caption += ($n + "`n") }
  $nx = if ($k + 1 -lt $list.Count) { $list[$k + 1][1] } else { '' }
  if ($t -eq 'ControlType.Image' -and $n -eq 'Like' -and -not $o.likes -and $nx -match '^[\d,.]+[KM]?$') { $o.likes = $nx }
  if ($t -eq 'ControlType.Image' -and $n -eq 'Comment' -and -not $o.comments -and $nx -match '^[\d,.]+[KM]?$') { $o.comments = $nx }
  if ($t -eq 'ControlType.Image' -and $n -eq 'Repost' -and -not $o.reposts -and $nx -match '^[\d,.]+[KM]?$') { $o.reposts = $nx }
}
$o.caption = $o.caption.Trim()
$o | ConvertTo-Json -Compress
