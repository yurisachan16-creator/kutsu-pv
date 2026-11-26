# H3 真动画镜头（2026-11-26，故事 v2「美铃来历」）

用户在两家审片建议里选“关键处做成真动画”。5 镜：S039 雨中伸手、S044 洋伞停下、S085 梦里牵手、S090 开门走出、S098 咲夜戴帽。

流程
1. 首帧：frames/Sxxx.jpg（分镜选图的 PNG 原图转 JPEG q95，1344×768）。
2. 提示词：prompts/Sxxx.txt（H3 首帧模式 MiniMaxH3ImageToVideo；只写画面内看得见的动作 + “One continuous shot with no cuts. No new people appear. Every object keeps its shape and nothing new appears.” + 在镜头时长内完成）。
3. 服务器本机跑：rsync 到 ~/kutsu_prod/blender/h3_v2/，`setsid nohup ./run_list.sh`（只用 8190，一次一条；run_i2v.py 卡忙或内存 <120G 自动等待；新增 --len，S085 用 192 帧=8 秒）。日志 run.log，结果 out_Sxxx_a/b.mp4。每条约 90 秒，192 帧约 170 秒。
4. 选种子：picks.json。strip.sh 视频 时长 输出.jpg 抽 5 帧看动作。
5. 后期（Mac）：scripts/h3_post.py 片段 时长 镜头 → 截取 → 12fps 取帧（一拍二）→ Real-ESRGAN anime_6B 超分 2560×1462 → 每张 2 帧 → pv/public/h3/Sxxx.mp4。
6. scripts/film2d_full.py --v3 发现 pv/public/h3/Sxxx.mp4 就改用视频（镜头 1.0→1.03 轻推）。

注意：本机 Mac 本地 ssh 里 `setsid nohup ... &` 后 ssh 不会自己退出，起完任务要另外确认、把本地那条连接停掉（远端不受影响）。
