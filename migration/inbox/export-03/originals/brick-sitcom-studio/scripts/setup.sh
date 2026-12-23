#!/usr/bin/env bash
# One-time setup for brick-sitcom-studio (Linux / macOS with Python 3.13 for bpy 5.x; 3.11 works with bpy 4.x).
# Creates a venv with Blender-as-a-module, local TTS, and downloads the Kokoro voice model from GitHub.
#   bash setup.sh [VENV_DIR]        default VENV_DIR=~/.cache/brick-sitcom/venv
set -euo pipefail
VENV="${1:-$HOME/.cache/brick-sitcom/venv}"
MODELS="${BRICK_MODELS:-$HOME/.cache/brick-sitcom/models}"
if command -v apt-get >/dev/null 2>&1; then
  (apt-get install -y -q ffmpeg sox espeak-ng libegl1 libgl1 >/dev/null 2>&1 || sudo apt-get install -y -q ffmpeg sox espeak-ng libegl1 libgl1) || true
elif command -v brew >/dev/null 2>&1; then
  brew install ffmpeg sox espeak-ng || true
fi
python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q bpy numpy soundfile kokoro-onnx pillow
mkdir -p "$MODELS"
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f "$MODELS/kokoro-v1.0.onnx" ] || curl -sSL -o "$MODELS/kokoro-v1.0.onnx" "$base/kokoro-v1.0.onnx"
[ -f "$MODELS/voices-v1.0.bin" ] || curl -sSL -o "$MODELS/voices-v1.0.bin" "$base/voices-v1.0.bin"
"$VENV/bin/python" -c "import bpy, kokoro_onnx; print('bpy', bpy.app.version_string, 'OK')"
echo "Python for the pipeline: $VENV/bin/python"
