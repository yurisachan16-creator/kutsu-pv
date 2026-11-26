#!/usr/bin/env python3
"""分镜首帧 AI 超分：Real-ESRGAN x4plus anime_6B（Mac GPU / MPS）把 1344×768 放大 4 倍，再缩到 2880×1645 存进 pv/public/film3/。
用 PNG 原图（关键画面沿用的镜头回到 assets/nai/KA-*.png，不用压缩过的 JPEG）。
用法：uv run -q --with torch --with spandrel --with pillow python -I scripts/upscale_frames.py [S001,S002]"""
import json, pathlib, sys, time
import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = ROOT / "assets/models/realesrgan/RealESRGAN_x4plus_anime_6B.pth"
OUT = ROOT / "pv/public/film3"; OUT.mkdir(parents=True, exist_ok=True)
picks = json.load(open(ROOT / "prompts/nai/board/picks.json"))
ka = json.load(open(ROOT / "prompts/nai/keyart/picks.json"))


def source(sid):
    p = picks[sid]
    if p.startswith("board/keyart/img/"):
        k = pathlib.Path(p).stem
        return ROOT / f"assets/nai/KA-{k}-s{ka[k]}.png"
    return ROOT / p


dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
model = ModelLoader().load_from_file(str(MODEL)).to(dev).eval()
only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
t0 = time.time()
for sid in picks:
    if only and sid not in only:
        continue
    im = Image.open(source(sid)).convert("RGB")
    x = torch.from_numpy(np.asarray(im).astype(np.float32) / 255).permute(2, 0, 1)[None].to(dev)
    with torch.no_grad():
        y = model(x).clamp(0, 1)
    up = Image.fromarray((y[0].permute(1, 2, 0).cpu().numpy() * 255 + 0.5).astype(np.uint8))
    up.resize((2880, 1645), Image.LANCZOS).save(OUT / f"{sid}.jpg", quality=95)
    print(sid, f"{time.time() - t0:.0f}s", flush=True)
print("done", len(only or picks))
