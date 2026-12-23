# clip 1 final: PC renders all 132 frames (one machine for the whole shot), then grade, flicker numbers, mp4 with the approved sound untouched
cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1; B=mo/c1_final.blend; mkdir -p mo/f3
for a in $(seq 1 11 132); do b=$((a+10)); bash ../gpu.sh $P clip_f1.py render $B mo/f3 1080 32 $a $b 1 2>&1 | grep -E "REND|rror:"; done
[ $(ls mo/f3/*.png | wc -l) = 132 ] || { echo "INCOMPLETE $(ls mo/f3 | wc -l)"; exit 1; }
bash ../cpu.sh $P clip_f1.py grade mo/f3 mo/f3g; bash ../cpu.sh $P mo/flick.py mo/f3 1 132 mo/flicker_final.png
bash ../cpu.sh ffmpeg -y -v error -framerate 24 -i mo/f3g/%04d.png -i ../S7/ep1_music_sfx.wav -t 5.5 -map 0:v -map 1:a -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart mo/clip1_test.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv=p=0 mo/clip1_test.mp4; echo FINAL-END
