#!/bin/bash
# Full-HD motion render queue. One director call per shot; skips shots marked done.
R=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm
PY=C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
cd $R/D/skill/scripts
export BRICK_GPU=1 BRICK_RES=1920x1080
run() { # EP SHOT SAMPLES [EP2_SET]
  local ep=$1 shot=$2 spp=$3 set=$4 F=$R/final/$1
  local tag=$(printf "s%02d" $shot)
  [ -f $F/$tag.done ] && { echo "skip $ep $tag"; return; }
  echo "$(date +%T) start $ep $tag spp=$spp set=$set"
  EP2_SET=$set BRICK_SAMPLES=$spp $PY director.py ../episodes/vid_$ep.json $F --shots $shot > $F/$tag.log 2>&1
  local rc=$?
  if [ $rc -eq 0 ] && grep -q "^DONE" $F/$tag.log; then touch $F/$tag.done; echo "$(date +%T) done $ep $tag $(ls $F/shots/$tag | wc -l) frames"
  else echo "$(date +%T) FAIL $ep $tag rc=$rc"; fi
}
for s in 1 2 3 4; do run EP4 $s 24; done
for s in 1 2 3 4 5; do run EP5 $s 24; done
for s in 1 2 3 4 8 9 10; do run EP2 $s 24; done
for s in 5 6 7; do run EP2 $s 24 classroom; done
for s in 1 10; do run EP3 $s 48; done
for s in 2 3 4 5 6 7 8 9 11 12; do run EP3 $s 24; done
echo ALLDONE
