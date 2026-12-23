#!/bin/bash
# Claude B's half of the full-HD render. Resumable: skips shots with a .done marker.
# usage: bash render_B.sh ep3        (Episode 3, 12 shots - ready now)
#        bash render_B.sh ep1        (Episode 1 rebuild of Higgsfield segs 1-9 - only after the user approves swarm/EP1 stills)
R=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm
PY=C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
cd $R/D/skill/scripts
export BRICK_GPU=1 BRICK_RES=1920x1080
run() { # EP SHOT SAMPLES [extra env assignments...]
  local ep=$1 shot=$2 spp=$3; shift 3
  local F=$R/final_B/$ep tag=$(printf "s%02d" $shot)
  [ -f $F/$tag.done ] && { echo "skip $ep $tag"; return; }
  echo "$(date +%T) start $ep $tag spp=$spp $*"
  env "$@" BRICK_SAMPLES=$spp $PY director.py ../episodes/vid_$ep.json $F --shots $shot > $F/$tag.log 2>&1
  if [ $? -eq 0 ] && grep -q "^DONE" $F/$tag.log; then touch $F/$tag.done; echo "$(date +%T) done $ep $tag $(ls $F/shots/$tag | wc -l) frames"
  else echo "$(date +%T) FAIL $ep $tag (see $F/$tag.log)"; fi
}
case "$1" in
  ep3)
    for s in 1 10; do run EP3 $s 48; done          # bright laptop screens need 48 spp
    for s in 2 3 4 5 6 7 8 9 11 12; do run EP3 $s 24; done ;;
  ep1)
    [ -f $R/final_B/EP1/timing.json ] || { echo "copy swarm/EP1 timing.json to final_B/EP1 first (see HANDOFF)"; exit 1; }
    N=$(python -c "import json;print(len(json.load(open('$R/D/skill/episodes/vid_EP1.json'))['shots']))")
    for s in $(seq 1 $N); do run EP1 $s 24; done ;;
  *) echo "usage: bash render_B.sh ep3|ep1"; exit 1 ;;
esac
echo ALLDONE $1
