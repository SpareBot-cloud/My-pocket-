// 2D parts for the suspension-bridge Short: decks + cables drawn from the same camera numbers as the three.js stills, gauge dial, ropes, chalk helpers, spool, glints.
import React from "react";
import { Easing } from "remotion";
import { INK, proj, Cam, P3, Hand } from "../style/flat2d";
import { DECK_Z, DECK_W, CABLE_X, TOWER_H } from "./BridgeCams";
import { k, L, rnd } from "./SkyParts";

export type Spec = { x: number; y0: number; y1: number; y2: number };
export const HS: Spec = { x: 28, y0: -40, y1: 100, y2: 430 };   // hero's bridge
export const RS: Spec = { x: -30, y0: -70, y1: 16, y2: 330 };    // rival's bridge (half-built: deck only to y=150)
const ZT = TOWER_H + 1.6, ZM = DECK_Z + 8, ZA = DECK_Z + 4;
export const cableZ = (s: Spec, y: number) => {
  if (y <= s.y1) { const u = Math.max(0, (y - s.y0) / (s.y1 - s.y0)); return ZA + (ZT - ZA) * Math.pow(u, 1.25); }
  const m = (s.y1 + s.y2) / 2, h = (s.y2 - s.y1) / 2, w = (y - m) / h; return ZT - (ZT - ZM) * (1 - w * w);
};
type Fall = (y: number) => { dz: number; dx?: number };
const NONE: Fall = () => ({ dz: 0 });
const yr = (a: number, b: number, st: number) => { const o: number[] = []; for (let y = a; y < b - 1e-6; y += st) o.push(y); o.push(b); return o; };
const wpx = (cam: Cam, depth: number, m: number, min = 1.2) => Math.max(min, (cam.f * m) / depth);
const camY = (cam: Cam) => { // camera world position along Y: solve from M (M = [R | -R*L]); position = -R^T * t
  const m = cam.M, t = [m[0][3], m[1][3], m[2][3]], r = [m[0].slice(0, 3), m[1].slice(0, 3), m[2].slice(0, 3)];
  return [-(r[0][0] * t[0] + r[1][0] * t[1] + r[2][0] * t[2]), -(r[0][1] * t[0] + r[1][1] * t[1] + r[2][1] * t[2]), -(r[0][2] * t[0] + r[1][2] * t[1] + r[2][2] * t[2])];
};
/** one smooth cable drawn as a tapered strip (no joints): steel body, thin wires running along it, a highlight, and a cable band every few hangers */
const WireStrip: React.FC<{ cam: Cam; pt: (x: number, y: number, z: number, ox?: number, oz?: number) => [number, number, number] | null; x: number; sp: Spec; y0: number; y1: number; dm: number; m: number; bright: number }> = ({ cam, pt, x, sp, y0, y1, dm, m, bright }) => {
  const runs: { p: [number, number]; w: number; y: number }[][] = []; let cur: { p: [number, number]; w: number; y: number }[] = [];
  for (const y of yr(y0, y1, 3)) { const a = pt(x, y, cableZ(sp, y)); if (!a) { if (cur.length) runs.push(cur); cur = []; continue; } cur.push({ p: [a[0], a[1]], w: wpx(cam, a[2], dm, 1.4), y }); }
  if (cur.length) runs.push(cur);
  return <g>{runs.filter((r) => r.length > 1).map((r, ri) => {
    const nr = r.map((q, i) => { const a = r[Math.max(0, i - 1)].p, b = r[Math.min(r.length - 1, i + 1)].p, tx = b[0] - a[0], ty = b[1] - a[1], l = Math.hypot(tx, ty) || 1; return [-ty / l, tx / l] as [number, number]; });
    const side = (o: number) => r.map((q, i) => [q.p[0] + nr[i][0] * q.w * o, q.p[1] + nr[i][1] * q.w * o] as [number, number]);
    const poly = (a: [number, number][]) => a.map((q, i) => `${i ? "L" : "M"}${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(" ");
    const Ls = side(0.5), Rs = side(-0.5), body = `${poly(Ls)} ${Rs.slice().reverse().map((q) => `L${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(" ")} Z`, wm = r.reduce((a, q) => a + q.w, 0) / r.length;
    const bands = r.map((q, i) => ({ q, i })).filter(({ q }) => Math.round(q.y) % 24 === 0);
    return <g key={ri}>
      <path d={body} fill="#5d6672" stroke={INK} strokeWidth={wm > 4 ? 2.6 : 1.8} strokeLinejoin="round" />
      {wm > 3.2 ? Array.from({ length: m }, (_, j) => { const o = ((j + 0.5) / m - 0.5) * 0.86; return <path key={j} d={poly(side(o))} fill="none" stroke={j % 3 === 0 ? "#2a2e35" : j % 3 === 1 ? "#7d8794" : "#454c56"} strokeWidth={Math.max(0.5, (wm / m) * 0.62)} strokeLinecap="round" />; }) : null}
      {wm > 3.2 ? <path d={poly(side(-0.3))} fill="none" stroke="#e4e9ef" strokeWidth={Math.max(0.7, wm * 0.1)} opacity={0.5 * bright} strokeLinecap="round" /> : null}
      {wm > 3.2 ? bands.map(({ q, i }) => <line key={`b${i}`} x1={Ls[i][0] + nr[i][0] * q.w * 0.12} y1={Ls[i][1] + nr[i][1] * q.w * 0.12} x2={Rs[i][0] - nr[i][0] * q.w * 0.12} y2={Rs[i][1] - nr[i][1] * q.w * 0.12} stroke="#23272e" strokeWidth={Math.max(1.4, q.w * 0.26)} strokeLinecap="butt" />) : null}
    </g>; })}</g>;
};
/** main cables of a bridge, for y in [ya, yb]. kind wire = bundle of thin wires (dark steel + highlight), chain = forged links.
 *  topDx = sideways shift (m) of the tower tops (sway); fall = per-y drop (m) for a broken cable; strands > 1 draws that many separate wires (close shots). */
export const Cables: React.FC<{ cam: Cam; sp: Spec; ya: number; yb: number; kind: "wire" | "chain"; topDx?: number; fall?: Fall; strands?: number; diam?: number; hangers?: [number, number] | null; bright?: number; cut?: number; lines?: number }> =
  ({ cam, sp, ya, yb, kind, topDx = 0, fall = NONE, strands = 1, diam, hangers = null, bright = 1, cut = 1e9, lines = 7 }) => {
    const cy = camY(cam)[1], y0 = Math.max(ya, cy + 4), ys = yr(y0, Math.min(yb, cut), 5), dm = diam ?? (kind === "chain" ? 1.5 : 1.15);
    const pt = (x: number, y: number, z: number, ox = 0, oz = 0): [number, number, number] | null => {
      const f = fall(y), zz = z + oz + f.dz; if (zz < 0.2) return null;
      const w = Math.max(0, 1 - Math.abs(y - sp.y1) / 70), dx = topDx * Math.pow(z / ZT, 2) * w + (f.dx ?? 0);
      return proj(cam, [x + dx + ox, y, zz]);
    };
    const out: React.ReactNode[] = [];
    [-1, 1].forEach((sd) => {
      const x = sp.x + sd * CABLE_X;
      if (kind === "wire") { out.push(<WireStrip key={`ws${sd}`} cam={cam} pt={pt} x={x} sp={sp} y0={y0} y1={Math.min(yb, cut)} dm={dm} m={Math.max(1, Math.min(lines, 11))} bright={bright} />); }
      else {
      const offs: [number, number][] = strands <= 1 ? [[0, 0]] : Array.from({ length: strands }, (_, i) => { const a = i * 2.4, r = dm * 0.5 * Math.sqrt((i + 0.5) / strands); return [Math.cos(a) * r, Math.sin(a) * r] as [number, number]; });
      offs.forEach(([ox, oz], oi) => {
        for (let i = 0; i < ys.length - 1; i++) {
          const a = pt(x, ys[i], cableZ(sp, ys[i]), ox, oz), b = pt(x, ys[i + 1], cableZ(sp, ys[i + 1]), ox, oz);
          if (!a || !b) continue;
          const w = strands <= 1 ? wpx(cam, (a[2] + b[2]) / 2, dm, kind === "chain" ? 2.2 : 1.6) : wpx(cam, (a[2] + b[2]) / 2, dm / Math.sqrt(strands) * 1.3, 0.7);
          if (strands <= 1) out.push(<g key={`${sd}${i}`}>
            <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={INK} strokeWidth={w + 2.6} strokeLinecap="round" />
            <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={kind === "chain" ? "#4a4d55" : "#6b7480"} strokeWidth={w} strokeLinecap="round" />
            {kind === "chain" && w > 5 ? <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke="#9aa0aa" strokeWidth={w * 0.55} strokeDasharray={`${w * 0.5} ${w * 0.5}`} opacity={0.8 * bright} /> : null}
            <line x1={a[0]} y1={a[1] - w * 0.18} x2={b[0]} y2={b[1] - w * 0.18} stroke="#c9d0d8" strokeWidth={Math.max(0.8, w * 0.22)} opacity={0.5 * bright} />
          </g>);
          else out.push(<line key={`${sd}-${oi}-${i}`} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={oi % 3 === 0 ? "#2a2e35" : oi % 3 === 1 ? "#58616e" : "#8d96a3"} strokeWidth={w} strokeLinecap="round" />);
        }
      });
      }
      if (hangers) {
        for (let y = Math.max(hangers[0], y0); y <= hangers[1]; y += 8) {
          if (y > cut) break;
          const f = fall(y), a = pt(x, y, cableZ(sp, y)), b2 = pt(sp.x + sd * (DECK_W / 2 + 0.3), y, DECK_Z + 0.9 - 0 * f.dz);
          const bb = proj(cam, [sp.x + sd * (DECK_W / 2 + 0.3), y, DECK_Z + 0.9 + f.dz]);
          if (!a || !b2 || DECK_Z + 0.9 + f.dz < 0.2) continue;
          out.push(<line key={`h${sd}${y}`} x1={a[0]} y1={a[1]} x2={bb[0]} y2={bb[1]} stroke="#2a2e35" strokeWidth={wpx(cam, a[2], 0.12, 0.9)} />);
        }
      }
    });
    return <g>{out}</g>;
  };

/** deck of a bridge between y a..b (painted far to near). fall(y) lowers segments (collapse). */
export const DeckSegs: React.FC<{ cam: Cam; sp: Spec; a: number; b: number; col?: string; fall?: Fall; topCol?: string }> = ({ cam, sp, a, b, col = "#3b4048", topCol = "#b59a76", fall = NONE }) => {
  const cy = camY(cam)[1], ys = yr(Math.max(a, cy + 4), b, 8).reverse(), out: React.ReactNode[] = [], hw = DECK_W / 2;
  for (let i = 0; i < ys.length - 1; i++) {
    const yn = ys[i + 1], yf = ys[i]; // near, far edge of the segment (ys is far->near)
    const f = fall((yn + yf) / 2), z = DECK_Z + f.dz; if (z < 0.2) continue;
    const dx = f.dx ?? 0, P = (x: number, y: number, zz: number) => proj(cam, [sp.x + x + dx, y, zz]);
    const n1 = P(-hw, yn, z), n2 = P(hw, yn, z), f1 = P(-hw, yf, z), f2 = P(hw, yf, z), g1 = P(-hw, yn, z - 1.6), g2 = P(hw, yn, z - 1.6), gf1 = P(-hw, yf, z - 1.6), gf2 = P(hw, yf, z - 1.6);
    const pl = (p: number[][]) => p.map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(" ");
    out.push(<g key={i}>
      <polygon points={pl([n1, g1, gf1, f1])} fill={col} /><polygon points={pl([n2, g2, gf2, f2])} fill={col} />
      <polygon points={pl([n1, n2, f2, f1])} fill={i % 2 ? topCol : "#a98f6c"} stroke={INK} strokeWidth={0.6} />
      <line x1={n1[0]} y1={n1[1]} x2={f1[0]} y2={f1[1]} stroke="#2a2e35" strokeWidth={Math.max(0.8, (cam.f * 0.12) / n1[2])} /><line x1={n2[0]} y1={n2[1]} x2={f2[0]} y2={f2[1]} stroke="#2a2e35" strokeWidth={Math.max(0.8, (cam.f * 0.12) / n2[2])} />
    </g>);
  }
  return <g>{out}</g>;
};

/* ---------- brass wind gauge (knots), in-world text only: "KNOTS" ---------- */
export const Gauge: React.FC<{ x: number; y: number; s?: number; v: number; shake?: number; t?: number }> = ({ x, y, s = 1, v, shake = 0, t = 0 }) => {
  const ang = -135 + (Math.min(80, Math.max(0, v)) / 80) * 270, jig = shake * Math.sin(t * 60) * 1.6;
  return <g transform={`translate(${x + jig} ${y}) scale(${s})`}>
    <rect x={-12} y={90} width={24} height={150} rx={5} fill="#5a3a20" stroke={INK} strokeWidth={5} />
    <circle r={92} fill="#b98a3a" stroke={INK} strokeWidth={7} /><circle r={80} fill="#f2ecdc" stroke={INK} strokeWidth={4} />
    {Array.from({ length: 9 }, (_, i) => { const a = ((-135 + i * 33.75) * Math.PI) / 180, c = Math.cos(a), sn = Math.sin(a), big = i % 2 === 0; return <g key={i}><line x1={c * (big ? 60 : 66) } y1={sn * (big ? 60 : 66)} x2={c * 74} y2={sn * 74} stroke={INK} strokeWidth={big ? 5 : 3} />{big ? <text x={c * 46} y={sn * 46} fontSize={17} fontWeight={900} textAnchor="middle" dominantBaseline="central" fill={INK} fontFamily="Arial, sans-serif">{i * 10}</text> : null}</g>; })}
    <path d="M-60,40 A74,74 0 0 0 60,40" fill="none" stroke="#c02a2a" strokeWidth={0} />
    <text y={22} fontSize={12} fontWeight={900} textAnchor="middle" fill={INK} fontFamily="Arial, sans-serif" letterSpacing={1}>KNOTS</text>
    <g transform={`rotate(${ang - 90})`}><path d="M-4,-8 L0,-70 L4,-8 Z" transform="rotate(180)" fill="#c02a2a" stroke={INK} strokeWidth={3} strokeLinejoin="round" /><path d="M-5,0 L0,60 L5,0 Z" fill="#c02a2a" stroke={INK} strokeWidth={3} strokeLinejoin="round" /></g>
    <circle r={9} fill="#2a2a2e" stroke={INK} strokeWidth={3} /><path d="M-52,-52 A74,74 0 0 1 -16,-72" stroke="rgba(255,255,255,.6)" strokeWidth={5} fill="none" strokeLinecap="round" />
  </g>;
};

/** mooring rope between two points with slack (0 = taut) and tremble */
export const Rope: React.FC<{ a: [number, number]; b: [number, number]; slack?: number; t?: number; w?: number; tremble?: number }> = ({ a, b, slack = 0.3, t = 0, w = 7, tremble = 0 }) => {
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 + slack * Math.hypot(b[0] - a[0], b[1] - a[1]) * 0.35 + tremble * Math.sin(t * 38) * 2;
  const d = `M${a[0]},${a[1]} Q${mx},${my} ${b[0]},${b[1]}`;
  return <g><path d={d} stroke={INK} strokeWidth={w + 3.4} fill="none" strokeLinecap="round" /><path d={d} stroke="#c2a468" strokeWidth={w} fill="none" strokeLinecap="round" /><path d={d} stroke="#8a7040" strokeWidth={w} fill="none" strokeLinecap="butt" strokeDasharray={`${w * 0.6} ${w * 1.6}`} /></g>;
};

/** reel of wire (side view) */
export const Spool: React.FC<{ x: number; y: number; u?: number; rot?: number }> = ({ x, y, u = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${u})`}>
    <rect x={-24} y={-18} width={48} height={36} rx={3} fill="#9aa4b0" stroke={INK} strokeWidth={4} />
    {[-16, -9, -2, 5, 12].map((o) => <line key={o} x1={-23} y1={o} x2={23} y2={o} stroke="#5a6470" strokeWidth={2} opacity={0.7} />)}
    <rect x={-30} y={-26} width={10} height={52} rx={3} fill="#b0763a" stroke={INK} strokeWidth={4} /><rect x={20} y={-26} width={10} height={52} rx={3} fill="#b0763a" stroke={INK} strokeWidth={4} />
    <ellipse cx={-25} cy={0} rx={2.6} ry={5} fill="#3a2410" /><path d="M24,-8 q10,-2 14,6 q3,10 -4,16" fill="none" stroke="#9aa4b0" strokeWidth={2.4} />
  </g>);

/** tiny glints drifting on the water */
export const Glints: React.FC<{ t: number; y0: number; y1: number; n?: number; seed?: number; col?: string; a?: number }> = ({ t, y0, y1, n = 26, seed = 3, col = "#ffffff", a = 0.5 }) => (
  <g>{Array.from({ length: n }, (_, i) => { const x = rnd(i * 3 + seed) * 720, yy = y0 + (y1 - y0) * Math.pow(rnd(i * 5 + seed), 0.8), ph = (t * 0.6 + rnd(i + seed * 7)) % 1, o = Math.sin(ph * Math.PI) * a, l = 6 + (yy - y0) * 0.05 + rnd(i) * 10;
    return <line key={i} x1={x} y1={yy} x2={x + l} y2={yy} stroke={col} strokeWidth={1.6 + (yy - y0) * 0.004} strokeLinecap="round" opacity={o} />; })}</g>);

/* ---------- chalk: stroke that draws itself, chalky edge, hand with chalk ---------- */
export const ChalkDefs: React.FC = () => <defs><filter id="chalk" filterUnits="userSpaceOnUse" x="0" y="0" width="720" height="1280"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="4" result="n" /><feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" /></filter></defs>;
export const Chalk: React.FC<{ d: string; len: number; p: number; col?: string; w?: number; fill?: string; dash?: string }> = ({ d, len, p, col = "#f4f1e6", w = 6, fill = "none", dash }) =>
  p <= 0 ? null : <path d={d} fill={fill === "none" ? "none" : fill} fillOpacity={fill === "none" ? 0 : Math.min(1, p * 1.5) * 0.35} stroke={col} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" filter="url(#chalk)" opacity={0.93}
    strokeDasharray={dash ?? len} strokeDashoffset={dash ? 0 : len * (1 - Math.min(1, p))} />;
export const ChalkText: React.FC<{ x: number; y: number; text: string; p: number; size?: number; col?: string; anchor?: "start" | "middle" | "end" }> = ({ x, y, text, p, size = 54, col = "#f4f1e6", anchor = "middle" }) =>
  p <= 0 ? null : <text x={x} y={y} fontSize={size} fontWeight={800} textAnchor={anchor} fill={col} fontFamily="'Comic Sans MS','Chalkboard SE','Segoe Print','DejaVu Sans',sans-serif" filter="url(#chalk)" opacity={0.95}>{text.slice(0, Math.ceil(text.length * Math.min(1, p)))}</text>;
/** forearm + fist holding a piece of chalk, tip at (x,y), arm coming from the bottom right */
export const ChalkHand: React.FC<{ x: number; y: number; on: number; skin?: string; sleeve?: string }> = ({ x, y, on, skin = "#f4d8bc", sleeve = "#e8e2d0" }) => {
  if (on <= 0.01) return null;
  const wx = x + 34, wy = y + 52, ex = x + 190, ey = y + 330, off = (1 - on) * 260, tube = (a: number[], b: number[], w1: number, w2: number) => { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy), nx = -dy / l, ny = dx / l; return `M${a[0] + (nx * w1) / 2},${a[1] + (ny * w1) / 2} L${b[0] + (nx * w2) / 2},${b[1] + (ny * w2) / 2} L${b[0] - (nx * w2) / 2},${b[1] - (ny * w2) / 2} L${a[0] - (nx * w1) / 2},${a[1] - (ny * w1) / 2} Z`; };
  return <g transform={`translate(${off} ${off * 1.2})`}>
    <path d={tube([wx, wy], [ex, ey], 40, 58)} fill={skin} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <path d={tube([L(wx, ex, 0.5), L(wy, ey, 0.5)], [ex + 30, ey + 80], 62, 70)} fill={sleeve} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <Hand x={wx} y={wy} ang={36} side="r" u={9.5} ink={6} skin={skin} grip="fist" />
    <rect x={x - 3} y={y - 3} width={12} height={26} rx={3} fill="#f6f4ea" stroke={INK} strokeWidth={3} transform={`rotate(-34 ${x} ${y})`} />
  </g>;
};
export const ease = Easing.inOut(Easing.cubic);
export const tube = (e: [number, number], w: [number, number], we: number, ww: number) => {
  const dx = w[0] - e[0], dy = w[1] - e[1], d = Math.hypot(dx, dy) || 1, nx = -dy / d, ny = dx / d;
  return `M${e[0] + (nx * we) / 2},${e[1] + (ny * we) / 2} L${w[0] + (nx * ww) / 2},${w[1] + (ny * ww) / 2} L${w[0] - (nx * ww) / 2},${w[1] - (ny * ww) / 2} L${e[0] - (nx * we) / 2},${e[1] - (ny * we) / 2} Z`;
};
/** big macro forearm (cream rolled sleeve + skin) ending in a Hand at the wrist; elbow is usually off-screen */
export const MacroArm: React.FC<{ elbow: [number, number]; wrist: [number, number]; grip?: "relaxed" | "open" | "fist" | "point" | "shake" | "flat"; side?: "l" | "r"; u?: number; skin?: string; sleeve?: string; wob?: number }> = ({ elbow, wrist, grip = "fist", side = "r", u = 16.5, skin = "#f4d8bc", sleeve = "#ece5d2" }) => {
  const ang = (Math.atan2(wrist[0] - elbow[0], wrist[1] - elbow[1]) * 180) / Math.PI, m: [number, number] = [L(elbow[0], wrist[0], 0.55), L(elbow[1], wrist[1], 0.55)];
  return <g><path d={tube(elbow, m, 170, 142)} fill={sleeve} stroke={INK} strokeWidth={9} strokeLinejoin="round" /><path d={tube(m, wrist, 112, 92)} fill={skin} stroke={INK} strokeWidth={9} strokeLinejoin="round" />
    <path d={tube(L2(elbow, m, 0.55), m, 150, 142)} fill="rgba(0,0,0,.08)" /><Hand x={wrist[0]} y={wrist[1]} ang={ang} side={side} u={u} ink={9} skin={skin} grip={grip} /></g>;
};
const L2 = (a: [number, number], b: [number, number], s: number): [number, number] => [L(a[0], b[0], s), L(a[1], b[1], s)];
/** jagged crack path from a to b */
export const crackPath = (a: [number, number], b: [number, number], n = 9, amp = 14, seed = 1) => {
  let d = `M${a[0]},${a[1]}`; for (let i = 1; i < n; i++) { const s = i / n; d += ` L${L(a[0], b[0], s) + (rnd(i + seed) - 0.5) * amp * 2},${L(a[1], b[1], s) + (rnd(i * 3 + seed) - 0.5) * amp * 2}`; } return d + ` L${b[0]},${b[1]}`;
};
export { k, L };
