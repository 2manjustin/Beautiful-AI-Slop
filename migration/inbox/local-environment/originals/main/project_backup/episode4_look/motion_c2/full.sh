#!/bin/bash
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export PYTHONUTF8=1
bash go1.sh "[*range(13,61),*range(145,169)]" > work/go7.txt 2>&1; [ -f work/built.json ] || exit 1
$P final.py probe Mac "[7,122,160]" > work/pm.txt 2>&1; $P final.py probe PC "[7,122,160]" > work/pp.txt 2>&1; $P final.py match > work/pmatch.txt 2>&1; bash ../../../cpu.sh $P skin.py "[7,122,160]" > work/skin.log 2>&1
for a in "7 540 700 1080 1300" "122 300 780 840 1380" "160 280 780 820 1380"; do bash ../../../gpu.sh $P noise.py $a 2>&1 | grep -aE "NOISE|Error|lock"; done > work/noise.txt
$P levels.py > work/levels.txt 2>&1; echo FULLDONE > work/full.txt
