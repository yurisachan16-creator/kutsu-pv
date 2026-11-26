#!/usr/bin/env python3
"""参考视频分析：切镜（场景变化 >0.35）、平均镜头时长、画面变化分布（12fps、320 宽的相邻帧差），每镜一帧的拼板。
用法：uv run -q --with pillow python -I scripts/ref_analyze.py 视频... --out 目录
输出：目录/stats.json、目录/sheet_<名>.jpg（最多 24 镜，每格标时间）"""
import json, pathlib, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
out = pathlib.Path(args[args.index("--out") + 1]); vids = [a for a in args if a != "--out" and a != str(out)]
out.mkdir(parents=True, exist_ok=True)
font = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 18)
stats = json.loads((out / "stats.json").read_text()) if (out / "stats.json").exists() else {}


def ff(v, vf):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", v, "-an", "-vf", vf, "-f", "null", "-"], capture_output=True, text=True)
    return r.stdout + r.stderr


for v in vids:
    name = pathlib.Path(v).stem
    if name in stats:
        continue
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True).stdout or 0)
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", ff(v, "scale=320:-2,select='gt(scene,0.35)',showinfo"))]
    diffs = [float(x) for x in re.findall(r"YAVG=([\d.]+)", ff(v, "fps=12,scale=320:-2,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG"))]
    cutset = {round(c * 12) for c in cuts}
    body = [d for i, d in enumerate(diffs) if i + 1 not in cutset and i not in cutset]   # 去掉切点处的跳变
    n = max(1, len(body))
    s = {"dur": round(dur, 1), "shots": len(cuts) + 1, "asl": round(dur / (len(cuts) + 1), 2),
         "still": round(sum(d < 0.6 for d in body) / n, 3), "low": round(sum(0.6 <= d < 3 for d in body) / n, 3), "high": round(sum(d >= 3 for d in body) / n, 3),
         "median_diff": round(sorted(body)[n // 2], 2) if body else 0}
    stats[name] = s
    # 拼板：每镜中点一帧，最多 24 格
    starts = [0.0] + cuts; ends = cuts + [dur]
    mids = [(a + b) / 2 for a, b in zip(starts, ends)]
    if len(mids) > 24:
        step = len(mids) / 24; mids = [mids[int(i * step)] for i in range(24)]
    tiles = []
    for t in mids:
        p = out / "_t.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2", str(p)])
        if p.exists():
            im = Image.open(p).convert("RGB"); d = ImageDraw.Draw(im)
            d.text((4, 2), f"{int(t // 60)}:{t % 60:04.1f}", font=font, fill="yellow", stroke_width=2, stroke_fill="black"); tiles.append(im)
    if tiles:
        cols = 6; rows = (len(tiles) + cols - 1) // cols
        sh = Image.new("RGB", (cols * 320, rows * 180), "black")
        for i, im in enumerate(tiles):
            sh.paste(im, ((i % cols) * 320, (i // cols) * 180))
        sh.save(out / f"sheet_{name}.jpg", quality=82)
    (out / "_t.png").unlink(missing_ok=True)
    (out / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1))
    print(name, s, flush=True)
