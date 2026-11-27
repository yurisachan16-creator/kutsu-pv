"""S085：取 out_S085_rs1.mp4 中间一半（避开 H3 自己加的前景树叶）→ 12fps 取原画 → anime_6B 4 倍到 3840×2176 → 每张停 3 帧（一拍三）拉长 → 补齐到镜头时长 → pv/public/h3_4k/S085.mp4
用法（cwd=项目根）：uv run -q --with torch --with spandrel --with pillow --with numpy python -I scripts/s085_crop_up.py 镜头时长秒"""
import pathlib, shutil, subprocess, sys, tempfile
import numpy as np, torch, torch.nn.functional as F
from PIL import Image
from spandrel import ModelLoader

dur = float(sys.argv[1])
dev = torch.device("mps")
net = ModelLoader().load_from_file("assets/models/realesrgan/RealESRGAN_x4plus_anime_6B.pth").to(dev).eval().model.half()
tmp = pathlib.Path(tempfile.mkdtemp(dir="blender/h3_v2")); (tmp / "s").mkdir(); (tmp / "u").mkdir()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "blender/h3_v2/out/out_S085_rs1.mp4", "-vf", "crop=960:544:518:218,fps=12", str(tmp / "s/%04d.png")], check=True)
frames = sorted((tmp / "s").glob("*.png"))
for f in frames:
    x = torch.from_numpy(np.asarray(Image.open(f).convert("RGB")).astype(np.float32) / 255).permute(2, 0, 1)[None].to(dev).half()
    with torch.no_grad():
        y = F.interpolate(net(x).float(), size=(2176, 3840), mode="bicubic", antialias=True).clamp(0, 1)
    Image.fromarray((y[0].permute(1, 2, 0).cpu().numpy() * 255 + .5).astype(np.uint8)).save(tmp / "u" / (f.stem + ".jpg"), quality=95)
need = len(frames) * 3 / 24
pad = max(0.0, dur + 0.15 - need)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "8", "-i", str(tmp / "u/%04d.jpg"), "-vf", f"fps=24,tpad=stop_mode=clone:stop_duration={pad:.3f}",
                "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-an", "pv/public/h3_4k/S085.mp4"], check=True)
shutil.rmtree(tmp)
print("S085", len(frames), "张原画，一拍三", f"{need:.2f}s + 补 {pad:.2f}s")
