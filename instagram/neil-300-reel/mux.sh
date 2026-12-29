#!/usr/bin/env bash
# Text over picture, then the two sound versions share the same video stream.
set -euo pipefail; cd "$(dirname "$0")"
T=$("${PY:-python3}" -c "import json;print(sum(s['frames'] for s in json.load(open('plan.json'))['segments']))")
# the end screen images have no transparency, so they are a separate input joined after the talking part
mkdir -p work/end; for f in work/ov/*.png; do n=$(basename "$f" .png); [ $((10#$n)) -lt "$T" ] || mv "$f" work/end/; done
ffmpeg -v error -y -i work/base.mp4 -framerate 30 -i work/ov/%04d.png -framerate 30 -start_number "$T" -i work/end/%04d.png -filter_complex "[0:v]setpts=PTS-STARTPTS,scale=in_color_matrix=bt709:in_range=tv,format=gbrp[b];[1:v]trim=end_frame=$T,setpts=PTS-STARTPTS,format=gbrap[o];[b][o]overlay=format=gbrp,format=gbrp,setsar=1[m];[2:v]format=gbrp,setsar=1[e];[m][e]concat=n=2:v=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -profile:v high -preset medium -crf 17 -maxrate 14M -bufsize 20M -r 30 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 work/video.mp4
for v in "mix reel-final" "nomusic reel-no-music"; do set -- $v; ffmpeg -v error -y -i work/video.mp4 -i "work/$1.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "out/$2.mp4"; done
ls -la out
