#!/bin/bash
# bun.sh LIST : one card slot (normal lock) for all pictures of LIST
H="D:/AI slop for claude/render_work/swarm/look4/E3_v3"; L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4
GPU_TEST=1 bash $L/gpu.sh /c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe -X utf8 "$H/m7/bundle.py" "$H/m7/$1" > "$H/m7/$1.log" 2>&1 </dev/null; echo END >> "$H/m7/$1.log"
