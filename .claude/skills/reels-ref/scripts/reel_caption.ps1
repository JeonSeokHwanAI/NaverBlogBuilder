# Expand the caption of the open reel (/reels/<id>/) and read the full text + hashtags via UI Automation (no video capture).
# Output: {"caption":"...","tags":["#..."]}  /  {"error":"..."}
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File reel_caption.ps1 [-Folder NaverBlogBuilder] [-WaitSec 10]
param([string]$Folder='NaverBlogBuilder',[int]$WaitSec=10)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\..\..\vscode-browser\scripts\wb_common.ps1"
$win = Get-WbWindow $Folder
if (-not $win) { '{"error":"NO_WINDOW"}'; exit 1 }
$wr = $win.Current.BoundingRectangle
$pl = $null
for ($i = 0; $i -lt $WaitSec * 2 -and -not $pl; $i++) {
  foreach ($e in (Find-WbElements $win 'Group' 'Video player' $false)) {
    $r = $e.Current.BoundingRectangle
    if (-not $r.IsEmpty -and $r.Y -ge $wr.Y + 100 -and $r.Y -lt $wr.Y + 400) { $pl = $r; break }
  }
  if (-not $pl) { Start-Sleep -Milliseconds 500 }
}
if (-not $pl) { '{"error":"NO_PLAYER"}'; exit 2 }
# press the caption button (wide button at the lower-left of the player) to expand it
foreach ($e in (Find-WbElements $win 'Button' '' $false)) {
  $r = $e.Current.BoundingRectangle
  if ($r.Y -gt $pl.Y + $pl.Height * 0.7 -and $r.Y -lt $pl.Bottom -and $r.X -lt $pl.X + 60 -and $r.Width -gt 150 -and $e.Current.Name -notmatch '^(Follow|See translation|Adjust volume)$') {
    Invoke-WbElement $e | Out-Null; break
  }
}
Start-Sleep -Milliseconds 1200
# the big overlay button name = "0 <acct> reels <acct> reels ... Follow <full caption>"
$full = $null
foreach ($e in (Find-WbElements $win 'Button' '' $false)) {
  $r = $e.Current.BoundingRectangle
  if ([Math]::Abs($r.Y - $pl.Y) -lt 5 -and [Math]::Abs($r.X - $pl.X) -lt 5 -and $e.Current.Name -match '^\d+ \S+ reels') { $full = $e.Current.Name; break }
}
if (-not $full) { '{"error":"NO_CAPTION"}'; exit 3 }
$i = $full.IndexOf(' Follow ')
$cap = if ($i -ge 0) { $full.Substring($i + 8) } else { $full }
$cap = $cap -replace '\s*See translation\s*$', ''
$tags = @([regex]::Matches($cap, '#[\p{L}\p{N}_]+') | ForEach-Object { $_.Value } | Select-Object -Unique)
@{ caption = $cap.Substring(0, [Math]::Min(4000, $cap.Length)); tags = $tags } | ConvertTo-Json -Compress
