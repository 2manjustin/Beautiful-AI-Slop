#!/bin/bash
# waits for the running s8_c job, then s7b_c and s8_c with the stronger tuck
cd "/d/AI slop for claude/render_work/swarm/look4/E2_v3"; until grep -q ALLDONE s8_c/build.txt; do sleep 2; done; cp s8_c/build.txt s8_c/build_1.txt; bash b7c/b7.sh s7b_c; bash b7c/b7.sh s8_c
