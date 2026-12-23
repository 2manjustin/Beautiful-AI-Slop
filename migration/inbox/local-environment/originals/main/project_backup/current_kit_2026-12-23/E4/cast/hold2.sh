#!/bin/bash
# hold2.sh test-script kind... : build through the cpu lock, then low-res pictures through the shared gpu queue as tests
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; T=$1; shift
for n in "$@"; do bash polite.sh cpu $P $T $n > out/b_$n.log 2>&1; grep "check\|hold\|^{\|Error\|CHECK\|MEAS" out/b_$n.log; done
for n in "$@"; do [ -f blend/$n.blend ] && GPU_TEST=1 bash ../../gpu.sh $P pc.py $n ${SPP:-32} ${PCT:-100} 2>&1 | grep "DONE\|Error"; done; echo ALLDONE
