"""每个镜头一张透明 PNG 字幕卡（960×540）：底部镜头号+说明+歌词，片名/念白/名字大字居中。输出 caps/S001.png… 和 caps.txt（ffmpeg concat 时长表）。"""
import sys; sys.path.insert(0, "."); import shots, os
from PIL import Image, ImageDraw, ImageFont
os.makedirs("caps", exist_ok=True)
CN = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 20)
JP = ImageFont.truetype("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 23)
BIG = ImageFont.truetype("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 54)
lines = []
for s in shots.SHOTS:
    im = Image.new("RGBA", (960, 540), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    m, sec = divmod(s["start"], 60); cap = f"{s['id']}  {int(m)}:{sec:05.2f}  {s['desc']}"
    lyr = s["lyric"] if s["lyric"] and not s["lyric"].startswith("“") else ""
    h = 34 + (32 if lyr else 0); d.rectangle((0, 540 - h, 960, 540), fill=(0, 0, 0, 150))
    d.text((14, 540 - h + 6), cap, font=CN, fill=(255, 255, 255, 255))
    if lyr: d.text((480, 540 - 18), lyr, font=JP, fill=(220, 240, 255, 255), anchor="ms")
    for fx in s["fx"]:
        if fx[0] in ("title", "text"):
            txt = fx[1].replace("、", "、\n") if fx[0] == "title" else fx[1]
            d.multiline_text((480, 230), txt, font=BIG, fill=(250, 246, 235, 255), anchor="mm", align="center", stroke_width=4, stroke_fill=(16, 24, 48, 255), spacing=14)
    im.save(f"caps/{s['id']}.png"); lines.append(f"file 'caps/{s['id']}.png'\nduration {s['end'] - s['start']:.4f}")
lines.append(f"file 'caps/{shots.SHOTS[-1]['id']}.png'")
open("caps.txt", "w").write("\n".join(lines) + "\n"); print(len(shots.SHOTS))
