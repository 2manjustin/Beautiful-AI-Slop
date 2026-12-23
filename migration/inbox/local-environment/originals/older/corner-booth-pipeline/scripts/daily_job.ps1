# Daily auto-continue: spend the free GPU quota on the next missing clips, then
# re-render every episode whose footage changed. Uses no Claude usage.
# Registered as Windows scheduled task "CornerBoothToYale-Daily".
# Remove with:  Unregister-ScheduledTask -TaskName CornerBoothToYale-Daily -Confirm:$false
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
if (-not (Test-Path "$root\scripts\render_episode.py")) { exit 0 }   # project folder gone
$py = "$root\.venv\Scripts\python.exe"
$log = "$root\output\daily_job.log"
"`n==== $(Get-Date -Format s) ====" | Out-File $log -Append -Encoding utf8

# Main takes first for every part (story coverage), then alternate angles.
& $py -u scripts\generate_clips.py --no-alts --retries 2 *>> $log
& $py -u scripts\generate_clips.py --retries 1 *>> $log
& $py -u scripts\enhance_clips.py *>> $log

foreach ($part in 1..4) {
    $cfg = Get-Content "config\part$part.json" -Raw | ConvertFrom-Json
    $ids = $cfg.clips | Where-Object { -not $_.source } | ForEach-Object { $_.id }
    $missing = @($ids | Where-Object { -not (Test-Path "assets\clips\$_.mp4") })
    $hasFallback = @($missing | Where-Object { Test-Path "assets\clips\fallback\$_.mp4" })
    if ($missing.Count -gt $hasFallback.Count) { "part $part waiting on: $($missing -join ', ')" | Out-File $log -Append -Encoding utf8; continue }
    $out = "output\part${part}_vertical.mp4"
    $newest = (Get-ChildItem assets\clips\*.mp4, assets\clips\fallback\*.mp4, "config\part$part.json" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1).LastWriteTime
    if ((Test-Path $out) -and (Get-Item $out).LastWriteTime -gt $newest) { continue }
    "rendering part $part" | Out-File $log -Append -Encoding utf8
    & $py -u scripts\generate_audio.py --parts $part *>> $log
    & $py -u scripts\render_episode.py --part $part --format both *>> $log
}
