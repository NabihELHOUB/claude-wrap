#!/usr/bin/env bash
# Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap)
# usage: finish.sh <silent.mp4> <page-dir> <out-prefix>
# Makes <out-prefix>-insta.mp4 (silent audio track: add the song with Instagram's Music sticker)
# and, if the page has preview.wav, <out-prefix>-preview.mp4 to check the sync locally (do not post it).
set -euo pipefail
V="$1"; DIR="$2"; OUT="$3"
ffmpeg -v error -y -i "$V" -f lavfi -i anullsrc=r=48000:cl=stereo -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -shortest -movflags +faststart "$OUT-insta.mp4"
echo "story for Instagram: $OUT-insta.mp4"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
FADE=$(python3 -c "print(max(0, $D - 0.5))")
if [ -f "$DIR/preview.wav" ]; then
  ffmpeg -v error -y -i "$V" -i "$DIR/preview.wav" -map 0:v -map 1:a -c:v copy -af "afade=t=out:st=$FADE:d=0.5,loudnorm=I=-16:TP=-1.5:LRA=9" -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT-preview.mp4"
  echo "local preview with the song (personal check only): $OUT-preview.mp4"
fi
