cd "D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals"; V="D:/AI slop for claude/render_work/review3"; PY=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
date; for c in $(find . -maxdepth 2 -name check.json -newer "$V/mark" | cut -d/ -f2); do echo "== $c"; tr -d '\n ' <$c/check.json; echo
S=$(grep -o '"source": "[^"]*"' $c/release.json | sed 's/.*E2_v3\///;s/"//'); T=$S/graded; [ "$(ls ../$T 2>/dev/null | wc -l)" -gt 20 ] || T=$S/motion; [ -s "../$T/0002.png" ] || T=$(dirname $S)/motion; echo "test $T"
$PY -X utf8 "$V/rv.py" $c $T | awk '{print $1,$3,$5,$7,$11,$13}' | paste -sd'|' ; done
tail -n 4 serve.log | cut -c1-140
