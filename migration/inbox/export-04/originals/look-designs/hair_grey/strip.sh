#!/bin/bash
cd "$(dirname "$0")"; export BRICK_GPU=1; PY=C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
while read n sh b; do bash ../gpu.sh $PY shot.py $sh $b work/s_$n.png 32 > work/s_$n.log 2>&1 || tail -4 work/s_$n.log; done < strip.txt; $PY strip.py
