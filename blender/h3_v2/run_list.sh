#!/bin/bash
# 服务器本机串行跑 5 镜 × 2 种子（一次一条，只用 8190；卡忙或内存 <120G 时 run_i2v 自动等待）。
cd "$(dirname "$0")"
run() { python3 -I run_i2v.py 8190 "$1" "frames/$2.jpg" "prompts/$2.txt" --w 1344 --h 768 --seed "$3" --len "$4" >> run.log 2>&1 || echo "$(date +%T) $1 失败" >> run.log; }
for s in S098 S090 S039 S044; do run "${s}_a" $s 20261126 124; run "${s}_b" $s 20261127 124; done
run S085_a S085 20261126 192; run S085_b S085 20261127 192
echo "$(date +%T) 全部结束" >> run.log
