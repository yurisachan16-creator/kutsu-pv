#!/usr/bin/env python3
"""歌词逐字对齐：Demucs 人声 + stable-ts（Whisper large-v3）强制对齐。
每句只在 THBWiki 时间附近的窗口里对齐（不会整首漂移）；对齐出的句首与 THBWiki 差超出 -0.15~+0.5 秒或失败的句子退回 THBWiki 时间（字平均分布）并标出。
输出 analysis/lyrics_aligned.json：[{t0, t1, text, chars:[{c, t}], src}]
用法：uv run -q --with stable-ts python -I scripts/align_lyrics.py"""
import json, pathlib, re
import stable_whisper, whisper

ROOT = pathlib.Path(__file__).resolve().parent.parent
VOC = ROOT / "analysis/demucs/htdemucs/06-kutsu/vocals.wav"
raw = (ROOT / "analysis/thbwiki-kutsu.raw").read_text()
ruby = lambda s: re.sub(r"\{\{ruby-(?:ja|cn)\|([^|}]*)\|[^}]*\}\}", r"\1", s).strip()
ev = []
for line in raw.splitlines():
    m = re.match(r"(time|sep)=(\d+):([\d.]+)", line)
    if m:
        ev.append({"k": m.group(1), "t": int(m.group(2)) * 60 + float(m.group(3)), "ja": ""})
    elif line.startswith("ja=") and ev:
        ev[-1]["ja"] = ruby(line[3:])
lines = []
for i, e in enumerate(ev):
    if e["k"] == "time" and e["ja"]:
        lines.append({"t0": e["t"], "t1": ev[i + 1]["t"] if i + 1 < len(ev) else e["t"] + 5, "text": e["ja"]})

SR = 16000
audio = whisper.load_audio(str(VOC))
model = stable_whisper.load_model("large-v3", device="cpu")
PUNCT = set("、。，．！？!?・…「」『』“”\"'（）() 　")
out, flagged = [], []
for L in lines:
    text = L["text"]; core = "".join(c for c in text if c not in PUNCT)
    lang = "ja" if re.search(r"[぀-ヿ]", text) else "zh"
    a0 = max(0.0, L["t0"] - 0.12); a1 = min(len(audio) / SR, L["t1"] + 0.3)   # 句首用 THBWiki（人工标、已核对与人声开口一致），窗口只放 0.12 秒余量
    chars = []
    try:
        res = model.align(audio[int(a0 * SR):int(a1 * SR)], core, language=lang, verbose=None)
        for w in res.all_words():
            wt = [c for c in w.word if c not in PUNCT and not c.isspace()]
            if not wt:
                continue
            step = (w.end - w.start) / len(wt)
            for j, c in enumerate(wt):
                chars.append({"c": c, "t": round(a0 + w.start + j * step, 3)})
    except Exception as ex:  # noqa: BLE001
        print("对齐失败", text, ex)
    ok = len(chars) == len(core) and chars and -0.15 <= chars[0]["t"] - L["t0"] <= 0.5 and chars[-1]["t"] < L["t1"] + 0.3
    if not ok:
        n = max(1, len(core)); span = min(L["t1"] - L["t0"] - 0.3, 0.28 * n)
        chars = [{"c": c, "t": round(L["t0"] + span * j / n, 3)} for j, c in enumerate(core)]
        flagged.append(text)
    out.append({"t0": L["t0"], "t1": L["t1"], "text": text, "chars": chars, "src": "align" if ok else "thbwiki",
                "shift": round(chars[0]["t"] - L["t0"], 2)})
    print(f"{'对齐' if ok else '退回'} {L['t0']:7.2f}→{chars[0]['t']:7.2f} ({chars[0]['t'] - L['t0']:+.2f}) {text}", flush=True)
(ROOT / "analysis/lyrics_aligned.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(f"完成：{len(out)} 句，对齐 {len(out) - len(flagged)}，退回 {len(flagged)}：{flagged}")
