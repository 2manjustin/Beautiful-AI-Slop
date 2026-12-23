#!/bin/bash
# go.sh "clips" : build (one cpu.sh slot, Episode 1 first), render the small test on the Mac, video + sheet -> work/<clip>.mp4 / .jpg
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; : > work/go.txt
for c in $1; do for i in $(seq 1 400); do [ "$(ls -d ../../cpu*.lock 2>/dev/null | wc -l)" -lt 3 ] && break; sleep 3; done
echo "== $c" >> work/go.txt; rm -f work/$c/built.json; bash ../../cpu.sh $P -X utf8 ep2_motion.py $c > work/$c.log 2>&1; grep -aE "BUILT|SOUNDS|RIDE|Error|line [0-9]|too short|jolt" work/$c.log | cut -c1-260 >> work/go.txt
[ -f work/$c/built.json ] && [ -z "$NOR" ] && $P test.py $c 2>&1 | tail -3 >> work/go.txt; done; echo ALLDONE >> work/go.txt
