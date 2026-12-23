#!/bin/bash
# run.sh script [spp] [res]: build on the PC, render on the Mac, grade
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; $P $1.py > work/$1.log 2>&1 || { tail -15 work/$1.log; exit 1; }; tail -40 work/$1.log
bash ../still_mac.sh blend/$1.blend work/$1_r.png ${2:-48} ${3:-1080x1920} && $P -c "from grade_a import grade; grade('work/$1_r.png','work/$1.png')"
