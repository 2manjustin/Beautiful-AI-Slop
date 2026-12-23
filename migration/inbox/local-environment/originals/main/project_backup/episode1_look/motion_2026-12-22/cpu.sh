#!/bin/bash
# At most 4 processor-heavy jobs across all agents, 3 threads each, low priority; waits while free memory is under 5 GB.  bash cpu.sh <command...>
# Build first through cpu.sh, then render through gpu.sh. Never nest them.
B="$(cd "$(dirname "$0")" && pwd)"; export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3
for i in $(seq 1 600); do
  [ "$(df -Pk "$(dirname "$0")" | awk 'NR==2{print int($4/1048576)}')" -lt 12 ] && { [ $((i%40)) = 1 ] && echo "waiting: under 12 GB disk free"; sleep 5; continue; }
  f=$(awk '/MemFree/{print int($2/1048576)}' /proc/meminfo); [ "${f:-9}" -lt 5 ] && { sleep 3; continue; }
  for s in 1 2 3 4; do K="$B/cpu$s.lock"
    if mkdir "$K" 2>/dev/null; then trap 'rmdir "$K" 2>/dev/null' EXIT INT TERM; nice -n 10 timeout 420 "$@"; exit $?; fi
    [ -n "$(find "$K" -maxdepth 0 -mmin +8 2>/dev/null)" ] && rmdir "$K" 2>/dev/null
  done; sleep 1
done; echo "cpu slot timeout"; exit 75
