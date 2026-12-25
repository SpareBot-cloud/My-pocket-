// Cheap camera/air effects laid over a scene, UNDER the captions: light beams (fake volumetric light), lens flare, floating pollen, water caustics.
import React from "react";
import { random } from "remotion";

const Layer: React.FC<{ children: React.ReactNode }> = ({ children }) => <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0, mixBlendMode: "screen", pointerEvents: "none" }}>{children}</svg>;

/** soft shafts from a light at (x,y), aimed at `ang` degrees (0 = straight down) */
export const Beams: React.FC<{ t: number; x: number; y: number; ang: number; a?: number; col?: string }> = ({ t, x, y, ang, a = 0.16, col = "#ffe2ac" }) => (
  <Layer><defs><linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={col} stopOpacity={1} /><stop offset="1" stopColor={col} stopOpacity={0} /></linearGradient></defs>
    <g transform={`translate(${x} ${y}) rotate(${-ang})`} style={{ filter: "blur(16px)" }}>{[-24, -10, 3, 17].map((d, i) => <path key={d} transform={`rotate(${d})`} d={`M-6,0 L6,0 L${50 + i * 14},1300 L${-40 - i * 8},1300 Z`} fill="url(#beam)" opacity={a * (0.75 + 0.25 * Math.sin(t * 0.9 + i * 2))} />)}</g></Layer>);

export const Flare: React.FC<{ x: number; y: number; a?: number }> = ({ x, y, a = 1 }) => (
  <Layer><defs><radialGradient id="sun"><stop offset="0" stopColor="#fff1d0" stopOpacity={0.75} /><stop offset="1" stopColor="#ffb860" stopOpacity={0} /></radialGradient></defs>
    <g opacity={a}><circle cx={x} cy={y} r={110} fill="url(#sun)" />
      {[[0.5, 26], [0.9, 48], [1.35, 18]].map(([k, r]) => <circle key={k} cx={x + (360 - x) * k} cy={y + (640 - y) * k} r={r} fill="#8fb4ff" opacity={0.09} />)}</g></Layer>);

export const Pollen: React.FC<{ t: number; n?: number; seed?: number; col?: string }> = ({ t, n = 40, seed = 1, col = "#ffe9b8" }) => (
  <Layer>{Array.from({ length: n }, (_, i) => { const r = (k: number) => random(`p${seed}-${i}-${k}`), big = i % 9 === 0, x = (r(1) * 780 + t * (6 + r(3) * 14)) % 760 - 20, y = (r(2) * 1300 - t * (4 + r(4) * 9) + 2600) % 1300;
    return <circle key={i} cx={x + Math.sin(t * (0.6 + r(5)) + i) * 9} cy={y} r={big ? 6 + r(6) * 5 : 0.9 + r(6) * 1.8} fill={col} opacity={(big ? 0.16 : 0.55) * (0.6 + 0.4 * Math.sin(t * 2 + i * 1.7))} />; })}</Layer>);

/** soft wobbly light net thrown by water onto a hull or wall in the box (x,y,w,h), strongest near the water (bottom) */
export const Caustics: React.FC<{ t: number; x: number; y: number; w: number; h: number; a?: number }> = ({ t, x, y, w, h, a = 0.26 }) => {
  const C = 13, R = 5, pt = (c: number, r: number): [number, number] => [x + (w * c) / C + (r % 2 ? w / C / 2 : 0) + Math.sin(t * 1.9 + c * 2.3 + r * 1.1) * 16, y + (h * r) / R + Math.sin(t * 2.4 + c * 1.7 + r * 2.9) * 8];
  const arc = (p: [number, number], q: [number, number], k: number) => `M${p} Q${(p[0] + q[0]) / 2 + Math.sin(k) * 9},${(p[1] + q[1]) / 2 + Math.cos(k * 1.7 + t * 2) * 11} ${q}`;
  return <Layer><g style={{ filter: "blur(2.4px)" }} fill="none" stroke="#bfe6ff" strokeWidth={3.2} strokeLinecap="round">{Array.from({ length: R }, (_, r) => <g key={r} opacity={(a * (r + 1)) / R}>
    {Array.from({ length: C }, (_, c) => <path key={c} d={arc(pt(c, r), pt(c + 1, r), c * 3 + r) + arc(pt(c, r), pt(c, r + 1), c + r * 5)} />)}</g>)}</g></Layer>;
};
