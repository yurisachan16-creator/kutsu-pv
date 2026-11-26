#!/bin/zsh
# 白膜帧 + 每镜字幕卡 + 原曲 → 白膜分镜视频
cd "$(dirname "$0")"
ffmpeg -v error -y -framerate 24 -i frames/%05d.jpg -f concat -safe 0 -i caps.txt -i ../../assets/audio/06-kutsu.flac \
  -filter_complex "[1:v]fps=24,format=rgba[c];[0:v][c]overlay=0:0:shortest=1,format=yuv420p[v]" \
  -map "[v]" -map 2:a -c:v libx264 -crf 20 -preset medium -c:a aac -b:a 192k -shortest -movflags +faststart ../../renders/greybox/白膜分镜_v1.mp4
