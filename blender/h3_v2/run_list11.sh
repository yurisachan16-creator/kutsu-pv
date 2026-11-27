#!/bin/bash
# 眼睛成圈的 5 镜改构图后重跑（1920×1088，只用 8190，一次一条）。
cd "$(dirname "$0")"
run() { [ -f "out_$1.mp4" ] && return; python3 -I run_i2v.py 8190 "$1" "frames/$2_rf.jpg" "prompts/$2_rf.txt" --w 1920 --h 1088 --seed "$3" --len "$4" >> run11.log 2>&1 || echo "$(date +%T) $1 失败" >> run11.log; }
run S090_rf1 S090 20261181 124; run S090_rf2 S090 20261182 124
run S105_rf1 S105 20261181 124; run S105_rf2 S105 20261182 124
run S110_rf1 S110 20261181 124; run S110_rf2 S110 20261182 124
run S047_rf1 S047 20261181 124; run S047_rf2 S047 20261182 124
run S085_rf1 S085 20261181 192; run S085_rf2 S085 20261182 192
echo "$(date +%T) 全部结束" >> run11.log
