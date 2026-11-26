#!/usr/bin/env python3
"""审片材料：每 3 秒抽一帧，3×3 拼成大图（每格 640 宽，左上角标时间）。
用法: review_pack.py 视频 输出目录
输出：00-character-refs.jpg（从 review/ 复制）+ NN-frames.jpg"""
import pathlib, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

video, out = sys.argv[1], pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
root = pathlib.Path(__file__).resolve().parent.parent
shutil.copy(root / "review/00-character-refs.jpg", out / "00-character-refs.jpg")
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True).stdout)
fdir = out / "frames"; fdir.mkdir(exist_ok=True)
ts = [i * 3 + 1.5 for i in range(int(dur // 3))]
for t in ts:
    o = fdir / f"{t:06.1f}.jpg"
    if not o.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", video, "-frames:v", "1", "-vf", "scale=640:-1", str(o)], check=True)
font = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 28)
cw, ch, lab = 640, 360, 38
for s in range(0, len(ts), 9):
    chunk = ts[s:s + 9]
    sh = Image.new("RGB", (3 * cw, 3 * (ch + lab)), (18, 18, 20)); d = ImageDraw.Draw(sh)
    for j, t in enumerate(chunk):
        x, y = (j % 3) * cw, (j // 3) * (ch + lab)
        d.text((x + 8, y + 4), f"{int(t // 60)}:{t % 60:04.1f}", font=font, fill=(255, 220, 120))
        sh.paste(Image.open(fdir / f"{t:06.1f}.jpg"), (x, y + lab))
    sh.save(out / f"{s // 9 + 1:02d}-frames.jpg", quality=86)
print(len(ts), "帧，", (len(ts) + 8) // 9, "张拼图 →", out)
