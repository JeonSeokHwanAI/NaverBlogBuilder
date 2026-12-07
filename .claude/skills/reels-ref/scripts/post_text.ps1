# Instagram post page (/p/<id>/) in the VS Code integrated browser: read the full caption text and hashtags (UI Automation).
# Prints one JSON line: {"caption":"...","tags":["#..",..]}. Usage: powershell -NoProfile -STA -ExecutionPolicy Bypass -File post_text.ps1 [-Folder NaverBlogBuilder] [-WaitSec 8]
param([string]$Folder='NaverBlogBuilder',[int]$WaitSec=8)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
. "$PSScriptRoot\..\..\vscode-browser\scripts\wb_common.ps1"
$win = Get-WbWindow $Folder
if (-not $win) { '{"error":"NO_WINDOW"}'; exit 1 }
$wr = $win.Current.BoundingRectangle
# 게시물 오른쪽 캡션 영역: 작성자 프로필 링크 다음부터 첫 "Like" 버튼 전까지의 Text·Hyperlink
for ($i = 0; $i -lt $WaitSec * 2; $i++) {
  $all = @($win.FindAll($TS::Descendants, $TC))
  $like = $all | Where-Object { try { $_.Current.Name -eq 'Like' -and $_.Current.ControlType.ProgrammaticName -eq 'ControlType.Button' } catch { $false } } | Select-Object -First 1
  if ($like) { break }
  Start-Sleep -Milliseconds 500
}
if (-not $like) { '{"error":"NOT_LOADED"}'; exit 2 }
$likeY = $like.Current.BoundingRectangle.Y
$parts = New-Object System.Collections.Generic.List[string]
$tags = New-Object System.Collections.Generic.List[string]
foreach ($e in $all) {
  try { $c = $e.Current } catch { continue }
  $r = $c.BoundingRectangle
  if ($r.IsEmpty -or $r.Y -lt $wr.Y + 150) { continue }
  $t = $c.ControlType.ProgrammaticName
  $n = $c.Name
  if (-not $n) { continue }
  if ($t -eq 'ControlType.Hyperlink' -and $n -match '^#\S+') { if (-not $tags.Contains($n)) { $tags.Add($n) }; continue }
  # 캡션 본문(첫 Like 버튼 위쪽이 아니라, 오른쪽 패널의 긴 글) — 첫 댓글 영역 전까지만 쓰기 어렵기 때문에 Text 를 모두 모으고 아래에서 자른다
  if ($t -eq 'ControlType.Text' -and $r.X -gt $wr.X + 200) { $parts.Add($n) }
}
# 캡션 안 해시태그(링크가 아닌 글자로 남은 것)도 뽑는다
$cap = ($parts -join "`n")
foreach ($m in [regex]::Matches($cap, '#[\p{L}\p{N}_]+')) { if (-not $tags.Contains($m.Value)) { $tags.Add($m.Value) } }
@{ caption = $cap.Substring(0, [Math]::Min(3000, $cap.Length)); tags = @($tags) } | ConvertTo-Json -Compress
