export BRICK_GPU=1; bash ../../look4/gpu.sh C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe frames.py "$@" 2>&1 | grep -E "^F[123] |^char|build|smile|Error|error|line "
