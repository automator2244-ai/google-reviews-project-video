#!/usr/bin/env bash
# Builds the whole reel. usage: ./build.sh ME.mp4 NEIL.mp4 face_landmarker.task
# Needs ffmpeg, node with playwright, and python (PY=...) with numpy scipy opencv-python-headless soundfile mediapipe.
set -euo pipefail
ME="$(realpath "$1")"; NL="$(realpath "$2")"; TASK="$(realpath "$3")"; cd "$(dirname "$0")"; PY="${PY:-python3}"; mkdir -p work out
[ -f work/face_me.npy ] || "$PY" face.py "$ME" 0 5.2 work/face_me.npy "$TASK"
[ -f work/quad.npz ] || "$PY" track.py "$NL"
rm -rf work/ov work/end; node overlay.js & A=$!; node end.js & E=$!; "$PY" picture.py "$ME" "$NL" & B=$!; "$PY" sound.py "$ME" "$NL" & C=$!; wait $A; wait $E; wait $B; wait $C
./mux.sh
ONLY=42 "$PY" picture.py "$ME" "$NL"; node cover.js work/f0042.png out/cover.jpg
