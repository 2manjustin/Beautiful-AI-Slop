#!/bin/bash
# b.sh 3a|3b : build + S3's camera ride + low-resolution pass
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1; w=$1; N=76; [ $w = 3b ] && N=80
bash ../../cpu.sh $P -X utf8 clip3.py $w mo/c$w.blend > mo/b$w.log 2>&1 || { echo BUILD-FAIL; exit 1; }
bash ../../cpu.sh $P -X utf8 ride_ep1.py mo/c$w.blend mo/c${w}_ride.blend $w >> mo/b$w.log 2>&1 || { echo RIDE-FAIL; exit 1; }
D=mo/low_$w; rm -rf $D; mkdir -p $D; bash ../../gpu.sh $P clip_f1.py render mo/c${w}_ride.blend $D/raw 540 12 1 $N 1 >> mo/b$w.log 2>&1; echo "LOW-END $w $(ls $D/raw | wc -l)"
