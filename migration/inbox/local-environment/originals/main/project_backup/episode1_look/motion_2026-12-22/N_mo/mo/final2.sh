#!/bin/bash
# final2.sh NAME FRAMES : like final.sh, but resumes (skips finished chunks) and pauses between chunks so short tests of others get the card
cd "$(dirname "$0")/.."; SPP=${SPP:-48}; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1; n=$1; D=mo/out_$n; mkdir -p $D/r4 $D/raw; t0=$(date +%s)
for a in $(seq 1 24 $2); do b=$((a+23)); [ $b -gt $2 ] && b=$2; k=0; for f in $(seq $a $b); do [ -s $D/r4/$(printf %04d $f).png ] && k=$((k+1)); done; [ $k -eq $((b-a+1)) ] && continue; bash ../gpu.sh $P clip_f1.py render mo/${n}_final.blend $D/r4 1080 $SPP $a $b 1 2>&1 | grep -E "REND|rror:"; sleep 12; done
echo "WALL render $(( $(date +%s)-t0 )) s"; for f in $D/r4/*.png; do ln -f $f $D/raw/0$(basename $f); done; echo "FRAMES $(ls $D/raw/*.png | wc -l) of $2"; echo RENDER-END
