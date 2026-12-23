#!/bin/bash
# s7c_e: build, prove against s7c_d, test pictures of the three frames and neighbours
L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; V="D:/AI slop for claude/render_work/swarm/look4/E2_v3"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; O="$V/s7c_e"
bash $L/cpu.sh $P -X utf8 "$V/b7c/run7e.py" s7c_e > "$O/build.log" 2>&1 </dev/null; grep -aE "BUILT|tucked|Error|line [0-9]" "$O/build.log" > "$O/build.txt"
C=$($P -c "import json;print(json.load(open(r'$O/6/built.json'))['code'])")
GPU_TEST=1 bash $L/gpu.sh $P -X utf8 "$V/b7/pic7.py" s7c_e "[52,53,54,65,66,67,78,79,80]" > "$O/pic.log" 2>&1 </dev/null; echo PICDONE >> "$O/build.txt"
bash $L/cpu.sh $P -X utf8 "$V/b7/same.py" "$V/s7c_d/6/pack/417dd35c7a.blend" "$V/s7c_e/6/pack/$C.blend" "$O/same.json" 2>&1 </dev/null | grep -aE "^FILE|^SAME|^DIFF|Error|line " >> "$O/build.txt"; echo ALLDONE >> "$O/build.txt"
