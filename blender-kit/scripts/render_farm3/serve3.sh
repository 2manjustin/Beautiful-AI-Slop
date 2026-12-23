# starts the service for $EP as soon as the old one has ended
cd "/d/AI slop for claude/render_work/swarm/look4/farm3"; F=../E${EP#ep0}_v3/finals; export PYTHONDONTWRITEBYTECODE=1
for i in $(seq 1 900); do /c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe -X utf8 -u final3.py serve go >> $F/serve.log 2> $F/serve_err.log; grep -q "another run" $F/serve_err.log || break; sleep 1; done; cat $F/serve_err.log >> $F/serve.log
