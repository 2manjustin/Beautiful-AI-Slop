#!/bin/bash
# pt.sh "names" [spp] [scale: 1 = 540x960 / 960x540] : build + render on the MacBook + grade
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; k=${3:-1}
$P test_places.py $1 2>&1 | grep -E "hidden|set |Error|error|line|File"
for n in ${1//,/ }; do case $n in v*) r=$((540*k))x$((960*k)); [ "$k" = half ] && r=270x480;; *) r=$((960*k))x$((540*k)); [ "$k" = half ] && r=480x270;; esac
 rm -f work/r_$n.png; bash ../still_mac.sh work/p_$n.blend work/r_$n.png ${2:-12} $r; $P -c "from grade_a import grade; grade('work/r_$n.png','work/g_$n.png')"; done
