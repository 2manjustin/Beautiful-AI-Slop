#!/bin/bash
# still.sh TAG EP:SHOT ...  -> retry/out/TAG/EP/stills  (private engine copy, stills only)
B=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm
T=$1; shift; cd $B/final_B/retry/skill/scripts
for js in "$@"; do e=${js%:*}; s=${js#*:}; O=$B/final_B/retry/out/$T/$e; mkdir -p $O
 [ -f $O/timing.json ] || cp $B/final/$e/timing.json $O/ 2>/dev/null || cp $B/$e/timing.json $O/
 BRICK_GPU=1 C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe director.py ../episodes/vid_$e.json $O --stills --shots $s > $O/log_$s.txt 2>&1; echo "$e $s rc=$?"; done
