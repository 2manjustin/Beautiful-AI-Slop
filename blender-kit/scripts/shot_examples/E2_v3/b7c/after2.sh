#!/bin/bash
# one after the other: s7b_c, s7c_d (with measure), s8_c
V="D:/AI slop for claude/render_work/swarm/look4/E2_v3"; cd "$V"; L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
bash b7c/b7.sh s7b_c; bash b7c/bd.sh; C=$($P -c "import json;print(json.load(open(r'$V/s7c_d/6/built.json'))['code'])")
bash $L/cpu.sh $P -X utf8 "$V/b7/cuff_any.py" "$V/s7c_d/6/pack/$C.blend" "$V/s7c_d/cuff_after.json" 2>&1 </dev/null | grep -aE "^VIS|Error|line " | cut -c1-900 >> s7c_d/build.txt; echo MEASURED >> s7c_d/build.txt; bash b7c/b7.sh s8_c
