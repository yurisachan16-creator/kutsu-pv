"""眼睛成圈的 5 镜：改构图（S047/S085 背影；S090/S105/S110 推近半身）重出 NovelAI 首帧。
从项目的 prompts/nai/board/gen.py 读角色词与光色（只读，不改项目代码），提示词与负面词写到同目录 ring_fix/，图输出到项目 assets/nai/BD-Sxxxr-s种子.png。
用法（cwd=项目根）：python3 -I prompts/nai/board/ring_fix_gen.py 种子,种子 [S047,S090]"""
import importlib.util, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent / "ring_fix"; HERE.mkdir(exist_ok=True)
spec = importlib.util.spec_from_file_location("bd", "prompts/nai/board/gen.py")
bd = importlib.util.module_from_spec(spec); spec.loader.exec_module(bd)
mod = bd.mod
BACK = "from behind, back view, facing away"
P = {
 "S047": ("2girls, 1.5::from behind, back view, full body::, a maid holding a black frilled parasol over a small girl with bat wings, both facing away from the viewer, "
          "standing still on a rainy lantern-lit street, thick white fog drifting around them, no faces visible", bd.RAIN,
          [(mod(bd.REM, BACK), .42, .6), (mod(bd.SAK_P, BACK), .58, .55)]),
 "S085": ("2girls, 1.5::from behind, back view, full body::, walking hand in hand away from the viewer down a long bright corridor toward warm light, "
          "joined hands in the center, no faces visible", bd.DREAM,
          [(mod(bd.MEI0, BACK), .42, .55), (mod(bd.REM, BACK), .57, .6)]),
 "S090": ("2girls, 1.4::cowboy shot::, a maid holding a black parasol over a small girl with bat wings, stepping out through an open black iron gate, "
          "snowy ground, calm faces", bd.SNOWMORN,
          [(mod(bd.REM, "calm faint smile, looking ahead"), .4, .55), (mod(bd.SAK_P, "calm face, looking ahead"), .64, .5)]),
 "S105": ("2girls, 1.4::cowboy shot::, a shrine maiden and a witch walking side by side toward the viewer on a sunny paved road, red brick wall and black iron gate behind", bd.DAY,
          [(mod(bd.REI, "looking ahead, calm"), .35, .5), (bd.MAR_W, .66, .5)]),
 "S110": ("1girl, solo, 1.4::cowboy shot, from side::, a witch riding a broom flying fast past the camera, big grin, wind blowing her blonde hair and dress, speed lines, "
          "blue sky, red brick gate pillar in the background", bd.DAY,
          [(mod(bd.MAR, "yellow eyes, detailed eyes"), .5, .45)]),
}
seeds = [int(x) for x in sys.argv[1].split(",")]
only = sys.argv[2].split(",") if len(sys.argv) > 2 else list(P)
for sid in only:
    frame, light, chars = P[sid]
    pf, uf = HERE / f"{sid}.txt", HERE / f"{sid}-uc.txt"
    pf.write_text(f"{frame}, {light}, {bd.STYLE}")
    uf.write_text(bd.uc_for(frame, chars) + (", face, looking at viewer, eyes" if "back view" in frame else ""))
    for s in seeds:
        cmd = ["python3", "-I", "scripts/nai_gen.py", "gen", "--name", f"BD-{sid}r", "--prompt-file", str(pf), "--uc-file", str(uf),
               "--model", "nai-diffusion-5-full", "--w", "1344", "--h", "768", "--seed", str(s)]
        for i, (c, x, y) in enumerate(chars):
            k = "" if i == 0 else str(i + 1)
            cmd += [f"--char{k}", c, f"--cx{k}", str(x), f"--cy{k}", str(y)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(sid, s, (r.stdout + r.stderr).strip().splitlines()[-1:], flush=True)
