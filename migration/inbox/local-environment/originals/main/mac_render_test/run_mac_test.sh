#!/bin/bash
# MacBook speed + quality test:  bash run_mac_test.sh
cd "$(dirname "$0")" || exit 1
B="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
[ -x "$B" ] || { echo "Blender was not found in Applications. Install Blender 5.3.1 first."; exit 1; }
"$B" --version | head -1
caffeinate -i "$B" -b --factory-startup -P test.py 2>&1 | grep -E "KIT|Error|line [0-9]"
