#!/bin/bash
# build.sh "views" spp WxH : builds one after the other, then renders them in one GPU turn
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export PYTHONUTF8=1; q=
for v in $1; do rm -f work/t_$v.blend; bash polite.sh cpu $P stage.py $v > work/x_$v.log 2>&1 </dev/null; echo "exit $?" >> work/x_$v.log; [ -f work/t_$v.blend ] && { echo "built $v $(date +%T) $(grep -a hidden work/x_$v.log | cut -c1-160)"; q=$q,$v; } || echo "FAILED $v: $(grep -aE 'Error|line [0-9]+' work/x_$v.log | sed 's/.*look4//' | tail -4 | tr '\n' ' ')"; done
[ -n "$q" ] && bash polite.sh gpu $P still.py $2 $3 ${q#,} </dev/null 2>&1 | grep -aE "STILL|Error|lock|busy"; echo ALLDONE
