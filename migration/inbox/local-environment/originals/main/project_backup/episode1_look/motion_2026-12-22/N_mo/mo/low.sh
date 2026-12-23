#!/bin/bash
# low.sh NAME MOOD FRAMES START_S LEN_S PANELS.json : quick 540x960 pass of every frame with grade, panel and approved sound -> mo/low_NAME.mp4 + mo/look.jpg
cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1; n=$1; D=mo/low_$n; rm -rf $D; mkdir -p $D
GPU_TEST=1 bash ../gpu.sh $P clip_f1.py render mo/${n}_ride.blend $D/raw 540 12 1 $3 1 2>&1 | grep -E "REND|rror:"
bash ../cpu.sh $P mo/fin.py $D/raw $D/fin mo/${n}_ride.track.json $2 $6
f0=$(ls $D/fin/full/*.png | head -1 | xargs basename | sed 's/\.png//;s/^0*//'); bash ../cpu.sh ffmpeg -y -v error -framerate 24 -start_number ${f0:-0} -i $D/fin/full/%05d.png -ss $4 -i ../S7/ep1_music_sfx.wav -t $5 -map 0:v -map 1:a -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart mo/low_$n.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv=p=0 mo/low_$n.mp4; $P mo/sheet12.py $D/fin/full mo/look.jpg; echo LOW-END
