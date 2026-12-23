#!/bin/bash
# final.sh : 3a and 3b, frozen scenes, 1080x1920, 48 samples (moving camera), 24-frame pieces
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1
for w in ${1:-3b 3a}; do N=76; [ $w = 3b ] && N=80; D=mo/fin_$w; mkdir -p $D/raw
 for k in 1 2 3; do for a in $(seq 1 24 $N); do b=$((a+23)); [ $b -gt $N ] && b=$N; m=0; for f in $(seq $a $b); do [ -s $D/raw/$(printf %04d $f).png ] || m=1; done; [ $m = 1 ] && bash ../../gpu.sh $P clip_f1.py render mo/c${w}_final.blend $D/raw 1080 48 $a $b 1 2>&1 | grep -E "REND|rror:|timeout"; done; done; echo "FINAL $w $(ls $D/raw/[0-9][0-9][0-9][0-9].png | wc -l) of $N"; done; echo FINAL-END
