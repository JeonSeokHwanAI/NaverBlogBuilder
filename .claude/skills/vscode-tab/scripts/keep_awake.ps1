# Keep the display on while Claude works (automation sends no mouse/keyboard input, so Windows sees the PC as idle).
# Uses SetThreadExecutionState only: no power setting is changed, and it ends by itself when this process ends.
# Usage (run in background): powershell -NoProfile -ExecutionPolicy Bypass -File keep_awake.ps1 [-Minutes 180]
# Stop early: powershell -NoProfile -ExecutionPolicy Bypass -File keep_awake.ps1 -Stop     Status: -Status
param([int]$Minutes=180, [switch]$Stop, [switch]$Status)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$pidFile = Join-Path $env:TEMP 'claude_keep_awake.pid'
function Get-Keeper {
  if (-not (Test-Path $pidFile)) { return $null }
  $id = (Get-Content $pidFile -ErrorAction SilentlyContinue | Select-Object -First 1) -as [int]
  if (-not $id) { return $null }
  $c = Get-CimInstance Win32_Process -Filter "ProcessId=$id" -ErrorAction SilentlyContinue
  if ($c -and $c.CommandLine -like '*keep_awake.ps1*') { return $c } else { return $null }
}
$k = Get-Keeper
if ($Status) { if ($k) { "ON pid=$($k.ProcessId)" } else { 'OFF' }; exit 0 }
if ($Stop) { if ($k) { Stop-Process -Id $k.ProcessId -Force; Remove-Item $pidFile -ErrorAction SilentlyContinue; "STOPPED $($k.ProcessId)" } else { 'OFF' }; exit 0 }
if ($k) { "ALREADY_ON pid=$($k.ProcessId)"; exit 0 }
Add-Type -Namespace KA -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
Set-Content -Path $pidFile -Value $PID -Encoding ascii
$until = (Get-Date).AddMinutes($Minutes)
"ON until $($until.ToString('HH:mm'))"
try {
  while ((Get-Date) -lt $until) {
    # ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
    [void][KA.P]::SetThreadExecutionState([uint32]'0x80000003')
    Start-Sleep -Seconds 30
  }
} finally {
  [void][KA.P]::SetThreadExecutionState([uint32]'0x80000000')
  Remove-Item $pidFile -ErrorAction SilentlyContinue
}
