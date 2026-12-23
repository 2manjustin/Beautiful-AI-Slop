#!/bin/bash
L=/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; cd "/d/AI slop for claude/render_work/swarm/look4/E4_v3/m8"; export PYTHONUTF8=1; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; D="D:/AI slop for claude/render_work/swarm/look4/E4_v3/m8"
KEY=16,18,20,24 GPU_TEST=1 bash $L/gpu.sh $P "$D/stills8.py" c8a_v3 1080x1920 48 >work/a3s.log 2>&1 </dev/null; GPU_TEST=1 bash $L/gpu.sh $P "$D/film8.py" c8a_v3 >work/a3f.log 2>&1 </dev/null; echo END >>work/a3f.log
