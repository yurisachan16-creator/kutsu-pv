#!/bin/sh
# 用法: ./render.sh 合成名 输出路径
BR=$(./find_browser.sh); OPT=""; [ -n "$BR" ] && OPT="--browser-executable=$BR"
exec npx remotion render src/index.ts "$1" "$2" --codec h264 --crf 18 $OPT --log=error
