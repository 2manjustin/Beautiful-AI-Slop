#!/bin/bash
# a.sh VERSION KEYS : c8a from c8a_src frames 14-37, without the big man (he stands on the left in c8c)
L=/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; R="D:/AI slop for claude/render_work/swarm/look4/E4_v3"; cd "$R/m8"; export PYTHONUTF8=1
bash $L/cpu.sh $P ../recut4.py "$R/c8a_src" "$R/m8/c8a_$1" 14 37 c8a.json >work/a_$1.log 2>&1 </dev/null; [ -f c8a_$1/built.json ] && CPU=1 KEY=$2 bash $L/cpu.sh $P film8.py c8a_$1 432x768 12 >work/a_$1.keys 2>&1 </dev/null; echo END >>work/a_$1.log
