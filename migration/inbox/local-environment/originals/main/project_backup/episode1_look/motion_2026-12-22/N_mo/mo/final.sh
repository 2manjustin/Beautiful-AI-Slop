#!/bin/bash
# final.sh NAME FRAMES : freezes mo/NAME_ride.blend (+ its face pictures) and renders every frame 1080x1920, SPP (48) samples, on the PC -> mo/out_NAME/raw/00001.png ..
cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1; n=$1; D=mo/out_$n; mkdir -p $D/r4 $D/raw; t0=$(date +%s); SPP=${SPP:-48}
for a in $(seq 1 24 $2); do b=$((a+23)); [ $b -gt $2 ] && b=$2; bash ../gpu.sh $P clip_f1.py render mo/${n}_final.blend $D/r4 1080 $SPP $a $b 1 2>&1 | grep -E "REND|rror:"; done
echo "WALL render $(( $(date +%s)-t0 )) s"; for f in $D/r4/*.png; do ln -f $f $D/raw/0$(basename $f); done; echo "FRAMES $(ls $D/raw/*.png | wc -l) of $2"; echo RENDER-END
