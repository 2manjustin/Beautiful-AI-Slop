#!/bin/bash
# mac_clip.sh NAME FRAMES : one whole clip on the MacBook (mo/NAME_final.blend, 1080x1920, 48 samples) -> mo/out_NAME/raw_mac/00001.png ..
cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; n=$1; D=mo/out_$n; mkdir -p $D/raw_mac $D/mf; rm -f $D/mf/tmp.blend; t0=$(date +%s)
$P mac_frames.py mo/${n}_final.blend $D/mf $2 > $D/mf.log 2>&1 & 
for f in $(seq 1 $2); do o=$D/raw_mac/$(printf %05d $f).png; b=$D/mf/f$(printf %05d $f).blend; [ -s $o ] && continue
  for i in $(seq 300); do [ -f $b ] && break; sleep 1; done
  while ps -ef | grep "still_mac.sh" | grep -v "grep\|gp8\|out_'$n'" >/dev/null; do sleep 3; done      # jobs of others go first (gp8 = an old hanging process of somebody else)
  for k in 1 2 3; do bash ../still_mac.sh $b $o 48 1080x1920; r=$?; [ -s $o ] && break; echo "frame $f try $k exit $r"; [ $r -eq 3 ] && sleep 30; done; rm -f $b; done
echo "FRAMES $(ls $D/raw_mac/*.png | wc -l) of $2 in $(( $(date +%s)-t0 )) s"; echo MACCLIP-END
