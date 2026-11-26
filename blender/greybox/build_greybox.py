"""白膜分镜搭建：读 shots.py，每镜一个独立小舞台（沿 x 相隔 400 米），简模人偶 + 简单场景 + 机位，按一拍二打关键帧。
用法：blender -b --factory-startup -P build_greybox.py -- [--save 路径.blend] [--only S001,S002]"""
import bpy, math, sys, os, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import SHOTS, END

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = argv[argv.index("--save") + 1] if "--save" in argv else None
ONLY = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None
FPS, STEP = 24, 2
def F(t): return int(round(t * FPS)) + 1
R = math.radians
def clamp(u): return max(0.0, min(1.0, u))
def ease(u): return 0.5 - 0.5 * math.cos(math.pi * clamp(u))
def lerp(a, b, u): return a + (b - a) * u

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'CONSTANT'
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END) - 1
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_shadows = True; sh.shadow_intensity = 0.35
sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_object_outline = True; sh.object_outline_color = (0.1, 0.1, 0.12)
sc.display.render_aa = '5'
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.view_settings.view_transform = 'Standard'
W = bpy.data.worlds.new("W"); sc.world = W

WHITE, GROUND, DARK, WATER = (0.9, 0.9, 0.88, 1), (0.66, 0.66, 0.64, 1), (0.42, 0.42, 0.44, 1), (0.62, 0.68, 0.74, 1)
BODY, SKIN, GOLD = (0.95, 0.94, 0.92, 1), (0.98, 0.95, 0.9, 1), (1.0, 0.78, 0.25, 1)
TOD = {"night": (0.05, 0.07, 0.15), "rain": (0.18, 0.21, 0.29), "dawn": (0.62, 0.58, 0.68), "day": (0.72, 0.8, 0.88), "dusk": (0.88, 0.56, 0.38),
       "fog": (0.66, 0.68, 0.7), "snow": (0.32, 0.36, 0.46), "dream": (0.98, 0.96, 0.9)}
FONT = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Unicode.ttf")

def base(kind):
    {"cube": lambda: bpy.ops.mesh.primitive_cube_add(size=1), "cyl": lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.5, depth=1),
     "sph": lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.5),
     "cone": lambda: bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.5, radius2=0, depth=1),
     "frust": lambda: bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.5, radius2=0.28, depth=1),
     "tor": lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.03, major_segments=48, minor_segments=8),
     "plane": lambda: bpy.ops.mesh.primitive_plane_add(size=1)}[kind]()
    o = bpy.context.active_object; m = o.data; m.name = kind
    if kind in ("sph", "cyl", "cone", "frust", "tor"): m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    bpy.data.objects.remove(o); return m
M = {k: base(k) for k in ("cube", "cyl", "sph", "cone", "frust", "tor", "plane")}
CUR = None
def ob(kind, loc=(0, 0, 0), scl=(1, 1, 1), rot=(0, 0, 0), col=WHITE, parent=None, name="o"):
    o = bpy.data.objects.new(name, M[kind]); CUR.objects.link(o)
    o.location = loc; o.scale = scl; o.rotation_euler = [R(a) for a in rot]; o.color = col
    if parent: o.parent = parent
    return o
def empty(loc=(0, 0, 0), parent=None, name="e"):
    o = bpy.data.objects.new(name, None); CUR.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def W3(O, x, y, z): return (O[0] + x, O[1] + y, z)

# ───────── 场景 ─────────
def buildings(O, xs, y0, y1, depth=4, h=(5, 8), doors=True, seed=0):
    rnd = random.Random(seed)
    for side in xs:
        y = y0
        while y < y1:
            L = rnd.uniform(4, 7); H = rnd.uniform(*h); fx = side + (depth / 2 if side > 0 else -depth / 2)
            ob("cube", W3(O, fx, y + L / 2, H / 2), (depth, L - 0.2, H), col=WHITE)
            if doors: ob("cube", W3(O, side - (0.02 if side > 0 else -0.02), y + L / 2, 1.05), (0.06, 1.0, 2.1), col=DARK)
            ob("cube", W3(O, side + (-0.4 if side > 0 else 0.4), y + L / 2, 2.6), (0.9, L - 0.2, 0.08), col=WHITE)
            y += L
def set_alley(O):
    ob("plane", W3(O, 0, 20, 0), (40, 80, 1), col=GROUND); buildings(O, (-3.2, 3.2), -10, 45, seed=1)
    ob("cube", W3(O, 0, 47, 5), (8, 1, 10))
def set_street(O):
    ob("plane", W3(O, 0, 15, 0), (50, 80, 1), col=GROUND); buildings(O, (-5.2, 5.2), -14, 40, h=(6, 10), seed=2)
def set_corner(O):
    ob("plane", W3(O, 0, 0, 0), (40, 40, 1), col=GROUND)
    ob("cube", W3(O, 0, 4.5, 3), (12, 3, 6)); ob("cube", W3(O, -5, -2, 3), (3, 10, 6))
    ob("cyl", W3(O, 1.4, 0.8, 1.6), (0.12, 0.12, 3.2), col=DARK); ob("sph", W3(O, 1.4, 0.8, 3.3), (0.35, 0.35, 0.35), col=(1, 0.95, 0.75, 1))
def set_junk(O):
    ob("plane", W3(O, 0, 5, 0), (40, 40, 1), col=GROUND); buildings(O, (-9,), -5, 20, doors=False, seed=3); buildings(O, (9,), -5, 20, doors=False, seed=4)
    rnd = random.Random(5)
    for x, y in ((-3, 3), (3.2, 3.4), (4, -1)): ob("cube", W3(O, x, y, 0.4), (1.6, 0.8, 0.8))
    for i in range(40):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 1.3); s = rnd.uniform(0.15, 0.45)
        ob(rnd.choice(["cube", "cyl", "sph"]), W3(O, math.cos(a) * r, 2.6 + math.sin(a) * r * 0.7, s / 2 + rnd.uniform(0, 0.5) * (1.3 - r)), (s, s * rnd.uniform(0.6, 1.4), s), rot=(rnd.uniform(0, 40), rnd.uniform(0, 40), rnd.uniform(0, 90)), col=(0.78, 0.76, 0.72, 1))
def set_doors(O):
    ob("plane", W3(O, 3, 0, 0), (40, 40, 1), col=GROUND); ob("cube", W3(O, 3, 2.6, 2.5), (13, 5, 5))
    ds = {}
    for i, x in enumerate((0, 3, 6)):
        ob("cube", W3(O, x, 0.1, 1.05), (1.1, 0.04, 2.2), col=DARK)
        hinge = empty(W3(O, x - 0.5, 0.06, 0), name=f"door{i}"); ob("cube", (0.5, -0.03, 1.05), (1, 0.06, 2.1), parent=hinge)
        hinge.rotation_euler.z = R(75); ds[f"door{i}"] = hinge
    return ds
def set_skyline(O):
    ob("plane", W3(O, 0, 50, 0), (200, 200, 1), col=GROUND); rnd = random.Random(6)
    for i in range(70):
        x, y = rnd.uniform(-45, 45), rnd.uniform(22, 95); h = rnd.uniform(3, 14)
        if abs(x - 6) < 4 and abs(y - 60) < 4: continue
        ob("cube", W3(O, x, y, h / 2), (rnd.uniform(3, 7), rnd.uniform(3, 7), h))
    ob("cube", W3(O, 6, 60, 13), (4, 4, 26)); ob("cone", W3(O, 6, 60, 29), (5.5, 5.5, 6)); ob("cyl", W3(O, 6, 57.9, 21), (2.4, 2.4, 0.2), rot=(90, 0, 0), col=(1, 0.95, 0.8, 1))
    ob("cube", W3(O, -12, 72, 5), (14, 8, 10)); ob("cube", W3(O, 0, 10, 3), (6, 3, 6))
def set_dock(O):
    ob("plane", W3(O, 0, -10, 0), (60, 26, 1), col=GROUND); ob("plane", W3(O, 0, 30, -0.4), (120, 56, 1), col=WATER)
    ob("cube", W3(O, 6, 9, 0.6), (14, 4.5, 3)); ob("cube", W3(O, 4, 9, 2.8), (4, 3, 1.6)); ob("cyl", W3(O, 7, 9, 6), (0.25, 0.25, 9), col=DARK)
    ob("cube", W3(O, 3, 5.4, 0.9), (0.9, 3.2, 0.1), rot=(-22, 0, 0)); rnd = random.Random(7)
    for i in range(8): ob("cube", W3(O, rnd.uniform(-8, -2), rnd.uniform(-3, 1.5), 0.4), (0.8, 0.8, 0.8))
    for x in (-6, -2, 2): ob("cyl", W3(O, x, 2.6, 0.4), (0.3, 0.3, 0.8), col=DARK)
def set_ship(O):
    ob("plane", W3(O, 0, 0, -2.5), (300, 300, 1), col=WATER); ob("cube", W3(O, 0, -2, -1.2), (4, 12, 2.4))
    ob("cube", W3(O, 0, 5.2, -1.2), (2.83, 2.83, 2.4), rot=(0, 0, 45)); ob("plane", W3(O, 0, -2, 0.01), (4, 12, 1), col=(0.75, 0.72, 0.68, 1))
    for x in (-1.95, 1.95): ob("cube", W3(O, x, -1, 0.5), (0.06, 10, 0.06))
    ob("cyl", W3(O, 0, -5, 4), (0.25, 0.25, 8), col=DARK)
def set_roof(O):
    ob("cube", W3(O, 0, 0, -0.5), (6, 6, 1)); rnd = random.Random(8)
    for i in range(40):
        x, y = rnd.uniform(-25, 25), rnd.uniform(-10, 40)
        if abs(x) < 4 and abs(y) < 4: continue
        top = rnd.uniform(-4, -0.5) if abs(y - 25) > 3 else 0; ob("cube", W3(O, x, y, top - 4), (rnd.uniform(3, 6), rnd.uniform(3, 6), 8))
    ob("cube", W3(O, 0, 25, -0.5), (6, 6, 1)); [ob("cube", W3(O, x, 25.6, 1.5), (0.6, 0.6, 3)) for x in (-1.4, 1.4)]
    ob("plane", W3(O, 0, 15, -8), (200, 200, 1), col=GROUND)
def set_window(O):
    ob("plane", W3(O, 0, 0, 0), (10, 8, 1), col=GROUND)
    for loc, s in (((-2.4, 2, 1.75), (3.2, 0.2, 3.5)), ((2.4, 2, 1.75), (3.2, 0.2, 3.5)), ((0, 2, 0.4), (1.6, 0.2, 0.8)), ((0, 2, 2.95), (1.6, 0.2, 1.1))):
        ob("cube", W3(O, *loc), s)
    ob("cube", W3(O, 0, 1.95, 1.6), (0.05, 0.05, 1.6), col=DARK); ob("cube", W3(O, 0, 1.95, 1.6), (1.6, 0.05, 0.05), col=DARK)
    ob("sph", W3(O, 3, 40, 12), (4, 4, 4), col=(1, 1, 0.9, 1)); ob("cube", W3(O, -1.1, 1.85, 1.6), (0.5, 0.1, 2.6), col=(0.8, 0.7, 0.75, 1)); ob("cube", W3(O, 1.1, 1.85, 1.6), (0.5, 0.1, 2.6), col=(0.8, 0.7, 0.75, 1))
def set_boundary(O):
    ob("plane", W3(O, 0, 20, -1), (300, 300, 1), col=WATER)
    ob("tor", W3(O, 0, 20, 5), (24, 24, 24), rot=(90, 0, 0), col=(1, 1, 1, 1)); ob("tor", W3(O, 0, 20, 5), (18, 18, 18), rot=(90, 0, 0), col=(1, 0.95, 0.85, 1))
    ship = empty(W3(O, 0, -15, 0), name="bship"); ob("cube", (0, 0, 0), (2, 6, 1.2), parent=ship); ob("cyl", (0, -1, 2.5), (0.15, 0.15, 4), parent=ship, col=DARK)
    return {"bship": ship}
def set_forest(O):
    ob("plane", W3(O, 0, 10, 0), (60, 80, 1), col=GROUND); ob("plane", W3(O, 0, 10, 0.01), (1.6, 80, 1), col=(0.8, 0.78, 0.72, 1)); rnd = random.Random(9)
    for i in range(46):
        side = rnd.choice((-1, 1)); x, y = side * rnd.uniform(1.8, 12), rnd.uniform(-8, 40); h = rnd.uniform(3, 6)
        ob("cyl", W3(O, x, y, h * 0.25), (0.3, 0.3, h * 0.5), col=DARK); ob("cone", W3(O, x, y, h * 0.75), (2, 2, h * 0.7), col=(0.95, 0.85, 0.88, 1))
def set_lake(O):
    ob("plane", W3(O, 0, -10, 0), (120, 23, 1), col=GROUND); ob("plane", W3(O, 0, 40, -0.2), (200, 78, 1), col=WATER)
    ob("cube", W3(O, 0, 66, 7), (34, 12, 14)); ob("cube", W3(O, 0, 66, 12), (6, 6, 24)); ob("cone", W3(O, 0, 66, 26), (8, 8, 5))
    for x in (-18, 18): ob("cyl", W3(O, x, 66, 10), (6, 6, 20)); ob("cone", W3(O, x, 66, 22.5), (7, 7, 5))
    ob("cube", W3(O, 0, 56, 1.5), (50, 0.6, 3)); ob("plane", W3(O, 0, 60, 0), (60, 16, 1), col=GROUND)
def set_gate(O):
    ob("plane", W3(O, 0, 5, 0), (60, 60, 1), col=GROUND); ob("plane", W3(O, 0, 9, 0.01), (2.4, 18, 1), col=(0.8, 0.79, 0.76, 1))
    for x0, x1 in ((-16, -2.4), (2.4, 16)): ob("cube", W3(O, (x0 + x1) / 2, 0, 1.6), (abs(x1 - x0), 0.5, 3.2))
    for x in (-2.0, 2.0): ob("cube", W3(O, x, 0, 1.9), (0.8, 0.8, 3.8)); ob("sph", W3(O, x, 0, 4.0), (0.45, 0.45, 0.45), col=(1, 0.95, 0.75, 1))
    leaves = {}
    for side, hx in (("L", -1.6), ("R", 1.6)):
        hinge = empty(W3(O, hx, 0, 0), name=f"leaf{side}"); d = 1 if side == "L" else -1
        for k in range(8): ob("cyl", (d * (0.1 + k * 0.2), 0, 1.45), (0.05, 0.05, 2.8), parent=hinge, col=DARK)
        for z in (0.12, 2.75, 1.5): ob("cube", (d * 0.8, 0, z), (1.6, 0.06, 0.08), parent=hinge, col=DARK)
        leaves[side] = hinge
    ob("cube", W3(O, 0, 19, 6.5), (30, 6, 13))
    for x in (-10, -6, 6, 10):
        for z in (3, 8.5): ob("cube", W3(O, x, 15.97, z), (1.4, 0.05, 2.2), col=DARK)
    ob("cube", W3(O, 3, 15.97, 9.3), (1.8, 0.05, 2.6), col=(1, 0.92, 0.7, 1)); ob("cube", W3(O, 3, 15.4, 7.95), (2.6, 1.2, 0.15))
    ob("cube", W3(O, 0, 15.6, 1.8), (4, 0.8, 3.6), col=DARK)
    return {"leafL": leaves["L"], "leafR": leaves["R"]}
def set_dream(O):
    ob("plane", W3(O, 0, 8, 0), (80, 80, 1), col=(0.96, 0.95, 0.92, 1))
    for x in (-0.75, 0.75): ob("cube", W3(O, x, 0, 1.25), (0.15, 0.15, 2.5))
    ob("cube", W3(O, 0, 0, 2.55), (1.65, 0.15, 0.15)); hinge = empty(W3(O, -0.68, 0, 0), name="dreamdoor"); ob("cube", (0.68, 0, 1.2), (1.36, 0.05, 2.4), parent=hinge)
    rnd = random.Random(10)
    for i in range(18): ob("sph", W3(O, rnd.uniform(-12, 12), rnd.uniform(4, 30), rnd.uniform(1, 7)), (0.5, 0.5, 0.5), col=(1, 0.97, 0.88, 1))
    ob("cube", W3(O, 0, 16, 1.5), (6, 0.3, 3)); ob("cube", W3(O, 0, 15.6, 1.6), (1.4, 0.05, 1.2), col=(1, 0.9, 0.6, 1))
    return {"dreamdoor": hinge}
SETS = {"alley": set_alley, "street": set_street, "corner": set_corner, "junk": set_junk, "doors": set_doors, "skyline": set_skyline, "dock": set_dock,
        "ship": set_ship, "roof": set_roof, "window": set_window, "boundary": set_boundary, "forest": set_forest, "lake": set_lake, "gate": set_gate, "dream": set_dream}

# ───────── 人偶 ─────────
HEIGHT = {"girl": 1.45, "meiling": 1.7, "remilia": 1.15, "sakuya": 1.65, "reimu": 1.55, "marisa": 1.5, "fairy": 0.85, "passer": 1.72, "child": 1.1}
HAIR = {"girl": (0.9, 0.42, 0.38, 1), "meiling": (0.9, 0.42, 0.38, 1), "remilia": (0.72, 0.74, 0.95, 1), "sakuya": (0.86, 0.9, 0.98, 1),
        "reimu": (0.35, 0.3, 0.3, 1), "marisa": (0.98, 0.88, 0.5, 1), "fairy": (0.6, 0.85, 0.98, 1), "passer": (0.55, 0.55, 0.55, 1), "child": (0.5, 0.45, 0.4, 1)}
FEMALE = {"girl", "meiling", "remilia", "sakuya", "reimu", "marisa", "fairy"}
def mannequin(a, O):
    who = a["who"]; s = HEIGHT[who] / 1.7; z0 = 8.2 if a.get("upstairs") else 0
    root = empty(W3(O, a["p"][0], a["p"][1], z0), name=f"{who}"); root.scale = (s, s, s); root.rotation_euler.z = R(a["r"])
    pel = empty((0, 0, 0.92), root); ch = empty((0, 0, 0), pel)
    bodyc = (1, 1, 0.9, 1) if a.get("glow") else BODY
    ob("cyl", (0, 0, 0.28), (0.32, 0.22, 0.56), parent=ch, col=bodyc)
    hd = empty((0, 0, 0.58), ch); ob("sph", (0, 0, 0.13), (0.24, 0.24, 0.27), parent=hd, col=SKIN); ob("sph", (0.05, -0.112, 0.12), (0.035, 0.02, 0.045), parent=hd, col=(0.12, 0.12, 0.16, 1)); ob("sph", (-0.05, -0.112, 0.12), (0.035, 0.02, 0.045), parent=hd, col=(0.12, 0.12, 0.16, 1))
    hc = HAIR[who]
    piv = {"root": root, "pel": pel, "ch": ch, "hd": hd}
    for side, x in (("aL", 0.21), ("aR", -0.21)):
        p = empty((x, 0, 0.5), ch); ob("cyl", (0, 0, -0.3), (0.085, 0.085, 0.6), parent=p, col=bodyc); piv[side] = p
    piv["hand"] = empty((0, 0, -0.62), piv["aR"])
    for side, x in (("lL", 0.09), ("lR", -0.09)):
        p = empty((x, 0, 0), pel); ob("cyl", (0, 0, -0.45), (0.12, 0.12, 0.9), parent=p, col=bodyc); ob("cube", (0, -0.04, -0.9), (0.1, 0.2, 0.07), parent=p, col=DARK); piv[side] = p
    if who in FEMALE: ob("frust", (0, 0, -0.2), (0.56, 0.5, 0.46), parent=pel, col=bodyc)
    if who in ("girl", "meiling"):
        ob("cube", (0, 0.1, -0.1), (0.27, 0.07, 0.75), parent=hd, col=hc); ob("sph", (0, 0.045, 0.2), (0.26, 0.24, 0.2), parent=hd, col=hc)
        for x in (0.11, -0.11): ob("cyl", (x, -0.06, -0.06), (0.035, 0.035, 0.34), parent=hd, col=hc)
    elif who == "remilia":
        ob("sph", (0, 0.045, 0.2), (0.26, 0.24, 0.2), parent=hd, col=hc); ob("sph", (0, 0, 0.26), (0.32, 0.32, 0.14), parent=hd, col=WHITE)
        for d in (1, -1): ob("cube", (d * 0.22, 0.14, 0.42), (0.4, 0.02, 0.2), rot=(0, d * 25, d * 25), parent=ch, col=(0.38, 0.33, 0.42, 1))
    elif who == "sakuya":
        ob("sph", (0, 0.045, 0.2), (0.26, 0.24, 0.2), parent=hd, col=hc); ob("cube", (0, -0.02, 0.27), (0.2, 0.06, 0.025), parent=hd, col=WHITE)
        for x in (0.1, -0.1): ob("cyl", (x, -0.07, 0.0), (0.03, 0.03, 0.2), parent=hd, col=hc)
    elif who == "reimu":
        ob("sph", (0, 0.045, 0.2), (0.26, 0.24, 0.2), parent=hd, col=hc)
        for d in (1, -1): ob("cube", (d * 0.12, 0.08, 0.3), (0.18, 0.04, 0.14), rot=(0, 0, d * 20), parent=hd, col=(0.95, 0.35, 0.35, 1))
    elif who == "marisa":
        ob("sph", (0, 0.045, 0.2), (0.26, 0.24, 0.2), parent=hd, col=hc); ob("cyl", (0, 0, 0.24), (0.55, 0.55, 0.02), parent=hd, col=(0.2, 0.2, 0.22, 1))
        ob("cone", (0, 0.02, 0.44), (0.28, 0.28, 0.42), parent=hd, col=(0.2, 0.2, 0.22, 1))
    elif who == "fairy":
        ob("sph", (0, 0.045, 0.2), (0.26, 0.24, 0.2), parent=hd, col=hc)
        for d in (1, -1): ob("cube", (d * 0.2, 0.12, 0.35), (0.3, 0.02, 0.2), rot=(0, d * 30, 0), parent=ch, col=(0.85, 0.95, 1, 1))
    else:
        ob("sph", (0, 0.045, 0.2), (0.26, 0.24, 0.2), parent=hd, col=hc)
        if who == "passer": ob("cyl", (0, 0, 0.27), (0.25, 0.25, 0.09), parent=hd, col=DARK)
    if who == "meiling" or a.get("hat_at") is not None:
        b1 = ob("cyl", (0, 0.01, 0.26), (0.32, 0.32, 0.07), parent=hd, col=(0.55, 0.65, 0.5, 1)); b2 = ob("cube", (0, -0.15, 0.27), (0.05, 0.015, 0.05), parent=hd, col=GOLD)
        piv["beret"] = (b1, b2)
    if a.get("bell") if "bell" in a else who in ("girl",):
        ob("cone", (0, 0, -0.07), (0.15, 0.15, 0.17), parent=piv["hand"], col=GOLD)
    if a.get("parasol"):
        ob("cone", (0, 0, 2.05), (1.5, 1.5, 0.35), parent=root, col=(0.85, 0.75, 0.82, 1)); ob("cyl", (0, 0, 1.5), (0.03, 0.03, 1.1), parent=root, col=DARK)
    if a["pose"] == "broom":
        ob("cyl", (0, 0, 0.85), (0.05, 0.05, 1.6), rot=(90, 0, 0), parent=root, col=DARK); ob("cone", (0, 0.85, 0.85), (0.3, 0.3, 0.4), rot=(-90, 0, 0), parent=root, col=(0.85, 0.75, 0.5, 1))
    return piv

ZERO = {"pel": 0.92, "ch": (0, 0, 0), "hd": (0, 0, 0), "aL": (0, -8, 0), "aR": (0, 8, 0), "lL": (0, 0, 0), "lR": (0, 0, 0)}
POSES = {
    "stand": {}, "hold": {"aR": (-75, 0, 15)}, "hug": {"aL": (-55, 0, -28), "aR": (-55, 0, 28)}, "reach": {"aR": (-85, 0, 0)},
    "sit": {"pel": 0.45, "lL": (-88, 0, 0), "lR": (-88, 0, 0)},
    "sit_hug": {"pel": 0.45, "lL": (-88, 0, 0), "lR": (-88, 0, 0), "aL": (-55, 0, -28), "aR": (-55, 0, 28)},
    "huddle": {"pel": 0.4, "lL": (-130, 0, 0), "lR": (-130, 0, 0), "ch": (25, 0, 0), "aL": (-65, 0, -22), "aR": (-65, 0, 22), "hd": (12, 0, 0)},
    "crouch": {"pel": 0.5, "lL": (-115, 0, 0), "lR": (-115, 0, 0), "ch": (40, 0, 0), "aL": (-70, 0, 0), "aR": (-70, 0, 0)},
    "sleep": {"pel": 0.45, "lL": (-88, 0, 0), "lR": (-88, 0, 0), "ch": (6, 14, 0), "hd": (25, 12, 0), "aL": (-35, 0, -12), "aR": (-35, 0, 12)},
    "stance": {"pel": 0.76, "lL": (0, -24, 0), "lR": (0, 24, 0), "aL": (-90, 0, -6), "aR": (-90, 0, 6)},
    "point": {"aR": (0, 92, 0)}, "grip": {"aL": (-95, 0, -12), "aR": (-95, 0, 12)}, "parasol_hold": {"aR": (-125, 0, 20)},
    "broom": {"lL": (-70, 0, 0), "lR": (-70, 0, 0), "aL": (-60, 0, -10), "aR": (-60, 0, 10)},
}
def addv(a, b): return tuple(x + y for x, y in zip(a, b))
def blend(a, b, w): return {k: (lerp(a[k], b[k], w) if isinstance(a[k], float) else tuple(lerp(x, y, w) for x, y in zip(a[k], b[k]))) for k in a}
def pose_of(name, a):
    st = dict(ZERO); st.update(POSES[name])
    if "hd" in a and not isinstance(a.get("hd"), tuple): st["hd"] = (a["hd"], 0, 0)
    return st
def state(a, t, D):
    st = pose_of(a["pose"], a); x, y = a["p"]; z = 8.2 if a.get("upstairs") else 0.0; rz = a["r"]; tw = TWO = math.tau
    for act in a["act"]:
        k = act[0]; at = act[1] if len(act) > 1 else 0.0; u = t - at
        if k in ("walk", "run", "flee") and "to" in a:
            tx, ty = a["to"]; spd = clamp(u / max(0.1, D - at)) if u > 0 else 0.0
            if k == "flee": spd = ease(u / 0.8) if u > 0 else 0
            if u > 0:
                x, y = lerp(a["p"][0], tx, spd), lerp(a["p"][1], ty, spd); rz = math.degrees(math.atan2(tx - a["p"][0], -(ty - a["p"][1])))
                fr, amp = (3.0, 42) if k != "walk" else (1.8, 24); ph = math.sin(tw * fr * u)
                st["lL"] = (amp * ph, 0, 0); st["lR"] = (-amp * ph, 0, 0); st["pel"] = st["pel"] + 0.02 * abs(ph)
                if a["pose"] not in ("hold", "reach", "parasol_hold", "hug"): st["aL"] = (-0.6 * amp * ph, -8, 0); st["aR"] = (0.6 * amp * ph, 8, 0)
                if k != "walk": st["ch"] = (15, 0, 0)
        elif k == "fly" and "to" in a:
            w = ease(u / 0.9) if u > 0 else 0; x, y = lerp(a["p"][0], a["to"][0], w), lerp(a["p"][1], a["to"][1], w); z = lerp(0.3, a.get("z1", 2.5), w)
        elif k == "shiver": st["ch"] = addv(st["ch"], (0, 3 * math.sin(tw * 6 * t), 0))
        elif k == "lookup": st["hd"] = addv(st["hd"], (-25 * ease(u / 0.6), 0, 0))
        elif k == "headdown": st["hd"] = addv(st["hd"], (25 * ease(u / 0.6), 0, 0))
        elif k == "tilt": st["hd"] = addv(st["hd"], (0, 15, 0))
        elif k == "ring":
            amp = act[2] if len(act) > 2 else 1.0
            if u > 0: st["aR"] = (-80 + 18 * amp * math.sin(tw * 5 * u), 0, 15)
        elif k == "dig": st["aL"] = (-65 + 25 * math.sin(tw * 2 * t), 0, 0); st["aR"] = (-65 - 25 * math.sin(tw * 2 * t), 0, 0)
        elif k == "rub": st["aL"] = (-72, 0, -10 + 25 * math.sin(tw * 3 * t))
        elif k == "raise_bell": st["aR"] = (lerp(-40, -115, ease(u / 1.0)), 0, 10)
        elif k == "raise_reach": st["aR"] = (lerp(-10, -88, ease(u / 1.2)), 0, 0)
        elif k == "bow_act": st["ch"] = addv(st["ch"], (40 * math.sin(math.pi * clamp(u / 1.4)), 0, 0))
        elif k == "lean": st["ch"] = addv(st["ch"], (30 * ease(u / 0.8), 0, 0))
        elif k == "turn": rz += act[2] * ease(u / 0.6)
        elif k == "stand_up": st = blend(st, pose_of("stand", {}), ease(u / 0.8))
        elif k == "slide_sleep": st = blend(pose_of("stand", {}), pose_of("sleep", {}), ease(u / 1.6))
        elif k == "wake": st["hd"] = (lerp(25, -5, ease(u / 0.6)), 0, 0); st["ch"] = (lerp(6, 0, ease(u / 0.6)), 0, 0)
        elif k == "shake_head":
            if 0 < u < 1.6: st["hd"] = addv(st["hd"], (0, 0, 20 * math.sin(tw * 2.5 * u)))
        elif k == "kick": st["lR"] = (-95 * math.sin(math.pi * clamp(u / 0.5)), 0, 0)
        elif k == "wave": st["aR"] = (0, 150 + 15 * math.sin(tw * 2 * t), 0)
        elif k == "chop": st["aR"] = ((-160 if u < 0 else lerp(-160, -60, clamp(u / 0.25))), 0, 0)
        elif k == "doze": st["hd"] = addv(st["hd"], (12 + 12 * math.sin(tw * 0.4 * t), 0, 0))
        elif k == "spin": rz += 360 * ease(u / 0.7)
    return st, (x, y, z), rz

def key(o, path, f, val):
    if path == "rotation_euler": o.rotation_euler = [R(v) for v in val]
    elif path == "location": o.location = val
    elif path == "z": o.location.z = val; path = "location"
    o.keyframe_insert(path, frame=f)
def animate_actor(a, piv, O, f0, f1):
    D = (f1 - f0) / FPS; frames = range(f0, f1, STEP) if a["act"] else [f0]
    for f in frames:
        t = (f - f0) / FPS; st, (x, y, z), rz = state(a, t, D)
        key(piv["root"], "location", f, W3(O, x, y, z)); piv["root"].rotation_euler.z = R(rz); piv["root"].keyframe_insert("rotation_euler", frame=f)
        key(piv["pel"], "z", f, st["pel"])
        for k in ("ch", "hd", "aL", "aR", "lL", "lR"): key(piv[k], "rotation_euler", f, st[k])
    if a.get("hat_at") is not None and "beret" in piv:
        for o in piv["beret"]:
            o.hide_render = True; o.keyframe_insert("hide_render", frame=f0); o.hide_render = False; o.keyframe_insert("hide_render", frame=f0 + int(a["hat_at"] * FPS))

# ───────── 机位、字幕、特效 ─────────
def cam_pos(c):
    az, el = R(c["az"]), R(c["el"]); t = Vector(c["t"])
    return t + c["d"] * Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))), t
def text_obj(body, parent, loc, size, col=(1, 1, 1, 1), name="txt"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.font = FONT; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu); CUR.objects.link(o); o.parent = parent; o.location = loc; o.color = col; return o
def setup_camera(s, O, f0, f1):
    c0 = s["cam"]; c1 = dict(c0); c1.update(c0.get("end", {}))
    cd = bpy.data.cameras.new(s["id"]); cd.lens = c0["lens"]; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_start = 0.01; cd.clip_end = 260
    cam = bpy.data.objects.new("CAM_" + s["id"], cd); CUR.objects.link(cam)
    D = f1 - f0
    for f in range(f0, f1, STEP):
        u = ease((f - f0) / max(1, D - 1)); c = {k: (lerp(c0[k], c1[k], u) if k in ("az", "el", "d", "lens") else [lerp(p, q, u) for p, q in zip(c0["t"], c1["t"])]) for k in ("t", "az", "el", "d", "lens")}
        pos, tgt = cam_pos(c); pos = pos + Vector((O[0], O[1], 0)); tgt = tgt + Vector((O[0], O[1], 0))
        cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    m = sc.timeline_markers.new(s["id"], frame=f0); m.camera = cam
    w = 0.1 * 18 / c0["lens"]; h = w * 9 / 16
    return cam, w, h
def falling(cam, w, h, kind, f0, f1):
    lens_w = w / 0.1; rnd = random.Random(hash(kind) & 0xffff); root = empty((0, 0, 0), cam); span = 2 * 8 * lens_w * 9 / 16 * 1.25
    for copy in (0, 1):
        for i in range(70 if kind == "rain" else 90):
            d = rnd.uniform(1.5, 8); x = rnd.uniform(-1.1, 1.1) * d * lens_w; y = rnd.uniform(0, span) + copy * span - span * 0.5
            if kind == "rain": ob("cyl", (x, y, -d), (0.012, 0.012, 0.35 * d / 4), parent=root, col=(0.86, 0.92, 1, 1))
            else: s0 = 0.035 * d / 4; ob("sph", (x, y, -d), (s0, s0, s0), parent=root, col=(1, 1, 1, 1))
    v = 9.0 if kind == "rain" else 1.2
    for f in range(f0, f1, STEP):
        t = (f - f0) / FPS; root.location = ((0.15 * math.sin(t) if kind == "snow" else 0), -((t * v) % span), 0); root.keyframe_insert("location", frame=f)
def flash(cam, w, h, f, n=4):
    p = ob("plane", (0, 0, -0.05), (w, h * 1.2, 1), parent=cam, col=(1, 1, 1, 1)); p.hide_render = True; p.keyframe_insert("hide_render", frame=1)
    p.hide_render = False; p.keyframe_insert("hide_render", frame=f); p.hide_render = True; p.keyframe_insert("hide_render", frame=f + n)
def pillar_bell(O, f0, f1, sway):
    br = ob("cube", W3(O, 2.0, -0.55, 2.75), (0.06, 0.3, 0.06), col=DARK); piv = empty(W3(O, 2.0, -0.62, 2.72))
    ob("cone", (0, 0, -0.16), (0.24, 0.24, 0.28), parent=piv, col=GOLD)
    ob("cube", W3(O, 2.0, -0.42, 1.75), (0.5, 0.04, 0.18), col=(0.95, 0.85, 0.55, 1))
    t = text_obj("紅美鈴", None, W3(O, 2.0, -0.445, 1.75), 0.11, col=(0.2, 0.15, 0.1, 1)); t.rotation_euler = (R(90), 0, 0)
    if sway:
        for f in range(f0, f1, STEP): piv.rotation_euler = (R(6 * math.sin((f - f0) / FPS * 2.2)), 0, 0); piv.keyframe_insert("rotation_euler", frame=f)

def hinge_anim(o, f0, at, a0, a1, dur):
    o.rotation_euler.z = R(a0); o.keyframe_insert("rotation_euler", frame=f0); o.keyframe_insert("rotation_euler", frame=f0 + int(at * FPS))
    for i in range(1, int(dur * FPS / STEP) + 1):
        f = f0 + int(at * FPS) + i * STEP; o.rotation_euler.z = R(lerp(a0, a1, ease(i * STEP / (dur * FPS)))); o.keyframe_insert("rotation_euler", frame=f)

for i, s in enumerate(SHOTS):
    if ONLY and s["id"] not in ONLY: continue
    CUR = bpy.data.collections.new(s["id"]); sc.collection.children.link(CUR)
    O = (i * 400.0, 0.0, 0.0); f0, f1 = F(s["start"]), F(s["end"])
    special = SETS[s["set"]](O) or {}
    W.color = TOD[s["tod"]]; W.keyframe_insert("color", frame=f0)
    for a in s["actors"]: animate_actor(a, mannequin(a, O), O, f0, f1)
    cam, w, h = setup_camera(s, O, f0, f1)
    for fx in s["fx"]:
        k = fx[0]
        if k in ("rain", "snow"): falling(cam, w, h, k, f0, f1)
        elif k == "door":
            a0, a1, dur = (fx[3], fx[4], fx[5]) if len(fx) > 3 else (75, 0, 0.3); hinge_anim(special[fx[1]], f0, fx[2], a0, a1, dur)
        elif k == "gate_open": hinge_anim(special["leafL"], f0, fx[1], 0, 80, 1.6); hinge_anim(special["leafR"], f0, fx[1], 0, -80, 1.6)
        elif k == "gate_opened": special["leafL"].rotation_euler.z = R(80); special["leafR"].rotation_euler.z = R(-80)
        elif k == "ship_move":
            sp = special["bship"]
            for f in range(f0, f1, STEP): sp.location.y = O[1] + lerp(-15, 30, (f - f0) / (f1 - f0)); sp.keyframe_insert("location", frame=f)
        elif k == "chair": ob("cube", W3(O, fx[1], fx[2], 0.42), (0.5, 0.5, 0.06)); ob("cube", W3(O, fx[1], fx[2] + 0.23, 0.75), (0.5, 0.05, 0.6))
        elif k == "pillar_bell": pillar_bell(O, f0, f1, len(fx) > 1 and fx[1])
print("镜头", len([s for s in SHOTS if not ONLY or s["id"] in ONLY]), "对象", len(bpy.data.objects), flush=True)
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=SAVE)
