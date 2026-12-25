// True-3D train shots: one Blender background plus one transparent train frame per video frame (blender-bg/ore3d.py,
// graded by ore3d_post.py into public/ore3dfx). Headlight glare, powder snow off the wheels and depth are added here
// from the per-frame screen anchors.
import React from "react";
import { Img, staticFile, random } from "remotion";
import A from "./ore3d_a.json";
import B from "./ore3d_b.json";
import C from "./ore3d_c.json";
import D from "./ore3d_d.json";

export type Q = [number, number, number]; // screen x, y (720x1280) and distance from the camera in metres
export type Trn = { lamps: Q[]; panto: Q; nose: Q; wheels: Q[]; wire: Q[] };
export type Seq = "a" | "b" | "c" | "d";
const SEQ = { a: A, b: B, c: C, d: D } as unknown as Record<Seq, { frames: Trn[][] }>;
const idx = (s: Seq, i: number) => Math.max(0, Math.min(SEQ[s].frames.length - 1, Math.round(i)));
export const trainsAt = (s: Seq, i: number) => SEQ[s].frames[idx(s, i)];

const FULL: React.CSSProperties = { position: "absolute", left: 0, top: 0, width: 720, height: 1280 };
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));

/** LED headlight glare: cool white, sized by distance */
const Glare: React.FC<{ q: Q; t: number }> = ({ q: [x, y, d] }) => {
  const r = clamp(170 / d, 3, 16);
  return <g><circle cx={x} cy={y} r={r * 3.6} fill="url(#o3g)" opacity={0.6} />
    <rect x={x - r * 9} y={y - r * 0.13} width={r * 18} height={r * 0.26} rx={r * 0.13} fill="#dcecff" opacity={0.3} />
    <circle cx={x} cy={y} r={r * 0.55} fill="#f8fbff" /></g>;
};
/** powder snow thrown back from the wheels: it trails towards where the train came from */
const Spray: React.FC<{ t: number; tr: Trn; seed: number; a: number }> = ({ t, tr, seed, a }) => {
  const w = tr.wheels; if (w.length < 2) return null;
  const bx = w[w.length - 1][0] - w[0][0], by = w[w.length - 1][1] - w[0][1], n = Math.hypot(bx, by) || 1, ux = bx / n, uy = by / n;
  return <g style={{ filter: "blur(3px)" }}>{w.flatMap((q, i) => {
    const s = clamp(150 / q[2], 2, 17);
    return Array.from({ length: 6 }, (_, j) => {
      const r = (k: number) => random(`sp${seed}-${i}-${j}-${k}`), ph = (t * (2.1 + r(1)) + j / 6 + r(2)) % 1;
      const x = q[0] + ux * ph * s * 9 + (r(3) - 0.5) * s * 3, y = q[1] + uy * ph * s * 9 - Math.sin(ph * Math.PI * 0.8) * s * (1.5 + 2 * r(4));
      return <circle key={`${i}-${j}`} cx={x} cy={y} r={s * (0.3 + ph * 1.1)} fill="#eef3ff" opacity={a * 0.5 * (1 - ph)} />;
    });
  })}</g>;
};

export const Run3D: React.FC<{ s: Seq; i: number; t: number; spray?: number; children?: React.ReactNode }> = ({ s, i, t, spray = 1, children }) => {
  const f = idx(s, i), trains = SEQ[s].frames[f];
  return <>
    <Img src={staticFile(`ore3dfx/${s}.jpg`)} style={FULL} />
    <Img src={staticFile(`ore3dfx/${s}/f${String(f).padStart(4, "0")}.png`)} style={FULL} />
    <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>
      <defs><radialGradient id="o3g"><stop offset="0" stopColor="#eef6ff" stopOpacity={0.9} /><stop offset="0.35" stopColor="#bcd8ff" stopOpacity={0.3} /><stop offset="1" stopColor="#9cc4ff" stopOpacity={0} /></radialGradient></defs>
      {trains.map((tr, k) => <g key={k}><Spray t={t} tr={tr} seed={k} a={spray} />{tr.lamps.map((q, m) => (q[2] > 2 ? <Glare key={m} q={q} t={t} /> : null))}</g>)}
    </svg>
    {children}
  </>;
};
