#!/bin/bash
# Episode 2 only, from the frozen engine copy (engine_v3). Resumable: skips shots with a .done marker.
R=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm
PY=C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
cd $R/engine_v3/scripts || exit 1
export BRICK_GPU=1 BRICK_RES=1920x1080
F=$R/final/EP2
run() { # SHOT SAMPLES [EP2_SET]
  local tag=$(printf "s%02d" $1)
  [ -f $F/$tag.done ] && { echo "skip EP2 $tag"; return; }
  echo "$(date +%T) start EP2 $tag spp=$2 set=$3 engine=v3"
  EP2_SET=$3 BRICK_SAMPLES=$2 $PY director.py ../episodes/vid_EP2.json $F --shots $1 > $F/$tag.log 2>&1
  local rc=$?
  if [ $rc -eq 0 ] && grep -q "^DONE" $F/$tag.log; then touch $F/$tag.done; echo "$(date +%T) done EP2 $tag $(ls $F/shots/$tag | wc -l) frames"
  else echo "$(date +%T) FAIL EP2 $tag rc=$rc"; fi
}
for s in 6 5 7; do run $s 24 classroom; done
for s in 1 2 4 3 8 9 10; do run $s 24; done
echo EP2_ALLDONE
