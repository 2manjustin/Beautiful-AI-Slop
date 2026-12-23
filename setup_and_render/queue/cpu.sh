#!/bin/bash
export TMP="D:\AI slop for claude\render_work\tmp" TEMP="D:\AI slop for claude\render_work\tmp"   # user: nothing new on C
# At most 4 processor-heavy jobs across all agents, 3 threads each, low priority; waits while free memory is under 5 GB.  bash cpu.sh <command...>
# Ep 2 sent (21:36): every job uses slots 1 to 4 again
# Build first through cpu.sh, then render through gpu.sh. Never nest them.
B="$(cd "$(dirname "$0")" && pwd)"; export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3; W=$B/cpu_ep2; mkdir -p "$W"; me=$W/$$.wait; K=
later=; S="1 2 3 4"
trap 'rm -f "$me"; [ -n "$K" ] && rmdir "$K" 2>/dev/null' EXIT; trap 'exit 143' INT TERM
for i in $(seq 1 900); do
  [ -z "$later" ] && touch "$me"
  [ "$(df -Pk /d | awk 'NR==2{print int($4/1048576)}')" -lt 12 ] && { [ $((i%40)) = 1 ] && echo "waiting: under 12 GB disk free"; sleep 5; continue; }
  f=$(awk '/MemFree/{print int($2/1048576)}' /proc/meminfo); [ "${f:-9}" -lt 5 ] && { sleep 3; continue; }
  if [ -n "$later" ] && [ -n "$(find "$W" -name '*.wait' -mmin -1 2>/dev/null | head -1)" ]; then sleep 2; continue; fi
  for s in $S; do k="$B/cpu$s.lock"
    if mkdir "$k" 2>/dev/null; then K=$k; rm -f "$me"; nice -n 10 timeout 420 "$@"; exit $?; fi
    [ -n "$(find "$k" -maxdepth 0 -mmin +8 2>/dev/null)" ] && rmdir "$k" 2>/dev/null
  done; sleep 1
done; echo "cpu slot timeout"; exit 75
