#!/bin/bash
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1; w=$1; N=76; [ $w = 3b ] && N=80; D=mo/low_$w; rm -rf $D; mkdir -p $D
for k in 1 2 3; do GPU_TEST=1 bash ../../gpu.sh $P clip_f1.py render mo/c${w}_ride.blend $D/raw 540 12 1 $N 1 > mo/l$w.log 2>&1; [ "$(ls $D/raw 2>/dev/null | wc -l)" = $N ] && break; done; echo "LOW-END $w $(ls $D/raw | wc -l)" > mo/r$w.log
