#!/usr/bin/env bash
# Joins the three parts into out/final-dentist.mp4: animation (real speed), Bnaya with captions, end card.
# One continuous music track under the whole film: up in the animation and the end card, down while he talks.
# Usage: MUSIC=/path/to/Advertime.mp3 ./build.sh   (https://archive.org/details/freepd, upbeat/Advertime.mp3)
set -euo pipefail
cd "$(dirname "$0")"
: "${MUSIC:?path to Advertime.mp3}"
A=out/animation.mp4 B=out/personal-captions.mp4 C=out/outro.mp4 X=0.25
d(){ ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$1"; }
read -r O1 O2 T < <(awk -v a="$(d $A)" -v b="$(d $B)" -v c="$(d $C)" -v x=$X 'BEGIN{o1=a-x;o2=o1+b-x;print o1,o2,o2+c}')
MS1=$(awk "BEGIN{print int($O1*1000)}") MS2=$(awk "BEGIN{print int($O2*1000)}")
# music gain: 1 in the animation, 0.13 under the voice, 1 on the end card; half second ramps
V="'if(lt(t,$O1-0.35),1,if(lt(t,$O1+0.15),1-0.87*(t-$O1+0.35)/0.5,if(lt(t,$O2-0.05),0.13,if(lt(t,$O2+0.35),0.13+0.87*(t-$O2+0.05)/0.4,1))))'"
ffmpeg -hide_banner -loglevel error -y -i $A -i $B -i $C -ss 13 -i "$MUSIC" -filter_complex "
[0:v]fps=30,settb=AVTB,format=yuv420p,setsar=1[a];[1:v]fps=30,settb=AVTB,format=yuv420p,setsar=1[b];[2:v]fps=30,settb=AVTB,format=yuv420p,setsar=1[c];
[a][b]xfade=transition=fade:duration=$X:offset=$O1[ab];[ab][c]xfade=transition=fade:duration=$X:offset=$O2,format=yuv420p[v];
[0:a]aresample=48000,aformat=channel_layouts=stereo[sa];
[1:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,loudnorm=I=-15.5:TP=-1.5:LRA=7,aresample=48000,adelay=$MS1:all=1[sb];
[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay=$MS2:all=1[sc];
[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration=$T,loudnorm=I=-18.5:TP=-3:LRA=11,aresample=48000,volume=$V:eval=frame,afade=t=in:d=0.4,afade=t=out:st=$(awk "BEGIN{print $T-1.3}"):d=1.3[m];
[sa][sb][sc][m]amix=inputs=4:duration=longest:normalize=0,alimiter=limit=0.89:level=false,atrim=duration=$T[au]" \
 -map "[v]" -map "[au]" -c:v libx264 -preset medium -crf 18 -profile:v high -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/final-dentist.mp4
echo "out/final-dentist.mp4: $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 out/final-dentist.mp4)"
