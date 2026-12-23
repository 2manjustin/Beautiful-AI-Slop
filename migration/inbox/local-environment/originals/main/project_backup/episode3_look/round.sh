#!/bin/bash
# round.sh "pc shots" "mac shots" spp WxH [nobuild] : builds through cpu.sh (one after the other per lane), then PC card and Mac at the same time -> work/g_<shot>.png
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export PYTHONUTF8=1
b() { n=$1; rm -f work/r_$n.png work/g_$n.png; [ "$2" = nobuild ] && return; rm -f work/t_$n.blend; bash ../cpu.sh $P ep3.py $n > work/x_$n.log 2>&1; [ -f work/t_$n.blend ] && echo "built $n $(date +%T)" || echo "BUILD FAILED $n: $(grep -aE 'Error|line [0-9]+' work/x_$n.log | grep -v freed | tail -3 | tr '\n' ' ')"; }
( for n in $1; do b $n $5; done ) & ( for n in $2; do b $n $5; done ) & wait
( q=; for n in $1; do [ -f work/t_$n.blend ] && q=$q,$n; done; [ -n "$q" ] && GPU_TEST=${GPU_TEST-1} bash ../gpu.sh $P still_pc.py $3 $4 ${q#,} 2>&1 | grep -aE "Error|lock|STILL" ) &
( for n in $2; do [ -f work/t_$n.blend ] || continue; for k in 1 2; do [ -f work/r_$n.png ] || bash ../still_mac.sh work/t_$n.blend work/r_$n.png $3 $4 2>&1 | grep -aE "Error|not reach"; done; [ -f work/r_$n.png ] && $P -c "import sys; sys.path.insert(0,'../E2'); from grade_a import grade; grade('work/r_$n.png','work/g_$n.png')" && echo "MAC $n $(date +%T)"; done ) & wait; echo ALLDONE
