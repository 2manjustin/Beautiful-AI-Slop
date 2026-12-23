#!/bin/bash
# r.sh W SPP shots... -> renders to w/<shot>.png through the shared gpu lock, then builds compare
cd "$(dirname "$0")"; PY=C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1; W=$1; S=$2; shift 2
for s in "$@"; do bash ../gpu.sh $PY skill/scripts/lookdev.py w/$s.png $s $W $S > w/$s.log 2>&1 || tail -5 w/$s.log; grep -E "REACH|Error|Time:" w/$s.log | tail -6; done
$PY cmp.py; $PY chars.py

cp w/F1.png w/F2.png w/F3.png .; $PY ../crops.py . crops.jpg
