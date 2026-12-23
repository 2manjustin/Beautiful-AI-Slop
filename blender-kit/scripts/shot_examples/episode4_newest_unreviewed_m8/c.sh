#!/bin/bash
# c.sh VERSION KEYS : builds c8c with this folder's script -> c8c_VERSION, look, key pictures on the processor (one job after the other)
L=/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; R="D:/AI slop for claude/render_work/swarm/look4/E4_v3"; cd "$R/m8"; export PYTHONUTF8=1; B="$R/m8/work/c8c_$1.blend"
bash $L/cpu.sh $P -u c8m.py "$B" >work/$1.log 2>&1 </dev/null; [ -f "$B" ] && bash $L/cpu.sh $P ../look4.py "$B" "$R/m8/c8c_$1" c8c.json >work/$1.look 2>&1 </dev/null
[ -f c8c_$1/built.json ] && CPU=1 KEY=$2 bash $L/cpu.sh $P film8.py c8c_$1 432x768 10 >work/$1.keys 2>&1 </dev/null; echo END >>work/$1.log
