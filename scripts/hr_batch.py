#!/usr/bin/env python3
"""审过的 1920×1088 H3 片段 → scripts/upscale_hr_tiled.py 分块超分 → pv/public/h3_4k/Sxxx.mp4（旧版已备份到 h3_4k_v1/）。
选用记录写在 blender/h3_v2/hr_picks.json（picks_final.json 不动）。
用法：python3 -I scripts/hr_batch.py S026=S026_hr1 ..."""
import json, pathlib, subprocess, sys, time

R = pathlib.Path(__file__).resolve().parent.parent
film = json.load(open(R / "pv/src/film/full4.json")); dur = {s["id"]: s["end"] - s["start"] for s in film["shots"]}
pp = R / "blender/h3_v2/hr_picks.json"; picks = json.loads(pp.read_text()) if pp.exists() else {}
t0 = time.time()
for arg in sys.argv[1:]:
    sid, name = arg.split("=")
    if picks.get(sid) == name:
        continue
    subprocess.run(["uv", "run", "-q", "--with", "torch", "--with", "spandrel", "--with", "pillow", "--with", "numpy", "python", "-I",
                    str(R / "scripts/upscale_hr_tiled.py"), "clip", str(R / f"blender/h3_v2/out/out_{name}.mp4"), f"{dur[sid]:.3f}",
                    str(R / f"pv/public/h3_4k/{sid}.mp4")], check=True, cwd=R)
    picks[sid] = name; pp.write_text(json.dumps(picks, indent=1))
    print(sid, name, f"{time.time() - t0:.0f}s", flush=True)
print("done", len(picks))
