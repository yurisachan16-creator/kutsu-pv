#!/usr/bin/env python3
"""完整分镜图（2026-11-25）：镜头表沿用 blender/greybox/shots.py（115 镜，切点吸附节拍），每镜一张 NovelAI 画面。
与关键画面图解重合的 17 镜直接沿用 keyart 选图（REUSE），其余 98 镜在这里出图。
NovelAI 5 full 1344×768（0 点）→ assets/nai/BD-Sxxx-s种子.png。
用法：python3 -I prompts/nai/board/gen.py [种子,种子] [S002,S003]"""
import importlib.util, subprocess, sys, pathlib

_spec = importlib.util.spec_from_file_location("keyart_gen", "prompts/nai/keyart/gen.py")
_ka = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_ka)
STYLE, MEI0, MEI0_UP, MEI, REM, SAK, SAK_P, MAR, BASE_UC, MEI_UC = (_ka.STYLE, _ka.MEI0, _ka.MEI0_UP, _ka.MEI, _ka.REM, _ka.SAK, _ka.SAK_P, _ka.MAR, _ka.BASE_UC, _ka.MEI_UC)

D = pathlib.Path("prompts/nai/board")

MEI_UP = ("girl, hong meiling, touhou, bright red hair, vermilion hair, very long straight hair, blunt bangs, two thin side braids framing face, black bow at braid tips, blue eyes, "
          "green beret, olive green cap, silver star badge on hat, star with chinese character, white blouse, short puffy sleeves, frilled sleeves, black neck ribbon, olive green chinese vest, frog buttons")
REM_P = REM + ", holding a pink frilled parasol"
REI = "girl, hakurei reimu, touhou, brown hair, medium hair, big red hair bow, hair tubes, red eyes, red and white miko outfit, detached white sleeves, red skirt, yellow neckerchief"
MAR_W = "girl, kirisame marisa, touhou, blonde hair, long hair, single side braid, yellow eyes, black witch hat with white bow, black vest, white blouse, black skirt, white apron, carrying a broom on her shoulder, grin"
CIR = "girl, cirno, touhou, short blue hair, blue bow, ice wings, blue dress, mischievous grin, flying"


def mod(base, *add, drop=()):
    for d in drop:
        base = base.replace(d, "")
    return ", ".join([base.strip(", ")] + list(add))


# 光色
RAIN = "rainy night, heavy rain, deep blue ambient light, red paper lanterns, warm amber lamplight accents, vivid colors"
NIGHT = "night, deep blue ambient light, warm street lamp light, vivid colors"
DAWN = "early morning, soft warm sunrise light, vivid colors"
DAYSH = "daytime, warm sunlight, vivid colors"
AFTER = "late afternoon, warm sunlight, long shadows, vivid colors"
DUSK = "dusk, orange and purple sky, vivid colors"
FOG = "foggy morning, pale soft light, vivid colors"
SEA = "dawn, misty, pale golden sunrise light through fog, vivid colors"
MAGIC = "glowing light, light particles, sparkles, fantasy, vivid colors"
SPRING = "spring, sunny day, vivid colors"
AUTUMN = "autumn, warm evening light, vivid colors"
LAKE = "morning, mist, soft light, vivid colors"
DAY = "sunny day, blue sky, bright vivid colors"
RAINDAY = "rainy day, gray sky, heavy rain, vivid colors"
SNOWDAY = "snowy day, overcast, soft light, vivid colors"
SNOWNIGHT = "snowy night, deep blue ambient light, warm light from a distant mansion window, vivid colors"
DREAM = "dreamy, soft glowing light, bright warm colors, light particles"
SNOWMORN = "snowy morning, soft bright light, vivid colors"
SUNSET = "sunset, golden hour, warm orange light, vivid colors"

GATE = "a tall black iron gate between red brick pillars"
MANSION = "scarlet devil mansion, large gothic western mansion, deep crimson red walls, dark slate roofs, tall central clock tower with a white clock face, many arched windows"

# 镜头: (画面词, 光色, [(角色词, x, y), ...])；角色为空 = 无人景或只有手脚
P = {
 # ── 前奏 ──
 "S002": ("1.5::upper body, from side::, 1girl, solo, hugging her knees, face half hidden behind her knees, wet hair, shivering, sad eyes, water dripping from the eaves", RAIN, [(MEI0_UP, .5, .5)]),
 "S003": ("1.6::lower body, feet focus, close-up, from side::, legs in a long gray changshan robe and black cloth shoes walking past on wet stone pavement, splashing puddle", RAIN, []),
 "S004": ("1.6::close-up, portrait, looking up::, 1girl, solo, raising her head, wet face, empty eyes, blurry figure walking away in the background", RAIN, [(MEI0_UP, .5, .5)]),
 "S005": ("no humans, scenery, 1.4::wide shot::, a western style clock tower rising above dark old shanghai rooftops, glowing clock face", RAIN, []),
 "S006": ("no humans, scenery, 1.4::wide shot, from below::, a tall narrow red brick western clock tower with arched windows and a glowing clock face against the night sky, rain streaks, dramatic, empty sky", RAIN, []),
 "S007": ("1.5::full body, from above::, 1girl, solo, curled up asleep on a stone step under the eaves, closed eyes, puddles reflecting lanterns", RAIN, [(MEI0, .5, .5)]),
 "S008": ("1.5::upper body::, 1girl, solo, sitting on a stone step under the eaves of an old shanghai alley, just woke up, sleepy eyes, gentle face, soft morning sunlight on her face, wet stones, clean face", DAWN, [(MEI0_UP, .5, .5)]),
 # ── 主歌 1 ──
 "S009": ("1.3::full body, wide shot::, 1girl, solo, walking toward a big pile of junk at an old flea market, broken wooden crates, cracked ceramic pots, rusty scrap, old shanghai street", DAYSH, [(MEI0, .5, .5)]),
 "S010": ("1.5::cowboy shot, from side::, 1girl, solo, crouching and digging through a pile of junk with both hands, broken crates, cracked pots", DAYSH, [(MEI0, .5, .5)]),
 "S011": ("1.5::upper body::, 1girl, solo, pulling a small black tarnished old bell out of a junk pile, surprised, dust", DAYSH, [(MEI0_UP, .5, .5)]),
 "S012": ("1.5::upper body::, 1girl, solo, holding up a small tarnished dark bell and shaking it, head tilt, puzzled", DAYSH, [(MEI0_UP, .5, .5)]),
 "S013": ("1.6::close-up, upper body::, 1girl, solo, rubbing a small tarnished bell with her sleeve, focused face, gold shine appearing under the dirt", DAYSH, [(MEI0_UP, .5, .5)]),
 "S014": ("1.6::close-up, hands focus::, 1girl, solo, holding up a small shiny golden brass bell in front of her face with both hands, bell in focus, sparkle", DAYSH, [(MEI0_UP, .5, .5)]),
 "S015": ("1.6::close-up, portrait, facing viewer::, 1girl, solo, first smile, bright smile, shining eyes, warm sparkles", DAYSH, [(MEI0_UP, .5, .5)]),
 # ── 念白 1 ──
 "S017": ("1.3::wide shot, full body::, 1girl, solo, small figure sitting at an empty street corner hugging a brass bell, single street lamp, empty street", NIGHT, [(MEI0, .5, .6)]),
 # ── 导歌 1 ──
 "S019": ("1.4::cowboy shot, from behind::, 1girl, solo, a wooden door shutting in front of her, narrow gap of light, startled", AFTER, [(MEI0, .5, .5)]),
 "S020": ("1.4::cowboy shot, from side::, 1girl, solo, ringing a brass bell in front of a red lacquered door with brass knockers, smile", AFTER, [(MEI0, .5, .5)]),
 "S021": ("1.5::upper body::, 1girl, solo, flinching as a red door shuts in front of her, closed door, wind blowing her hair", AFTER, [(MEI0_UP, .5, .5)]),
 "S022": ("1.5::upper body, facing viewer::, 1girl, solo, smiling bravely, ringing a brass bell, slight tears, in front of a blue wooden door", AFTER, [(MEI0_UP, .5, .5)]),
 "S023": ("1.4::full body, from behind::, 1girl, solo, standing alone in front of a closed blue wooden door, shoulders drooping, holding a bell at her side", AFTER, [(MEI0, .5, .5)]),
 "S024": ("1.3::full body, wide shot::, 1girl, solo focus, ringing a brass bell toward people walking on a busy old shanghai street, crowd in changshan and qipao, rickshaw", AFTER, [(MEI0, .5, .5)]),
 "S025": ("1.6::close-up, portrait, facing viewer::, 1girl, solo, pleading eyes, parted lips, holding a small brass bell by its handle beside her cheek", AFTER, [(MEI0_UP, .5, .5)]),
 # ── 副歌 1 ──
 "S026": ("1.3::wide shot, from above::, 1girl, solo focus, a girl standing still at the side of a busy street while a crowd of people flows past her, motion blur crowd", DAYSH, [(MEI0, .3, .5)]),
 "S027": ("1.4::full body, from side::, 1girl, solo focus, 1.5::bowing, bent over::, head down, holding a bell, people walking past without looking", DAYSH, [(MEI0, .5, .5)]),
 "S028": ("1.6::lower body, feet focus, close-up, from side::, many feet in leather shoes and cloth shoes walking past on a stone street, motion blur", DAYSH, []),
 "S029": ("1.4::cowboy shot::, 1girl, solo focus, ringing a brass bell, a man in a gray changshan walking straight past her in the foreground, motion blur", DAYSH, [(MEI0, .55, .5)]),
 "S030": ("1.3::full body, wide shot, from side::, 1girl, solo, standing alone at the roadside, long shadow, holding a bell, few people", DUSK, [(MEI0, .5, .5)]),
 "S031": ("1.3::wide shot, from above::, 1girl, solo, small figure standing alone on an empty street, street lamps, closed shops", NIGHT, [(MEI0, .4, .6)]),
 "S032": ("1.4::full body::, 1girl, solo, standing in the rain on an empty street, soaked, holding a bell to her chest", RAIN, [(MEI0, .5, .5)]),
 "S033": ("1.6::close-up, hands focus::, 1girl, solo, two small hands holding a small brass bell to her chest, raindrops on the bell, wet sleeves", RAIN, [(MEI0_UP, .5, .5)]),
 "S034": ("1.6::lower body, feet focus, close-up, from side::, leather shoes stepping through a puddle, splash", RAIN, []),
 "S035": ("1.6::close-up, portrait, looking up::, 1girl, solo, hopeful eyes, wet hair", RAIN, [(MEI0_UP, .5, .5)]),
 "S036": ("1.4::cowboy shot, from side::, 1girl, solo focus, a man with a black umbrella walking past her without stopping, she looks after him", RAIN, [(MEI0, .35, .5)]),
 "S037": ("1.5::upper body, from side::, 1girl, solo, looking down, wet bangs covering her eyes", RAIN, [(MEI0_UP, .5, .5)]),
 "S038": ("1.5::upper body::, 1girl, solo, hugging a brass bell tightly to her chest, closed eyes, tears", RAIN, [(MEI0_UP, .5, .5)]),
 "S040": ("1.5::from behind, over the shoulder::, 1girl, solo, reaching out one open hand toward an empty rainy street, puffy white sleeve, red hair, pale skin", RAIN, [(MEI0_UP, .5, .5)]),
 # ── 间奏 1 ──
 "S041": ("2girls, 1.3::wide shot::, a maid holding a black frilled parasol over a small girl, walking out of the street corner, fog", RAIN, [(REM, .45, .6), (SAK_P, .58, .55)]),
 "S042": ("no humans, scenery, 1.5::reflection focus, puddle, close-up::, a rain puddle on a dark stone street reflecting a black parasol and the blurred silhouettes of two figures walking closer, red paper lantern reflections, ripples from raindrops", RAIN, []),
 "S043": ("1.6::lower body, feet focus, close-up, from side::, small red shoes with white frilled socks stopping on a wet stone street, puddle reflecting red lanterns, raindrops", RAIN, []),
 "S045": ("2girls, 1.4::upper body, from side::, rain, black parasol", RAIN, [(mod(REM, "bending forward, looking down at the bell, curious"), .35, .45), (mod(MEI0_UP, "sitting, holding a brass bell, looking up, surprised"), .68, .6)]),
 "S046": ("1.5::close-up, portrait::, 1girl, solo, faint smile, turning away, under a black parasol", RAIN, [(REM, .5, .5)]),
 "S047": ("2girls, 1.3::wide shot, from behind::, a maid and a small girl under a black parasol walking away into fog, lanterns", RAIN, [(REM, .45, .6), (SAK_P, .55, .55)]),
 "S048": ("1.5::upper body, from side, running::, 1girl, solo, running fast through a rainy lantern-lit street, determined face, long red hair streaming behind her, holding a brass bell, motion lines, rain", RAIN, [(MEI0_UP, .5, .5)]),
 # ── 主歌 2 ──
 "S049": ("1.3::wide shot, full body::, 1girl, solo, standing on an old wooden dock in thick fog, looking around, lost, chinese junk boats", FOG, [(MEI0, .5, .55)]),
 "S050": ("1girl, 1boy, 1.4::cowboy shot::, an old sailor with a straw hat pointing toward the foggy sea, the girl looking where he points, dock", FOG, [(mod(MEI0, "looking into the distance"), .65, .5)]),
 "S051": ("1.3::full body, wide shot::, 1girl, solo, practicing kung fu horse stance on old shanghai rooftops, fists at waist, determined", DAWN, [(MEI0, .5, .55)]),
 "S052": ("1.4::cowboy shot::, 1girl, solo, standing straight like a guard with hands behind her back on a rooftop, proud face", DAWN, [(MEI0, .5, .5)]),
 "S053": ("1.4::cowboy shot::, 1girl, solo focus, ringing a bell and smiling on a busy old shanghai street, shop fronts with wooden signboards, red lanterns, a small child waving at her", DAYSH, [(MEI0, .4, .5)]),
 "S054": ("1.3::full body, wide shot::, 1girl, solo, walking up a wooden gangplank onto a chinese junk sailing ship, dock", FOG, [(MEI0, .5, .55)]),
 "S055": ("1.3::full body, from behind::, 1girl, solo, standing at the bow of a sailing ship, looking ahead into a sea of fog, wind blowing her hair", SEA, [(MEI0, .5, .55)]),
 # ── 导歌 2 ──
 "S058": ("no humans, scenery, 1.3::wide shot::, a small chinese junk sailing ship entering a wall of thick fog on a calm sea", SEA, []),
 "S059": ("no humans, scenery, 1.3::wide shot::, a small wooden rowboat without mast or sails passing through a shimmering glowing barrier of light in the fog, magic", MAGIC, []),
 "S060": ("1.3::full body, wide shot::, 1girl, solo, walking along a path through cherry blossom trees, petals falling, holding a bell", SPRING, [(MEI0, .5, .55)]),
 "S061": ("1.3::full body, wide shot::, 1girl, solo, walking along a mountain path under red maple trees, falling leaves", AUTUMN, [(MEI0, .5, .55)]),
 "S062": ("no humans, scenery, 1.3::wide shot::, a misty lake, small fairies flying over the water, reeds", LAKE, []),
 # ── 副歌 2 ──
 "S063": (f"1.5::from behind, back view, cowboy shot::, 1girl, solo, standing on a lakeshore looking across a misty lake at {MANSION} on the far shore, long red hair blowing in the wind, cherry blossom petals and red autumn leaves drifting", LAKE, [(MEI0_UP, .4, .55)]),
 "S064": (f"1.3::wide shot, full body, from below::, 1girl, solo, a small figure standing in front of a huge black iron gate between red brick pillars, {MANSION} behind the gate", DAY, [(MEI0, .5, .7)]),
 "S065": (f"1.4::cowboy shot::, 1girl, solo, ringing a brass bell held up toward a closed black iron gate, hopeful smile", DAY, [(MEI0, .5, .5)]),
 "S066": (f"no humans, scenery, 1.4::view through the bars::, a closed black iron gate, an empty garden path leading to {MANSION}", DAY, []),
 "S067": ("1.4::full body::, 1girl, solo, sitting down against a red brick gate pillar, holding a brass bell in her lap with both hands, calm gentle face, soft determined smile, quiet resolve, black iron gate", DAY, [(MEI0, .5, .5)]),
 "S068": (f"1.4::full body::, 1girl, solo, standing straight like a guard beside {GATE}, hands behind back", DAY, [(MEI0, .5, .5)]),
 "S069": (f"1.4::full body::, 1girl, solo, standing guard in front of a closed tall black iron gate between red brick pillars, soaked by heavy rain, holding a brass bell, patient, {MANSION} behind the gate", RAINDAY, [(MEI0, .5, .5)]),
 "S070": (f"1.4::full body::, 1girl, solo, standing guard in front of a closed tall black iron gate between red brick pillars, holding a brass bell, snow falling, snow on her hair and shoulders, patient, {MANSION} behind the gate", SNOWDAY, [(MEI0, .5, .5)]),
 "S071": ("2girls, 1.4::cowboy shot::, comedic, black iron gate", DAY, [(mod(MEI0, "waving her arm to shoo away, annoyed"), .38, .5), (CIR, .72, .35)]),
 "S072": ("1.5::upper body, from behind::, 1girl, solo, turning her head back over her shoulder, surprised, black iron gate", DAY, [(MEI0_UP, .5, .5)]),
 "S073": ("1.6::lower body, feet focus, close-up::, small red shoes with white frilled socks walking on a stone garden path, seen through black iron bars", DAY, []),
 "S074": ("1.5::upper body::, 1girl, solo, gripping black iron gate bars with both hands, face close to the bars, holding her breath, wide eyes", DAY, [(MEI0_UP, .5, .5)]),
 "S075": (f"1.3::wide shot, from behind::, 1girl, solo, a small girl with a parasol walking away down a garden path toward {MANSION}, seen through black iron gate bars", DAY, [(REM_P, .5, .6)]),
 "S076": ("1.5::upper body, from side::, 1girl, solo, looking down, disappointed, one hand on iron bars", DAY, [(MEI0_UP, .5, .5)]),
 "S077": ("1.5::cowboy shot::, 1girl, solo, pressing one palm flat against a closed black iron gate, sad gentle face", DUSK, [(MEI0, .5, .5)]),
 "S078": ("1.5::from behind, over the shoulder, upper body::, 1girl, solo, pressing one pale palm flat against the black iron bars of a closed gate, her hand and the bars in front of her, a quiet mansion garden beyond the gate, sunset, red hair over her back", DUSK, [(MEI0_UP + ", pale skin", .45, .55)]),
 "S079": ("1.4::full body::, 1girl, solo, asleep sitting against a red brick gate pillar, snow falling, snow on her hair", SNOWNIGHT, [(MEI0, .5, .5)]),
 # ── 间奏 2 ──
 "S081": ("1.4::view through window::, 1girl, solo, a small girl standing behind a lit upstairs window of a red mansion looking down, curtain", SNOWNIGHT, [(REM, .5, .5)]),
 # ── 桥段（梦）──
 "S082": ("no humans, scenery, 1.3::wide shot::, a huge iron gate slowly opening by itself, warm golden light pouring out", DREAM, []),
 "S083": ("1.5::pov, reaching towards viewer::, 1girl, solo, silhouette in bright light, reaching out her hand toward viewer, gentle smile", DREAM, [(REM, .5, .5)]),
 "S085": ("2girls, 1.4::from behind, holding hands::, walking hand in hand down a long bright corridor toward warm light, joined hands in the center", DREAM, [(MEI0, .42, .55), (REM, .56, .6)]),
 "S086": ("1.4::full body::, 1girl, solo, sitting in a cozy armchair by a fireplace in a warm room, wrapped in a blanket, peaceful smile, holding a bell", DREAM, [(MEI0, .5, .5)]),
 "S087": ("1.5::upper body::, 1girl, solo, waking up, sleepy eyes, snow on her hair, closed black iron gate behind her", SNOWMORN, [(MEI0_UP, .5, .5)]),
 # ── 终段 ──
 "S088": ("no humans, scenery, 1.3::wide shot::, snow-covered black iron gate and red brick pillars, quiet morning, clear sky", SNOWMORN, []),
 "S089": ("1.4::full body, from behind::, 1girl, solo, sitting in the snow looking up as the huge black iron gate in front of her swings open", SNOWMORN, [(MEI0, .5, .65)]),
 "S090": (f"2girls, 1.3::full body, wide shot::, a tall black iron gate swung open, a maid holding a black parasol over a small girl walking out through the gate, snowy ground, {MANSION} in background", SNOWMORN, [(REM, .42, .55), (SAK_P, .62, .5)]),
 "S091": ("1.4::full body::, 1girl, solo, getting up from the snow, one knee on the ground, rising to her feet, flustered, holding a bell to her chest", SNOWMORN, [(MEI0, .5, .5)]),
 "S092": ("3girls, 1.4::cowboy shot, from side::, open iron gate", SNOWMORN, [(mod(REM, "looking up at her, faint smile"), .3, .55), (mod(MEI0, "standing nervously, holding a bell to her chest"), .62, .5), (SAK_P, .15, .45)]),
 "S093": ("1.5::upper body::, 1girl, solo, holding a shiny golden brass bell up with both hands, bell in focus, taking a deep breath, determined", SNOWMORN, [(MEI0_UP, .5, .5)]),
 "S095": ("1.6::close-up, portrait::, 1girl, solo, closed eyes, gentle smile, listening, under a black parasol", SNOWMORN, [(REM, .5, .5)]),
 "S096": ("1.5::upper body::, 1girl, solo, shaking her head, embarrassed sad smile, looking down", SNOWMORN, [(MEI0_UP, .5, .5)]),
 "S097": ("2girls, 1.4::cowboy shot::, snow, iron gate", SNOWMORN, [(mod(REM, "reaching out her hand to her, gentle smile"), .35, .5), (mod(MEI0, "kneeling in the snow, looking up at the offered hand, surprised, teary eyes"), .65, .55)]),
 "S098": ("2girls, 1.4::cowboy shot::, snow, iron gate", SNOWMORN, [(mod(SAK, "placing a green beret on her head, gentle smile"), .35, .5), (mod(MEI0_UP, "green beret with silver star badge, tears of joy, smile", drop=("no hat, ",)), .65, .5)]),
 "S099": (f"2girls, 1.3::full body, from behind::, holding hands, walking through an open iron gate into a snowy garden toward {MANSION}", SNOWMORN, [(MEI, .45, .55), (REM, .58, .62)]),
 "S100": (f"1.4::full body::, 1girl, solo, standing proudly at attention beside {GATE}, hands behind her back, big smile", DAY, [(MEI, .5, .5)]),
 "S102": ("2girls, 1.4::cowboy shot::, comedic, cheerful, black iron gate", DAY, [(mod(MEI, "laughing, gently patting the fairy's head with one hand"), .4, .5), (mod(CIR, "pouting, puffed cheeks, hands on hips, cute", drop=("mischievous grin, ", "flying")), .66, .55)]),
 "S103": ("1.5::upper body::, 1girl, solo, turning her head, listening, alert", DAY, [(MEI_UP, .5, .5)]),
 "S104": ("1.6::lower body, feet focus, close-up::, two pairs of feet walking on a dirt road, brown loafers with white socks, black boots, red skirt hem, black skirt hem", DAY, []),
 "S105": ("3girls, 1.3::full body, wide shot::, a shrine maiden and a witch walking up the road toward a red mansion gate, the gate guard waiting", DAY, [(REI, .3, .55), (MAR_W, .45, .55), (MEI, .8, .5)]),
 "S106": ("1.5::upper body, facing viewer::, 1girl, solo, standing up straight, bright smile", DAY, [(MEI_UP, .5, .5)]),
 "S107": ("1.4::cowboy shot::, 1girl, solo, ringing a shiny brass bell hanging from an iron bracket on a red brick gate pillar, welcoming smile", DAY, [(MEI, .5, .5)]),
 "S108": ("1.4::full body, from side::, 1girl, solo, 1.5::bowing, bent over::, polite bow at the gate, hands together in front", DAY, [(MEI, .5, .5)]),
 "S109": ("2girls, 1.4::cowboy shot::, at the gate", DAY, [(mod(MEI, "reaching out one hand with a warm smile"), .35, .5), (mod(REI, "walking toward her, looking at her hand"), .7, .5)]),
 # ── 尾声 ──
 "S111": (f"1.3::wide shot::, 1girl, solo, small figure of a gate guard standing beside {GATE}, the red mansion glowing", SUNSET, [(MEI, .4, .6)]),
 "S112": ("no humans, scenery, 1.5::close-up::, a small shiny brass bell hanging from an iron bracket on a red brick gate pillar, a blank wooden name plaque below it", SUNSET, []),
 "S114": ("no humans, 1.6::close-up::, a brass bell swaying in the wind on a pillar, falling leaves, sparkle", SUNSET, []),
 "S115": (f"no humans, scenery, 1.3::wide shot::, {MANSION} beside a calm lake, reflection on the water, peaceful", SUNSET, []),
}

# 与关键画面重合、直接沿用 keyart 选图的镜头
REUSE = {"S001": "K01", "S016": "K02", "S018": "K03", "S039": "K04", "S044": "K05", "S056": "K06", "S057": "K07", "S080": "K10", "S084": "K11", "S094": "K13", "S101": "K15", "S110": "K16", "S113": "K17"}


def uc_for(frame, chars):
    words = [c for c, _, _ in chars]
    uc = BASE_UC
    if not words:
        uc += ", 1girl, character, face" if "feet" in frame or "hand" in frame else ", people, character, 1girl"
        return uc
    if all("hong meiling" in w for w in words):
        uc += ", " + MEI_UC + ", loli, child"
        if all("no hat" in w for w in words):
            uc += ", hat, beret"
    if not any("izayoi sakuya" in w for w in words):
        uc += ", maid headdress, maid apron"
    return uc


def main():
    seeds = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "1125201").split(",")]
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    for sid, (frame, light, chars) in P.items():
        if only and sid not in only:
            continue
        (D / f"{sid}.txt").write_text(f"{frame}, {light}, {STYLE}")
        (D / f"{sid}-uc.txt").write_text(uc_for(frame, chars))
        for s in seeds:
            cmd = ["python3", "-I", "scripts/nai_gen.py", "gen", "--name", f"BD-{sid}", "--prompt-file", str(D / f"{sid}.txt"),
                   "--uc-file", str(D / f"{sid}-uc.txt"), "--model", "nai-diffusion-5-full", "--w", "1344", "--h", "768", "--seed", str(s)]
            for i, (c, x, y) in enumerate(chars):
                k = "" if i == 0 else str(i + 1)
                cmd += [f"--char{k}", c, f"--cx{k}", str(x), f"--cy{k}", str(y)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            print(sid, s, (r.stdout + r.stderr).strip().splitlines()[-1:], flush=True)


if __name__ == "__main__":
    main()
