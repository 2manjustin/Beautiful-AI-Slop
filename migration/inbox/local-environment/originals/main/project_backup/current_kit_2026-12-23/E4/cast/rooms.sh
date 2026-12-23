#!/bin/bash
# rooms.sh views... : room scenes, build then picture then skin
cd "$(dirname "$0")"; P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; for v in "$@"; do bash polite.sh cpu $P stage2.py $v 2>&1 | grep "hold\|check\|Error\|line \|saved\|mark" | cut -c1-300; done; bash pics.sh ${SPP:-40} 60 "$@"; $P skin2.py "$@"; echo ROOMSDONE
