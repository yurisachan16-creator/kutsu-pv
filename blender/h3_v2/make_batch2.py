#!/usr/bin/env python3
"""第二批 H3：分段动静（副歌1+间奏1、副歌2+间奏2+桥段+终段）里除已做 5 镜外的 65 镜。写首帧/提示词/run_list2.sh。"""
import importlib.util, json, math, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]; D = R / "blender/h3_v2"
sys.path.insert(0, str(R / "blender/greybox")); import shots
from PIL import Image
STY = ("Japanese 2D TV anime cut, keep the exact drawing style, linework, flat colors and lighting of the first frame. Limited 2D cel animation with small held poses "
       "between key drawings. Strictly no 3D render look, no CG smoothness, no morphing, no overly smooth interpolated motion.")
EXTRA = "One continuous shot with no cuts. Only the people already in the frame appear. Every object keeps its shape and nothing new appears."
ACT = {
 "S026": "The red-haired girl stands still at the side of the street while the crowd of people keeps flowing past her.",
 "S027": "The red-haired girl holds her deep bow; the passersby keep walking past without looking at her.",
 "S028": "The feet keep walking past on the stone street, one pair after another.",
 "S029": "The red-haired girl shakes the brass bell twice; the man in the gray robe walks straight past her without turning.",
 "S030": "The red-haired girl stands still at the roadside; an evening breeze gently moves her long hair and skirt.",
 "S031": "The small figure stands still on the empty night street; the street lamps glow steadily.",
 "S032": "Rain falls on the red-haired girl; she keeps standing and holds the bell to her chest; her wet hair sways slightly.",
 "S033": "Raindrops fall onto the small brass bell held in two hands; the hands tighten their grip a little.",
 "S034": "A leather shoe steps into the shallow puddle with a small splash of a few droplets, then the next foot follows. The water surface stays flat and simple.",
 "S035": "The red-haired girl slowly raises her eyes upward with a hopeful look; raindrops run down her wet hair.",
 "S036": "The man with the black umbrella walks past the red-haired girl without stopping; she turns her head to follow him with her eyes.",
 "S037": "The red-haired girl lowers her head further and her wet bangs fall over her eyes; rain keeps falling.",
 "S038": "The red-haired girl squeezes her eyes shut and lowers her head a little; a tear rolls down her cheek.",
 "S040": "The red-haired girl keeps her open hand reaching out into the rain; raindrops land on her palm and her fingers slowly curl in a little.",
 "S041": "The maid holding the black frilled parasol and the small girl walk slowly forward out of the street corner through the heavy rain.",
 "S042": "The two pairs of feet walk forward side by side through the wet street, step by step.",
 "S043": "The small red shoes take one last step and stop; the puddle ripples around them.",
 "S045": "The small girl with bat wings leans down closer to look at the brass bell; the red-haired girl looks up at her in surprise.",
 "S046": "The small girl with bat wings smiles faintly, then slowly turns her head away.",
 "S047": "The maid and the small girl under the black parasol keep walking away into the fog and slowly become fainter.",
 "S048": "The red-haired girl runs down the rainy lantern-lit street away from the camera, her long hair streaming behind her.",
 "S064": "The small red-haired girl stands still in front of the huge iron gate; a breeze moves her hair; clouds drift slowly.",
 "S065": "The red-haired girl shakes the brass bell twice toward the closed gate with a hopeful smile.",
 "S066": "The empty garden path stays quiet; the leaves on the trees sway slightly in the wind.",
 "S067": "The red-haired girl settles down against the brick pillar, rests the bell in her lap and nods to herself with a determined smile.",
 "S068": "The red-haired girl stands straight beside the gate like a guard; her hair and skirt sway gently in the breeze.",
 "S069": "Heavy rain pours down on the red-haired girl standing guard beside the gate; she does not move.",
 "S070": "Snow keeps falling on the red-haired girl standing guard in front of the gate; she holds the bell and stays still.",
 "S071": "The red-haired girl waves her arm to shoo away the ice fairy; the fairy dodges back with a grin.",
 "S072": "The red-haired girl quickly turns her head back over her shoulder in surprise.",
 "S073": "The small red shoes walk a few steps along the stone garden path beyond the iron bars.",
 "S074": "The red-haired girl grips the iron bars tighter and leans closer, holding her breath with wide eyes.",
 "S075": "The small girl with the parasol keeps walking away along the garden path toward the mansion and grows smaller.",
 "S076": "The red-haired girl lowers her head in disappointment; her hand slides slightly down the iron bar.",
 "S077": "The red-haired girl keeps her palm pressed against the closed iron gate and slowly closes her eyes.",
 "S078": "The hand stays pressed against the iron bars and the fingers slowly curl around one bar.",
 "S079": "The red-haired girl sleeps against the brick pillar; snow keeps falling; her chest rises and falls slowly.",
 "S080": "The red-haired girl sleeps leaning against the pillar; snow falls gently; she breathes slowly; the brass bell rests in her lap.",
 "S081": "The small girl behind the lit window looks down quietly; the curtain sways slightly; snow falls outside.",
 "S082": "The huge iron gate slowly swings open by itself and warm golden light pours out through the opening.",
 "S083": "The silhouetted small girl in the bright light slowly reaches her hand closer toward the viewer with a gentle smile.",
 "S084": "The red-haired girl walks forward through the open doorway into the warm bright room; her hand is held by a small hand reaching in from the edge of the frame. Only the red-haired girl appears.",
 "S086": "The red-haired girl in the armchair pulls the blanket around her shoulders and smiles peacefully; the fire flickers.",
 "S087": "The red-haired girl slowly blinks awake; a little snow falls from her hair.",
 "S088": "The snow-covered gate stands quiet; a few snowflakes drift down in the still morning air.",
 "S089": "The huge iron gate in front of the sitting girl swings open; she looks up.",
 "S091": "The red-haired girl rises from one knee to her feet in the snow, clutching the bell to her chest. The background stays exactly the same.",
 "S092": "The small girl with bat wings looks up at the red-haired girl with a faint smile; the red-haired girl holds the bell nervously; the maid holds the parasol still.",
 "S093": "The red-haired girl raises the golden bell a little higher with both hands and takes a deep breath.",
 "S094": "The red-haired girl swings the golden bell above her head with all her strength, ringing it again and again, smiling with eyes closed.",
 "S095": "The small girl with bat wings listens with closed eyes and her gentle smile slowly widens.",
 "S096": "The red-haired girl slowly shakes her head with an embarrassed sad smile and looks down.",
 "S097": "The small girl with bat wings reaches her hand toward the kneeling red-haired girl; the red-haired girl looks at the offered hand.",
 "S099": "The red-haired girl and the small girl with bat wings walk forward hand in hand through the open gate.",
 "S100": "The red-haired girl stands proudly at attention beside the gate and puffs out her chest with a big smile.",
 "S101": "The red-haired gate guard dozes while standing and her head nods down; the maid beside her keeps her hands on her hips and glares.",
 "S102": "The red-haired girl blocks the ice fairy's playful punch with her forearm and laughs.",
 "S103": "The red-haired girl turns her head quickly, listening.",
 "S104": "Two pairs of feet walk forward along the dirt road.",
 "S105": "The shrine maiden and the witch walk up the road toward the gate; the gate guard turns to face them.",
 "S106": "The red-haired girl straightens up and breaks into a bright smile.",
 "S107": "The red-haired girl rings the brass bell hanging on the pillar and opens her other arm in welcome.",
 "S108": "The red-haired girl holds her polite bow at the gate and stays bowed. The camera does not move.",
 "S109": "The red-haired girl reaches out her hand with a warm smile; the shrine maiden walks closer and looks at her hand.",
 "S110": "The witch on the broom flies fast over the gate guard's head; the gate guard's hair and skirt blow in the wind.",
}
picks = json.load(open(R / "prompts/nai/board/picks.json")); ka = json.load(open(R / "prompts/nai/keyart/picks.json"))
def src(sid):
    p = picks[sid]
    if p.startswith("board/keyart/img/"):
        k = pathlib.Path(p).stem; return R / f"assets/nai/KA-{k}-s{ka[k]}.png"
    return R / p
S = shots.SHOTS; lines = []
for i, s in enumerate(S):
    sid = s["id"]
    if sid not in ACT: continue
    dur = (S[i + 1]["start"] if i + 1 < len(S) else 376.58) - s["start"]
    n = max(124, 17 * math.ceil((dur * 24 + 4 - 5) / 17) + 5)
    im = Image.open(src(sid)).convert("RGB"); assert im.size == (1344, 768), sid
    im.save(D / f"frames/{sid}.jpg", quality=95)
    body = f"Begin in the composition of <Picture 1>. {ACT[sid]} {EXTRA} Complete the beat by {max(0.4, dur - 0.2):.1f} seconds and let the final state continue."
    (D / f"prompts/{sid}.txt").write_text(f"For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.\n\n"
                                          f"integrated_multimodal_description: [Shot 1] {STY} {body}\n\noverall_soundscape: Quiet ambience matching the scene.\n\nnon_diegetic_music: N/A\n")
    lines.append(f'run "{sid}_a" {sid} 20261126 {n}')
(D / "run_list2.sh").write_text("#!/bin/bash\n# 第二批 65 镜：服务器本机串行（只用 8190，一次一条）。\ncd \"$(dirname \"$0\")\"\n"
    'run() { [ -f "out_$1.mp4" ] && return; python3 -I run_i2v.py 8190 "$1" "frames/$2.jpg" "prompts/$2.txt" --w 1344 --h 768 --seed "$3" --len "$4" >> run2.log 2>&1 || echo "$(date +%T) $1 失败" >> run2.log; }\n'
    + "\n".join(lines) + '\necho "$(date +%T) 全部结束" >> run2.log\n')
print(len(lines), "镜；长于 124 帧的：", [l.split()[1] + ":" + l.split()[-1] for l in lines if int(l.split()[-1]) > 124])
