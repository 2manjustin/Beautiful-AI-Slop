cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
bash ../cpu.sh $P clip1_final.py mo/c1.blend 2>&1 | grep "rror\|too short\|drivers\|SOUNDS\|px/frame" | cut -c1-190; bash ../cpu.sh $P mo/pierce.py mo/c1.blend 1 132 6 2>&1 | grep "^f \|rror:"; bash ../cpu.sh $P ride_ep1.py mo/c1.blend mo/c1_ride.blend 1 2>&1 | grep "MOVE\|SAVED\|rror:" | cut -c1-400
bash mo/low.sh c1 day 132 0 5.5 mo/panels_c1.json
