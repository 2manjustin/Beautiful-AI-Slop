#!/bin/bash
# Wait for the running queue to print a new ALLDONE, then re-run it (renders only shots without .done: the EP4 s02 / EP5 s05 redos).
R=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm
base=$1
while [ "$(grep -c ALLDONE $R/final/queue.log)" -le "$base" ]; do sleep 60; done
echo "$(date +%T) chain: starting redo pass" >> $R/final/queue.log
bash $R/final/queue.sh >> $R/final/queue.log 2>&1
echo "$(date +%T) chain: redo pass finished" >> $R/final/queue.log
