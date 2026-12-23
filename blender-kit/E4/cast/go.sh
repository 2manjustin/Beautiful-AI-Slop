#!/bin/bash
cd "/tmp/claude/s/005653541762/scratchpad/swarm/look4/E4/cast"; bash polite.sh cpu /c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe test.py $1 > out/b_$1.log 2>&1; grep -q "^saved" out/b_$1.log || { echo BUILD FAILED; tail -15 out/b_$1.log; exit 1; }
grep "hold\|gap\|depth\|check" out/b_$1.log; bash polite.sh gpu /c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe pc.py $1 ${2:-40} 2>&1 | grep "DONE\|Error\|timeout"
