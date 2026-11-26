#!/bin/zsh
# 整片 4K（3840×2160）：Remotion --scale=2 渲染 full4.json（film4/ 5376 宽静帧 + h3_4k/ 3840 宽动画）
# → ffmpeg 摄影处理（颗粒减半 + 轻度自适应锐化 + 轻色差 + 饱和对比）→ x264 CRF 16
# 用法：scripts/render_film2d_4k.sh [版本号，默认 4k]   （MacBook Air 约 45–60 分钟）
set -e
cd "$(dirname "$0")/.."
OUT=renders/film2d
RAW=$OUT/_${1:-4k}_raw_2160p.mp4
FINAL=$OUT/靴の音_2D_${1:-4k}_2160p.mp4
POST="cas=0.35,rgbashift=rh=-1:bh=1:edge=smear,eq=saturation=1.06:contrast=1.04,noise=c0s=3:c0f=t+u:c1s=1:c1f=t+u:c2s=1:c2f=t+u"
python3 -I scripts/film2d_full.py --4k
cd pv
BR=$(./find_browser.sh); OPT=(); [ -n "$BR" ] && OPT=(--browser-executable="$BR")
npx remotion render src/index.ts Film-full4 "$PWD/../$RAW" --scale=2 --codec h264 --crf 12 --concurrency=2 "${OPT[@]}" --log=error
cd ..
ffmpeg -v error -y -i "$RAW" -i pv/public/full.wav -map 0:v -map 1:a -vf "$POST" -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 320k -shortest "$FINAL"
rm -f "$RAW"
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,nb_frames -of compact "$FINAL"
