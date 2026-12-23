#!/bin/bash
# after.sh OUT DIR FRAMES : when the build is there, small processor stills
H="D:/AI slop for claude/render_work/swarm/look4/E3_v3"; until [ -e "$H/$2/BDONE" ]; do sleep 2; done; [ -f "$H/$2/built.json" ] || exit 1
bash C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/cpu.sh /c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe -u -X utf8 "$H/m7/cpupic.py" $1 $2:$3 > "$H/$1.log" 2>&1 </dev/null; echo END >> "$H/$1.log"
