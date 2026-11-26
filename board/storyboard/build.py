#!/usr/bin/env python3
"""完整分镜页：镜头表 blender/greybox/shots.py + 选图 prompts/nai/board/picks.json → board/storyboard/分镜.html（本地打开）。
沿用关键画面的镜头读 board/keyart/img/Kxx.jpg，其余读 assets/nai/BD-Sxxx-s种子.png，统一转成 board/storyboard/img/Sxxx.jpg。"""
import html, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "blender/greybox"))
import shots  # noqa: E402
from PIL import Image  # noqa: E402

SONG_END = 376.58
SECTIONS = {"S001": "前奏", "S009": "主歌 1", "S017": "念白 1", "S018": "导歌 1", "S026": "副歌 1", "S041": "间奏 1", "S049": "主歌 2",
            "S057": "念白 2", "S058": "导歌 2", "S064": "副歌 2", "S080": "间奏 2", "S082": "桥段（梦）", "S088": "终段", "S111": "尾声"}
picks = json.load(open(ROOT / "prompts/nai/board/picks.json"))
img_dir = ROOT / "board/storyboard/img"; img_dir.mkdir(parents=True, exist_ok=True)


def mmss(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


S = shots.SHOTS
blocks, open_grid = [], False
for i, s in enumerate(S):
    sid = s["id"]
    src = ROOT / picks[sid]
    dst = img_dir / f"{sid}.jpg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        im = Image.open(src).convert("RGB"); im = im.resize((960, round(im.height * 960 / im.width)), Image.LANCZOS); im.save(dst, quality=84)
    if sid in SECTIONS:
        if open_grid:
            blocks.append("</div>")
        end = next((S[j]["start"] for j in range(i + 1, len(S)) if S[j]["id"] in SECTIONS), SONG_END)
        blocks.append(f'<h2 class="sec">{SECTIONS[sid]}<span>{mmss(s["start"])} – {mmss(end)}</span></h2><div class="grid">')
        open_grid = True
    dur = (S[i + 1]["start"] if i + 1 < len(S) else SONG_END) - s["start"]
    lyric = f'<p class="ly">{html.escape(s["lyric"])}</p>' if s["lyric"] else ""
    key = '<span class="key">关键画面</span>' if "keyart" in picks[sid] else ""
    blocks.append(f'''<figure class="shot"><img src="img/{sid}.jpg" alt="{html.escape(s["desc"])}" loading="lazy">
<figcaption><div class="meta"><b>{sid}</b><span>{mmss(s["start"])}</span><span>{dur:.1f} 秒</span>{key}</div>
<p class="desc">{html.escape(s["desc"])}</p>{lyric}</figcaption></figure>''')
blocks.append("</div>")

page = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>靴の音 完整分镜</title>
<style>
:root {{ --bg:#15110f; --panel:#201a17; --ink:#f3ebe4; --dim:#a8998e; --red:#d9473a; --gold:#e6b44c; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.6 "PingFang SC","Hiragino Sans GB",sans-serif; }}
main {{ max-width:1400px; margin:0 auto; padding:36px 16px 80px; }}
h1 {{ font-size:clamp(22px,3.6vw,34px); margin:0 0 4px; }}
.sub {{ color:var(--dim); margin:0 0 8px; }}
.sec {{ margin:44px 0 14px; font-size:clamp(19px,2.6vw,26px); color:var(--gold); border-bottom:1px solid #3a302b; padding-bottom:8px; }}
.sec span {{ margin-left:12px; font-size:14px; color:var(--dim); font-weight:400; font-variant-numeric:tabular-nums; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:14px; }}
.shot {{ margin:0; background:var(--panel); border-radius:8px; overflow:hidden; }}
.shot img {{ display:block; width:100%; height:auto; aspect-ratio:1344/768; object-fit:cover; }}
figcaption {{ padding:9px 12px 12px; }}
.meta {{ display:flex; flex-wrap:wrap; gap:4px 10px; color:var(--dim); font-size:13px; font-variant-numeric:tabular-nums; }}
.meta b {{ color:var(--ink); }}
.key {{ color:#fff; background:var(--red); padding:0 8px; border-radius:99px; font-size:12px; }}
.desc {{ margin:4px 0 0; font-size:17px; }}
.ly {{ margin:2px 0 0; color:var(--dim); font-size:14px; font-family:"Hiragino Mincho ProN",serif; }}
</style></head><body><main>
<h1>靴の音を、響かせて、その手を · 完整分镜</h1>
<p class="sub">故事 v2「美铃来历」· {len(S)} 镜，切点都在节拍上 · 红色标签 = 已确认的关键画面 · 画面是 NovelAI 首帧草稿，之后做成 2D 动画</p>
{chr(10).join(blocks)}
</main></body></html>
'''
(ROOT / "board/storyboard/分镜.html").write_text(page)
print("board/storyboard/分镜.html", len(S), "镜")
