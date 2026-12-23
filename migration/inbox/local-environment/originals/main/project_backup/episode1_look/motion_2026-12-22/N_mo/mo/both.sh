cd "$(dirname "$0")/.."; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
for t in "greet 168" "handover 192"; do set -- $t; bash mo/go.sh move_tests.py $1 ${1}1 640 8 $2 ${ST:-8}; $P mo/view.py mo/${1}1g mo/$1.jpg 4 480 1:$(($2+1)):8; done
