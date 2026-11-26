#!/bin/zsh
# 整片 2D v3：Remotion 1440p 渲染（超分首帧 film3/ + 关键帧运镜 full3.json，镜头每帧平滑、按景别封顶放大）→ ffmpeg 摄影处理（轻色差 + 饱和对比 + 颗粒）
# 用法：scripts/render_film2d_v3.sh [输出版本号，默认 v3]   （约 25–30 分钟）
set -e
cd "$(dirname "$0")/.."
OUT=renders/film2d
RAW=$OUT/_${1:-v3}_raw_1440p.mp4
FINAL=$OUT/靴の音_2D_${1:-v3}_1440p.mp4
POST="rgbashift=rh=-1:bh=1:edge=smear,eq=saturation=1.06:contrast=1.04,noise=c0s=6:c0f=t+u:c1s=2:c1f=t+u:c2s=2:c2f=t+u"
python3 -I scripts/film2d_full.py --v3
cd pv
BR=$(./find_browser.sh); OPT=(); [ -n "$BR" ] && OPT=(--browser-executable="$BR")
npx remotion render src/index.ts Film-full3 "$PWD/../$RAW" --scale=1.3333333 --codec h264 --crf 14 "${OPT[@]}" --log=error
cd ..
ffmpeg -v error -y -i "$RAW" -i pv/public/full.wav -map 0:v -map 1:a -vf "$POST" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 256k -shortest "$FINAL"
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,nb_frames -of compact "$FINAL"
