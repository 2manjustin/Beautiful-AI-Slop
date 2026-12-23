#!/bin/bash
# polite.sh cpu|gpu <command...> : waits until nobody else needs the machine (Episode 3 first), then goes through the shared queue
cd "$(dirname "$0")"; L=../..; k=$1; shift
for i in $(seq 1 400); do
  if [ $k = cpu ]; then n=$(ls -d $L/cpu?.lock 2>/dev/null | wc -l); [ $n -le 2 ] && exec bash $L/cpu.sh "$@"
  else [ -d $L/gpu.lock ] || [ -n "$(find $L/gpu_tests -name '*.wait' -mmin -1 2>/dev/null | head -1)" ] || exec env GPU_TEST=1 bash $L/gpu.sh "$@"; fi
  sleep 3
done; echo "polite: machine stayed busy"; exit 75
