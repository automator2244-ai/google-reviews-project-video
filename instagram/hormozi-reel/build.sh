#!/usr/bin/env bash
# Builds the whole reel. usage: ./build.sh /path/to/1000585600.mp4
# Needs ffmpeg, node with playwright, and python with numpy, scipy, opencv-python-headless, soundfile (PY=/path/to/python to choose one).
set -euo pipefail
SRC="$(realpath "$1")"; cd "$(dirname "$0")"; PY="${PY:-python3}"; mkdir -p work out
if [ "${ONLY_MUX:-}" != 1 ]; then node overlay.js; "$PY" picture.py "$SRC"; "$PY" sound.py "$SRC"; fi
# level 4.0 and about 6 Mbps: heavier files (level 5.0, 11 Mbps) got stuck in the phone player
mux() { ffmpeg -v error -y -i work/picture.mp4 -i "work/$1.wav" -map 0:v -map 1:a -c:v libx264 -profile:v high -level 4.0 -refs 3 -preset slow -crf 20 -maxrate 6M -bufsize 9M -pix_fmt yuv420p -r 30 -g 60 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "out/$2.mp4"; }
mux mix reel-final & mux nomusic reel-no-music & wait
ffmpeg -v error -y -ss 1.43 -i "$SRC" -frames:v 1 -vf "crop=608:1080:112:150,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5" work/cover.png
node cover.js work/cover.png out/cover.jpg
ls -la out
