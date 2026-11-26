#!/bin/zsh
# 让 GPT（codex）和 Grok 审同一套材料。用法: review_run.sh 材料目录
# 只读：codex 用 read-only 沙箱；grok 只放行 Read，其余一律拒绝。结果写到 材料目录/gpt.txt、grok.txt
D=${1:A}; P=$(cat ${0:A:h}/../review/prompt.md)
IMGS=($D/00-character-refs.jpg $D/[0-9][0-9]-frames.jpg(N))
LIST=$(for f in $IMGS; do print -n "${f:t}、"; done)
( cd $D && timeout 1500 codex exec --skip-git-repo-check --sandbox read-only "$P" -i $IMGS </dev/null > gpt-full.txt 2>&1
  awk '/^codex$/{f=1;next} f' gpt-full.txt | grep -v "^tokens used\|^[0-9,]*$\|^hook:" | awk '!seen[$0]++' > gpt.txt ) &
( cd $D && timeout 2400 grok -p "请用读文件工具依次查看当前目录下这些图片（不要拆图，直接看整张，格子已经够大）：${LIST%、}。全部看完后再按下面的要求输出审片结果。

$P" --cwd $D --max-turns 40 --permission-mode dontAsk --allow Read > grok.txt 2>&1 ) &
wait
echo "GPT $(wc -l < $D/gpt.txt) 行，Grok $(wc -l < $D/grok.txt) 行"
