#!/bin/bash
# pics.sh SPP PCT names... : pictures only
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; s=$1; p=$2; shift 2; for n in "$@"; do GPU_TEST=1 bash ../../gpu.sh $P pc.py $n $s $p 2>&1 | grep "DONE\|Error"; done; echo ALLDONE
