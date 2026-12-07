# Capture the on-screen tile of each matching hyperlink (e.g. Instagram explore grid reels) as a JPG.
# Uses UI Automation for the link rectangles (scrolls each into view if needed) and screen copy for the pixels.
# The VS Code window must be visible (not covered). Output: <OutDir>/img/NNNN.jpg + <OutDir>/_tiles.tsv (no, href, file, name)
# Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File wb_capture_links.ps1 -OutDir <dir> [-Match "/(reel|p)/"] [-NameEquals Reel] [-Max 10] [-StartNo 1] [-Folder <folder name>]
param([string]$OutDir,[string]$Match='/(reel|p)/',[string]$NameEquals='',[int]$Max=10,[int]$StartNo=1,[string]$Folder='',[string[]]$Skip=@())
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\wb_common.ps1"
Add-Type -AssemblyName System.Drawing
$win = Get-WbWindow $Folder
if (-not $win) { "NO_WINDOW $Folder"; exit 1 }
$img = Join-Path $OutDir 'img'; New-Item -ItemType Directory -Force $img | Out-Null
$tsv = Join-Path $OutDir '_tiles.tsv'
$wr = $win.Current.BoundingRectangle
# -Skip "a,b,c" arrives as one string via -File -> split on commas
$seen = @{}; foreach ($s in $Skip) { foreach ($x in ($s -split ',')) { if ($x.Trim()) { $seen[$x.Trim()] = 1 } } }
$no = $StartNo; $n = 0; $rows = New-Object System.Collections.Generic.List[string]
$links = @()
for ($t = 0; $t -lt 3 -and $links.Count -eq 0; $t++) { $links = @(Find-WbElements $win 'Hyperlink' $NameEquals $false); if (-not $links.Count) { Start-Sleep -Milliseconds 800 } }
foreach ($e in $links) {
  if ($n -ge $Max) { break }
  if ($NameEquals -and $e.Current.Name -ne $NameEquals) { continue }
  $p = $null; $href = ''
  try { if ($e.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$p)) { $href = $p.Current.Value } } catch {}
  if (-not $href -or $href -notmatch $Match) { continue }
  $code = ([regex]::Match($href, '/(?:reel|p)/([^/?#]+)')).Groups[1].Value
  if (-not $code -or $seen.ContainsKey($code)) { continue }
  $r = $e.Current.BoundingRectangle
  if ($r.IsEmpty -or $r.Top -lt $wr.Top + 150 -or $r.Bottom -gt $wr.Bottom - 80) {
    $sp = $null
    if ($e.TryGetCurrentPattern([System.Windows.Automation.ScrollItemPattern]::Pattern, [ref]$sp)) { $sp.ScrollIntoView(); Start-Sleep -Milliseconds 1200; $r = $e.Current.BoundingRectangle }
  }
  if ($r.IsEmpty -or $r.Width -lt 60 -or $r.Height -lt 60) { continue }
  $x = [int]$r.X; $y = [int]$r.Y; $w = [int]$r.Width; $h = [int]$r.Height
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($x, $y, 0, 0, $bmp.Size); $g.Dispose()
  $file = Join-Path $img ('{0:D4}.jpg' -f $no)
  $enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
  $ep = New-Object System.Drawing.Imaging.EncoderParameters 1
  $ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 88L
  $bmp.Save($file, $enc, $ep); $bmp.Dispose()
  $seen[$code] = 1
  $rows.Add("$no`t$href`t$(Split-Path $file -Leaf)`t$($e.Current.Name)")
  "CAPTURED $no $code ${w}x${h}"
  $no++; $n++
}
Add-Content -Path $tsv -Value $rows -Encoding UTF8
"DONE $n -> $OutDir"
