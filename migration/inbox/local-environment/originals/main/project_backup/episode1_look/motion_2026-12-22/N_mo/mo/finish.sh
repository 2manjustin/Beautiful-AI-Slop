#!/bin/bash
# finish.sh NAME MOOD FRAMES PANELS SOUND.wav : grade + S3 hard check + flicker + mp4 for review
cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; n=$1; D=mo/out_$n; rm -rf $D/fin
bash ../cpu.sh $P mo/fin.py $D/raw $D/fin mo/${n}_final.track.json $2 $4; f0=$(ls $D/fin/full/*.png | head -1 | xargs basename | sed 's/\.png//;s/^0*//')
bash ../cpu.sh ffmpeg -y -v error -framerate 24 -start_number ${f0:-0} -i $D/fin/full/%05d.png -i $5 -map 0:v -map 1:a -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -frames:v $3 -movflags +faststart $D/$n.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv=p=0 $D/$n.mp4; bash ../cpu.sh $P mo/flickm.py $D/raw; echo FINISH-END
