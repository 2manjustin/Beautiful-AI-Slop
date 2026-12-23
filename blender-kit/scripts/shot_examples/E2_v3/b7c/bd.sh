#!/bin/bash
# b.sh : build s7c_c -> ../s7c_c/build.txt
L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; V="D:/AI slop for claude/render_work/swarm/look4/E2_v3"; S=s7c_d
bash $L/cpu.sh /c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe -X utf8 "$V/b7c/run7c.py" $S > "$V/$S/build.log" 2>&1 </dev/null
(grep -aE "BUILT|SOUNDS|RIDE|LIPS|MOUTH|CONTACT|Error|line [0-9]|too short" "$V/$S/build.log" | cut -c1-320; echo "ALLDONE $(date +%T)") > "$V/$S/build.txt"
