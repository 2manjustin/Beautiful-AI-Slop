#!/bin/bash
# b.sh SHOT DIR FRAMES : build into a NEW folder, then stills (processor and card locks as usual; Episode 2 goes first there)
H="D:/AI slop for claude/render_work/swarm/look4/E3_v3"; L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; O="$H/$2"
[ -e "$O" ] && { echo "$2 exists: new folder needed"; exit 1; }; mkdir -p "$O"
bash $L/cpu.sh $P -u -X utf8 "$H/m7/e3.py" $1 "$O" > "$O/build.log" 2>&1 </dev/null
[ -f "$O/built.json" ] && GPU_TEST=1 bash $L/gpu.sh $P -X utf8 "$H/../E2_v3/m4/look1.py" "$O" $3 > "$O/look.log" 2>&1 </dev/null; echo END > "$O/DONE"
