#!/usr/bin/env python3
"""关键画面图解页：读 prompts/nai/keyart/shots.json + board/keyart/img/Kxx.jpg → board/keyart/图解.html（本地打开）。"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
SHOTS = {s["id"]: s for s in json.load(open(ROOT / "prompts/nai/keyart/shots.json"))}
ACTS = [
    ("第一幕 · 上海", "没有人为她停下", ["K01", "K02", "K03", "K04"]),
    ("第二幕 · 洋伞", "唯一停下的脚步", ["K05", "K06", "K07", "K08"]),
    ("第三幕 · 门前", "等了一年又一年", ["K09", "K10", "K11"]),
    ("第四幕 · 开门", "她的名字叫「紅 美鈴」", ["K12", "K13", "K14", "K15", "K16", "K17"]),
]
HANDS = {"K04": "伸手 ① 没人握", "K10": "伸手 ② 按在门上", "K14": "伸手 ③ 大小姐伸手", "K16": "伸手 ④ 她迎接别人"}

cards = []
n = 0
for title, sub, ids in ACTS:
    cards.append(f'<header class="act"><h2>{title}</h2><p>{sub}</p></header>')
    for sid in ids:
        n += 1
        s = SHOTS[sid]
        badge = f'<span class="hand">{HANDS[sid]}</span>' if sid in HANDS else ""
        cards.append(f'''<figure class="card">
  <img src="img/{sid}.jpg" alt="{html.escape(s["caption"])}" loading="lazy">
  <figcaption><div class="meta"><span class="no">{n:02d}</span><span>{s["section"]}</span><span class="time">{s["time"]}</span>{badge}</div>
  <p>{html.escape(s["caption"])}</p></figcaption>
</figure>''')

page = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>靴の音 关键画面</title>
<style>
:root {{ --bg:#15110f; --panel:#201a17; --ink:#f3ebe4; --dim:#a8998e; --red:#d9473a; --gold:#e6b44c; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.7 "PingFang SC","Hiragino Sans GB",sans-serif; }}
main {{ max-width:1080px; margin:0 auto; padding:40px 16px 80px; }}
.top h1 {{ font-size:clamp(24px,4vw,38px); margin:0 0 4px; letter-spacing:.04em; }}
.top .sub {{ color:var(--dim); margin:0 0 20px; }}
.top .line {{ font-size:clamp(17px,2.2vw,21px); background:var(--panel); border-left:4px solid var(--red); padding:14px 18px; border-radius:6px; margin:0 0 18px; }}
.beats {{ display:flex; flex-wrap:wrap; gap:6px 4px; align-items:center; color:var(--dim); font-size:15px; margin-bottom:8px; }}
.beats b {{ color:var(--ink); background:#2c2420; padding:3px 10px; border-radius:99px; font-weight:500; }}
.act {{ margin:56px 0 18px; border-bottom:1px solid #3a302b; padding-bottom:10px; }}
.act h2 {{ margin:0; font-size:clamp(20px,3vw,28px); color:var(--gold); }}
.act p {{ margin:2px 0 0; color:var(--dim); }}
.card {{ margin:0 0 34px; background:var(--panel); border-radius:10px; overflow:hidden; }}
.card img {{ display:block; width:100%; height:auto; }}
figcaption {{ padding:14px 20px 18px; }}
.meta {{ display:flex; flex-wrap:wrap; gap:8px 12px; align-items:center; color:var(--dim); font-size:14px; }}
.no {{ color:var(--ink); font-weight:700; }}
.time {{ font-variant-numeric:tabular-nums; }}
.hand {{ color:#fff; background:var(--red); padding:1px 10px; border-radius:99px; font-size:13px; }}
figcaption p {{ margin:6px 0 0; font-size:clamp(18px,2.4vw,24px); line-height:1.6; }}
.end {{ margin-top:56px; background:var(--panel); border-radius:10px; padding:18px 22px; color:var(--dim); }}
.end b {{ color:var(--ink); }}
</style></head><body><main>
<section class="top">
<h1>靴の音を、響かせて、その手を</h1>
<p class="sub">故事 v2「美铃来历」· 关键画面图解（17 张，按歌曲时间排）· 2026-11-25</p>
<p class="line">清末上海，一个没有名字的女孩捡到一只铜铃，想当“迎接所有人的门铃”，却没有人为她停下脚步。她追着一把洋伞，在一座红色洋馆门前等了一年又一年，直到大门打开，大小姐给了她名字——<b>紅 美鈴</b>（美丽的铃）。</p>
<div class="beats"><b>捡到铃</b>→<b>没人理</b>→<b>洋伞停下</b>→<b>追过去</b>→<b>在门前等</b>→<b>门开了</b>→<b>得到名字</b>→<b>迎接别人</b></div>
</section>
{chr(10).join(cards)}
<section class="end"><b>这一页只用来确认故事。</b>画面是 NovelAI 草稿，不是成片。请看：故事讲得通吗？能打动你吗？有哪一幕、哪一张想改？确认之后再按这条线出完整分镜。</section>
</main></body></html>
'''
(ROOT / "board/keyart/图解.html").write_text(page)
print("board/keyart/图解.html", n, "张")
