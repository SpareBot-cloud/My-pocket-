// Small 2D drawing parts for the skyscraper-with-a-hole Short (wind streaks, vortices, anemometer board, mug, phone, clipboard, banner/sign on a tower face).
import React from "react";
import { Easing, interpolate } from "remotion";
import { INK, proj, Cam, P3 } from "../style/flat2d";

export const io = Easing.inOut(Easing.sin);
export const k = (t: number, a: number, b: number, e = io) => interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
export const L = (a: number, b: number, s: number) => a + (b - a) * s;
const fr = (n: number) => { const s = Math.sin(n * 12.9898) * 43758.5453; return s - Math.floor(s); };
export const rnd = fr;

/** wind streaks flowing right -> left (dir -1) or left -> right (dir 1) */
export const Streaks: React.FC<{ t: number; t0?: number; n?: number; y0?: number; y1?: number; sp?: number; a?: number; w?: number; len?: number; seed?: number; dir?: 1 | -1; col?: string }> = ({ t, t0 = 0, n = 26, y0 = 0, y1 = 1280, sp = 1400, a = 0.7, w = 3, len = 170, seed = 0, dir = -1, col = "#ffffff" }) => {
  const W = 720;
  return <g strokeLinecap="round" fill="none" stroke={col}>{Array.from({ length: n }, (_, i) => {
    const yy = y0 + fr(i * 1.7 + seed) * (y1 - y0), v = sp * (0.7 + 0.6 * fr(i * 3.1 + seed)), ln = len * (0.55 + 0.9 * fr(i * 5.3 + seed)), span = W + 2 * ln;
    const m = (((t - t0) * v + fr(i * 7.7 + seed) * span) % span + span) % span, x = dir < 0 ? W + ln - m : -ln + m, wob = 7 * Math.sin(i * 2 + t * 5);
    return <path key={i} d={`M${x},${yy} c${-dir * ln * 0.3},${-wob} ${-dir * ln * 0.65},${wob} ${-dir * ln},0`} strokeWidth={w * (0.6 + 0.8 * fr(i * 9.1 + seed))} opacity={a * (0.5 + 0.5 * fr(i * 4.4 + seed))} />;
  })}</g>;
};
/** spiral (vortex) centred at cx,cy */
export const spiralPath = (cx: number, cy: number, r: number, turns: number, dir: 1 | -1, rot = 0) => {
  const N = Math.round(26 * turns), pts: string[] = [];
  for (let i = 0; i <= N; i++) { const th = (i / N) * turns * Math.PI * 2, rr = (r * i) / N, a = dir * th + rot; pts.push(`${(cx + Math.cos(a) * rr).toFixed(1)},${(cy + Math.sin(a) * rr).toFixed(1)}`); }
  return `M${pts.join(" L")}`;
};
export const Swirl: React.FC<{ cx: number; cy: number; r: number; dir: 1 | -1; t: number; col?: string; w?: number; o?: number; turns?: number }> = ({ cx, cy, r, dir, t, col = "#fff", w = 3, o = 1, turns = 2.3 }) =>
  <path d={spiralPath(cx, cy, r, turns, dir, t * 6 * dir)} stroke={col} strokeWidth={w} fill="none" strokeLinecap="round" opacity={o} />;

/** meters-on-a-wall transform: local (x along +y world, y down) -> screen, for a vertical wall plane. cam = Cam */
export const wall = (c: Cam, o: P3, ex: P3 = [0, 1, 0], ey: P3 = [0, 0, -1]) => {
  const a = proj(c, o), b = proj(c, [o[0] + ex[0], o[1] + ex[1], o[2] + ex[2]]), d = proj(c, [o[0] + ey[0], o[1] + ey[1], o[2] + ey[2]]);
  return `matrix(${b[0] - a[0]} ${b[1] - a[1]} ${d[0] - a[0]} ${d[1] - a[1]} ${a[0]} ${a[1]})`;
};

/* ---------- wind board: pole + spinning cups + dark LED board + windsock ---------- */
export const Anemo: React.FC<{ x: number; y: number; s?: number; t: number; mph: number | null; spin: number; sock: number; shake?: number; hot?: boolean }> = ({ x, y, s = 1, t, mph, spin, sock, shake = 0, hot }) => {
  const sx = shake ? Math.sin(t * 55) * shake : 0, ang = spin * 360 * t, blur = spin > 3;
  const on = mph !== null, txt = on ? `${mph}` : "";
  return <g transform={`translate(${x + sx} ${y}) scale(${s})`}>
    {/* tripod base + pole */}
    <path d="M-34,0 L0,-40 L34,0 M0,-40 L0,-330" stroke={INK} strokeWidth={14} strokeLinecap="round" fill="none" /><path d="M-34,0 L0,-40 L34,0 M0,-40 L0,-330" stroke="#9aa3ac" strokeWidth={7} strokeLinecap="round" fill="none" />
    {/* board */}
    <rect x={-92} y={-300} width={184} height={104} rx={12} fill="#14181c" stroke={INK} strokeWidth={7} />
    <rect x={-84} y={-292} width={168} height={88} rx={8} fill={on ? (hot ? "#3a0c0c" : "#0b2a18") : "#10151b"} />{on ? null : <path d="M-84,-262 L-40,-292 L-6,-292 L-60,-204 L-84,-204 Z" fill="rgba(255,255,255,.07)" />}
    {on ? <><text x={-12} y={-232} fontSize={56} fontWeight={900} textAnchor="middle" dominantBaseline="central" fill={hot ? "#ff4a3a" : "#44ff88"} fontFamily="'DejaVu Sans Mono', monospace">{txt}</text>
      <text x={56} y={-224} fontSize={26} fontWeight={900} textAnchor="middle" dominantBaseline="central" fill={hot ? "#ff4a3a" : "#44ff88"} fontFamily="'DejaVu Sans Mono', monospace">MPH</text></> : null}
    {/* cups (top-down spinning arms seen from the side: three cups orbiting) */}
    <g transform="translate(0 -338)">
      <circle r={8} fill="#555" stroke={INK} strokeWidth={4} />
      {blur ? <ellipse rx={42} ry={11} fill="rgba(255,255,255,.35)" stroke="rgba(20,18,16,.45)" strokeWidth={3} /> : null}
      {[0, 120, 240].map((a, i) => { const q = ((a + ang) * Math.PI) / 180, cx = Math.cos(q) * 38, dep = Math.sin(q); return <g key={i} opacity={blur ? 0.55 : 1}><path d={`M0,0 L${cx},${dep * 4}`} stroke={INK} strokeWidth={4} /><path d={`M${cx - 10},${dep * 4 - 8} q-2,16 10,16 q12,0 10,-16 Z`} fill="#e84a3a" stroke={INK} strokeWidth={3.5} /></g>; })}
    </g>
    {/* windsock on a short arm to the left */}
    <g transform="translate(0 -318)"><path d="M0,0 L-58,-12" stroke={INK} strokeWidth={6} strokeLinecap="round" /><Sock x={-58} y={-12} t={t} a={sock} /></g>
  </g>;
};
/** windsock hanging from (x,y): a=0 droops straight down, a=1 streams horizontally to the left */
export const Sock: React.FC<{ x: number; y: number; t: number; a: number }> = ({ x, y, t, a }) => {
  const ang = L(86, 6, a) + (a > 0.6 ? Math.sin(t * 24) * 5 * a : Math.sin(t * 2) * 2), r = (ang * Math.PI) / 180, len = 112, segs = [0, 1, 2, 3];
  return <g transform={`translate(${x} ${y})`}>{segs.map((i) => { const f0 = i / 4, f1 = (i + 1) / 4, fl = a > 0.6 ? Math.sin(t * 26 - i * 1.4) * 4 * a : 0;
    const p0 = [-Math.sin(r) * len * f0, Math.cos(r) * len * f0 + (i ? fl : 0)], p1 = [-Math.sin(r) * len * f1, Math.cos(r) * len * f1 + fl], w0 = L(15, 6, f0), w1 = L(15, 6, f1), nx = Math.cos(r), ny = Math.sin(r);
    return <path key={i} d={`M${p0[0] - nx * w0},${p0[1] - ny * w0} L${p1[0] - nx * w1},${p1[1] - ny * w1} L${p1[0] + nx * w1},${p1[1] + ny * w1} L${p0[0] + nx * w0},${p0[1] + ny * w0} Z`} fill={i % 2 ? "#f6f2ea" : "#f0701c"} stroke={INK} strokeWidth={3.5} strokeLinejoin="round" />; })}
    <circle r={9} fill="none" stroke={INK} strokeWidth={5} /></g>;
};

/* ---------- mug, phone, clipboard, pencil ---------- */
export const Mug: React.FC<{ x: number; y: number; u: number; tilt?: number; steam?: number; t?: number; level?: number }> = ({ x, y, u, tilt = 0, steam = 0, t = 0, level = 1 }) => <g transform={`translate(${x} ${y}) rotate(${tilt})`}>
  <path d={`M${7 * u},${-10 * u} q${9 * u},0 ${9 * u},${6 * u} q0,${6 * u} ${-9 * u},${6 * u}`} fill="none" stroke={INK} strokeWidth={Math.max(2.4, 2.2 * u)} strokeLinecap="round" />
  <path d={`M${-7.5 * u},${-12 * u} L${-6.5 * u},${8 * u} q0,${2 * u} ${3 * u},${2 * u} L${4.5 * u},${10 * u} q${3 * u},0 ${3 * u},${-2 * u} L${7.5 * u},${-12 * u} Z`} fill="#f4f0e6" stroke={INK} strokeWidth={Math.max(2, 1.6 * u)} strokeLinejoin="round" />
  {level > 0 ? <path d={`M${-6.8 * u},${-10.6 * u} L${6.8 * u},${-10.6 * u} L${6.9 * u},${-9.2 * u} L${-6.9 * u},${-9.2 * u} Z`} fill="#4a2a14" opacity={0.95} /> : null}
  <rect x={-7.5 * u} y={-4 * u} width={15 * u} height={4 * u} fill="#d8302a" opacity={0.9} />
  {steam > 0 ? [-3, 0, 3].map((d, i) => <path key={i} d={`M${d * u},${-14 * u} q${-3 * u},${-5 * u} 0,${-9 * u} q${3 * u},${-4 * u} 0,${-8 * u}`} stroke="rgba(255,255,255,.75)" strokeWidth={Math.max(2, 1.4 * u)} fill="none" strokeLinecap="round" transform={`translate(${Math.sin(t * 3 + i) * 1.5 * u} 0)`} opacity={steam} />) : null}
</g>;
export const Phone: React.FC<{ x: number; y: number; u: number; ang?: number; lit?: boolean }> = ({ x, y, u, ang = 0, lit = true }) => <g transform={`translate(${x} ${y}) rotate(${ang})`}>
  <rect x={-3.6 * u} y={-7 * u} width={7.2 * u} height={14 * u} rx={1.6 * u} fill="#1a1c22" stroke={INK} strokeWidth={Math.max(1.8, 1.2 * u)} />
  <rect x={-2.9 * u} y={-6 * u} width={5.8 * u} height={11.6 * u} rx={1 * u} fill={lit ? "#5ac8fa" : "#0c0e12"} /></g>;
export const Clipboard: React.FC<{ x: number; y: number; u: number; ang?: number }> = ({ x, y, u, ang = 0 }) => <g transform={`translate(${x} ${y}) rotate(${ang})`}>
  <rect x={-11 * u} y={-15 * u} width={22 * u} height={30 * u} rx={1.6 * u} fill="#8a5a2c" stroke={INK} strokeWidth={Math.max(2.2, 1.5 * u)} />
  <rect x={-9 * u} y={-12 * u} width={18 * u} height={25 * u} fill="#fbfaf4" stroke={INK} strokeWidth={Math.max(1.2, 0.6 * u)} />
  {[-7, -3, 1, 5, 9].map((d) => <path key={d} d={`M${-7 * u},${d * u} L${(d === 9 ? 1 : 7) * u},${d * u}`} stroke="#6a7a90" strokeWidth={Math.max(1.2, 0.7 * u)} />)}
  <rect x={-4.5 * u} y={-17 * u} width={9 * u} height={4.4 * u} rx={1 * u} fill="#b8bcc2" stroke={INK} strokeWidth={Math.max(1.8, 1.1 * u)} /></g>;

/* ---------- sign / banner drawn on a tower wall (meters, via wall()) ---------- */
const FONT = "'DejaVu Sans', Arial, sans-serif";
export const RentSign: React.FC<{ c: Cam; on1: number; on2: number }> = ({ c, on1, on2 }) => on1 <= 0 ? null : <g transform={wall(c, [13.2, -33, 156.6])}>
  {[-31, -17].map((x) => <rect key={x} x={x + 33 - 0.2} y={4.4} width={0.4} height={1.6} fill="#5a626a" stroke={INK} strokeWidth={0.12} />)}
  <rect x={0.4} y={0} width={15.2} height={4.8} rx={0.3} fill="#d8242c" stroke={INK} strokeWidth={0.22} />
  <rect x={0.9} y={0.45} width={14.2} height={3.9} rx={0.15} fill="none" stroke="#fff" strokeWidth={0.1} />
  <text x={8} y={1.65} fontSize={1.9} fontWeight={900} textAnchor="middle" dominantBaseline="central" fill="#fff" fontFamily={FONT} opacity={Math.min(1, on1 * 3)}>OFFICES</text>
  <text x={8} y={3.45} fontSize={1.5} fontWeight={900} textAnchor="middle" dominantBaseline="central" fill="#ffe14a" fontFamily={FONT} opacity={Math.min(1, on2 * 3)}>FOR RENT</text></g>;
/** banner hanging from the roof edge: drop 0..1 reveals it downward; word0..2 pop the three lines */
export const Banner: React.FC<{ c: Cam; drop: number; w: [number, number, number]; sway?: number }> = ({ c, drop, w, sway = 0 }) => drop <= 0 ? null : <g transform={wall(c, [13.3, -30, 150])}>
  <clipPath id="bnclip"><rect x={-1} y={-1} width={16} height={10.5 * drop + 1} /></clipPath>
  <path d="M1.6,0 L-0.3,-1" stroke={INK} strokeWidth={0.12} /><path d="M12.4,0 L14.3,-1" stroke={INK} strokeWidth={0.12} />
  <g clipPath="url(#bnclip)" transform={`rotate(${sway} 7 0)`}>
    <rect x={0} y={0} width={14} height={9.6} fill="#fbfaf2" stroke={INK} strokeWidth={0.2} /><rect x={0.4} y={0.4} width={13.2} height={8.8} fill="none" stroke="#d8242c" strokeWidth={0.28} />
    {["NO", "HOLES", "HERE"].map((s, i) => { const pop = Easing.out(Easing.back(2.4))(Math.min(1, w[i])); return pop > 0 ? <text key={s} x={7} y={1.9 + i * 2.7} fontSize={s === "HOLES" ? 2.5 : 2.9} fontWeight={900} textAnchor="middle" dominantBaseline="central" fill="#d8242c" stroke={INK} strokeWidth={0.1} fontFamily={FONT} transform={`translate(7 ${1.9 + i * 2.7}) scale(${pop}) translate(-7 ${-(1.9 + i * 2.7)})`}>{s}</text> : null; })}
  </g></g>;
/** lit office windows on the east face of the rival's tower: cells 3.25 x 3.75 m, rows counted down from the roof */
export const LitWindows: React.FC<{ c: Cam; t: number; rows: number }> = ({ c, t, rows }) => <g transform={wall(c, [13.05, -37, 150])}>
  {Array.from({ length: rows * 8 }, (_, n) => { const r = Math.floor(n / 8), q = n % 8, d = Math.abs(q - 3.5) * 0.12 + r * 0.045, on = 15.55 + d + fr(n * 1.3) * 0.5; return t > on && fr(n * 2.9) > 0.22 ? <rect key={n} x={q * 3.25 + 0.2} y={r * 3.75 + 0.15} width={2.85} height={2.7} fill="rgba(255,228,150,.5)" /> : null; })}</g>;
