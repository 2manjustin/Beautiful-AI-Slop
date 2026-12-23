#!/bin/bash
cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1; rm -rf mo/part_c2
for r in "80 100" "180 202" "218 218"; do GPU_TEST=1 bash ../gpu.sh $P clip_f1.py render mo/c2_ride.blend mo/part_c2/raw 540 12 $r 1 2>&1 | grep "REND\|rror:"; done; echo PART-END
