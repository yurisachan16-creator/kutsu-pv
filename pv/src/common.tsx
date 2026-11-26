// 通用层：雨、竖排明朝体歌词、分层视差镜头、暗角。不做“每拍一闪”，镜头运动只跟剧情走。
import React from 'react';
import {AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame, Easing} from 'remotion';
import {loadFont} from '@remotion/google-fonts/ShipporiMinchoB1';

// 不限定 subsets：日文字形在编号子集里，只给 latin 会回退成黑体
export const {fontFamily: MINCHO} = loadFont('normal', {weights: ['800']});
export const FPS = 24;
export const BEAT = 0.458026 * FPS;
export const INK = '#1a0f2e', GOLD = '#ffd36a';
const ease = Easing.inOut(Easing.sin);

export const Rain: React.FC<{n?: number; alpha?: number; speed?: number}> = ({n = 140, alpha = 0.5, speed = 1}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{pointerEvents: 'none'}}>
    {Array.from({length: n}).map((_, i) => {
      const sp = (60 + random(`s${i}`) * 50) * speed, len = 40 + random(`l${i}`) * 70;
      const x = random(`rx${i}`) * 2100 - 90, y = ((random(`ry${i}`) * 1300 + fr * sp) % 1300) - 150;
      return <div key={i} style={{position: 'absolute', left: x - y * 0.18, top: y, width: 2, height: len, background: `rgba(190,210,255,${alpha * (0.4 + random(`a${i}`) * 0.6)})`, transform: 'rotate(10deg)'}} />;
    })}
  </AbsoluteFill>;
};

export const Vignette: React.FC = () => <AbsoluteFill style={{pointerEvents: 'none', background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(10,5,30,0.5) 100%)'}} />;

// 竖排歌词：逐字浮现，镜头结束前淡出
export const VText: React.FC<{text: string; start: number; x: number; y?: number; size?: number; color?: string; per?: number}> = ({text, start, x, y = 90, size = 84, color = '#fff6ea', per = 3}) => {
  const fr = useCurrentFrame();
  return <div style={{position: 'absolute', left: x, top: y, writingMode: 'vertical-rl', fontFamily: MINCHO, fontWeight: 800, fontSize: size, lineHeight: 1.05, letterSpacing: '0.06em', color}}>
    {[...text].map((c, i) => {
      const t = fr - start - i * per;
      const o = interpolate(t, [0, 6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      const dy = interpolate(t, [0, 8], [-14, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
      return <span key={i} style={{display: 'inline-block', opacity: o, transform: `translateY(${dy}px)`, textShadow: `0 0 16px rgba(255,80,80,0.5), 3px 3px 0 ${INK}`}}>{c}</span>;
    })}
  </div>;
};

// 一个镜头：底图 + 可选人物层（人物层放大得比底图快一点，形成视差；人物层略大，盖住底图里的原人物）
export type Move = {s0: number; s1: number; x0?: number; x1?: number; y0?: number; y1?: number; r0?: number; r1?: number; ox?: number; oy?: number; fgBoost?: number; blur0?: number};
// pos：objectPosition。原图比 16:9 高，默认上下各裁约 9%；要露出画面顶部时传 'top'
export const Shot: React.FC<{src: string; fg?: string; dur: number; m: Move; pos?: string; dir?: string; mirror?: boolean; children?: React.ReactNode; over?: React.ReactNode}> = ({src, fg, dur, m, pos = 'center', dir = 'ch1', mirror = false, children, over}) => {
  const fr = useCurrentFrame();
  const t = interpolate(fr, [0, dur], [0, 1], {extrapolateRight: 'clamp', easing: ease});
  const s = m.s0 + (m.s1 - m.s0) * t;
  const x = (m.x0 ?? 0) + ((m.x1 ?? 0) - (m.x0 ?? 0)) * t, y = (m.y0 ?? 0) + ((m.y1 ?? 0) - (m.y0 ?? 0)) * t;
  const r = (m.r0 ?? 0) + ((m.r1 ?? 0) - (m.r0 ?? 0)) * t;
  const blur = m.blur0 ? interpolate(fr, [0, 6], [m.blur0, 0], {extrapolateRight: 'clamp'}) : 0;
  const origin = `${m.ox ?? 50}% ${m.oy ?? 50}%`;
  const fs = s * (1 + (m.fgBoost ?? 0.03) * t + 0.008);
  const img = (file: string, sc: number) => <Img src={staticFile(`${dir}/${file}.png`)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transformOrigin: origin, transform: `translate(${x}px, ${y}px) rotate(${r}deg) scale(${sc})${mirror ? ' scaleX(-1)' : ''}`, filter: `saturate(1.15) blur(${blur}px)`}} />;
  return <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
    {img(src, s)}
    {children && <AbsoluteFill style={{transformOrigin: origin, transform: `translate(${x}px, ${y}px) rotate(${r}deg) scale(${s})`}}>{children}</AbsoluteFill>}
    {fg && img(fg, fs)}
    {over}
  </AbsoluteFill>;
};
