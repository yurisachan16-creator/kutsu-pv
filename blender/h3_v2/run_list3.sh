#!/bin/bash
# 第二批里崩坏的 5 镜换种子重跑（只用 8190，一次一条）。
cd "$(dirname "$0")"
run() { [ -f "out_$1.mp4" ] && return; python3 -I run_i2v.py 8190 "$1" "frames/$2.jpg" "prompts/$2.txt" --w 1344 --h 768 --seed "$3" --len "$4" >> run3.log 2>&1 || echo "$(date +%T) $1 失败" >> run3.log; }
run S034_b S034 20261127 124
run S038_b S038 20261127 124
run S084_b S084 20261127 124
run S091_b S091 20261127 124
run S108_b S108 20261127 124
echo "$(date +%T) 全部结束" >> run3.log
