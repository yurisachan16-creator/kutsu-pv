#!/bin/bash
# 用户反馈返修：S047 换提示词，S048、S078 换首帧（只用 8190，一次一条）。
cd "$(dirname "$0")"
run() { [ -f "out_$1.mp4" ] && return; python3 -I run_i2v.py 8190 "$1" "frames/$2.jpg" "prompts/$2.txt" --w 1344 --h 768 --seed "$3" --len 124 >> run4.log 2>&1 || echo "$(date +%T) $1 失败" >> run4.log; }
run S047_c S047 20261128; run S047_d S047 20261129; run S047_e S047 20261130
run S048_c S048 20261128; run S048_d S048 20261129
run S078_c S078 20261128; run S078_d S078 20261129
echo "$(date +%T) 全部结束" >> run4.log
