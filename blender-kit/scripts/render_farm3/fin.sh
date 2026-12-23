# fin.sh SHOT [CODE:RANGES[@SHIFT] ...] : joins the parts of a shot, then colours and checks it (processor queue, repeated until done)
cd "/d/AI slop for claude/render_work/swarm/look4/farm3"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export EP=${EP:-ep03} PYTHONDONTWRITEBYTECODE=1; F=../E${EP#ep0}_v3/finals; c=$1
if [ $# -gt 1 ]; then "$P" -X utf8 parts3b.py join "$@" || exit 1; touch $F/$c/joined; fi
for i in 1 2 3 4 5; do bash C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/cpu.sh "$P" -X utf8 final3.py finish $c; k=$?; [ $k = 75 ] || [ $k = 124 ] || break; done; exit $k
