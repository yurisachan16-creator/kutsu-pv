#!/usr/bin/env python3
"""整片 2D 动画镜头表：blender/greybox/shots.py（115 镜时间）+ 分镜选图 → pv/src/film/full.json（合成 Film-full）。
运镜按景别自动生成（读分镜提示词里的景别标签），天气按天色，个别镜头在 OVERRIDE 里加片名/闪白/震屏/粒子。
用法：python3 -I scripts/film2d_full.py"""
import importlib.util, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "blender/greybox"))
import shots  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


bd = load("bd", "prompts/nai/board/gen.py")
ka = load("ka", "prompts/nai/keyart/gen.py")
KA = {s[0]: (s[4], s[6]) for s in ka.SHOTS}   # Kxx -> (画面词, 角色)
SONG_END, BAR0, BEAT = 376.58, 0.4068, 0.458026
BUMP = {f"S{i:03d}" for i in list(range(26, 41)) + list(range(64, 80)) + list(range(88, 111))}  # 副歌 1、副歌 2、终段

RAIN = {"t": "rain", "n": 70, "a": 0.18}
SNOW = {"t": "fall", "n": 90, "speed": 2.2, "size": [3, 8], "a": 0.85}
DREAM = {"t": "fall", "shape": "spark", "n": 40, "speed": -1.2, "size": [4, 10], "color": "255,230,170", "a": 0.7}
PINK = {"t": "fall", "shape": "petal", "n": 50, "speed": 1.6, "size": [6, 12], "color": "255,190,215", "a": 0.9}
RED = {"t": "fall", "shape": "petal", "n": 40, "speed": 1.8, "size": [8, 14], "color": "220,70,40", "a": 0.9}
OVERRIDE = {
    "S001": [{"t": "fade", "at": 0, "d": 1.5, "dir": "in"}],
    "S006": [{"t": "flash", "at": 0.0, "a": 0.8}, {"t": "title", "text": "靴の音を、\n響かせて、\nその手を", "x": 0.06, "y": 0.1, "size": 100, "at": 0.05, "vertical": True,
              "sub": "凋叶棕「彩」より　東方Project 二次創作"}],
    "S014": [{"t": "flash", "at": 0.05, "a": 0.6}, {"t": "sparkle", "x": 0.5, "y": 0.45, "at": 0.3, "size": 90}, {"t": "sparkle", "x": 0.62, "y": 0.32, "at": 0.8}],
    "S015": [{"t": "sparkle", "x": 0.3, "y": 0.3, "at": 0.4}, {"t": "sparkle", "x": 0.72, "y": 0.25, "at": 1.1}],
    "S016": [{"t": "sparkle", "x": 0.85, "y": 0.4, "at": 0.5}],
    "S019": [{"t": "shake", "at": 0.35, "amp": 10}], "S021": [{"t": "shake", "at": 0.3, "amp": 10}], "S023": [{"t": "shake", "at": 0.25, "amp": 12}],
    "S059": [{"t": "fall", "shape": "spark", "n": 60, "speed": -0.8, "size": [4, 10], "color": "200,230,255", "a": 0.8}],
    "S060": [PINK], "S061": [RED], "S063": [PINK, RED],
    "S069": [{"t": "rain", "n": 150, "a": 0.34}],   # 雨天守门：再叠一层大雨（11-27：原雨太淡看不出）
    "S089": [{"t": "flash", "at": 0.4, "a": 0.5}, {"t": "shake", "at": 0.4, "amp": 8}],
    "S094": [{"t": "flash", "at": 0.0, "a": 0.7}, {"t": "sparkle", "x": 0.42, "y": 0.15, "at": 0.4, "size": 100}, {"t": "sparkle", "x": 0.6, "y": 0.2, "at": 1.2},
             {"t": "sparkle", "x": 0.3, "y": 0.35, "at": 2.0}],
    "S098": [{"t": "flash", "at": 0.25, "a": 0.5}, {"t": "title", "text": "紅　美鈴", "x": 0.05, "y": 0.1, "size": 150, "at": 0.25, "vertical": True}],
    "S110": [{"t": "shake", "at": 0.2, "amp": 12}],
    "S114": [{"t": "sparkle", "x": 0.45, "y": 0.5, "at": 0.6, "size": 80}, {"t": "sparkle", "x": 0.6, "y": 0.35, "at": 1.4}],
}


def kind(frame):
    f = frame.lower()
    if any(k in f for k in ("feet focus", "hand focus", "hands focus", "object focus")):
        return "insert"
    if "close-up" in f or "portrait" in f:
        return "close"
    if "upper body" in f:
        return "upper"
    if "wide shot" in f or "scenery" in f:
        return "wide"
    return "mid"


def camera(k, cx, i, dur):
    fast = dur < 2.4
    m = 1.3 if fast else 1.0
    flip = i % 2 == 1
    if k == "wide":
        a, b = [0.4, 0.5, 1.12], [0.6, 0.5, 1.12]
    elif k == "insert":
        a, b = [0.44, 0.5, 1.1], [0.56, 0.5, 1.1]
    elif k == "close":
        a, b = [cx, 0.42, 1.0], [cx, 0.4, 1.0 + 0.07 * m]
    elif k == "upper":
        a, b = [cx, 0.42, 1.0], [cx, 0.4, 1.0 + 0.08 * m]
    else:
        a, b = [0.5, 0.48, 1.0], [cx, 0.45, 1.0 + 0.1 * m]
    if flip:
        a, b = b, a
    return {"from": [round(v, 3) for v in a], "to": [round(v, 3) for v in b], **({"ease": "fast"} if fast else {})}


V2 = "--v2" in sys.argv
ENERGY = BUMP  # 副歌 1、副歌 2、终段：按拍跳切推近


def K(at, x, y, s, ease=None):
    k = {"at": round(at, 3), "x": round(x, 3), "y": round(y, 3), "s": round(s, 3)}
    if ease:
        k["ease"] = ease
    return k


def beats_in(t0, t1, every=1):
    n0 = int((t0 - BAR0) / BEAT) + 1
    out_, n = [], n0
    while BAR0 + n * BEAT < t1 - 0.15:
        if (n - n0) % every == 0 and BAR0 + n * BEAT > t0 + 0.15:
            out_.append(BAR0 + n * BEAT - t0)
        n += 1
    return out_


# 重点镜头的手调运镜（镜头内秒数，d = 镜头时长）
SPECIAL = {
    "S001": lambda d: [K(0, .5, .5, 1.0), K(d, .5, .56, 1.1, "slow")],                                              # 开场：朝她慢推（用户 11-26：横摇不好）
    "S004": lambda d: [K(0, .5, .75, 1.22), K(0.7, .5, .32, 1.25, "settle"), K(d, .5, .3, 1.28, "slow")],          # 抬头：上摇到脸停住
    "S006": lambda d: [K(0, .45, .5, 1.0), K(d, .45, .45, 1.07, "slow")],                                          # 片名：钟楼稳推
    "S014": lambda d: [K(0, .5, .5, 1.0), K(0.1, .5, .45, 1.28, "snap"), K(d, .5, .44, 1.32, "slow")],             # ほら：一拍砸近
    "S039": lambda d: [K(0, .78, .38, 1.22), K(d * 0.8, .3, .45, 1.22, "slow"), K(d, .28, .45, 1.24, "slow")],     # 伸手：沿手臂滑向手
    "S040": lambda d: [K(0, .5, .5, 1.28), K(d, .5, .5, 1.0, "slow")],                                              # 没人握：慢慢拉开
    "S047": lambda d: [K(0, .5, .5, 1.0), K(d, .5, .5, 1.3, "linear")],                                             # 洋伞走进雾里：推向背影
    "S048": lambda d: [K(0, .5, .5, 1.0), K(0.5, .5, .45, 1.16, "fast"), K(d, .5, .44, 1.2, "slow")],              # 追上去
    "S056": lambda d: [K(0, .5, .6, 1.12), K(d, .5, .35, 1.2, "slow")],                                             # 船头摇铃：上摇
    "S063": lambda d: [K(0, .6, .42, 1.35), K(d, .5, .5, 1.0, "slow")],                                             # 洋馆出现：拉开
    "S064": lambda d: [K(0, .5, .72, 1.45), K(d * 0.85, .5, .5, 1.0, "slow"), K(d, .5, .5, 1.0)],                  # 巨大铁门前：从她拉开露出大门
    "S077": lambda d: [K(0, .5, .5, 1.0), K(d, .45, .45, 1.15, "slow")],
    "S078": lambda d: [K(0, .5, .5, 1.05), K(d, .5, .5, 1.2, "linear")],
    "S089": lambda d: [K(0, .5, .45, 1.3), K(0.4, .5, .45, 1.3), K(0.9, .5, .5, 1.0, "settle"), K(d, .5, .5, 1.02)],  # 门开：迅速后拉
    "S098": lambda d: [K(0, .5, .5, 1.0), K(0.25, .55, .4, 1.1, "snap"), K(d, .62, .35, 1.18, "slow")],            # 得名：推向美铃
    "S110": lambda d: [K(0, .25, .5, 1.2), K(0.35, .6, .4, 1.2, "settle"), K(d, .62, .38, 1.24, "slow")],          # 魔理沙：甩镜
    "S113": lambda d: [K(0, .5, .5, 1.0), K(d, .55, .45, 1.1, "slow")],
    "S115": lambda d: [K(0, .5, .45, 1.2), K(d, .5, .5, 1.0, "slow")],
}


HIRES = "--4k" in sys.argv   # 4K：用 film4/（5376 宽静帧）和 h3_4k/（3840 宽动画），输出 full4.json，渲染时 --scale=2
V3 = "--v3" in sys.argv or HIRES
# v3：按景别封顶放大倍数（全身镜头里的小脸放大会糊），所有关键帧统一夹住
CAP = {"close": 1.2, "upper": 1.18, "mid": 1.12, "wide": 1.15, "insert": 1.15}


def capped(keys, k):
    if V3:
        for key in keys:
            key["s"] = round(min(key["s"], CAP[k]), 3)
    return keys


def camera_v2(sid, k, cx, i, t0, d):
    if sid in SPECIAL:
        return {"keys": capped(SPECIAL[sid](d), k)}, False
    cy = {"close": .38, "upper": .4, "mid": .35, "wide": .5, "insert": .5}[k]
    v = i % 3
    if sid in ENERGY and not (k in ("wide", "insert") and v == 2):
        # 按拍推近：v2 每拍两帧内跳到位；v3 每两拍一级、幅度小、4 帧推到位（太跳会显得卡）
        bs = beats_in(t0, t0 + d, (1 if d < 1.6 else 2) if V3 else (1 if d < 2.6 else 2))
        keys, sc, x, y = [K(0, .5, .48, 1.0)], 1.0, .5, .48
        top = CAP[k] if V3 else (1.3 if k in ("close", "upper") else 1.36)
        step = 0.05 if V3 else (0.1 if k in ("close", "upper") else 0.12)
        for b in bs:
            keys.append(K(b, x, y, sc, "linear"))                       # 拍前保持
            sc = min(top, sc + step)
            x, y = x + (cx - x) * 0.5, y + (cy - y) * 0.5
            keys.append(K(b + (4 if V3 else 2) / 24, x, y, sc, "fast" if V3 else "snap"))
        keys.append(K(d, x, y, min(top, sc + 0.02), "slow"))
        return {"keys": capped(keys, k)}, False
    if k in ("close", "upper"):
        tpl = [[K(0, cx, .46, 1.0), K(min(.6, d * .3), cx, cy, 1.12, "settle"), K(d, cx, cy - .01, 1.15, "slow")],
               [K(0, cx, cy, 1.24), K(d * .75, cx, .47, 1.04, "slow"), K(d, cx, .47, 1.04)],
               [K(0, cx - .05, cy, 1.12), K(d, cx + .05, cy, 1.14, "linear")]][v]
    elif k == "mid" and V3:
        # 全身/七分身：不再“从脚摇到脸”（会把小脸放大糊掉），改为整幅轻推、轻拉、轻移
        tpl = [[K(0, cx, .56, 1.0), K(d, cx, .46, 1.1, "slow")],
               [K(0, cx, .45, 1.12), K(d * .8, cx, .5, 1.02, "slow"), K(d, cx, .5, 1.02)],
               [K(0, .5, .5, 1.0), K(min(.6, d * .3), cx, .47, 1.07, "settle"), K(d, cx, .46, 1.1, "slow")]][v]
    elif k == "mid":
        tpl = [[K(0, cx, .74, 1.26), K(min(1.0, d * .4), cx, cy, 1.26, "settle"), K(d, cx, cy - .02, 1.29, "slow")],
               [K(0, cx, cy, 1.3), K(d * .8, cx, .5, 1.05, "slow"), K(d, cx, .5, 1.05)],
               [K(0, .5, .5, 1.0), K(min(.6, d * .3), cx, .45, 1.12, "settle"), K(d, cx, .43, 1.16, "slow")]][v]
    elif k == "wide":
        a, b = (.38, .62) if i % 2 == 0 else (.62, .38)
        tpl = [K(0, a, .5, 1.12), K(d, b, .5, 1.17, "linear")]
    else:
        a, b = (.4, .58) if i % 2 == 0 else (.6, .42)
        tpl = [K(0, a, .5, 1.12), K(min(.5, d * .3), (a + b) / 2, .5, 1.14, "settle"), K(d, b, .5, 1.16, "slow")]
    return {"keys": capped(tpl, k)}, sid in ENERGY


out = []
CX = {}
S = shots.SHOTS
for i, s in enumerate(S):
    sid = s["id"]
    frame, chars = (bd.P[sid][0], bd.P[sid][2]) if sid in bd.P else KA[bd.REUSE[sid]]
    cx = chars[0][1] if chars else 0.5
    CX[sid] = cx
    end = S[i + 1]["start"] if i + 1 < len(S) else SONG_END
    dur = end - s["start"]
    fx = []
    if s["tod"] == "rain":
        fx.append(RAIN)
    elif s["tod"] == "snow":
        fx.append(SNOW)
    elif s["tod"] == "dream":
        fx.append(DREAM)
    fx += OVERRIDE.get(sid, [])
    if V3 and sid in ("S026", "S049", "S064", "S111"):   # 动静段落交界：闪白 + 漏光
        fx += [{"t": "flash", "at": 0.0, "a": 0.5, "d": 0.35}, {"t": "leak", "at": 0.0, "d": 0.8}]
    if sid == "S115":
        fx.append({"t": "fade", "at": round(dur - 3.5, 2), "d": 3.4, "dir": "out"})
    if V2 or V3:
        cam, bump = camera_v2(sid, kind(frame), cx, i, s["start"], dur)
        shot = {"id": sid, "start": s["start"], "end": end, "img": f"{'film4' if HIRES else 'film3'}/{sid}.jpg", "cam": cam, "fx": fx}
        if bump:
            shot["bump"] = 0.012
        if V3 and (ROOT / f"pv/public/h3/{sid}.mp4").exists():
            # H3 真动画镜头：用超分后的一拍二视频，镜头只轻推（视频不宜再放大）
            shot["video"] = f"{'h3_4k' if HIRES else 'h3'}/{sid}.mp4"
            shot["cam"] = {"keys": [K(0, .5, .5, 1.0), K(dur, .5, .5, 1.03, "slow")]}
            shot.pop("bump", None)
    else:
        shot = {"id": sid, "start": s["start"], "end": end, "img": f"film2/{sid}.jpg", "cam": camera(kind(frame), cx, i, dur), "fx": fx}
        if sid in BUMP:
            shot["bump"] = 0.015
    out.append(shot)

def lyrics(shots_out):
    """THBWiki 歌词（analysis/thbwiki-kutsu.raw）→ [{t0, t1, text, side}]；注音只留汉字；歌词放在人物的另一侧。"""
    import re as _re
    raw = (ROOT / "analysis/thbwiki-kutsu.raw").read_text()
    ev = []
    for line in raw.splitlines():
        m = _re.match(r"(time|sep)=(\d+):([\d.]+)", line)
        if m:
            ev.append([m.group(1), int(m.group(2)) * 60 + float(m.group(3)), ""])
        elif line.startswith("ja=") and ev and ev[-1][0] == "time":
            ev[-1][2] = _re.sub(r"\{\{ruby-(?:ja|cn)\|([^|}]*)\|[^}]*\}\}", r"\1", line[3:]).strip()
    out_ = []
    for i, (kind, t, text) in enumerate(ev):
        if kind != "time" or not text:
            continue
        t1 = ev[i + 1][1] if i + 1 < len(ev) else t + 5
        t1 = min(t1 - 0.05, t + 7)
        sh = next((s for s in shots_out if s["start"] <= t < s["end"]), None)
        cx = CX.get(sh["id"], 0.5) if sh else 0.5
        # 句子期间若有镜头带片名（片名都在左侧），歌词改放右边
        if any(any(e["t"] == "title" for e in s["fx"]) for s in shots_out if s["start"] < t1 and s["end"] > t):
            cx = 0.0
        if len(text) > 11:   # 长句在最靠中间的“、”后断成两列（竖排从右往左）
            cuts = [k + 1 for k, ch in enumerate(text[:-1]) if ch in "、，"]
            if cuts:
                k = min(cuts, key=lambda c: abs(c - len(text) / 2)); text = text[:k] + "\n" + text[k:]
        item = {"t0": round(t, 2), "t1": round(t1, 2), "text": text, "side": "left" if cx >= 0.5 else "right"}
        al = ALIGNED.get(round(t, 2))
        if al and al["chars"]:
            ts, k, last = [], 0, al["chars"][0]["t"]
            for ch in text:   # 标点、换行沿用前一个字的时间
                if k < len(al["chars"]) and ch == al["chars"][k]["c"]:
                    last = al["chars"][k]["t"]; k += 1
                ts.append(round(last, 3))
            item["times"] = ts
            item["t0"] = round(min(t, ts[0] - 0.35), 2)                       # 先半透明出现，唱到才点亮
            item["t1"] = round(max(min(t1, ts[-1] + 2.5), ts[-1] + 0.6), 2)
        out_.append(item)
    for it in out_:   # 用户 11-26 看 v7：歌词整体提前 0.5 秒（出现、点亮、消失一起）
        it["t0"] = round(it["t0"] + LYRIC_SHIFT, 2); it["t1"] = round(it["t1"] + LYRIC_SHIFT, 2)
        if "times" in it:
            it["times"] = [round(x + LYRIC_SHIFT, 3) for x in it["times"]]
    for a_, b_ in zip(out_, out_[1:]):   # 前后句不重叠
        a_["t1"] = round(min(a_["t1"], b_["t0"] - 0.05), 2)
    return out_


LYRIC_SHIFT = -0.5   # 歌词整体偏移（秒），负数=提前
_al_path = ROOT / "analysis/lyrics_aligned.json"
ALIGNED = {round(x["t0"], 2): x for x in json.loads(_al_path.read_text())} if _al_path.exists() else {}


name = "full4" if HIRES else "full3" if V3 else ("full2" if V2 else "full")
film = {"id": name, "t0": 0.0, "t1": SONG_END, "audio": "full.wav", "beat": {"bar0": BAR0, "beat": BEAT}, "shots": out}
if V3:
    film["smooth"] = True
    film["lyrics"] = lyrics(out)  # 镜头每帧平滑移动 + 静图亚像素位移
p = ROOT / f"pv/src/film/{name}.json"
p.write_text(json.dumps(film, ensure_ascii=False, indent=1))
print(p, len(out), "镜", sum(1 for x in out if x.get("bump")), "镜按拍放大")
