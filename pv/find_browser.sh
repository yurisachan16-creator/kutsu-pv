#!/bin/sh
# 找一个可用的无头 Chromium：优先环境变量 REMOTION_BROWSER，其次 Playwright 缓存，最后交给 Remotion 自己下载。
if [ -n "$REMOTION_BROWSER" ]; then echo "$REMOTION_BROWSER"; exit 0; fi
for d in "$HOME/Library/Caches/ms-playwright" "$HOME/.cache/ms-playwright"; do
  f=$(find "$d" -maxdepth 4 -name 'chrome-headless-shell' -type f 2>/dev/null | sort | tail -1)
  [ -n "$f" ] && { echo "$f"; exit 0; }
done
echo ""
