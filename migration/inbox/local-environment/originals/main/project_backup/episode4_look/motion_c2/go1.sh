#!/bin/bash
# go1.sh ["frames"] : build, look at frames
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export PYTHONUTF8=1; rm -f work/built.json
bash ../../../cpu.sh $P c2.py > work/build.log 2>&1 </dev/null; grep -aE "^(M |BUILT|THUMB|HIDDEN|RING|LANE|FACES|BAKE)|Error|line [0-9]" work/build.log | cut -c1-700
[ -f work/built.json ] && $P test.py ${1:+"$1"} 2>&1 | tail -4; echo ALLDONE
