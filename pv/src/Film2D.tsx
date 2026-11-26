// Film2D：用 NovelAI 首帧静图 + 代码做 2D 动画（不经 AI 视频，画面不会崩）。
// 读 JSON 镜头表：每镜 {id, start, end, img | video, cam, fx[]}。运动按一拍二（每 2 帧更新一次）。
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate, Easing, random} from 'remotion';
import {FPS, MINCHO} from './common';

type CamKey = {at: number; x: number; y: number; s: number; ease?: string};
type Cam = {from?: [number, number, number]; to?: [number, number, number]; ease?: string; keys?: CamKey[]};
type Fx = {[k: string]: any; t: string};
// bump：按拍轻微放大（副歌/终段卡点用），值为放大幅度，如 0.015；需要 Film.beat 节拍网格
export type Shot2D = {id: string; start: number; end: number; img?: string; video?: string; videoFrom?: number; cam?: Cam; fx?: Fx[]; bump?: number};
export type Lyric = {t0: number; t1: number; text: string; side: string; times?: number[]};
export type Film = {id: string; t0: number; t1: number; audio: string; shots: Shot2D[]; beat?: {bar0: number; beat: number}; smooth?: boolean; lyrics?: Lyric[]};

// 竖排歌词（明朝体）：有逐字时间（times）时卡拉 OK 式点亮——整句先半透明出现，唱到哪个字点亮哪个字；
// 没有时间时退回旧做法（逐字显现）。句尾 0.3 秒淡出；放在人物的另一侧
const Lyrics: React.FC<{lines: Lyric[]; t0: number}> = ({lines, t0}) => {
  const t = t0 + useCurrentFrame() / FPS;
  const L = lines.find((l) => t >= l.t0 && t < l.t1 + 0.3);
  if (!L) return null;
  const chars = [...L.text];
  const reveal = Math.floor((t - L.t0) / 0.06) + 1;
  const lit = (i: number) => L.times ? interpolate(t, [L.times[i] - 0.04, L.times[i] + 0.04], [0.3, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : (i < reveal ? 1 : 0);
  const o = interpolate(t, [L.t0, L.t0 + 0.12, L.t1, L.t1 + 0.3], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <div style={{position: 'absolute', top: H * 0.08, height: H * 0.84, [L.side === 'left' ? 'left' : 'right']: W * 0.05, writingMode: 'vertical-rl',
    fontFamily: MINCHO, fontWeight: 700, fontSize: 50, color: '#fff6e4', letterSpacing: '0.12em', lineHeight: 1.5, whiteSpace: 'pre', opacity: o,
    textShadow: '0 0 12px rgba(10,14,40,0.85), 2px 2px 0 rgba(10,14,40,0.9)'}}>
    {chars.map((c, i) => <span key={i} style={{opacity: lit(i)}}>{c}</span>)}
  </div>;
};
const W = 1920, H = 1080;
const twos = (f: number) => Math.floor(f / 2) * 2;   // 一拍二
const mod = (v: number, m: number) => ((v % m) + m) % m;

// 飘落/上升粒子：雪（dot）、樱花红叶（petal）、梦里的光点（spark，speed 取负值往上飘）
const Fall: React.FC<{n?: number; color?: string; size?: [number, number]; speed?: number; drift?: number; a?: number; shape?: string; seed?: string}> = (
  {n = 80, color = '255,255,255', size = [3, 8], speed = 3, drift = 1, a = 0.85, shape = 'dot', seed = 'f'}) => {
  const f = twos(useCurrentFrame());
  return <AbsoluteFill style={{pointerEvents: 'none'}}>{Array.from({length: n}).map((_, i) => {
    const r = (k: string) => random(`${seed}${k}${i}`);
    const sz = size[0] + r('z') * (size[1] - size[0]), sp = speed * (0.6 + r('s') * 0.8);
    const y = mod(r('y') * (H + 80) + f * sp, H + 80) - 40;
    const x = r('x') * W + Math.sin(f * 0.05 + r('p') * 6) * 28 * drift;
    const op = a * (0.55 + 0.45 * r('a'));
    if (shape === 'petal') return <div key={i} style={{position: 'absolute', left: x, top: y, width: sz * 1.7, height: sz, borderRadius: '80% 0 80% 0',
      background: `rgba(${color},${op})`, transform: `rotate(${f * (2 + r('r') * 4) + r('o') * 360}deg)`}} />;
    if (shape === 'spark') return <div key={i} style={{position: 'absolute', left: x - sz * 2, top: y - sz * 2, width: sz * 4, height: sz * 4, borderRadius: '50%', mixBlendMode: 'screen',
      background: `radial-gradient(circle, rgba(${color},${op}) 0%, rgba(${color},${op * 0.3}) 40%, rgba(${color},0) 70%)`}} />;
    return <div key={i} style={{position: 'absolute', left: x, top: y, width: sz, height: sz, borderRadius: '50%', background: `rgba(${color},${op})`, filter: sz > 6 ? 'blur(1.5px)' : undefined}} />;
  })}</AbsoluteFill>;
};
// 漏光转场：暖色光带从左扫到右（动静段落交界用）
const Leak: React.FC<{at: number; d?: number; color?: string}> = ({at, d = 0.8, color = '255,200,140'}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at * FPS, (at + d) * FPS], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)});
  if (p <= 0 || p >= 1) return null;
  const a = Math.sin(p * Math.PI) * 0.85, x = -60 + p * 220;
  return <AbsoluteFill style={{mixBlendMode: 'screen', pointerEvents: 'none',
    background: `linear-gradient(100deg, rgba(${color},0) ${x - 40}%, rgba(${color},${a}) ${x}%, rgba(255,240,220,${a * 0.6}) ${x + 12}%, rgba(${color},0) ${x + 45}%)`}} />;
};
// 淡入淡出（黑场）
const Fade: React.FC<{at: number; d?: number; dir?: string}> = ({at, d = 1, dir = 'in'}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [at * FPS, (at + d) * FPS], dir === 'in' ? [1, 0] : [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: '#000', opacity: o}} />;
};

const Glow: React.FC<{x: number; y: number; r: number; color?: string; base?: number; amp?: number; spd?: number; seed?: string}> = ({x, y, r, color = '255,196,110', base = 0.35, amp = 0.18, spd = 1, seed = 'g'}) => {
  const f = twos(useCurrentFrame());
  const n = Math.sin(f * 0.21 * spd + random(seed) * 6) * 0.5 + Math.sin(f * 0.53 * spd + random(seed + 'b') * 6) * 0.3 + (random(`${seed}${Math.floor(f / 6)}`) - 0.5) * 0.4;
  const a = Math.max(0, base + amp * n);
  return <div style={{position: 'absolute', left: x * W - r, top: y * H - r, width: 2 * r, height: 2 * r, borderRadius: '50%', mixBlendMode: 'screen',
    background: `radial-gradient(circle, rgba(${color},${a}) 0%, rgba(${color},${a * 0.45}) 35%, rgba(${color},0) 70%)`}} />;
};
const Cone: React.FC<{x: number; y: number; w: number; h: number; t0: number; t1: number; dur: number; a?: number}> = ({x, y, w, h, t0, t1, a = 0.55}) => {
  const f = twos(useCurrentFrame());
  const p = interpolate(f, [t0 * FPS, t1 * FPS], [0.05, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return <div style={{position: 'absolute', left: x * W - (w * W * p) / 2, top: y * H - h * H * 0.15, width: w * W * p, height: h * H, mixBlendMode: 'screen',
    background: `radial-gradient(ellipse at 50% 15%, rgba(255,205,120,${a}) 0%, rgba(255,180,90,${a * 0.4}) 40%, rgba(255,170,80,0) 72%)`}} />;
};
const Rain: React.FC<{n?: number; a?: number}> = ({n = 60, a = 0.2}) => {
  const f = twos(useCurrentFrame());
  return <AbsoluteFill style={{pointerEvents: 'none'}}>{Array.from({length: n}).map((_, i) => {
    const sp = 36 + random(`s${i}`) * 26, L = 40 + random(`l${i}`) * 80;
    const x = random(`x${i}`) * W, y = ((random(`y${i}`) * H + f * sp) % (H + 160)) - 120;
    return <div key={i} style={{position: 'absolute', left: x - y * 0.1, top: y, width: 2, height: L, background: `rgba(220,235,255,${a})`, transform: 'rotate(6deg)'}} />;
  })}</AbsoluteFill>;
};
// 2D 动画风格的水滴：白芯 + 深色描边，落下后溅一个小环
const Drop: React.FC<{x: number; y0: number; y1: number; at: number}> = ({x, y0, y1, at}) => {
  const f = twos(useCurrentFrame()); const s = at * FPS;
  const fall = interpolate(f, [s, s + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.quad)});
  const ring = interpolate(f, [s + 10, s + 22], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const hang = interpolate(f, [s - 18, s], [0.6, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const y = y0 + (y1 - y0) * fall;
  return <>
    {ring < 1 && fall < 1 && <svg style={{position: 'absolute', left: x * W - 14, top: y * H - 20}} width={28} height={40}>
      <path d={`M14 ${4 + (1 - hang) * 10} C 22 18, 24 26, 14 34 C 4 26, 6 18, 14 ${4 + (1 - hang) * 10} Z`} fill="#e9f4ff" stroke="#22304e" strokeWidth={2.5} />
      <ellipse cx={11} cy={24} rx={2.5} ry={4} fill="#fff" /></svg>}
    {ring > 0 && ring < 1 && <div style={{position: 'absolute', left: x * W - 60 * ring, top: y1 * H - 8 * ring, width: 120 * ring, height: 16 * ring, borderRadius: '50%',
      border: `3px solid rgba(220,240,255,${1 - ring})`}} />}
  </>;
};
const Flash: React.FC<{t: number; d?: number; a?: number}> = ({t, d = 0.25, a = 0.85}) => {
  const f = useCurrentFrame(); const o = interpolate(f, [t * FPS, t * FPS + 1, (t + d) * FPS], [0, a, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: '#fff', opacity: o}} />;
};
const Title: React.FC<{text: string; x: number; y: number; size: number; t: number; vertical?: boolean; sub?: string}> = ({text, x, y, size, t, vertical, sub}) => {
  const f = useCurrentFrame(); const s0 = t * FPS;
  const o = interpolate(f, [s0, s0 + 2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const sc = interpolate(f, [s0, s0 + 5], [1.6, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.8))});
  return <div style={{position: 'absolute', left: x * W, top: y * H, opacity: o, transform: `scale(${sc})`, transformOrigin: 'left top'}}>
    <div style={{writingMode: vertical ? 'vertical-rl' : 'horizontal-tb', fontFamily: MINCHO, fontWeight: 800, fontSize: size, color: '#fff6e4', letterSpacing: '0.1em', lineHeight: 1.25, whiteSpace: 'pre',
      textShadow: '0 0 18px rgba(255,190,90,0.55), 3px 3px 0 #10183a'}}>{text}</div>
    {sub && <div style={{fontFamily: MINCHO, fontWeight: 800, fontSize: size * 0.28, color: '#e8dcc8', marginTop: 18, letterSpacing: '0.2em'}}>{sub}</div>}
  </div>;
};
const Sparkle: React.FC<{x: number; y: number; at: number; size?: number}> = ({x, y, at, size = 60}) => {
  const f = useCurrentFrame(); const p = interpolate(f, [at * FPS, at * FPS + 4, at * FPS + 12], [0, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <svg style={{position: 'absolute', left: x * W - size, top: y * H - size, opacity: p, transform: `scale(${0.6 + p * 0.6}) rotate(${p * 30}deg)`}} width={size * 2} height={size * 2}>
    <path d={`M${size} 0 L${size * 1.12} ${size * 0.88} L${size * 2} ${size} L${size * 1.12} ${size * 1.12} L${size} ${size * 2} L${size * 0.88} ${size * 1.12} L0 ${size} L${size * 0.88} ${size * 0.88} Z`} fill="#fffbe8" /></svg>;
};

const EASE: {[k: string]: (t: number) => number} = {
  fast: Easing.out(Easing.cubic), settle: Easing.out(Easing.poly(4)), snap: Easing.out(Easing.exp), linear: Easing.linear, in: Easing.in(Easing.quad), slow: Easing.inOut(Easing.sin),
};
// 关键帧镜头：keys 按镜头内秒数排列，每段用“到达那一帧”的 ease
const keyCam = (keys: CamKey[], t: number): [number, number, number] => {
  if (t <= keys[0].at) return [keys[0].x, keys[0].y, keys[0].s];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t < b.at) {
      const p = (EASE[b.ease ?? 'slow'] ?? EASE.slow)(Math.min(1, Math.max(0, (t - a.at) / Math.max(1e-6, b.at - a.at))));
      return [a.x + (b.x - a.x) * p, a.y + (b.y - a.y) * p, a.s + (b.s - a.s) * p];
    }
  }
  const z = keys[keys.length - 1]; return [z.x, z.y, z.s];
};

const useCamera = (cam: Cam | undefined, dur: number, shake?: Fx, bump?: {amp: number; start: number; bar0: number; beat: number}, smooth?: boolean) => {
  // smooth：镜头每帧都动（日本动画里一拍二是人物作画，推拉摇的摄影是每帧平滑的）；否则沿用旧的一拍二镜头
  const f = smooth ? useCurrentFrame() : twos(useCurrentFrame());
  const c = cam ?? {from: [0.5, 0.5, 1.0], to: [0.5, 0.5, 1.06]};
  let x: number, y: number, s: number;
  if (c.keys && c.keys.length) {
    [x, y, s] = keyCam(c.keys, f / FPS);
  } else {
    const ease = c.ease === 'fast' ? Easing.out(Easing.cubic) : c.ease === 'linear' ? Easing.linear : Easing.inOut(Easing.sin);
    const p = interpolate(f, [0, Math.max(1, dur - 1)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
    [x, y, s] = c.from!.map((v, i) => v + (c.to![i] - v) * p);
  }
  let dx = 0, dy = 0;
  if (shake) {
    const k = interpolate(useCurrentFrame(), [shake.at * FPS, (shake.at + (shake.d ?? 0.4)) * FPS], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    const on = useCurrentFrame() >= shake.at * FPS ? k : 0;
    dx = (random(`sx${f}`) - 0.5) * 2 * (shake.amp ?? 14) * on; dy = (random(`sy${f}`) - 0.5) * 2 * (shake.amp ?? 14) * on;
  }
  // 按拍轻微放大：每拍开头顶一下再衰减
  let bk = 1;
  if (bump && bump.amp) {
    const ph = mod((bump.start + f / FPS - bump.bar0) / bump.beat, 1);
    bk = 1 + bump.amp * Math.exp(-ph * 5);
  }
  // 以 (x,y) 为取景中心放大 s 倍，保证不露边
  const s2 = Math.max(s * bk, 1.0);
  const tx = Math.min(0, Math.max(W - W * s2, W / 2 - x * W * s2)) + dx;
  const ty = Math.min(0, Math.max(H - H * s2 * (1097 / 1080), H / 2 - y * H * s2)) + dy;
  return {tx, ty, s2, style: {transform: `translate(${tx}px, ${ty}px) scale(${s2})`, transformOrigin: '0 0'}};
};

const BIG = 1.5;  // smooth 模式：静图先按 1.5 倍排版，再用 transform 缩小——位移是亚像素的（不按整像素跳），也始终是从大图缩小
const ShotView: React.FC<{s: Shot2D; dur: number; beat?: Film['beat']; smooth?: boolean}> = ({s, dur, beat, smooth}) => {
  const shake = s.fx?.find((e) => e.t === 'shake');
  const cam = useCamera(s.cam, dur, shake, s.bump && beat ? {amp: s.bump, start: s.start, ...beat} : undefined, smooth);
  const camStyle = cam.style;
  const fx = s.fx ?? [];
  return <AbsoluteFill style={{background: '#0b1230', overflow: 'hidden'}}>
    {!s.video && (smooth
      ? <Img src={staticFile(s.img!)} style={{position: 'absolute', left: 0, top: 0, width: W * BIG, height: 1097 * BIG, display: 'block',
          transform: `translate(${cam.tx}px, ${cam.ty}px) scale(${cam.s2 / BIG})`, transformOrigin: '0 0'}} />
      // 旧做法：静图按最终尺寸直接排版（位置会按整像素取整，慢推时会抖）
      : <Img src={staticFile(s.img!)} style={{position: 'absolute', left: cam.tx, top: cam.ty, width: W * cam.s2, height: 1097 * cam.s2, display: 'block'}} />)}
    <AbsoluteFill style={camStyle}>
      {s.video && <OffthreadVideo src={staticFile(s.video)} startFrom={s.videoFrom ?? 0} muted style={{width: W, height: H, objectFit: 'cover'}} />}
      {fx.map((e, i) => e.t === 'glow' ? <Glow key={i} {...(e as any)} seed={`${s.id}${i}`} /> : e.t === 'cone' ? <Cone key={i} {...(e as any)} dur={dur} />
        : e.t === 'drop' ? <Drop key={i} {...(e as any)} /> : e.t === 'sparkle' ? <Sparkle key={i} {...(e as any)} /> : null)}
    </AbsoluteFill>
    {fx.map((e, i) => e.t === 'rain' ? <Rain key={i} n={e.n} a={e.a} /> : e.t === 'flash' ? <Flash key={i} t={e.at} d={e.d} a={e.a} />
      : e.t === 'fall' ? <Fall key={i} {...(e as any)} seed={`${s.id}${i}`} />
      : e.t === 'leak' ? <Leak key={i} at={e.at} d={e.d} color={e.color} />
      : e.t === 'title' ? <Title key={i} text={e.text} x={e.x} y={e.y} size={e.size} t={e.at} vertical={e.vertical} sub={e.sub} /> : null)}
    <AbsoluteFill style={{boxShadow: 'inset 0 0 220px rgba(5,8,25,0.55)'}} />
    {fx.map((e, i) => e.t === 'fade' ? <Fade key={i} at={e.at} d={e.d} dir={e.dir} /> : null)}
  </AbsoluteFill>;
};

export const Film2D: React.FC<{film: Film}> = ({film}) => {
  const fr = (sec: number) => Math.round((sec - film.t0) * FPS);
  return <AbsoluteFill style={{background: '#000'}}>
    <Audio src={staticFile(film.audio)} />
    {film.shots.map((s) => {
      const a = fr(s.start), b = fr(s.end);
      return <Sequence key={s.id} from={a} durationInFrames={b - a}><ShotView s={s} dur={b - a} beat={film.beat} smooth={film.smooth} /></Sequence>;
    })}
    {film.lyrics && <Lyrics lines={film.lyrics} t0={film.t0} />}
  </AbsoluteFill>;
};
export const filmFrames = (film: Film) => Math.round((film.t1 - film.t0) * FPS);
