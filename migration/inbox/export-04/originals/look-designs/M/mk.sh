#!/bin/bash
# mk.sh TAG : render w/mo/f1.blend in GPU slices into w/mo/TAG, grade into w/mo/TAG_fin, add the original audio -> test.mp4
# (run `clip.py prep w/mo/f1.blend` first; use a new TAG for every new version, finished frames are skipped)
cd "$(dirname "$0")"; PY=C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1 BRICK_SLICE=160; D=w/mo/${1:?tag}; mkdir -p $D
for i in 1 2 3 4 5 6; do [ $(ls $D/????.png 2>/dev/null | wc -l) -ge 120 ] && break; bash ../gpu.sh $PY skill/scripts/clip.py render w/mo/f1.blend $D 960 24 2>&1 | grep -E "RENDERED|Error"; sleep 4; done
$PY skill/scripts/clip.py finish $D ${D}_fin
ffmpeg -v error -y -framerate 24 -i ${D}_fin/%04d.png -ss 196.3 -t 5 -i ../../../ref2/sample.mp4 -map 0:v -map 1:a -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -t 5 test.mp4
