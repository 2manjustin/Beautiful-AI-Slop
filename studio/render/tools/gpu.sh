#!/bin/bash
export TMP="D:\AI slop for claude\render_work\tmp" TEMP="D:\AI slop for claude\render_work\tmp"   # user: nothing new on C
# One GPU job at a time across all agents:  bash gpu.sh <command...>     low-resolution tests go first:  GPU_TEST=1 bash gpu.sh <command...>
B=${GPU_DIR:-C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4}; L=$B/gpu.lock; T=$B/gpu_tests; mkdir -p $T; me=$T/$$.wait; got=
trap 'rm -f $me; [ -n "$got" ] && rmdir $L 2>/dev/null' EXIT; trap 'exit 143' INT TERM
# Ep 2 rendered (21:30): no more late rule, Ep 3 and 4 tests use both lanes like before
late=   # 23 Dec 00:37: Episode 3 finished, Episode 4 tests use both lanes without waiting (old rule in tools/gpu.sh.before_ep3_done)
voice=; echo "$* $PWD" | grep -qE "scream|_mad|mad_|clone[0-9]*\.py|design[0-9]*\.py|tts" && voice=1   # 23:25: voice jobs only lane 1, so they alternate with the finals
for i in $(seq 1 6000); do
  [ "$(df -Pk /d | awk 'NR==2{print int($4/1048576)}')" -lt 12 ] && { [ $((i%40)) = 1 ] && echo "waiting: under 12 GB disk free"; sleep 5; continue; }
  if [ -n "$late" ]; then
    [ -n "$(find $T -name '*.wait' -mmin -1 2>/dev/null | head -1)$(find $B/gpu_late/last -mmin -6 2>/dev/null)" ] && { sleep 3; continue; }
  fi
  ok=1; [ -n "$late" ] && ok=; if [ -n "$GPU_TEST" ]; then touch $me; elif [ -n "$(find $T -name '*.wait' -mmin -1 2>/dev/null | head -1)" ]; then ok=; fi   # finals wait while a live test is queued
  if [ -n "$ok" ] && mkdir $L 2>/dev/null; then got=1; rm -f $me; timeout 420 "$@"; exit $?; fi
  # second lane, low-res tests only: when the card has 4 GB free and the PC 6 GB (18:40)
  if [ -n "$GPU_TEST" ] && [ -z "$voice" -o -n "$late" ] && [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | tr -d '\r')" -gt 4000 ] && [ "$(awk '/MemFree/{print int($2/1048576)}' /proc/meminfo)" -ge 6 ]; then
    [ -n "$(find $B/gpu2.lock -maxdepth 0 -mmin +8 2>/dev/null)" ] && rmdir $B/gpu2.lock 2>/dev/null
    if mkdir $B/gpu2.lock 2>/dev/null; then [ -n "$late" ] && touch $B/gpu_late/last; L=$B/gpu2.lock; got=1; rm -f $me; timeout 420 "$@"; exit $?; fi
  fi
  # stale lock (>8 min): its holder is dead, since every job is capped at 7 min
  [ -n "$(find $L -maxdepth 0 -mmin +8 2>/dev/null)" ] && rmdir $L 2>/dev/null
  sleep 1.5
done
echo "gpu lock timeout"; exit 75
