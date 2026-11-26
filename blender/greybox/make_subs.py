"""把分镜信息做成 ASS 字幕：底部 镜头号+时间+画面说明，下面一行歌词；片名/念白/名字作为大字居中。"""
import sys; sys.path.insert(0, "."); import shots
def ts(t): h, r = divmod(t, 3600); m, s = divmod(r, 60); return f"{int(h)}:{int(m):02d}:{s:05.2f}"
L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 960", "PlayResY: 540", "", "[V4+ Styles]",
     "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: Cap,PingFang SC,19,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,3,2,0,1,14,14,12,1",
     "Style: Lyr,Hiragino Mincho ProN,22,&H00D8F0FF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,2,1,2,14,14,40,1",
     "Style: Big,Hiragino Mincho ProN,58,&H00F0FAFF,&H00FFFFFF,&H00101830,&H00000000,1,0,0,0,100,100,6,0,1,4,2,5,20,20,20,1", "",
     "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for s in shots.SHOTS:
    a, b = s["start"], s["end"]; m, sec = divmod(a, 60)
    L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{s['id']}  {int(m)}:{sec:05.2f}  {s['desc']}")
    if s["lyric"] and not s["lyric"].startswith("“"): L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Lyr,,0,0,0,,{s['lyric']}")
    for fx in s["fx"]:
        if fx[0] == "title": L.append(f"Dialogue: 1,{ts(a)},{ts(b)},Big,,0,0,0,{{\\fad(60,200)}}" + fx[1].replace("、", "、\\N"))
        if fx[0] == "text": L.append(f"Dialogue: 1,{ts(a)},{ts(b)},Big,,0,0,0,{{\\fad(200,200)\\fs44}}" + fx[1])
open("storyboard.ass", "w", encoding="utf-8").write("\n".join(L) + "\n"); print(len(L))
