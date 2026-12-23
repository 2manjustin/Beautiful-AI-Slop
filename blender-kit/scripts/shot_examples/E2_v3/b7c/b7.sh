#!/bin/bash
# b7.sh SHOT : build s7b_c / s8_c, then the cuff measure
L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; V="D:/AI slop for claude/render_work/swarm/look4/E2_v3"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; mkdir -p "$V/$1"; echo building > "$V/$1/build.txt"
bash $L/cpu.sh $P -X utf8 "$V/b7c/run7.py" $1 > "$V/$1/build.log" 2>&1 </dev/null
grep -aE "BUILT|SOUNDS|RIDE|CONTACT|Error|line [0-9]|too short|miss" "$V/$1/build.log" | cut -c1-260 > "$V/$1/build.txt"
C=$($P -c "import json;print(json.load(open(r'$V/$1/7/built.json'))['code'])"); bash $L/cpu.sh $P -X utf8 "$V/b7/cuff_any.py" "$V/$1/7/pack/$C.blend" "$V/$1/cuff_after.json" 2>&1 </dev/null | grep -aE "^VIS|Error|line " | cut -c1-900 >> "$V/$1/build.txt"; echo ALLDONE >> "$V/$1/build.txt"
