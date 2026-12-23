#!/bin/bash
# batch.sh "clip:frames ..." : several tests one after the other (frames empty = whole clip) -> work/batch.txt
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; : > work/batch.txt
for q in $1; do c=${q%%:*}; f=${q#*:}; [ "$f" = "$q" ] && $P test.py $c >> work/batch.txt 2>&1 || $P test.py $c "$f" >> work/batch.txt 2>&1; done; echo ALLDONE >> work/batch.txt
