#!/usr/bin/env python3
"""审片页：故事脚本（docs/story-origin-v2.md）+ 115 镜分镜（blender/greybox/shots.py、pv/src/film/full3.json）+ 歌词（THBWiki）+ 动画提示词
→ board/review/data.json、board/review/index.html。由 scripts/review_server.py 提供页面并接收反馈。
用法：python3 -I board/review/build.py"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "board/review"
sys.path.insert(0, str(ROOT / "blender/greybox"))
import shots as SH  # noqa: E402

film = json.loads((ROOT / "pv/src/film/full3.json").read_text())
desc = {s["id"]: s["desc"] for s in SH.SHOTS}
SEC_START = {"S001": "前奏", "S009": "主歌 1", "S017": "念白 1", "S018": "导歌 1", "S026": "副歌 1", "S041": "间奏 1", "S049": "主歌 2",
             "S057": "念白 2", "S058": "导歌 2", "S064": "副歌 2", "S080": "间奏 2", "S082": "桥段", "S088": "终段", "S111": "尾声"}

# 故事脚本：逐段表格
story = (ROOT / "docs/story-origin-v2.md").read_text()
script = {}
for line in story.splitlines():
    if line.startswith("| ") and not line.startswith("| 段落") and not line.startswith("|---"):
        c = [x.strip().replace("**", "") for x in line.strip("|").split(" | ")]
        if len(c) >= 4:
            script[c[0]] = {"time": c[1], "lyric": c[2], "story": c[3]}
oneline = re.search(r"## 一句话\n\n(.+?)\n", story).group(1).replace("**", "")

# 歌词（日文 + 中文）
raw = (ROOT / "analysis/thbwiki-kutsu.raw").read_text()
ruby = lambda s: re.sub(r"\{\{ruby-(?:ja|cn)\|([^|}]*)\|[^}]*\}\}", r"\1", s).strip()
ev = []
for line in raw.splitlines():
    m = re.match(r"(time|sep)=(\d+):([\d.]+)", line)
    if m:
        ev.append({"k": m.group(1), "t": int(m.group(2)) * 60 + float(m.group(3)), "ja": "", "zh": ""})
    elif line.startswith("ja=") and ev:
        ev[-1]["ja"] = ruby(line[3:])
    elif line.startswith("zh=") and ev:
        ev[-1]["zh"] = ruby(line[3:])
lyr = []
for i, e in enumerate(ev):
    if e["k"] == "time" and e["ja"]:
        lyr.append({"t0": e["t"], "t1": ev[i + 1]["t"] if i + 1 < len(ev) else e["t"] + 5, "ja": e["ja"], "zh": e["zh"]})

FX = {"rain": "雨", "flash": "闪白", "leak": "漏光转场", "title": "片名字", "shake": "震屏", "sparkle": "闪光", "fade": "淡入淡出"}


def fx_labels(fx):
    out = []
    for e in fx:
        if e["t"] == "fall":
            out.append({"petal": "花瓣", "spark": "光点"}.get(e.get("shape"), "雪"))
        elif e["t"] in FX:
            out.append(FX[e["t"]])
    return list(dict.fromkeys(out))


def cam_label(cam):
    k = cam.get("keys") or []
    if len(k) < 2:
        return "固定"
    s0, s1 = k[0]["s"], k[-1]["s"]; x0, x1 = k[0]["x"], k[-1]["x"]; y0, y1 = k[0]["y"], k[-1]["y"]
    parts = []
    if len(k) > 4:
        parts.append("按拍推近")
    elif s1 - s0 > 0.03:
        parts.append("推近")
    elif s0 - s1 > 0.03:
        parts.append("拉远")
    if abs(x1 - x0) > 0.05:
        parts.append("横摇")
    if abs(y1 - y0) > 0.08:
        parts.append("上下摇")
    return "、".join(parts) or "轻推"


def h3_action(sid):
    p = ROOT / f"blender/h3_v2/prompts/{sid}.txt"
    if not p.exists():
        return ""
    m = re.search(r"Begin in the composition of <Picture 1>\. (.*?) (?:One continuous|Complete the beat)", p.read_text(), re.S)
    return m.group(1).strip() if m else ""


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


sections, cur = [], None
shots = []
for s in film["shots"]:
    sid = s["id"]
    if sid in SEC_START:
        name = SEC_START[sid]
        cur = {"name": name, "start": s["start"], "shots": [], **script.get(name, {"time": "", "lyric": "", "story": ""})}
        sections.append(cur)
    video = bool(s.get("video"))
    item = {"id": sid, "start": round(s["start"], 3), "end": round(s["end"], 3), "time": mmss(s["start"]), "dur": round(s["end"] - s["start"], 2),
            "section": cur["name"], "mode": "动画" if video else "插画", "desc": desc[sid],
            "cam": "人物动作（H3 生成）" if video else cam_label(s.get("cam", {})), "fx": fx_labels(s.get("fx", [])),
            "lyrics": [{"ja": l["ja"], "zh": l["zh"]} for l in lyr if l["t0"] < s["end"] - 0.1 and l["t1"] > s["start"] + 0.1],
            "h3": h3_action(sid) if video else "", "reversed": sid == "S082"}
    shots.append(item); cur["shots"].append(sid)
for sec in sections:
    ss = [x for x in shots if x["section"] == sec["name"]]
    sec["end"] = ss[-1]["end"]; sec["range"] = f"{mmss(sec['start'])}–{mmss(sec['end'])}"
    sec["mode"] = "动画" if all(x["mode"] == "动画" for x in ss) else ("插画" if all(x["mode"] == "插画" for x in ss) else "混合")

data = {"title": "靴の音を、響かせて、その手を", "oneline": oneline, "sections": sections, "shots": shots}
(OUT / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))

PAGE = r"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>靴の音 审片</title>
<style>
:root{--bg:#15110f;--panel:#201a17;--panel2:#2a221e;--ink:#f3ebe4;--dim:#a8998e;--line:#3a302b;--red:#d9473a;--gold:#e6b44c;--green:#5fae7c;--blue:#5b8fd9}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 "PingFang SC","Hiragino Sans GB",sans-serif}
a{color:var(--gold)}
.wrap{display:grid;grid-template-columns:minmax(0,1fr);gap:0}
@media(min-width:1100px){.wrap{grid-template-columns:minmax(420px,44%) minmax(0,1fr)}}
.left{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 16px}
@media(min-width:1100px){.left{height:100vh;overflow:auto;border-bottom:0;border-right:1px solid var(--line);padding:20px}}
video{width:100%;background:#000;border-radius:8px;display:block;max-height:32vh}
@media(min-width:1100px){video{max-height:none}}
.now{margin:8px 0 0;font-size:14px;color:var(--dim)}.now b{color:var(--ink)}
.ctl{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;align-items:center;font-size:13px;color:var(--dim)}
button{font:inherit;cursor:pointer;border:1px solid var(--line);background:var(--panel2);color:var(--ink);border-radius:6px;padding:5px 12px}
button:hover{border-color:var(--gold)}
button.primary{background:var(--red);border-color:var(--red);color:#fff;font-weight:600}
.intro{display:none}
@media(min-width:1100px){.intro{display:block;margin-top:18px}}
.intro h1{font-size:22px;margin:0 0 4px}.intro p{color:var(--dim);margin:6px 0}
.howto{background:var(--panel);border-left:4px solid var(--gold);border-radius:6px;padding:10px 14px;margin:12px 0;font-size:14px}
textarea{width:100%;min-height:58px;resize:vertical;background:#120e0c;color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px;font:inherit}
textarea:focus{outline:none;border-color:var(--gold)}
.right{padding:16px 16px 120px;min-width:0}
.top-mobile h1{font-size:20px;margin:6px 0}
@media(min-width:1100px){.top-mobile{display:none}}
.sec{margin:28px 0 12px;padding:14px 16px;background:var(--panel);border-radius:10px;border-top:3px solid var(--gold)}
.sec h2{margin:0;font-size:20px;color:var(--gold);display:flex;flex-wrap:wrap;gap:6px 12px;align-items:baseline}
.sec h2 small{font-size:13px;color:var(--dim);font-weight:400;font-variant-numeric:tabular-nums}
.badge{font-size:12px;padding:1px 8px;border-radius:99px;font-weight:600;color:#fff}
.b-anim{background:var(--blue)}.b-still{background:#6b5d53}.b-mix{background:#8a6d3b}
.sec .story{margin:8px 0 4px;font-size:15px}.sec .gist{color:var(--dim);font-size:13px;margin:0 0 8px}
.shot{display:grid;grid-template-columns:minmax(0,1fr);gap:10px;background:var(--panel);border:1px solid transparent;border-radius:10px;padding:10px;margin:10px 0;scroll-margin-top:36vh}
@media(min-width:700px){.shot{grid-template-columns:300px minmax(0,1fr)}}
@media(min-width:1100px){.shot{scroll-margin-top:16px}}
.shot.marked{border-color:var(--red)}.shot.good{border-color:var(--green)}
.shot.playing{box-shadow:0 0 0 2px var(--gold)}
.thumb{position:relative;cursor:pointer;border-radius:6px;overflow:hidden;align-self:start}
.thumb img{width:100%;display:block;aspect-ratio:16/9;object-fit:cover}
.thumb .play{position:absolute;inset:auto 8px 8px auto;background:rgba(0,0,0,.65);border-radius:99px;padding:2px 10px;font-size:13px}
.meta{display:flex;flex-wrap:wrap;gap:4px 10px;font-size:13px;color:var(--dim);font-variant-numeric:tabular-nums;align-items:center}
.meta b{color:var(--ink);font-size:14px}
.fx{font-size:12px;color:var(--dim);border:1px solid var(--line);border-radius:99px;padding:0 7px}
.desc{font-size:17px;margin:4px 0 2px}
.ly{margin:2px 0;font-size:14px}.ly .ja{font-family:"Hiragino Mincho ProN",serif}.ly .zh{color:var(--dim);margin-left:8px}
details{font-size:13px;color:var(--dim);margin:4px 0}summary{cursor:pointer}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 6px}
.tag{font-size:13px;padding:2px 10px;border-radius:99px;background:var(--panel2)}
.tag.on{background:var(--red);border-color:var(--red);color:#fff}
.tag.pos.on{background:var(--green);border-color:var(--green)}
.bar{position:fixed;left:0;right:0;bottom:0;z-index:10;background:rgba(21,17,15,.96);border-top:1px solid var(--line);padding:10px 16px;display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}
.bar .msg{color:var(--dim);font-size:13px;flex:1 1 240px}
</style></head><body>
<div class="wrap">
 <aside class="left">
  <video id="v" src="film_720p.mp4" controls preload="metadata" playsinline></video>
  <p class="now" id="now">点任意一镜的画面，就从那一镜开始播放。</p>
  <div class="ctl"><button id="playAll">从头播放全片</button><label><input type="checkbox" id="cont" checked> 播完这一镜继续往下播</label><label><input type="checkbox" id="follow" checked> 列表跟着播放滚动</label></div>
  <div class="intro">
   <h1>靴の音を、響かせて、その手を · 审片</h1>
   <p id="oneline"></p>
   <div class="howto"><b>怎么提意见：</b>①点画面看这一镜；②觉得不好就点下面的标签，或者写一句话（觉得好的可以点「保留」）；③每段、整片也可以写；④最后点底部的<b>「提交给 Claude」</b>。写的内容会自动保存，关掉页面也不会丢。</div>
   <p><b>整片意见</b></p>
   <textarea id="overall" placeholder="整体感受，比如：哪一段节奏拖、哪里看不懂、画风、歌词字幕……"></textarea>
  </div>
 </aside>
 <main class="right">
  <div class="top-mobile"><h1>靴の音 · 审片</h1><div class="howto">点画面看这一镜；不好就点标签或写一句话；最后点底部「提交给 Claude」。</div>
   <p><b>整片意见</b></p><textarea id="overall2" placeholder="整体感受"></textarea></div>
  <div id="list"></div>
 </main>
</div>
<div class="bar"><span class="msg" id="msg">已标记 0 镜</span><button id="copy">复制成文字</button><button id="save">保存草稿</button><button class="primary" id="submit">提交给 Claude</button></div>
<script>
const DATA = __DATA__;
const TAGS = ["画面崩坏", "看不懂", "不好看", "动作不对", "节奏/时长不对", "歌词位置", "前后不连贯", "运镜不好"];
const KEY = "kutsu-review-v9";
let st = {overall: "", sections: {}, shots: {}};
try { const s = localStorage.getItem(KEY); if (s) st = Object.assign(st, JSON.parse(s)); } catch (e) {}
const $ = (q) => document.querySelector(q);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const byId = Object.fromEntries(DATA.shots.map((s) => [s.id, s]));
$("#oneline").textContent = DATA.oneline;

function shotHTML(s) {
  const f = st.shots[s.id] || {tags: [], text: ""};
  const ly = s.lyrics.map((l) => `<div class="ly"><span class="ja">${esc(l.ja)}</span><span class="zh">${esc(l.zh)}</span></div>`).join("");
  const h3 = s.h3 ? `<details><summary>动画动作提示词（英文）</summary>${esc(s.h3)}${s.reversed ? "（生成后倒放使用）" : ""}</details>` : "";
  const tags = TAGS.map((t) => `<button class="tag ${f.tags.includes(t) ? "on" : ""}" data-t="${t}">${t}</button>`).join("") +
    `<button class="tag pos ${f.tags.includes("保留") ? "on" : ""}" data-t="保留">保留 👍</button>`;
  return `<article class="shot" id="${s.id}" data-id="${s.id}">
    <div class="thumb" data-play="${s.id}"><img src="thumbs/${s.id}.jpg" loading="lazy" alt="${esc(s.desc)}"><span class="play">▶ ${s.time}</span></div>
    <div><div class="meta"><b>${s.id}</b><span>${s.time}</span><span>${s.dur.toFixed(1)} 秒</span>
      <span class="badge ${s.mode === "动画" ? "b-anim" : "b-still"}">${s.mode}</span><span>${esc(s.cam)}</span>${s.fx.map((x) => `<span class="fx">${esc(x)}</span>`).join("")}</div>
     <p class="desc">${esc(s.desc)}</p>${ly}${h3}
     <div class="tags">${tags}</div>
     <textarea data-note="${s.id}" placeholder="哪里不好、想怎么改（可不写）">${esc(f.text || "")}</textarea></div></article>`;
}
function render() {
  $("#list").innerHTML = DATA.sections.map((sec) => {
    const b = sec.mode === "动画" ? "b-anim" : sec.mode === "插画" ? "b-still" : "b-mix";
    return `<section class="sec" id="sec-${esc(sec.name)}"><h2>${esc(sec.name)}<small>${sec.range} · ${sec.shots.length} 镜</small><span class="badge ${b}">${sec.mode}</span></h2>
      <p class="story">${esc(sec.story)}</p><p class="gist">歌词大意：${esc(sec.lyric)}</p>
      <textarea data-sec="${esc(sec.name)}" placeholder="这一段的意见（可不写）">${esc(st.sections[sec.name] || "")}</textarea></section>` +
      sec.shots.map((id) => shotHTML(byId[id])).join("");
  }).join("");
  ["#overall", "#overall2"].forEach((q) => { $(q).value = st.overall || ""; });
  DATA.shots.forEach(mark);
}
function mark(s) {
  const f = st.shots[s.id], el = document.getElementById(s.id); if (!el) return;
  const bad = f && (f.tags.some((t) => t !== "保留") || (f.text || "").trim());
  el.classList.toggle("marked", !!bad); el.classList.toggle("good", !bad && !!(f && f.tags.includes("保留")));
}
function count() { return Object.entries(st.shots).filter(([k, f]) => f.tags.some((t) => t !== "保留") || (f.text || "").trim()).length; }
let timer = null;
function changed() {
  try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {}
  $("#msg").textContent = `已标记 ${count()} 镜 · 已自动保存`;
  clearTimeout(timer); timer = setTimeout(() => post("/save", true), 2500);
}
async function post(path, quiet) {
  try {
    const r = await fetch(path, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(st)});
    const j = await r.json(); if (!quiet || path === "/submit") $("#msg").textContent = `已标记 ${count()} 镜 · ${j.msg}`; return true;
  } catch (e) {
    if (!quiet) $("#msg").textContent = `已标记 ${count()} 镜 · 连不上本地服务（意见已存在浏览器里）。请点「复制成文字」，粘贴给 Claude。`;
    return false;
  }
}
function toMD() {
  const L = [`# 《靴の音》审片反馈`, ""];
  if ((st.overall || "").trim()) L.push("## 整体", st.overall.trim(), "");
  const secs = Object.entries(st.sections).filter(([k, v]) => v.trim()); if (secs.length) { L.push("## 段落"); secs.forEach(([k, v]) => L.push(`- **${k}**：${v.trim()}`)); L.push(""); }
  const m = Object.entries(st.shots).filter(([k, f]) => f.tags.length || (f.text || "").trim()).sort();
  L.push(`## 镜头（${m.length} 镜）`); m.forEach(([k, f]) => L.push(`- **${k}** ${byId[k].time}「${byId[k].desc}」｜${f.tags.join("、") || "—"}｜${(f.text || "").trim()}`));
  return L.join("\n");
}
document.addEventListener("click", (e) => {
  const t = e.target.closest(".tag");
  if (t) { const id = t.closest(".shot").dataset.id; const f = st.shots[id] = st.shots[id] || {tags: [], text: ""};
    const k = t.dataset.t; f.tags = f.tags.includes(k) ? f.tags.filter((x) => x !== k) : [...f.tags, k]; t.classList.toggle("on"); mark(byId[id]); changed(); return; }
  const p = e.target.closest("[data-play]"); if (p) { playShot(p.dataset.play); }
});
document.addEventListener("input", (e) => {
  const el = e.target;
  if (el.dataset.note) { const f = st.shots[el.dataset.note] = st.shots[el.dataset.note] || {tags: [], text: ""}; f.text = el.value; mark(byId[el.dataset.note]); changed(); }
  else if (el.dataset.sec) { st.sections[el.dataset.sec] = el.value; changed(); }
  else if (el.id === "overall" || el.id === "overall2") { st.overall = el.value; const o = el.id === "overall" ? "#overall2" : "#overall"; $(o).value = el.value; changed(); }
});
const v = $("#v"); let stopAt = null;
function playShot(id) { const s = byId[id]; v.currentTime = s.start + 0.01; stopAt = $("#cont").checked ? null : s.end; v.play(); }
$("#playAll").onclick = () => { v.currentTime = 0; stopAt = null; v.play(); };
let lastId = null;
v.addEventListener("timeupdate", () => {
  const t = v.currentTime;
  if (stopAt !== null && t >= stopAt) { v.pause(); stopAt = null; }
  const s = DATA.shots.find((x) => t >= x.start && t < x.end); if (!s || s.id === lastId) return;
  if (lastId) document.getElementById(lastId)?.classList.remove("playing");
  lastId = s.id; const el = document.getElementById(s.id); el.classList.add("playing");
  $("#now").innerHTML = `正在播放 <b>${s.id}</b> ${s.time} · ${esc(s.section)} · ${esc(s.desc)}`;
  if ($("#follow").checked && !v.paused) el.scrollIntoView({behavior: "smooth", block: "start"});
});
$("#save").onclick = () => post("/save", false);
$("#copy").onclick = async () => { try { await navigator.clipboard.writeText(toMD()); $("#msg").textContent = `已标记 ${count()} 镜 · 已复制，可以直接粘贴给 Claude`; } catch (e) { prompt("复制下面的文字：", toMD()); } };
$("#submit").onclick = async () => { if (await post("/submit", false)) $("#submit").disabled = true; };
render(); $("#msg").textContent = `已标记 ${count()} 镜`;
</script></body></html>
"""
(OUT / "index.html").write_text(PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False)))
print("board/review/index.html", len(sections), "段", len(shots), "镜", sum(1 for s in shots if s["mode"] == "动画"), "镜动画")
