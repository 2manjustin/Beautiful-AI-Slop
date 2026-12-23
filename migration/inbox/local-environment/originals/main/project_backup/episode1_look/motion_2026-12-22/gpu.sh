#!/bin/bash
# One GPU job at a time across all agents:  bash gpu.sh <command...>     low-resolution tests go first:  GPU_TEST=1 bash gpu.sh <command...>
B=${GPU_DIR:-C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4}; L=$B/gpu.lock; T=$B/gpu_tests; mkdir -p $T; me=$T/$$.wait; got=
trap 'rm -f $me; [ -n "$got" ] && rmdir $L 2>/dev/null' EXIT; trap 'exit 143' INT TERM
for i in $(seq 1 1400); do
  [ "$(df -Pk "$(dirname "$0")" | awk 'NR==2{print int($4/1048576)}')" -lt 12 ] && { [ $((i%40)) = 1 ] && echo "waiting: under 12 GB disk free"; sleep 5; continue; }
  ok=1; if [ -n "$GPU_TEST" ]; then touch $me; elif [ -n "$(find $T -name '*.wait' -mmin -1 2>/dev/null | head -1)" ]; then ok=; fi   # finals wait while a live test is queued
  if [ -n "$ok" ] && mkdir $L 2>/dev/null; then got=1; rm -f $me; timeout 420 "$@"; exit $?; fi
  # stale lock (>8 min): its holder is dead, since every job is capped at 7 min
  [ -n "$(find $L -maxdepth 0 -mmin +8 2>/dev/null)" ] && rmdir $L 2>/dev/null
  sleep 1.5
done
echo "gpu lock timeout"; exit 75
