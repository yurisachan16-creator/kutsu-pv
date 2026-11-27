# 靴の音を、響かせて、その手を — 东方 Project 二次创作 AI PV

凋叶棕『彩』（例大祭9，2012）第 6 首「靴の音を、響かせて、その手を」的同人 PV。故事是红美铃的来历：清末上海一个没有名字的女孩捡到一只铜铃，追着一把洋伞来到红魔馆门前，等了一年又一年，最后得到名字「紅 美鈴」。

完整故事脚本见 [docs/story.md](docs/story.md)。

这个仓库是**制作过程的备份**：脚本、分镜表、提示词、选图清单和审片记录。音乐、歌词、视频、生成图片、模型都不在仓库里（见文末「不包含的内容」）。

## 成片规格

- 6 分 17 秒，115 镜，24 fps；定稿 3840×2160，另有 2560×1440 版
- 分段动静：副歌 1、间奏 1、副歌 2 到终段共 70 镜是 AI 视频（人物会动），其余是插画加运镜，只在 4 个段落交界处切换
- 竖排日文歌词，逐字卡拉 OK 式点亮（整句先半透明出现，唱到哪个字点亮哪个字）

## 制作流程

1. **故事与分镜**：先写事件脚本（[docs/story.md](docs/story.md)），再把 115 镜的时间吸附到节拍上（131 BPM），镜头表在 [blender/greybox/shots.py](blender/greybox/shots.py)。
2. **首帧**：每镜一张 NovelAI Diffusion 5 画面，提示词生成器 [prompts/nai/board/gen.py](prompts/nai/board/gen.py)，关键画面 [prompts/nai/keyart/gen.py](prompts/nai/keyart/gen.py)，选用的种子在 `picks.json`。客户端 [scripts/nai_gen.py](scripts/nai_gen.py)。
3. **动画镜头**：MiniMax H3 首帧图生视频（ComfyUI，GPU 服务器上一次一条），提示词只写画面里看得见的动作，见 [blender/h3_v2/](blender/h3_v2/)。每镜 2–3 个种子，人工挑选（`picks_final.json`、`reject.txt`）。
4. **超分**：Real-ESRGAN x4plus anime_6B（Mac GPU，半精度）。动画按 12 fps 取帧做一拍二，再超分合成 24 fps：[scripts/h3_post.py](scripts/h3_post.py)、[scripts/upscale_4k.py](scripts/upscale_4k.py)。
5. **合成**：Remotion + 自写组件 [pv/src/Film2D.tsx](pv/src/Film2D.tsx)（关键帧运镜、按景别限制放大、雨雪花瓣光点、闪白、漏光转场、竖排卡拉 OK 歌词）。镜头表由 [scripts/film2d_full.py](scripts/film2d_full.py) 生成，渲染脚本 [scripts/render_film2d_v3.sh](scripts/render_film2d_v3.sh)（1440p）、[scripts/render_film2d_4k.sh](scripts/render_film2d_4k.sh)（4K）。
6. **歌词时间**：逐字时间按假名音拍对齐（一个汉字可能唱两拍），用人声音高曲线抽查标记是否落在换音点上；工具见 [scripts/align_lyrics.py](scripts/align_lyrics.py)、[scripts/refine_lyrics.py](scripts/refine_lyrics.py)、[scripts/import_ext_timing.py](scripts/import_ext_timing.py)。
7. **4K 返修**：动画镜头改用 1920×1088 重新生成（[blender/h3_v2/run_list8.sh](blender/h3_v2/run_list8.sh)），分块超分到 4K（[scripts/upscale_hr_tiled.py](scripts/upscale_hr_tiled.py)、[scripts/hr_batch.py](scripts/hr_batch.py)）。用动漫人脸检测扫全片小脸（[scripts/face_sweep.py](scripts/face_sweep.py)）：4K 画面里脸宽不到约 200 像素时，H3 会把眼睛画成空心圈，超分救不回来，只能改构图（背影或推近半身，[prompts/nai/board/ring_fix_gen.py](prompts/nai/board/ring_fix_gen.py)）。H3 反复在画面两侧加前景树叶的镜头，取画面中间一半再拉长（[scripts/s085_crop_up.py](scripts/s085_crop_up.py)）。
8. **审片**：本地审片网页（[board/review/build.py](board/review/build.py) + [scripts/review_server.py](scripts/review_server.py)），逐镜点标签写意见，提交后自动返修。三轮反馈记录在 [review/feedback/](review/feedback/)。外部 AI 审片用 [scripts/review_run.sh](scripts/review_run.sh)。

整个流程由 Claude Code 编排执行。

## 复现须知

- NovelAI：令牌放在 `~/.config/novelai/token`（脚本只读文件，不打印）。
- H3：需要一台装了 MiniMax H3 的 ComfyUI 服务器。服务器 SSH 别名和地址用环境变量 `H3_SSH`、`H3_SSH_HOSTNAME` 指定。
- Python 依赖用 `uv run --with ...` 临时安装（见各脚本开头的用法）；Remotion 在 `pv/`（`npm install`）。
- 音源、歌词时间、首帧图片需要自己准备，仓库里没有。

## 不包含的内容

- 音乐（原曲、分离人声）以及所有带音乐的视频
- 歌词原文、译文和歌词时间轴（版权属于原作者与译者）；`shots.py` 里的每镜歌词改为从本地文件读取
- 生成的图片、视频和模型权重
- MMD 模型（条款禁止二次配布）、下载的参考视频、服务器配置

## 署名

- 原作：東方Project（上海アリス幻樂団）
- 歌曲：凋叶棕「靴の音を、響かせて、その手を」（『彩』）　演唱：めらみぽっぷ
- 画面：NovelAI Diffusion 5、MiniMax H3、Real-ESRGAN
- 本作为东方 Project 二次创作，不用于商业目的。
