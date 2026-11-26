#!/bin/zsh
# 用法：strip.sh 视频 时长秒 输出.jpg —— 在 [0, 时长] 内均匀抽 5 帧横排，看动作是否完成、有无崩坏
v=$1; d=$2; o=$3; tmp=$(mktemp -d)
for i in 0 1 2 3 4; do t=$(python3 -c "print(round($d*$i/4*0.97,2))"); ffmpeg -v error -y -ss $t -i $v -frames:v 1 -vf "scale=448:256,drawtext=fontfile=/System/Library/Fonts/Supplemental/Arial.ttf:text='$t':x=6:y=6:fontsize=22:fontcolor=yellow:borderw=2" $tmp/$i.png 2>/dev/null || ffmpeg -v error -y -ss $t -i $v -frames:v 1 -vf scale=448:256 $tmp/$i.png; done
ffmpeg -v error -y -i $tmp/0.png -i $tmp/1.png -i $tmp/2.png -i $tmp/3.png -i $tmp/4.png -filter_complex hstack=5 $o; rm -r $tmp
