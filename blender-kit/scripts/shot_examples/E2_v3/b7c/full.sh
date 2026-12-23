#!/bin/bash
# full.sh SHOT OLD_BLEND : build + cuff measure, full small test, comparison with the old build
L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; V="D:/AI slop for claude/render_work/swarm/look4/E2_v3"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; cd "$V"
bash b7c/b7.sh $1; C=$($P -c "import json;print(json.load(open(r'$V/$1/7/built.json'))['code'])")
GPU_TEST=1 bash $L/gpu.sh $P -X utf8 "$V/b7/pic7.py" $1 2>&1 </dev/null | grep -aE "^PIC|Error" > "$V/$1/pic3.log"; echo PICDONE >> "$V/$1/pic3.log"
bash $L/cpu.sh $P -X utf8 "$V/b7/same.py" "$V/$2" "$V/$1/7/pack/$C.blend" "$V/$1/same.json" 2>&1 </dev/null | grep -aE "^FILE|^SAME|^DIFF|Error|line " > "$V/$1/same.txt"; echo SAMEDONE >> "$V/$1/same.txt"
