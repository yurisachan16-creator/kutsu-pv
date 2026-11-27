"""每个动画镜头取 3 个时刻的 4K 帧，用 lbpcascade_animeface 找脸，按原尺寸裁出脸（放大到 200 宽），按镜头拼板，标注脸宽像素。
用法：uv run -q --with opencv-python-headless --with pillow python -I scripts/face_sweep.py 4K成片 full4.json 级联xml 输出目录
级联 xml 用 nagadomi/lbpcascade_animeface（不在仓库）；OpenCV 要固定 opencv-python-headless==4.10.0.84，新版没有 CascadeClassifier。
用途：查 4K 成片里的小脸——脸宽小于约 200 像素时 H3 常把眼睛画成空心圈，这类镜头要改构图（背影或推近）。"""
import json, pathlib, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

film, spec, casc, out = sys.argv[1:5]
out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
det = cv2.CascadeClassifier(casc)
font = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 18)
shots = [s for s in json.load(open(spec))["shots"] if s.get("video")]
rows, report = [], []
for s in shots:
    tiles = []
    for r in (0.2, 0.55, 0.9):
        t = s["start"] + (s["end"] - s["start"]) * r
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", film, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        small = cv2.resize(img, (1920, 1080)); g = cv2.equalizeHist(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
        faces = det.detectMultiScale(g, scaleFactor=1.1, minNeighbors=4, minSize=(24, 24))
        for (x, y, w, h) in faces:
            X, Y, W, H = [v * 2 for v in (x, y, w, h)]
            crop = img[max(0, Y):Y + H, max(0, X):X + W]
            if crop.size == 0:
                continue
            im = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)).resize((200, 200), Image.LANCZOS)
            ImageDraw.Draw(im).text((4, 2), f"{W}px", font=font, fill="yellow", stroke_width=2, stroke_fill="black")
            tiles.append(im)
            report.append((s["id"], round(t, 1), int(W)))
    if not tiles:
        continue
    tiles = tiles[:8]
    row = Image.new("RGB", (90 + 204 * len(tiles), 200), (20, 20, 20))
    ImageDraw.Draw(row).text((6, 80), s["id"], font=font, fill="white")
    for i, im in enumerate(tiles):
        row.paste(im, (90 + 204 * i, 0))
    rows.append(row)
for k in range(0, len(rows), 8):
    ch = rows[k:k + 8]; W = max(r.width for r in ch)
    sh = Image.new("RGB", (W, 204 * len(ch)), (0, 0, 0))
    for i, r in enumerate(ch):
        sh.paste(r, (0, 204 * i))
    sh.save(out / f"faces_{k // 8 + 1:02d}.jpg", quality=85)
json.dump(report, open(out / "faces.json", "w"))
print(len(shots), "动画镜头；检出脸", len(report), "张；有脸的镜头", len(rows), "；拼板", (len(rows) + 7) // 8, "张")
