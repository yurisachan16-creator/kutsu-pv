#!/bin/bash
# 第三轮用户反馈返修（只用 8190，一次一条）。
cd "$(dirname "$0")"
run() { [ -f "out_$1.mp4" ] && return; python3 -I run_i2v.py 8190 "$1" "frames/$2.jpg" "prompts/$2.txt" --w 1344 --h 768 --seed "$3" --len 124 >> run6.log 2>&1 || echo "$(date +%T) $1 失败" >> run6.log; }
run S067_i S067 20261141; run S067_j S067 20261142
run S069_i S069 20261141; run S069_j S069 20261142
run S102_i S102 20261141; run S102_j S102 20261142
echo "$(date +%T) 全部结束" >> run6.log
