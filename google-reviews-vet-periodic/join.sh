#!/usr/bin/env bash
# Joins the animation and the end card into out/final-vet-periodic.mp4, both at SPEED (Bnaya asked for 1.08 on 18.11).
# Both parts are rendered at 30/SPEED fps (250/9 for 1.08), so the speed-up lands on exactly 30 fps
# without dropping frames (dropping ~2 frames a second looked like the video kept getting stuck, 17.12).
# The animation's music fades out before the card. Pitch stays natural (atempo). A keyframe every 2 seconds.
set -euo pipefail
cd "$(dirname "$0")"
SPEED=${SPEED:-1.08}
A=out/google-reviews-vet-periodic-full.mp4 B=out/outro.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$A")
FADE=$(awk "BEGIN{print $D - 0.7}")
ffmpeg -hide_banner -loglevel error -y -i "$A" -i "$B" -filter_complex \
  "[0:v]format=yuv420p,setsar=1[v0];[1:v]format=yuv420p,setsar=1[v1];
   [0:a]aformat=sample_fmts=fltp:channel_layouts=stereo,aresample=48000,afade=t=out:st=$FADE:d=0.7[a0];
   [1:a]aformat=sample_fmts=fltp:channel_layouts=stereo,aresample=48000[a1];
   [v0][a0][v1][a1]concat=n=2:v=1:a=1[cv][ca];[cv]setpts=PTS/$SPEED,fps=30[v];[ca]atempo=$SPEED[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p -g 60 -keyint_min 60 \
  -c:a aac -b:a 192k -movflags +faststart out/final-vet-periodic.mp4
echo "out/final-vet-periodic.mp4: $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/final-vet-periodic.mp4) seconds"
