#!/usr/bin/env python3
"""H3 片段后期：截 [0, 时长] → 按 12fps 取帧（一拍二）→ Real-ESRGAN anime_6B 超分到 2560×1462 → 每张显示 2 帧合成 24fps → pv/public/h3/镜头.mp4
用法：uv run -q --with torch --with spandrel --with pillow --with numpy python -I scripts/h3_post.py 片段.mp4 时长秒 镜头ID"""
import pathlib, shutil, subprocess, sys, tempfile
import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

ROOT = pathlib.Path(__file__).resolve().parent.parent
clip, dur, sid = sys.argv[1], float(sys.argv[2]), sys.argv[3]
out = ROOT / "pv/public/h3"; out.mkdir(parents=True, exist_ok=True)
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "src").mkdir(); (tmp / "up").mkdir()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-t", f"{dur + 0.1:.3f}", "-vf", "fps=12", str(tmp / "src/%04d.png")], check=True)
dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
model = ModelLoader().load_from_file(str(ROOT / "assets/models/realesrgan/RealESRGAN_x4plus_anime_6B.pth")).to(dev).eval()
net = model.model.half()   # 半精度：快约 40%，与全精度平均差 0.0002
frames = sorted((tmp / "src").glob("*.png"))
for f in frames:
    x = torch.from_numpy(np.asarray(Image.open(f).convert("RGB")).astype(np.float32) / 255).permute(2, 0, 1)[None].to(dev).half()
    with torch.no_grad():
        y = net(x).float().clamp(0, 1)
    Image.fromarray((y[0].permute(1, 2, 0).cpu().numpy() * 255 + 0.5).astype(np.uint8)).resize((2560, 1462), Image.LANCZOS).save(tmp / "up" / f.name)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "12", "-i", str(tmp / "up/%04d.png"), "-vf", "fps=24", "-c:v", "libx264", "-crf", "12",
                "-pix_fmt", "yuv420p", "-an", str(out / f"{sid}.mp4")], check=True)
shutil.rmtree(tmp)
print(sid, len(frames), "张原画 →", out / f"{sid}.mp4")
