#!/bin/bash
# c2.sh VERSION KEYS : build c8c -> look (c8c_VERSIONraw) -> Leo's wrists (c8c_VERSION) -> measurement -> key pictures, all on the processor
L=/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; R="D:/AI slop for claude/render_work/swarm/look4/E4_v3"; cd "/d/AI slop for claude/render_work/swarm/look4/E4_v3/m8"; export PYTHONUTF8=1; B="$R/m8/work/c8c_$1.blend"
bash $L/cpu.sh $P -u c8m.py "$B" >work/$1.log 2>&1 </dev/null; [ -f "$B" ] && bash $L/cpu.sh $P ../look4.py "$B" "$R/m8/c8c_$1raw" c8c.json >work/$1.look 2>&1 </dev/null
bash $L/cpu.sh $P wrist.py c8c_$1raw c8c_$1 "1:1" 1 >work/$1.wrist 2>&1 </dev/null; bash $L/cpu.sh $P measure.py c8c_$1 "(1,36,72)" >>work/$1.wrist 2>&1 </dev/null
[ -f c8c_$1/built.json ] && CPU=1 KEY=$2 bash $L/cpu.sh $P film8.py c8c_$1 432x768 10 >work/$1.keys 2>&1 </dev/null; echo END >>work/$1.log
