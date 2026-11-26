#!/usr/bin/env python3
"""审片页本地服务：只监听 127.0.0.1。
GET  静态文件（board/review/ 下，支持 Range，视频可拖动）
POST /save    存草稿 → review/feedback/draft.json
POST /submit  存定稿 → review/feedback/feedback_时间.json + .md，然后退出（Claude 会收到后台任务结束的通知）
用法：python3 -I scripts/review_server.py [端口，默认 8765]"""
import datetime, http.server, json, os, pathlib, sys, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEB = ROOT / "board/review"; FB = ROOT / "review/feedback"; FB.mkdir(parents=True, exist_ok=True)
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".json": "application/json; charset=utf-8",
         ".jpg": "image/jpeg", ".png": "image/png", ".mp4": "video/mp4", ".css": "text/css; charset=utf-8"}


def to_md(d):
    data = json.loads((WEB / "data.json").read_text())
    shots = {s["id"]: s for s in data["shots"]}
    out = [f"# 《靴の音》审片反馈 {datetime.datetime.now():%Y-%m-%d %H:%M}", ""]
    if d.get("overall", "").strip():
        out += ["## 整体", d["overall"].strip(), ""]
    secs = {k: v for k, v in d.get("sections", {}).items() if v.strip()}
    if secs:
        out.append("## 段落")
        out += [f"- **{k}**：{v.strip()}" for k, v in secs.items()] + [""]
    marked = [(k, v) for k, v in d.get("shots", {}).items() if v.get("tags") or v.get("text", "").strip()]
    marked.sort(key=lambda kv: kv[0])
    out.append(f"## 镜头（{len(marked)} 镜）")
    for k, v in marked:
        s = shots.get(k, {})
        out.append(f"- **{k}** {s.get('time', '')}「{s.get('desc', '')}」｜{'、'.join(v.get('tags', [])) or '—'}｜{v.get('text', '').strip()}")
    return "\n".join(out) + "\n"


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        rel = self.path.split("?")[0].lstrip("/") or "index.html"
        p = (WEB / rel).resolve()
        if WEB.resolve() not in p.parents and p != WEB.resolve() or not p.is_file():
            self.send_error(404); return
        size = p.stat().st_size; ctype = TYPES.get(p.suffix, "application/octet-stream")
        rng = self.headers.get("Range")
        if rng and rng.startswith("bytes="):
            a, _, b = rng[6:].partition("-")
            start = int(a) if a else max(0, size - int(b)); end = int(b) if (a and b) else size - 1
            end = min(end, size - 1, start + 8 * 1024 * 1024 - 1)
            self.send_response(206); self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            start, end = 0, size - 1; self.send_response(200)
        self.send_header("Content-Type", ctype); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1)); self.send_header("Cache-Control", "no-cache"); self.end_headers()
        with open(p, "rb") as fh:
            fh.seek(start); left = end - start + 1
            while left > 0:
                chunk = fh.read(min(1 << 20, left))
                if not chunk: break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
                left -= len(chunk)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); body = self.rfile.read(n)
        try:
            d = json.loads(body)
        except ValueError:
            self.send_error(400); return
        if self.path == "/save":
            (FB / "draft.json").write_text(json.dumps(d, ensure_ascii=False, indent=1)); msg = "草稿已保存"
        elif self.path == "/submit":
            ts = f"{datetime.datetime.now():%Y%m%d_%H%M%S}"
            (FB / f"feedback_{ts}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
            (FB / f"feedback_{ts}.md").write_text(to_md(d))
            (FB / "draft.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
            msg = f"已提交给 Claude（review/feedback/feedback_{ts}.md）"
            print("SUBMITTED", f"feedback_{ts}.md", flush=True)
            threading.Timer(1.0, lambda: os._exit(0)).start()
        else:
            self.send_error(404); return
        out = json.dumps({"ok": True, "msg": msg}, ensure_ascii=False).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)


print(f"审片页 http://127.0.0.1:{PORT}/", flush=True)
http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
