#!/bin/bash
# bo.sh SHOT DIR : only builds, into a NEW folder, through the normal processor lock
H="D:/AI slop for claude/render_work/swarm/look4/E3_v3"; L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; O="$H/$2"
[ -e "$O" ] && { echo "$2 exists: new folder needed"; exit 1; }; mkdir -p "$O"
bash $L/cpu.sh $P -u -X utf8 "$H/m7/e3.py" $1 "$O" > "$O/build.log" 2>&1 </dev/null; echo END > "$O/BDONE"
