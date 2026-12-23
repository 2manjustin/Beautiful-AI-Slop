#!/bin/bash
# go.sh SCRIPT NAME TAG W SPP FRAMES [step] : build mo/NAME.blend with SCRIPT, render, grade into mo/TAGg
cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1; B=mo/$2.blend; T=$3; W=$4; S=$5; N=$6; st=${7:-1}; h=$((N/2/st*st))
rm -f $B; $P $1 $B $2 2>&1 | grep -vE "HIPEW|^Info|Packed|color:|Cycles GPU|wrist px|Read blend"
[ -f $B ] || { echo "BUILD FAILED"; exit 1; }
rm -rf mo/$T mo/${T}g
for r in "1 $h" "$((h+1)) $N"; do bash ../gpu.sh $P clip_f1.py render $B mo/$T $W $S $r $st 2>&1 | grep -E "REND|rror:"; done
$P clip_f1.py grade mo/$T mo/${T}g
