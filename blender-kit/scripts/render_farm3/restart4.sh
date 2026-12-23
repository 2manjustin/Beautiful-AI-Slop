# one time: old service has no stop_PID yet. Restart when the Mac has just finished and no PC render of mine is running
cd "/d/AI slop for claude/render_work/swarm/look4/farm3"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; F=../E3_v3/finals; export EP=ep03 PYTHONDONTWRITEBYTECODE=1
w() { powershell.exe -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { \$_.Name -like 'python*' -and \$_.CommandLine -match 'worker\.py' } | Measure-Object).Count" | tr -d '\r'; }
n=$(grep -c " Mac [0-9].*\(ok\|missing\)" $F/serve.log)
for i in $(seq 1 1200); do m=$(grep -c " Mac [0-9].*\(ok\|missing\)" $F/serve.log); if [ "$m" -gt "$n" ]; then n=$m; k=$(w); echo "$(date +%T) Mac batch done, PC renders: $k"; [ "$k" = 0 ] && break; fi; sleep 1; done
powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { \$_.Name -like 'python*' -and \$_.CommandLine -match 'final3\.py serve go' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -ErrorAction SilentlyContinue }"
sleep 1; echo "$(date +%T) restarted"; exec "$P" -X utf8 -u final3.py serve go >> $F/serve.log 2>&1
