# restarts my own Episode 3 service between two Mac batches (no batch is lost)
cd "/d/AI slop for claude/render_work/swarm/look4/farm3"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; F=../E3_v3/finals; export EP=ep03 PYTHONDONTWRITEBYTECODE=1
n=$(grep -c "Mac .* ok" $F/serve.log)
for i in $(seq 1 1200); do [ "$(grep -c 'Mac .* ok' $F/serve.log)" -gt "$n" ] && { tail -n 1 $F/serve.log | grep -q "PC takes ep03" || break; n=$(grep -c "Mac .* ok" $F/serve.log); }; sleep .5; done
powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { \$_.Name -like 'python*' -and (\$_.CommandLine -match 'final3\.py serve go' -or \$_.CommandLine -match 'parts3\.py render s7') } | ForEach-Object { \$_.ProcessId.ToString() + ' ' + \$_.CommandLine; Stop-Process -Id \$_.ProcessId -Force }"
sleep 1; cp $F/serve.log $F/serve_1.log; "$P" -X utf8 -u final3.py serve go > $F/serve.log 2>&1 &
sleep 2; TRY=1 "$P" -X utf8 -u parts3.py render s7 8cb311e608 Mac > $F/parts_s7.log 2>&1; wait
