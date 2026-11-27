#!/bin/bash
# S100 补跑（等 run_list8 全部结束后再开始，仍只用 8190、一次一条）。
cd "$(dirname "$0")"
while ! grep -q 全部结束 run8.log 2>/dev/null; do sleep 30; done
run() { [ -f "out_$1.mp4" ] && return; python3 -I run_i2v.py 8190 "$1" "frames/$2_hr.jpg" "prompts/$2.txt" --w 1920 --h 1088 --seed "$3" --len 124 >> run9.log 2>&1 || echo "$(date +%T) $1 失败" >> run9.log; }
run S100_hr3 S100 20261161; run S100_hr4 S100 20261162
echo "$(date +%T) 全部结束" >> run9.log
