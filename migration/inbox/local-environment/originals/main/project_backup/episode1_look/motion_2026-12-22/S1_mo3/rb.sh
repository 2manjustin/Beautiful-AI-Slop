#!/bin/bash
# rb.sh 3a|3b : rebuild + ride, swapped in at once
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; w=$1; L=mo/b$w.build.log
bash ../../cpu.sh $P -X utf8 clip3.py $w mo/c$w.blend > $L 2>&1 && bash ../../cpu.sh $P -X utf8 ride_ep1.py mo/c$w.blend mo/n${w}_ride.blend $w >> $L 2>&1 && mv mo/n${w}_ride.blend mo/c${w}_ride.blend && mv mo/n${w}_ride.track.json mo/c${w}_ride.track.json; echo RB-END >> $L
