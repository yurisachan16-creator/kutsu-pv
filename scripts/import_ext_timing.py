#!/usr/bin/env python3
"""导入外部逐字时间轴（用户 2026-11-26 下载的 kutsu_2012_word_timing_bundle，按『彩』2012 CD 原版对齐，零点=FLAC 第一个采样）。
analysis/ext_timing/kutsu_2012_character_timing.csv（字/词单位 start_ms）+ kutsu_2012_mora_timing.csv（音拍）→ analysis/lyrics_aligned.json
（与 film2d_full.py 的 ALIGNED 格式相同：[{t0, t1, text, chars:[{c, t}], src}]；旧的自家对齐结果先备份为 lyrics_aligned_self.json）。
音高抽查（L1、L2、L24、L71）外部标记落在换音点上，自家结果在“今（いま）”这类多音拍汉字处错一拍，所以改用外部数据。
用法：python3 -I scripts/import_ext_timing.py"""
import csv, json, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT = ROOT / "analysis/ext_timing"
OUT = ROOT / "analysis/lyrics_aligned.json"; BAK = ROOT / "analysis/lyrics_aligned_self.json"
PUNCT = set("、。，．！？!?・…「」『』“”\"'（）() 　")
if OUT.exists() and not BAK.exists():
    shutil.copy(OUT, BAK)
old = json.loads(BAK.read_text())   # 只取行的 t0/t1/text（来自 THBWiki）
units = list(csv.DictReader(open(EXT / "kutsu_2012_character_timing.csv", encoding="utf-8-sig")))
moras = list(csv.DictReader(open(EXT / "kutsu_2012_mora_timing.csv", encoding="utf-8-sig")))
mora_by_unit = {}
for m in moras:
    mora_by_unit.setdefault(m["unit_id"][:8], []).append(int(m["start_ms"]) / 1000)
out = []
for li, L in enumerate(old, 1):
    chars = []
    for u in (u for u in units if int(u["source_line"]) == li):
        cs = [c for c in u["text"] if c not in PUNCT]
        mt = mora_by_unit.get(u["unit_id"], [int(u["start_ms"]) / 1000])
        for j, c in enumerate(cs):   # 多字单位：第 j 个字对到第 floor(j*m/k) 个音拍
            chars.append({"c": c, "t": round(mt[min(len(mt) - 1, j * len(mt) // len(cs))], 3)})
    core = [c for c in L["text"] if c not in PUNCT]
    assert [c["c"] for c in chars] == core, (li, L["text"])
    out.append({"t0": L["t0"], "t1": L["t1"], "text": L["text"], "chars": chars, "src": "ext"})
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
print("导入", len(out), "句", sum(len(x["chars"]) for x in out), "字；第一字", out[0]["chars"][0])
