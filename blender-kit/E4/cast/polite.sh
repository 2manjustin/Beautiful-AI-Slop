#!/bin/bash
# polite.sh cpu|gpu cmd... : starts only when Episode 3 has nothing waiting (gpu: card free and no queue; cpu: two slots free), then goes through the shared lock script
L="$(cd "$(dirname "$0")/../.." && pwd)"; k=$1; shift
for i in $(seq 1 1200); do
  if [ $k = gpu ]; then [ ! -d $L/gpu.lock ] && [ -z "$(ls $L/gpu_tests 2>/dev/null)" ] && sleep 4 && [ ! -d $L/gpu.lock ] && exec bash $L/gpu.sh "$@"
  else [ "$(ls -d $L/cpu[1-4].lock 2>/dev/null | wc -l)" -le 2 ] && exec bash $L/cpu.sh "$@"; fi; sleep 2
done; echo "never quiet"; exit 75
