#!/bin/bash
# go.sh SHOT VERSION : build -> look -> ../n3_SHOT_VERSION
L=/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; R="D:/AI slop for claude/render_work/swarm/look4/E4_v3"; cd "/d/AI slop for claude/render_work/swarm/look4/E4_v3/n3"; export PYTHONUTF8=1
rm -f work/$1.blend; bash $L/cpu.sh $P -u c3m.py $1 >work/$1.log 2>&1 </dev/null; cp c3m.py work/$1_$2.py; cp lips.json work/$1_$2_lips.json; grep -aE "^(C |JUMP|HIDDEN|FACES|BUILT)|Error|line [0-9]" work/$1.log | cut -c1-900; [ -f work/$1.blend ] || exit 1
cd ..; bash $L/cpu.sh $P look4.py "$R/n3/work/$1.blend" "$R/$1_$2" specs/$1.json 2>&1 </dev/null | grep -aE "^LOOK4|Error|line [0-9]" | cut -c1-600
