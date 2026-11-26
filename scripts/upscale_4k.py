#!/usr/bin/env python3
"""4K 素材：Real-ESRGAN x4plus anime_6B（Mac GPU，半精度）。
- 静帧：分镜选图 PNG 原图（1344×768）4 倍 → 5376×3072 原尺寸存 pv/public/film4/Sxxx.jpg（4K 渲染时运镜最大放大约 1.2 倍，仍有余量）
- 动画：blender/h3_v2/picks_final.json 里每镜选用的 H3 片段 → 截镜头时长 → 12fps 取帧（一拍二）→ 4 倍 → GPU 缩到 3840×2194 → pv/public/h3_4k/Sxxx.mp4
已存在的跳过（可断点续跑）。用法：uv run -q --with torch --with spandrel --with pillow --with numpy python -I scripts/upscale_4k.py [stills|clips|all]"""
import json, pathlib, shutil, subprocess, sys, tempfile, time
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from spandrel import ModelLoader

R = pathlib.Path(__file__).resolve().parent.parent
mode = sys.argv[1] if len(sys.argv) > 1 else "all"
dev = torch.device("mps")
net = ModelLoader().load_from_file(str(R / "assets/models/realesrgan/RealESRGAN_x4plus_anime_6B.pth")).to(dev).eval().model.half()


def up(img, size=None):
    x = torch.from_numpy(np.asarray(img.convert("RGB")).astype(np.float32) / 255).permute(2, 0, 1)[None].to(dev).half()
    with torch.no_grad():
        y = net(x).float()
        if size:
            y = F.interpolate(y, size=(size[1], size[0]), mode="bicubic", antialias=True)
    return Image.fromarray((y.clamp(0, 1)[0].permute(1, 2, 0).cpu().numpy() * 255 + 0.5).astype(np.uint8))


t0 = time.time()
if mode in ("stills", "all"):
    out = R / "pv/public/film4"; out.mkdir(parents=True, exist_ok=True)
    picks = json.load(open(R / "prompts/nai/board/picks.json")); ka = json.load(open(R / "prompts/nai/keyart/picks.json"))
    for sid, p in picks.items():
        dst = out / f"{sid}.jpg"
        if dst.exists():
            continue
        if p.startswith("board/keyart/img/"):
            k = pathlib.Path(p).stem; p = f"assets/nai/KA-{k}-s{ka[k]}.png"
        up(Image.open(R / p)).save(dst, quality=94)
        print("still", sid, f"{time.time() - t0:.0f}s", flush=True)
if mode in ("clips", "all"):
    out = R / "pv/public/h3_4k"; out.mkdir(parents=True, exist_ok=True)
    film = json.load(open(R / "pv/src/film/full3.json")); dur = {s["id"]: s["end"] - s["start"] for s in film["shots"]}
    for sid, name in json.load(open(R / "blender/h3_v2/picks_final.json")).items():
        dst = out / f"{sid}.mp4"
        if dst.exists():
            continue
        tmp = pathlib.Path(tempfile.mkdtemp(dir=R / "blender/h3_v2")); (tmp / "s").mkdir(); (tmp / "u").mkdir()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(R / f"blender/h3_v2/out/out_{name}.mp4"), "-t", f"{dur[sid] + 0.15:.3f}", "-vf", "fps=12", str(tmp / "s/%04d.png")], check=True)
        for fr in sorted((tmp / "s").glob("*.png")):
            up(Image.open(fr), (3840, 2194)).save(tmp / "u" / (fr.stem + ".jpg"), quality=95)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "12", "-i", str(tmp / "u/%04d.jpg"), "-vf", "fps=24", "-c:v", "libx264", "-crf", "12",
                        "-preset", "fast", "-pix_fmt", "yuv420p", "-an", str(dst)], check=True)
        shutil.rmtree(tmp)
        print("clip", sid, name, f"{time.time() - t0:.0f}s", flush=True)
print("done", f"{time.time() - t0:.0f}s")
