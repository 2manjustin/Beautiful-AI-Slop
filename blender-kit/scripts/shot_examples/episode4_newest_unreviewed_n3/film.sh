#!/bin/bash
# film.sh SHOT : low-res film on the card, runs again until it is complete
cd "/d/AI slop for claude/render_work/swarm/look4/E4_v3"; L=/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4
for k in 1 2 3; do [ -f $1/sheet.jpg ] && break; PYTHONUTF8=1 GPU_TEST=1 bash $L/gpu.sh /c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe motion4.py $1 >> n3/$1.film 2>&1 </dev/null; done; grep -aE "^MOTION|Error" n3/$1.film | tail -n 3
