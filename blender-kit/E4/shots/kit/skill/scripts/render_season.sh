#!/usr/bin/env bash
# Usage: render_season.sh SKILL_DIR OUT_ROOT PYTHON ep01 ep02 ...
# Renders + assembles each episode in order. Log: OUT_ROOT/epNN/render.log ; finished: OUT_ROOT/epNN/epNN.mp4
set -u
S="$1"; OUT="$2"; PY="$3"; shift 3
for e in "$@"; do
  O="$OUT/$e"; mkdir -p "$O"
  [ -f "$O/timing.json" ] || "$PY" "$S/scripts/voices.py" "$S/episodes/$e.json" "$O" >> "$O/render.log" 2>&1
  rm -rf "$O/shots"
  (cd /tmp && "$PY" "$S/scripts/director.py" "$S/episodes/$e.json" "$O" >> "$O/render.log" 2>&1) || { echo "RENDER FAILED $e" >> "$O/render.log"; continue; }
  (cd /tmp && "$PY" "$S/scripts/assemble.py" "$S/episodes/$e.json" "$O" >> "$O/render.log" 2>&1) || echo "ASSEMBLE FAILED $e" >> "$O/render.log"
done
echo ALL_DONE > "$OUT/season.done"
