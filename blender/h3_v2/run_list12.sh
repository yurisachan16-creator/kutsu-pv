#!/bin/bash
# S085 短任务重跑：1920×1088、124 帧（只用 8190，一次一条）。
cd "$(dirname "$0")"
run() { [ -f "out_$1.mp4" ] && return; python3 -I run_i2v.py 8190 "$1" "frames/S085_rf.jpg" "prompts/S085_rs.txt" --w 1920 --h 1088 --seed "$2" --len 124 >> run12.log 2>&1 || echo "$(date +%T) $1 失败" >> run12.log; }
run S085_rs1 20261191; run S085_rs2 20261192
echo "$(date +%T) 全部结束" >> run12.log
