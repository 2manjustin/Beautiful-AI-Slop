#!/bin/bash
# one round: finals 960x540 into E/, crops, side by side, zooms
cd "$(dirname "$0")"; P=C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1 RES=960x540 SPP=${SPP:-32}
bash ../gpu.sh $P shots.py ${1:-F1,F2,F3} final 2>&1 | grep -E "Error|line [0-9]|short|wrist|render [0-9]"
for f in F1 F2 F3; do cp $f.png work/${f}_d.png; done; $P big.py; $P ../crops.py . crops.jpg; $P compare.py; $P zoom.py
