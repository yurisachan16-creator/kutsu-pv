#!/bin/bash
# 第二轮用户反馈返修（只用 8190，一次一条）。
cd "$(dirname "$0")"
run() { [ -f "out_$1.mp4" ] && return; python3 -I run_i2v.py 8190 "$1" "frames/$2.jpg" "prompts/$2.txt" --w 1344 --h 768 --seed "$3" --len 124 >> run5.log 2>&1 || echo "$(date +%T) $1 失败" >> run5.log; }
run S042_f S042 20261131; run S042_g S042 20261132; run S042_h S042 20261133
run S043_f S043 20261131; run S043_g S043 20261132
run S047_f S047 20261131; run S047_g S047 20261132; run S047_h S047 20261133
run S078_f S078 20261131; run S078_g S078 20261132
run S102_f S102 20261131; run S102_g S102 20261132
echo "$(date +%T) 全部结束" >> run5.log
