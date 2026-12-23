#!/bin/bash
# film.sh RAWROOT OUT.mp4 : RAWROOT_3a/raw + RAWROOT_3b/raw -> grade, panels, check, joined 156 frames with sound
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; R=$1; J=$R.join; rm -rf $J; mkdir -p $J; n=1
for w in 3a 3b; do rm -rf ${R}_$w/fin; bash ../../cpu.sh $P -X utf8 mo/fin.py ${R}_$w/raw ${R}_$w/fin mo/c${w}_ride.track.json rush mo/p$w.json; for f in ${R}_$w/fin/full/*.png; do ln "$f" $J/$(printf %05d $n).png; n=$((n+1)); done; done
bash ../../cpu.sh ffmpeg -y -v error -framerate 24 -i $J/%05d.png -i ../../S7/ep1_clips/c3.wav -map 0:v -map 1:a -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac -b:a 256k -t 6.5 -movflags +faststart $2
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv=p=0 $2; echo FILM-END
