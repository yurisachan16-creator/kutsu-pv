#!/bin/bash
# 高分辨率试跑：1920×1088（只用 8190，一次一条）。
cd "$(dirname "$0")"
run() { [ -f "out_$1.mp4" ] && return; python3 -I run_i2v.py 8190 "$1" "frames/$2_hr.jpg" "prompts/$2.txt" --w 1920 --h 1088 --seed "$3" --len 124 >> run7.log 2>&1 || echo "$(date +%T) $1 失败" >> run7.log; }
run S100_hr1 S100 20261126; run S100_hr2 S100 20261151
run S044_hr1 S044 20261126; run S044_hr2 S044 20261151
echo "$(date +%T) 全部结束" >> run7.log
