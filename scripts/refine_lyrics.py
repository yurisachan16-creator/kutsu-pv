#!/usr/bin/env python3
"""歌词时间精修：把逐字对齐结果吸附到人声起音点（librosa onset，backtrack 到起音开始）。
- 句首：THBWiki 时间往前 0.1 到往后 0.45 秒内的第一个明显起音（实测 THBWiki 平均早约 0.26 秒）
- 其余字：±0.15 秒内最近的起音，且不早于上一个字 0.06 秒；找不到就沿用对齐时间（并整体跟着句首平移）
输入 analysis/lyrics_aligned.json（首次运行时备份为 lyrics_aligned_raw.json），输出覆盖 lyrics_aligned.json，并打印验证分数。
用法：uv run -q --with librosa python -I scripts/refine_lyrics.py"""
import json, pathlib, shutil
import numpy as np, librosa

ROOT = pathlib.Path(__file__).resolve().parent.parent
P = ROOT / "analysis/lyrics_aligned.json"; RAW = ROOT / "analysis/lyrics_aligned_raw.json"
if not RAW.exists():
    shutil.copy(P, RAW)
al = json.loads(RAW.read_text())
y, sr = librosa.load(str(ROOT / "analysis/demucs/htdemucs/06-kutsu/vocals.wav"), sr=22050)
hop = 220; fps = sr / hop
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop); env = env / (np.percentile(env, 99) + 1e-9)
on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, backtrack=True, units="time", delta=0.04, wait=3)
peaks = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, backtrack=False, units="time", delta=0.04, wait=3)


def score(ts, d=0.0):
    idx = np.clip(np.round((np.array(ts) + d) * fps).astype(int), 0, len(env) - 1)
    return float(np.mean([env[i:i + 7].max() for i in idx]))   # 起音开始后 70ms 内的最大起音强度


snapped = total = 0; heads = []
for x in al:
    ts = [c["t"] for c in x["chars"]]
    cand = on[(on >= x["t0"] - 0.10) & (on <= x["t0"] + 0.45)]
    head = float(cand[0]) if len(cand) else x["t0"]
    heads.append(head - x["t0"])
    shift = head - ts[0]; new = [head]
    for t in ts[1:]:
        t2 = t + shift if x.get("src") != "align" else t
        lo = new[-1] + 0.06
        c = on[(on >= max(lo, t2 - 0.15)) & (on <= t2 + 0.15)]
        if len(c):
            new.append(float(c[np.argmin(np.abs(c - t2))])); snapped += 1
        else:
            new.append(max(lo, t2))
        total += 1
    for c_, t in zip(x["chars"], new):
        c_["t"] = round(t, 3)
    x["head_shift"] = round(head - x["t0"], 3)
P.write_text(json.dumps(al, ensure_ascii=False, indent=1))

A0 = [c["t"] for x in json.loads(RAW.read_text()) for c in x["chars"]]
A1 = [c["t"] for x in al for c in x["chars"]]
ds = np.arange(-0.30, 0.31, 0.02)
for name, ts in (("精修前", A0), ("精修后", A1)):
    sc = [score(ts, d) for d in ds]; b = int(np.argmax(sc))
    print(f"{name}：原位起音强度 {score(ts):.3f}｜最佳偏移 {ds[b]:+.2f}s（{sc[b]:.3f}）")
rnd = np.random.default_rng(0).uniform(40, 340, len(A1))
print(f"随机时间基线 {score(rnd):.3f}｜句首相对 THBWiki 平均 {np.mean(heads):+.3f}s（中位 {np.median(heads):+.3f}s）｜句内字吸附到起音 {snapped}/{total}")
