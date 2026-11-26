#!/usr/bin/env python3
"""关键画面图解（2026-11-25）：按 docs/story-origin-v2.md 每段 1–2 张，共 17 张，用来确认故事讲不讲得通。
NovelAI 5 full，1344×768（0 点档）。输出 assets/nai/KA-Kxx-s种子.png，镜头表另存 shots.json 给图解页用。
用法：python3 -I prompts/nai/keyart/gen.py [种子,种子] [K01,K02]"""
import json, subprocess, sys, pathlib

D = pathlib.Path("prompts/nai/keyart")
STYLE = "anime screencap, tv anime, anime coloring, flat color, clean lineart, cel shading, simple shading, very aesthetic, no text"

# 角色词
MEI0 = "girl, hong meiling, touhou, tall, slender, long legs, bright red hair, vermilion hair, very long straight hair, blunt bangs, two thin side braids framing face, black bow at braid tips, blue eyes, no hat, faded white blouse, short puffy sleeves, black neck ribbon, faded olive green chinese vest, frog buttons, worn olive green long skirt with side slit, 1.4::white pants under skirt::, patched clothes"
MEI0_UP = "girl, hong meiling, touhou, bright red hair, vermilion hair, very long straight hair, blunt bangs, two thin side braids framing face, black bow at braid tips, blue eyes, no hat, faded white blouse, short puffy sleeves, black neck ribbon, faded olive green chinese vest, frog buttons, patched clothes"
MEI = "girl, hong meiling, touhou, tall, slender, long legs, older sister, bright red hair, vermilion hair, very long straight hair, blunt bangs, two thin side braids framing face, black bow at braid tips, blue eyes, cheerful open smile, green beret, olive green cap, silver star badge on hat, star with chinese character, white blouse, short puffy sleeves, frilled sleeves, black neck ribbon, olive green chinese vest, frog buttons, olive green long skirt, high side slit, white pants under skirt, black chinese shoes"
REM = "girl, remilia scarlet, touhou, short light blue hair, red eyes, small bat wings, white mob cap with red ribbon, pale pink dress, red ribbon, short sleeves, wrist cuffs"
SAK = "girl, izayoi sakuya, touhou, silver hair, short hair, bob cut, two thin side braids, green hair ribbons on braids, blue eyes, cool beautiful face, maid headdress, blue and white maid dress, white apron"
SAK_P = SAK + ", holding a black parasol"
MAR = "girl, kirisame marisa, touhou, blonde hair, long hair, single side braid, black witch hat with white bow, black vest, white blouse, black skirt, white apron, riding a broom, flying, grin"

# 光色
NIGHT = "night, deep blue ambient light, red paper lanterns, warm amber lamplight accents, vivid colors"
DAWN = "early morning, soft warm sunrise light, vivid colors"
DUSK = "dusk, deep blue sky, warm light from the door gap, vivid colors"
SEA = "dawn, misty, pale golden sunrise light through fog, vivid colors"
MOON = "night, deep blue moonlight, warm candle light, vivid colors"
LAKE = "morning, mist, soft light, vivid colors"
SNOWDAY = "snowy day, overcast, soft light, vivid colors"
SNOWNIGHT = "snowy night, deep blue ambient light, warm light from a distant mansion window, vivid colors"
DREAM = "dreamy, soft glowing light, bright warm colors, light particles"
SNOWMORN = "snowy morning, soft bright light, vivid colors"
DAY = "sunny day, blue sky, bright vivid colors"
SUNSET = "sunset, golden hour, warm orange light, vivid colors"

# 编号, 段落, 时间, 大字说明, 画面词, 光色, 角色[(词, x, y)]
SHOTS = [
 ("K01", "前奏", "0:00", "清末上海，雨夜。一个没有名字的女孩，缩在屋檐下发抖。",
  "1.4::full body, wide shot::, 1girl, solo, sitting on a stone step hugging her knees under the narrow eaves of an old shanghai alley, heavy rain, wet stone pavement, puddles, shivering, lonely, sad face", NIGHT, [(MEI0, .5, .5)]),
 ("K02", "主歌 1", "0:58", "天亮了。她在破烂堆里翻出一只发黑的旧铜铃，用袖子擦亮——她第一次笑了。",
  "1.5::cowboy shot::, 1girl, solo, kneeling beside a pile of junk, broken wooden crates, cracked ceramic pots, rusty scrap, hugging a small shiny golden brass bell to her chest with both hands, first smile, happy, sparkle", DAWN, [(MEI0, .5, .5)]),
 ("K03", "导歌 1", "1:20", "她挨家挨户摇铃。铃声很亮，可每扇门都在她面前关上。",
  "1.4::cowboy shot, from side::, 1girl, solo, standing in front of an old wooden door, ringing a small brass bell held up in one hand, the door is closing, narrow gap of warm light, disappointed face, old shanghai alley", DUSK, [(MEI0, .5, .5)]),
 ("K04", "副歌 1", "2:00", "一天又一天，路人的脚步从她面前走过，没有一双停下。她向雨里伸出手——没有人握住。",
  "1.4::upper body, from side::, 1girl, solo focus, reaching out one open hand, holding a brass bell against her chest with the other hand, rain, crowded street, blurry people with umbrellas walking past without looking at her, teary eyes", NIGHT, [(MEI0_UP, .5, .5)]),
 ("K05", "间奏 1", "2:15", "大雨里，一把洋伞停在她面前。伞下的大小姐看了看她怀里的铃，嘴角一勾，转身走进雾里。女孩追了上去。",
  "2girls, 1.5::from below, pov, looking down at viewer::, standing in heavy rain, a maid holding a black parasol over a small girl, the small girl looking down with a faint smile, wet street, fog", NIGHT, [(REM, .4, .5), (SAK_P, .66, .5)]),
 ("K06", "主歌 2", "2:59", "她追到码头，洋伞已经不见了。她站上开往东方雾海的船头，摇响铜铃。",
  "1.4::full body, from side, wide shot::, 1girl, solo, standing at the bow of a small wooden sailing boat on a misty sea, holding up a brass bell and ringing it, wind blowing her long hair, determined face, fog", SEA, [(MEI0, .5, .5)]),
 ("K07", "念白 2", "3:03", "远方的红色洋馆里，大小姐听见了极远处的铃声，抬起了眼睛。",
  "1.5::upper body::, 1girl, solo, sitting by a tall arched window in a dark red western mansion room, looking up, faint smile, listening, red curtains", MOON, [(REM, .5, .5)]),
 ("K08", "导歌 2", "3:20", "船驶进浓雾，穿过结界，季节一页页翻过——湖对岸，红色的洋馆出现了。",
  "1.3::wide shot, from behind, scenery::, 1girl, solo, small figure standing on a lakeshore, misty lake, a red western mansion with a clock tower across the lake, cherry blossom petals and red autumn leaves blowing in the wind", LAKE, [(MEI0, .5, .7)]),
 ("K09", "副歌 2", "3:35", "她在大铁门前摇铃，门没有开。她就守在门口：日晒、雨淋、雪落。",
  "1.4::full body::, 1girl, solo, standing guard in front of a closed tall black iron gate between red brick pillars, holding a brass bell, snow falling, snow on her hair and shoulders, patient, red mansion behind the gate", SNOWDAY, [(MEI0, .5, .5)]),
 ("K10", "副歌 2 → 间奏 2", "3:50", "门里传来脚步声，又远去了。她把手按在紧闭的铁门上，靠着门柱睡着了。",
  "1.4::full body::, 1girl, solo, sitting asleep leaning against a red brick gate pillar, closed eyes, one hand resting on the black iron gate bars, old brass bell in her lap, snow, snow on her hair", SNOWNIGHT, [(MEI0, .5, .5)]),
 ("K11", "桥段", "4:20", "她做了一个梦：门开了，有人牵起她的手，带她走进温暖的屋里。",
  "1.4::cowboy shot, from behind::, 1girl, being led by the hand through an open doorway into a warm bright room, a small hand holding her hand, dreamy, soft glow, light particles", DREAM, [(MEI0, .5, .5)]),
 ("K12", "终段", "4:38", "醒来时，门轴响了。大门打开——咲夜撑着伞，大小姐走了出来。",
  "2girls, 1.3::full body, wide shot::, a tall black iron gate swung open, a maid holding a black parasol over a small girl walking out through the gate, snowy ground, red mansion in background", SNOWMORN, [(REM, .42, .55), (SAK_P, .62, .5)]),
 ("K13", "终段", "4:50", "她站起来，用尽全力摇响铜铃——这是最好听的一次。",
  "1.5::upper body, facing viewer::, 1girl, solo, ringing a shiny golden brass bell held high above her head with all her strength, eyes closed, joyful smile, sparkles, snow", SNOWMORN, [(MEI0_UP, .5, .5)]),
 ("K14", "终段", "5:03", "大小姐向她伸出手，给了她名字——紅 美鈴。咲夜替她戴上星徽贝雷帽。",
  "2girls, 1.4::cowboy shot::, a small girl reaching out her hand to a kneeling red-haired girl, the red-haired girl wearing a green beret with a silver star badge, tears of joy, smile, snowy morning, iron gate", SNOWMORN, [(REM, .35, .5), (MEI, .65, .55)]),
 ("K15", "终段", "5:10", "门番的日子：站岗，打瞌睡，被咲夜敲醒。",
  "2girls, 1.4::cowboy shot::, a red-haired gate guard sleeping while standing, leaning against a red brick gate pillar, a silver-haired maid standing beside her with hands on hips, annoyed, comedic", DAY,
  [(MEI.replace("cheerful open smile", "1.3::closed eyes, sleeping while standing::, drooling, zzz, arms at sides"), .36, .5), (SAK + ", hands on hips, annoyed, glaring at her, eyes open", .68, .5)]),
 ("K16", "终段", "5:33", "客人来了。美铃笑着伸手迎接——魔理沙骑着扫帚从她头顶冲了过去。",
  "2girls, 1.3::full body, from below, wide shot::, a red-haired gate guard reaching out one hand with a big smile at the gate, a witch riding a broom flying fast over her head, speed lines, red mansion", DAY, [(MEI, .45, .65), (MAR, .6, .25)]),
 ("K17", "尾声", "5:50", "黄昏。门柱上挂着那只擦亮的铜铃。美铃靠着门柱打瞌睡，嘴角带笑。风一吹，铃轻轻响了一声。",
  "1.4::full body::, 1girl, solo, dozing peacefully sitting against a red brick gate pillar, smiling in her sleep, a small shiny brass bell hanging from an iron bracket on the pillar above her, falling leaves", SUNSET, [(MEI, .5, .55)]),
]

BASE_UC = ("nsfw, lowres, artistic error, scan artifacts, worst quality, bad quality, jpeg artifacts, very displeasing, logo, watermark, signature, text, "
           "realistic, photorealistic, 3d, painting, impasto, thick painting, oil painting, detailed illustration, intricate details, 1990s (style), retro artstyle, "
           "multiple views, dutch angle, crossed arms, extra arms, extra hands, bad hands, deformed hands, fused fingers, modern clothes, car, smartphone, halo")
MEI_UC = "brown eyes, amber eyes, yellow eyes, green eyes, orange hair, pink hair, purple hair, gradient hair, thick braids, multiple braids, twin tails, hair bun, red bow on braid"


def uc_for(chars):
    words = [c for c, _, _ in chars]
    uc = BASE_UC
    if all("hong meiling" in w for w in words):
        uc += ", " + MEI_UC + ", loli, child"
        if all("no hat" in w for w in words):
            uc += ", hat, beret"
    if not any("izayoi sakuya" in w for w in words):
        uc += ", maid headdress, maid apron"
    return uc


def main():
    seeds = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "1125101,1125102").split(",")]
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    json.dump([{"id": i, "section": sec, "time": t, "caption": cap} for i, sec, t, cap, *_ in SHOTS],
              open(D / "shots.json", "w"), ensure_ascii=False, indent=1)
    for sid, sec, t, cap, frame, light, chars in SHOTS:
        if only and sid not in only:
            continue
        prompt = f"{frame}, {light}, {STYLE}"
        (D / f"{sid}.txt").write_text(prompt)
        (D / f"{sid}-uc.txt").write_text(uc_for(chars))
        for s in seeds:
            cmd = ["python3", "-I", "scripts/nai_gen.py", "gen", "--name", f"KA-{sid}", "--prompt-file", str(D / f"{sid}.txt"),
                   "--uc-file", str(D / f"{sid}-uc.txt"), "--model", "nai-diffusion-5-full", "--w", "1344", "--h", "768", "--seed", str(s),
                   "--char", chars[0][0], "--cx", str(chars[0][1]), "--cy", str(chars[0][2])]
            if len(chars) > 1:
                cmd += ["--char2", chars[1][0], "--cx2", str(chars[1][1]), "--cy2", str(chars[1][2])]
            r = subprocess.run(cmd, capture_output=True, text=True)
            print(sid, s, (r.stdout + r.stderr).strip().splitlines()[-1:], flush=True)


if __name__ == "__main__":
    main()
