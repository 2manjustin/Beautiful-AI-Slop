cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
bash ../cpu.sh $P clip1_final.py mo/c1.blend 2>&1 | grep -v "HIPEW\|^Info\|Warn" | cut -c1-230 | tail -12
bash ../cpu.sh $P mo/pierce.py mo/c1.blend 1 132 3 2>&1 | grep "^f \|done\|rror:" | cut -c1-120
echo "== flicker, 110 frames, previous figure, raw"; bash ../cpu.sh $P mo/flick.py mo/f2 1 110 mo/look.png; echo PREP-END
