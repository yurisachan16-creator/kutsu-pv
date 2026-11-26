#!/usr/bin/env python3
"""NovelAI 首帧 → H3 视频（Codex 11-24 给的模板：A=MiniMaxH3ImageToVideo，B=H3HybridRefFL2VAToVideo + 三视图）。
先建 SSH 隧道（本机 1818N → 服务器 818N）。
用法：python3 -I run_i2v.py 端口 名称 首帧.png 提示词.txt [--sheet 三视图.png]   （给 --sheet 即 B 模式）"""
import urllib.error, argparse, json, time, uuid, mimetypes, urllib.error, urllib.parse, urllib.request
from pathlib import Path

D = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("port", type=int); ap.add_argument("name"); ap.add_argument("frame"); ap.add_argument("prompt")
ap.add_argument("--sheet"); ap.add_argument("--sheet2"); ap.add_argument("--seed", type=int, default=20261124)
ap.add_argument("--w", type=int, default=1024); ap.add_argument("--h", type=int, default=576)
ap.add_argument("--fl2va", default="minimax_h3_fl2va_pruned_int8_convrot.safetensors")
ap.add_argument("--len", type=int, default=124); ap.add_argument("--crf", type=float, default=12); ap.add_argument("--upscale", action="store_true")
a = ap.parse_args()
BASE = f"http://127.0.0.1:{a.port}"
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def get(path):   # 断线重试：隧道断了就等它恢复（最多约 40 分钟），不把服务器上还在跑的任务当失败
    for _ in range(240):
        try:
            with op.open(BASE + path, timeout=30) as r: return json.load(r)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError): time.sleep(10)
    raise SystemExit('隧道 40 分钟未恢复')

def upload(path):
    path = Path(path); b = uuid.uuid4().hex; ct = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"type\"\r\n\r\ninput\r\n"
            f"--{b}\r\nContent-Disposition: form-data; name=\"subfolder\"\r\n\r\nkutsu_h3\r\n"
            f"--{b}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n"
            f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{path.name}\"\r\nContent-Type: {ct}\r\n\r\n").encode() \
           + path.read_bytes() + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(BASE + "/upload/image", data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    with op.open(req, timeout=300) as r: j = json.load(r)
    return f"{j['subfolder']}/{j['name']}" if j.get("subfolder") else j["name"]

if a.port in (18188, 8188): raise SystemExit("不用 8188（网页主入口）")
import subprocess
def mem_ok():
    r = subprocess.run(["sh", "-c", "free -g | awk 'NR==2{print $7}'"], capture_output=True, text=True)
    try: return int(r.stdout.strip()) >= 120
    except ValueError: return False
t_wait = time.time()
while True:   # 卡上有别人的任务就等，空闲了再交，不插队；服务器可用内存低于 120G 也等
    if not mem_ok(): time.sleep(30); continue
    q = get("/queue")
    if not (q["queue_running"] or q["queue_pending"]): break
    if time.time() - t_wait > 3 * 3600: raise SystemExit(f"端口 {a.port} 等了 3 小时仍不空闲")
    time.sleep(15)

text = (D / a.prompt).read_text()
if a.sheet:   # 混合节点：参考图先编号，首帧最后
    text = text.replace("<FF>", "<Picture 2>").replace("<REF>", "<Picture 1> shows front, side and back views of the same character; use it for her face, hair, clothing and silhouette. ")
else:
    text = text.replace("<FF>", "<Picture 1>").replace("<REF>", "")
ff = upload(a.frame)
L = {"clip_name": "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", "type": "minimax", "device": "default"}
g = {
    "1": {"class_type": "LoadImage", "inputs": {"image": ff}},
    "2": {"class_type": "CLIPLoader", "inputs": L},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_video_vae_fp16.safetensors"}},
    "4": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}},
    "9": {"class_type": "BasicGuider", "inputs": {"model": ["8", 0], "conditioning": ["6", 0]}},
    "10": {"class_type": "BasicScheduler", "inputs": {"model": ["8", 0], "scheduler": "simple", "steps": 8, "denoise": 1.0}},
    "11": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
    "12": {"class_type": "RandomNoise", "inputs": {"noise_seed": a.seed}},
    "13": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["12", 0], "guider": ["9", 0], "sampler": ["11", 0], "sigmas": ["10", 0], "latent_image": ["6", 1]}},
    "14": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["13", 0]}},
    "15": {"class_type": "VAEDecode", "inputs": {"samples": ["14", 0], "vae": ["3", 0]}},
    "16": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["14", 1], "vae": ["4", 0]}},
    "17": {"class_type": "CreateVideo", "inputs": {"images": ["15", 0], "fps": 24, "audio": ["16", 0]}},
    "18": {"class_type": "SaveVideo", "inputs": {"video": ["17", 0], "filename_prefix": f"kutsu_h3/i2v_{a.name}", "format": "mp4", "codec": "h264", "codec.encoding": "re-encode", "codec.encoding.crf": a.crf}},
    "8": {"class_type": "MiniMaxH3SigmaShift", "inputs": {"model": ["7", 0], "shift_video": 12.0, "shift_audio": 3.0}},
}
LORA = "minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors"
if a.sheet:
    sh = upload(a.sheet)
    g["19"] = {"class_type": "LoadImage", "inputs": {"image": sh}}
    g["21"] = {"class_type": "PrimitiveStringMultiline", "inputs": {"value": text}}
    g["22"] = {"class_type": "PrimitiveInt", "inputs": {"value": a.w}}
    g["23"] = {"class_type": "PrimitiveInt", "inputs": {"value": a.h}}
    g["6"] = {"class_type": "H3HybridRefFL2VAToVideo", "inputs": {
        "clip": ["2", 0], "vae": ["3", 0], "audio_vae": ["4", 0], "prompt": ["21", 0], "width": ["22", 0], "height": ["23", 0],
        "length": a.len, "model_mode": "auto", "ref2va_model": "minimax_h3_ref2va_pruned_int8_convrot.safetensors",
        "fl2va_model": a.fl2va, "ref_image_size": "match",
        "first_frame": ["1", 0], "ref_image_1": ["19", 0]}}
    if a.sheet2:
        g["20"] = {"class_type": "LoadImage", "inputs": {"image": upload(a.sheet2)}}
        g["6"]["inputs"]["ref_image_2"] = ["20", 0]
    g["7"] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["6", 2], "lora_name": LORA, "strength_model": 1.0}}
else:
    g["5"] = {"class_type": "UNETLoader", "inputs": {"unet_name": a.fl2va, "weight_dtype": "default"}}
    g["6"] = {"class_type": "MiniMaxH3ImageToVideo", "inputs": {"clip": ["2", 0], "vae": ["3", 0], "first_frame": ["1", 0],
              "width": a.w, "height": a.h, "length": a.len, "prompt": text}}
    g["7"] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["5", 0], "lora_name": LORA, "strength_model": 1.0}}
if a.upscale:
    g["30"] = {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "4x-UltraSharp.pth"}}
    g["31"] = {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["30", 0], "image": ["15", 0]}}
    g["32"] = {"class_type": "ImageScale", "inputs": {"image": ["31", 0], "upscale_method": "lanczos", "width": 2560, "height": 1440, "crop": "disabled"}}
    g["33"] = {"class_type": "CreateVideo", "inputs": {"images": ["32", 0], "fps": 24, "audio": ["16", 0]}}
    g["34"] = {"class_type": "SaveVideo", "inputs": {"video": ["33", 0], "filename_prefix": f"kutsu_h3/up_{a.name}", "format": "mp4", "codec": "h264", "codec.encoding": "re-encode", "codec.encoding.crf": 14}}
(D / f"request_{a.name}.json").write_text(json.dumps(g, ensure_ascii=False, indent=1))

req = urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": g, "client_id": str(uuid.uuid4())}).encode(), headers={"Content-Type": "application/json"})
try:
    with op.open(req, timeout=60) as r: pid = json.load(r)["prompt_id"]
except urllib.error.HTTPError as e:
    raise SystemExit("提交被拒：" + e.read().decode()[:2000])
print("提交成功", a.name, pid, flush=True)
t0 = time.time()
while True:
    h = get(f"/history/{pid}")
    if pid in h:
        st = h[pid]["status"]
        if st.get("status_str") != "success":
            raise SystemExit("失败：" + json.dumps(st.get("messages", [])[-2:], ensure_ascii=False)[:1500])
        got = 0
        for nid, out in h[pid]["outputs"].items():
            for it in out.get("images", []) + out.get("videos", []):
                qs = urllib.parse.urlencode({k: it[k] for k in ("filename", "subfolder", "type")})
                dst = D / (f"up_{a.name}.mp4" if nid == "34" else f"out_{a.name}.mp4")
                with op.open(f"{BASE}/view?{qs}", timeout=600) as r: dst.write_bytes(r.read())
                got += 1
        print(f"完成 {a.name}：{time.time() - t0:.1f} 秒，下载 {got} 个文件", flush=True)
        raise SystemExit(0 if got else 1)
    time.sleep(5)
