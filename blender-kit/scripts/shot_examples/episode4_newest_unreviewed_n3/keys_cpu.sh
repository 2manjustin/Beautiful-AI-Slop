#!/bin/bash
# keys_cpu.sh SHOT KEYS : key frames on the processor (tool switch CPU=1 of motion4.py), 432x768
cd "/d/AI slop for claude/render_work/swarm/look4/E4_v3"; L=/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; KEY=$2 CPU=1 PYTHONUTF8=1 bash $L/cpu.sh /c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe motion4.py $1 > n3/$1.keys 2>&1 </dev/null
