#!/bin/bash
# one command: bash rebuild_ep1.sh [voices folder]   voices + music + effects -> ep1_full_mix.wav, ep1_clips/, then listens for the bleeped word
cd "$(dirname "$0")" || exit 1; export PYTHONIOENCODING=utf8
/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe ep1.py "$@" || exit 1
/c/Users/justi/AppData/Local/Programs/Python/Python313/python.exe check_words.py "$@"
