#!/bin/bash
# After the stills: all moves on S1's newest frames -> work/mv/<clip>.mp4, sheet_moves.jpg, work/mv_check.json.   bash motion_tests.sh   (about 12 short GPU jobs, one at a time)
cd C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S3; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; A="1 2 3a 3b 4a 4b 4c 5 6 7 8 9"; f="MOVE|GAIN|MV|CHECK|Error|Traceback"
for c in $A; do cp ../S1/work/t_$c.blend ext/work/ || echo "KEEPS OLD FILE $c"; done; rm -f work/mvgain.json
for g in 1,2,3a,3b 4a,4b,4c,5 6,7,8,9; do bash ../cpu.sh $P move_ep1.py $g 2>&1 | grep -E "$f"; bash ../cpu.sh $P work/mvtrack.py $g 2>&1 | grep -E "Error"; done
for c in 1 2 3b 4a 4b 4c 5 6 7 8 9; do BRICK_GPU=1 bash ../gpu.sh $P work/gainloop.py $c 2>&1 | grep -E "$f"; done
for g in 1,2,3a,3b 4a,4b,4c,5 6,7,8,9; do bash ../cpu.sh $P move_ep1.py $g 2>&1 | grep -E "Error"; done
for q in 1:3 3a:1 3b:1 2:4 4a:2 4b:2 4c:2 5:4 6:4 7:4 8:12 9:3; do BRICK_GPU=1 bash ../gpu.sh $P mv_render.py ${q%:*} ${q#*:} 2>&1 | grep -E "$f"; done
bash ../cpu.sh $P mv_finish.py 2>&1 | grep -E "$f"; cp work/mv_sheet.jpg sheet_moves.jpg; echo ALLDONE
