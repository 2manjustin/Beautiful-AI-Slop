#!/bin/bash
# go.sh "clips" spp WxH : build each clip, render on the PC card (shared queue), grade, board beside the floor
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; ok=""
for n in ${1//,/ }; do rm -f work/t_$n.blend work/g_$n.png work/b_$n.jpg; $( [ $n = 3a ] && echo $P door3a.py work/t_3a.blend || echo $P ep.py $n ) > work/x_$n.log 2>&1; grep hidden work/x_$n.log; [ -f work/t_$n.blend ] && ok=$ok,$n || echo "BUILD FAILED $n"; done
bash ../gpu.sh $P still_pc.py $2 $3 ${ok#,} 2>&1 | grep -E "STILL|Error|lock"
for n in ${1//,/ }; do [ -f work/g_$n.png ] && $P board.py work/g_$n.png work/b_$n.jpg || echo "NO PICTURE $n"; done; echo ALLDONE
