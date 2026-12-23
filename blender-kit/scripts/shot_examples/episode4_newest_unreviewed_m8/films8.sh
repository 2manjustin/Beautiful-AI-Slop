#!/bin/bash
# films8.sh SHOT... : test films one after the other through the card queue
L=/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; cd "/d/AI slop for claude/render_work/swarm/look4/E4_v3/m8"; for s in "$@"; do GPU_TEST=1 bash $L/gpu.sh /c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe -X utf8 "D:/AI slop for claude/render_work/swarm/look4/E4_v3/m8/film8.py" $s >work/film_$s.log 2>&1 </dev/null; done; echo END >work/films.done
