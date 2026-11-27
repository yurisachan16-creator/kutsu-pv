#!/usr/bin/env python3
"""高分辨率 H3 片段（1920×1088）→ 4K：Real-ESRGAN anime_6B 分块（2×2，重叠 32 像素，羽化拼接）4 倍后在 GPU 上缩到 3840×2176，避免一次处理 7680 宽爆显存。
用法：
  单帧测试：uv run ... python -I scripts/upscale_hr_tiled.py frame 输入.png 输出.png
  整段：    uv run ... python -I scripts/upscale_hr_tiled.py clip 片段.mp4 时长秒 输出.mp4"""
import pathlib, shutil, subprocess, sys, tempfile
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from spandrel import ModelLoader

R = pathlib.Path(__file__).resolve().parent.parent
dev = torch.device("mps")
net = ModelLoader().load_from_file(str(R / "assets/models/realesrgan/RealESRGAN_x4plus_anime_6B.pth")).to(dev).eval().model.half()
OUT_W, OUT_H, OV = 3840, 2176, 32


def up(img):
    x = torch.from_numpy(np.asarray(img.convert("RGB")).astype(np.float32) / 255).permute(2, 0, 1)[None].to(dev).half()
    _, _, h, w = x.shape; hh, ww = h // 2, w // 2
    acc = torch.zeros(1, 3, h * 4, w * 4, device=dev); wsum = torch.zeros(1, 1, h * 4, w * 4, device=dev)
    for y0, y1 in ((0, hh + OV), (hh - OV, h)):
        for x0, x1 in ((0, ww + OV), (ww - OV, w)):
            with torch.no_grad():
                t = net(x[:, :, y0:y1, x0:x1]).float()
            th, tw = t.shape[2], t.shape[3]
            m = torch.ones(1, 1, th, tw, device=dev); f = OV * 4
            ramp = torch.linspace(0, 1, f, device=dev)
            if y0 > 0: m[:, :, :f, :] *= ramp.view(1, 1, f, 1)
            if y1 < h: m[:, :, -f:, :] *= ramp.flip(0).view(1, 1, f, 1)
            if x0 > 0: m[:, :, :, :f] *= ramp.view(1, 1, 1, f)
            if x1 < w: m[:, :, :, -f:] *= ramp.flip(0).view(1, 1, 1, f)
            acc[:, :, y0 * 4:y1 * 4, x0 * 4:x1 * 4] += t * m; wsum[:, :, y0 * 4:y1 * 4, x0 * 4:x1 * 4] += m
            del t
    y = F.interpolate(acc / wsum.clamp(min=1e-6), size=(OUT_H, OUT_W), mode="bicubic", antialias=True).clamp(0, 1)
    return Image.fromarray((y[0].permute(1, 2, 0).cpu().numpy() * 255 + 0.5).astype(np.uint8))


if sys.argv[1] == "frame":
    up(Image.open(sys.argv[2])).save(sys.argv[3])
else:
    clip, dur, dst = sys.argv[2], float(sys.argv[3]), sys.argv[4]
    tmp = pathlib.Path(tempfile.mkdtemp(dir=R / "blender/h3_v2")); (tmp / "s").mkdir(); (tmp / "u").mkdir()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-t", f"{dur + 0.15:.3f}", "-vf", "fps=12", str(tmp / "s/%04d.png")], check=True)
    for fr in sorted((tmp / "s").glob("*.png")):
        up(Image.open(fr)).save(tmp / "u" / (fr.stem + ".jpg"), quality=95)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "12", "-i", str(tmp / "u/%04d.jpg"), "-vf", "fps=24", "-c:v", "libx264", "-crf", "12",
                    "-preset", "fast", "-pix_fmt", "yuv420p", "-an", dst], check=True)
    shutil.rmtree(tmp)
    print("ok", dst)
