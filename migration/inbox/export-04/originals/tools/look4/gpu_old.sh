#!/bin/bash
# One GPU job at a time across all agents:  bash gpu.sh <command...>
L=C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/gpu.lock
for i in $(seq 1 400); do
  if mkdir $L 2>/dev/null; then trap 'rmdir $L 2>/dev/null' EXIT INT TERM; timeout 420 "$@"; exit $?; fi
  # stale lock (>8 min): its holder is dead, since every job is capped at 7 min
  [ -n "$(find $L -maxdepth 0 -mmin +8 2>/dev/null)" ] && rmdir $L 2>/dev/null
  sleep 1.5
done
echo "gpu lock timeout"; exit 75
