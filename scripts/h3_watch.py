#!/usr/bin/env python3
"""H3 第二批流水线：每分钟从服务器拉新完成的 out_Sxxx_a.mp4 → 一拍二取帧 → anime_6B 半精度超分 → pv/public/h3/Sxxx.mp4。
服务器 run2.log 出现“全部结束”且本地都处理完就退出。跳过 blender/h3_v2/reject.txt 里列出的片段名。
用法：uv run -q --with torch --with spandrel --with pillow --with numpy python -I scripts/h3_watch.py"""
import json, pathlib, shutil, subprocess, tempfile, time
import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

R = pathlib.Path(__file__).resolve().parent.parent
OUT = R / "blender/h3_v2/out"; PUB = R / "pv/public/h3"; PUB.mkdir(parents=True, exist_ok=True)
import os
# GPU 服务器：SSH 别名与地址从环境变量读（不写进仓库），例如 H3_SSH=myserver H3_SSH_HOSTNAME=10.0.0.5
HOST = os.environ.get("H3_SSH", "h3server")
SSH = ["ssh", "-n", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20"] + ([ "-o", "HostName=" + os.environ["H3_SSH_HOSTNAME"]] if os.environ.get("H3_SSH_HOSTNAME") else []) + [HOST]
film = json.load(open(R / "pv/src/film/full3.json"))
DUR = {s["id"]: s["end"] - s["start"] for s in film["shots"]}
dev = torch.device("mps")
model = ModelLoader().load_from_file(str(R / "assets/models/realesrgan/RealESRGAN_x4plus_anime_6B.pth")).to(dev).eval()
net = model.model.half()
done_log = R / "blender/h3_v2/watch_done.txt"; done = set(done_log.read_text().split()) if done_log.exists() else set()


def post(clip, sid):
    tmp = pathlib.Path(tempfile.mkdtemp(dir=R / "blender/h3_v2")); (tmp / "s").mkdir(); (tmp / "u").mkdir()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-t", f"{DUR[sid] + 0.15:.3f}", "-vf", "fps=12", str(tmp / "s/%04d.png")], check=True)
    for f in sorted((tmp / "s").glob("*.png")):
        x = torch.from_numpy(np.asarray(Image.open(f).convert("RGB")).astype(np.float32) / 255).permute(2, 0, 1)[None].to(dev).half()
        with torch.no_grad():   # 在 GPU 上缩到 2560（带抗锯齿），比 CPU 上对 5376 宽大图做 LANCZOS 快得多
            y = torch.nn.functional.interpolate(net(x).float(), size=(1462, 2560), mode="bicubic", antialias=True).clamp(0, 1)
        Image.fromarray((y[0].permute(1, 2, 0).cpu().numpy() * 255 + 0.5).astype(np.uint8)).save(tmp / "u" / (f.stem + ".jpg"), quality=95)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "12", "-i", str(tmp / "u/%04d.jpg"), "-vf", "fps=24", "-c:v", "libx264", "-crf", "12",
                    "-pix_fmt", "yuv420p", "-an", str(PUB / f"{sid}.mp4")], check=True)
    shutil.rmtree(tmp)


while True:
    subprocess.run(["rsync", "-a", "--bwlimit=1500", "--partial", "-e", " ".join(SSH[:-1]), f"{HOST}:kutsu_prod/blender/h3_v2/out_*.mp4",
                    f"{HOST}:kutsu_prod/blender/h3_v2/run2.log", str(OUT) + "/"], capture_output=True)
    reject = set((R / "blender/h3_v2/reject.txt").read_text().split()) if (R / "blender/h3_v2/reject.txt").exists() else set()
    todo = [c for c in sorted(OUT.glob("out_S*_*.mp4")) if c.stem[4:] not in done and c.stem[4:] not in reject and c.stem[4:8 + 4] and c.stem[4:8] in DUR]
    todo = [c for c in todo if c.stem[4:8] not in ("S039", "S044", "S085", "S090", "S098")]   # 第一批 5 镜（含未选的 b 版）整个跳过，已单独处理
    for c in todo:
        name = c.stem[4:]; sid = name[:4]; t = time.time()
        post(c, sid); done.add(name); done_log.write_text("\n".join(sorted(done)))
        print(time.strftime("%H:%M:%S"), name, f"{time.time() - t:.0f}s", flush=True)
    log = (OUT / "run2.log").read_text() if (OUT / "run2.log").exists() else ""
    if "全部结束" in log and not todo:
        print("全部处理完", flush=True); break
    time.sleep(60)
