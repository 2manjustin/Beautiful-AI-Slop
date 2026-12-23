#!/bin/bash
# all.sh "pc clips" "mac clips" spp WxH [nobuild] : builds side by side through cpu.sh, then one batch on the PC card and the rest on the Mac
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; ALL="$1,$2"
b() { n=$1; rm -f work/t_$n.blend; if [ $n = 3a ]; then bash ../cpu.sh $P door3a.py work/t_3a.blend; else bash ../cpu.sh $P ep.py $n; fi > work/x_$n.log 2>&1; [ -f work/t_$n.blend ] && echo "built $n $(date +%T)" || echo "BUILD FAILED $n: $(grep Error work/x_$n.log | grep -v freed | tail -1)"; }
for n in ${ALL//,/ }; do rm -f work/r_$n.png work/g_$n.png work/b_$n.jpg; [ "$5" = nobuild ] || b $n & done; wait
done_() { [ -f work/g_$1.png ] && $P board.py work/g_$1.png work/b_$1.jpg && echo "DONE $1 $(date +%T)" || echo "NO PICTURE $1"; }
( [ -n "$1" ] && bash ../gpu.sh $P still_pc.py $3 $4 $1 2>&1 | grep -E "Error|lock"; for n in ${1//,/ }; do done_ $n; done ) &
( for n in ${2//,/ }; do for k in 1 2; do [ -f work/r_$n.png ] || bash ../still_mac.sh work/t_$n.blend work/r_$n.png $3 $4 >/dev/null 2>&1; done; [ -f work/r_$n.png ] && $P -c "from grade_a import grade; grade('work/r_$n.png','work/g_$n.png')"; done_ $n; done ) &
wait; echo ALLDONE
