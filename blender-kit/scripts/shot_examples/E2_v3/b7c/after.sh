#!/bin/bash
# one after the other (one slot): waits for s8_c, then s7b_c again, then s7c_c with its measure
V="D:/AI slop for claude/render_work/swarm/look4/E2_v3"; cd "$V"; L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
until grep -q ALLDONE s8_c/build.txt 2>/dev/null; do sleep 3; done
bash b7c/b7.sh s7b_c; echo building > s7c_c/build.txt; bash b7c/b.sh; C=$($P -c "import json;print(json.load(open(r'$V/s7c_c/6/built.json'))['code'])")
bash $L/cpu.sh $P -X utf8 "$V/b7/cuff_any.py" "$V/s7c_c/6/pack/$C.blend" "$V/s7c_c/cuff_after.json" 2>&1 </dev/null | grep -aE "^VIS|Error|line " | cut -c1-900 >> s7c_c/build.txt; echo MEASURED >> s7c_c/build.txt
