// "A harmless leaf gave him a rash" — the lacquer / chestnut nocebo experiment (Japan). Stickman Animation Style V2.2, 720x1280 30fps on Arghya's voiceover.
// Backgrounds: LacquerBg.tsx (three.js + Poly Haven) -> public/lq/<shot>.png ; 2D stickmen/hands/shoes from style/flat2d.tsx; cameras shared via LacquerCams.ts.
// The voice ends on "the reason", so the last shot lands exactly on the first frame (loop: "...the reason a harmless leaf gave him a rash").
// In-world text (proofread): CHESTNUT, LACQUER (leaf-tray tags), NOCEBO (blackboard); speech bubbles LACQUER!, CHESTNUT, LIE.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, staticFile, Img, Easing, interpolate } from "remotion";
import { StickLook, InkScale, V2_INK, LEG22, walk, Stick2D, Hand, ArmOver, armGeom, reachArm, shoulderAt, proj, poly, Pose, Grip, Outfit, Cam, P3, INK } from "../style/flat2d";
import { Captions } from "../Main";
import { Bubble, Spark } from "./Sucralose";
import { SHOTS, camOf } from "./LacquerCams";
import { BOY, DOC } from "./LacquerCast";
import { Leaf } from "./LacquerLeaves";

const io = Easing.inOut(Easing.sin);
const k = (t: number, a: number, b: number, e = io) => interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
const L = (a: number, b: number, s: number) => a + (b - a) * s;
const CAM: Record<string, Cam> = Object.fromEntries(Object.entries(SHOTS).map(([n, s]) => [n, camOf(s)]));
const pp = (c: string, p: P3) => proj(CAM[c], p);
type Who = { x: number; y: number; h: number };
const who = (c: string, x: number, y: number, z = 0, hm = 1.75): Who => { const a = pp(c, [x, y, z]), b = pp(c, [x, y, z + hm]); return { x: a[0], y: a[1], h: a[1] - b[1] }; };
const blink = (t: number, o = 0) => Math.floor(t * 30 + o) % 83 < 3;
const SKIN = "#f4d8bc", SEAT = -0.3;
type Seg = [number, number];

const BG: React.FC<{ n: string; clip?: string; dim?: number }> = ({ n, clip, dim = 0 }) => (
  <Img src={staticFile(`lq/${n}.png`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280, clipPath: clip, filter: dim ? `brightness(${1 - dim})` : undefined }} />);
const Z: React.FC<{ t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; children: React.ReactNode }> = ({ t, a, b, z0 = 1, z1 = 1.08, fx = 360, fy = 640, children }) => (
  <AbsoluteFill style={{ transform: `scale(${L(z0, z1, k(t, a, b, Easing.linear))})`, transformOrigin: `${fx}px ${fy}px` }}>{children}</AbsoluteFill>);
const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;
const tableClip = (c: string, w: number) => poly(CAM[c], [[-w / 2, 0.78, 0], [w / 2, 0.78, 0], [w / 2, 1.62, 0.77], [-w / 2, 1.62, 0.77]]);

/* ---------- red rash on a stick arm (wide shots): halo + bumps along the forearm ---------- */
const bump = (i: number) => { const f = (n: number) => { const s = Math.sin(n * 12.9898 + i * 78.233) * 43758.5453; return s - Math.floor(s); }; return [f(1), f(2), f(3)]; };
const ArmRash: React.FC<{ p: Who; side: "l" | "r"; seg: Seg; on: number; n?: number }> = ({ p, side, seg, on, n = 14 }) => {
  if (on <= 0) return null; const g = armGeom(p, side, seg), u = g.u;
  return <g><path d={`M${g.e[0]},${g.e[1]} L${g.w[0]},${g.w[1]}`} stroke="rgba(225,70,60,.6)" strokeWidth={7 * u * Math.min(1, on * 1.4)} strokeLinecap="round" />
    {Array.from({ length: n }, (_, i) => { const [a, b, c] = bump(i), s = 0.1 + a * 0.85, x = L(g.e[0], g.w[0], s) + (b - 0.5) * 6 * u, y = L(g.e[1], g.w[1], s) + (c - 0.5) * 6 * u, r = Math.min(1, Math.max(0, on * 1.6 - (i / n) * 0.6));
      return r > 0 ? <circle key={i} cx={x} cy={y} r={(1.1 + c * 0.6) * u * r} fill="#e0584a" stroke="#8a1f1a" strokeWidth={Math.max(0.8, 0.35 * u)} /> : null; })}</g>;
};
const Itch: React.FC<{ x: number; y: number; t: number; u: number }> = ({ x, y, t, u }) => <g stroke="#c4302a" strokeWidth={Math.max(1.5, 0.7 * u)} strokeLinecap="round" fill="none" opacity={0.85}>
  {[-1, 0, 1].map((i) => <path key={i} transform={`translate(${x + i * 5 * u} ${y - 8 * u + Math.sin(t * 22 + i) * 1.2 * u}) rotate(${i * 18})`} d={`M0,0 l${1.2 * u},${-3.5 * u} l${1.2 * u},${3.5 * u} l${1.2 * u},${-3.5 * u}`} />)}</g>;

/** round speech bubble holding a drawing instead of text */
const IconBubble: React.FC<{ x: number; y: number; tx: number; ty: number; on: number; children: React.ReactNode }> = ({ x, y, tx, ty, on, children }) => {
  const sc = Easing.out(Easing.back(2))(Math.min(1, on)), w = 190, h = 190;
  return <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0, transform: `scale(${sc})`, transformOrigin: `${tx}px ${ty}px` }}>
    <path d={`M${x - 20},${y + h / 2 - 6} L${tx},${ty} L${x + 20},${y + h / 2 - 6} Z`} fill="#fff" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <rect x={x - w / 2} y={y - h / 2} width={w} height={h} rx={60} fill="#fff" stroke={INK} strokeWidth={5} /><g transform={`translate(${x} ${y + 6})`}>{children}</g></svg>;
};
/* ---------- 2D wall clock (spins on "Minutes pass") ---------- */
const WallClock: React.FC<{ c: string; spin: number }> = ({ c, spin }) => {
  const a = pp(c, [0.45, 3.5, 2.72]), r = Math.abs(pp(c, [0.67, 3.5, 2.72])[0] - a[0]);
  return <g transform={`translate(${a[0]} ${a[1]})`}><circle r={r * 1.1} fill="#5a4028" stroke={INK} strokeWidth={r * 0.06} /><circle r={r} fill="#f6f2e6" stroke={INK} strokeWidth={r * 0.05} />
    {Array.from({ length: 12 }, (_, i) => <path key={i} d={`M0,${-r * 0.85} L0,${-r * 0.72}`} transform={`rotate(${i * 30})`} stroke={INK} strokeWidth={r * 0.05} />)}
    <path d={`M0,0 L0,${-r * 0.5}`} transform={`rotate(${spin / 12 + 40})`} stroke={INK} strokeWidth={r * 0.09} strokeLinecap="round" /><path d={`M0,0 L0,${-r * 0.78}`} transform={`rotate(${spin})`} stroke={INK} strokeWidth={r * 0.06} strokeLinecap="round" /><circle r={r * 0.07} fill={INK} /></g>;
};

/* ---------- lacquer tree icon for the boy's speech bubble ---------- */
const TreeIcon: React.FC<{ s: number }> = ({ s }) => <g transform={`scale(${s})`}>
  <path d="M-5,40 L-4,0 Q-3,-14 -12,-24 M-4,6 Q6,-6 14,-16 M-4,-6 Q-12,-14 -20,-16" stroke={INK} strokeWidth={9} fill="none" strokeLinecap="round" /><path d="M-5,40 L-4,0 Q-3,-14 -12,-24 M-4,6 Q6,-6 14,-16 M-4,-6 Q-12,-14 -20,-16" stroke="#7a4a28" strokeWidth={5} fill="none" strokeLinecap="round" />
  {[[-14, -28, -40], [16, -20, 20], [-24, -18, -70], [0, -34, -5], [26, -10, 50]].map(([x, y, r], i) => <g key={i} transform={`translate(${x} ${y}) rotate(${r}) scale(.2)`}><Leaf kind="lacquer" s={1} /></g>)}
  {[[-2, 18], [-5, 28], [0, 34]].map(([x, y], i) => <path key={i} d={`M${x},${y} q3,4 0,7 q-3,-3 0,-7 Z`} fill="#f3eddc" stroke={INK} strokeWidth={1.2} />)}</g>;

/* ============ MACRO: top-down table, bare forearms + scientist's hand with a leaf (S1, S5, S6, S8, S10-S12, S15) ============ */
const LA = { e: [150, -90] as [number, number], w: [205, 400] as [number, number] }, RA = { e: [575, -90] as [number, number], w: [515, 400] as [number, number] };
const tube = (e: [number, number], w: [number, number], we: number, ww: number, bulge = 1.08) => {
  const dx = w[0] - e[0], dy = w[1] - e[1], d = Math.hypot(dx, dy), nx = -dy / d, ny = dx / d, mx = (e[0] + w[0]) / 2, my = (e[1] + w[1]) / 2, bw = ((we + ww) / 4) * bulge;
  return `M${e[0] + (nx * we) / 2},${e[1] + (ny * we) / 2} Q${mx + nx * bw},${my + ny * bw} ${w[0] + (nx * ww) / 2},${w[1] + (ny * ww) / 2} L${w[0] - (nx * ww) / 2},${w[1] - (ny * ww) / 2} Q${mx - nx * bw},${my - ny * bw} ${e[0] - (nx * we) / 2},${e[1] - (ny * we) / 2} Z`;
};
const MU = 16.5; // hand scale (px per unit) in macro
const Forearm: React.FC<{ id: string; a: { e: [number, number]; w: [number, number] }; rash: number; bumps: number; t: number; hand?: Grip; wob?: number }> = ({ id, a, rash, bumps, t, hand = "relaxed", wob = 0 }) => {
  const d = tube(a.e, a.w, 150, 106), ang = (Math.atan2(a.w[0] - a.e[0], a.w[1] - a.e[1]) * 180) / Math.PI, N = 46;
  return <g>
    <defs><clipPath id={`fc${id}`}><path d={d} /></clipPath><radialGradient id={`fg${id}`} cx="0.35" cy="0.3" r="0.9"><stop offset="0" stopColor="#fbe6cf" /><stop offset="0.7" stopColor={SKIN} /><stop offset="1" stopColor="#d9b494" /></radialGradient>
      <filter id={`fb${id}`}><feGaussianBlur stdDeviation="16" /></filter></defs>
    <path d={d} fill={`url(#fg${id})`} stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    <g clipPath={`url(#fc${id})`}>
      <ellipse cx={L(a.e[0], a.w[0], 0.55)} cy={L(a.e[1], a.w[1], 0.55)} rx={100} ry={250} fill="#e24a3c" opacity={0.62 * rash} filter={`url(#fb${id})`} transform={`rotate(${-ang} ${L(a.e[0], a.w[0], 0.55)} ${L(a.e[1], a.w[1], 0.55)})`} />
      {Array.from({ length: N }, (_, i) => { const [p, q, r] = bump(i + 5), s = 0.2 + p * 0.74, x = L(a.e[0], a.w[0], s) + (q - 0.5) * 78, y = L(a.e[1], a.w[1], s) + (r - 0.5) * 20, v = Math.min(1, Math.max(0, bumps * 1.5 - (i / N) * 0.5));
        return v > 0 ? <g key={i} transform={`translate(${x} ${y}) scale(${v * (0.75 + r * 0.6)})`}><circle r={9} fill="#e0584a" stroke="#8a1f1a" strokeWidth={2.2} /><circle cx={-2.6} cy={-3} r={2.6} fill="rgba(255,255,255,.7)" /></g> : null; })}
    </g>
    <Hand x={a.w[0]} y={a.w[1]} ang={ang + wob} side={a.w[0] < 360 ? "l" : "r"} u={MU} ink={11} skin={SKIN} grip={hand} />
    {rash > 0.6 ? <Itch x={a.w[0] + 78} y={a.w[1] - 120} t={t} u={7} /> : null}
  </g>;
};
const Sleeve: React.FC<{ s: [number, number]; w: [number, number] }> = ({ s, w }) => <g><path d={tube(s, w, 150, 112, 1.05)} fill="#f7f6f1" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
  <path d={tube([L(s[0], w[0], 0.86), L(s[1], w[1], 0.86)], w, 114, 108, 1)} fill="#e4e1d6" stroke={INK} strokeWidth={8} strokeLinejoin="round" /></g>;
/** scientist's hand (right side, leaf held by the stem). tip = where the leaf tip should be; dir = leaf direction in degrees (180 = left). */
const SciHand: React.FC<{ tip: [number, number]; dir?: number; kind: "chestnut" | "lacquer"; leaf?: boolean; len?: number }> = ({ tip, dir = 172, kind, leaf = true, len = 250 }) => {
  const r = (dir * Math.PI) / 180, ux = Math.cos(r), uy = Math.sin(r), hand = 44, wrist: [number, number] = [tip[0] - ux * (len + hand), tip[1] - uy * (len + hand)];
  const lp: [number, number] = [wrist[0] + ux * hand, wrist[1] + uy * hand], from: [number, number] = [wrist[0] - ux * 220 + 20, wrist[1] - uy * 220 + 6], ang = (Math.atan2(ux, uy) * 180) / Math.PI;
  return <g><Sleeve s={[Math.max(from[0], 640), from[1]]} w={wrist} />
    {leaf ? <g transform={`translate(${lp[0]} ${lp[1]}) rotate(${dir})`}><ellipse cx={len * 0.5} cy={26} rx={len * 0.45} ry={9} fill="rgba(0,0,0,.18)" /><Leaf kind={kind} s={len / 100} /></g> : null}
    <Hand x={wrist[0]} y={wrist[1]} ang={ang} side="r" u={MU} ink={11} skin={SKIN} grip="fist" /></g>;
};
const TAG = (x: number) => pp("macro", [x, -0.135 - 0.2 * 1.05, 0.0]);
const Macro: React.FC<{ t: number }> = ({ t }) => {
  // ---- timeline (voice seconds) ----
  const loop = t < 1.8 || t >= 26.5;
  let lr = 0, lb = 0, rr = 0, rb = 0, focus = 190, zoom = 1, sci: { tip: [number, number]; dir?: number; kind: "chestnut" | "lacquer"; leaf?: boolean } | null = null, rest: { kind: "chestnut" | "lacquer"; p: [number, number]; rot: number } | null = null;
  let scratch: [number, number] | null = null, ring: number | null = null;
  const LP: [number, number] = [70, 250];
  if (t < 1.8) { rest = { kind: "chestnut", p: LP, rot: 12 }; lr = k(t, 1.15, 1.8); lb = k(t, 1.3, 1.8) * 0.6; zoom = L(1.12, 1.2, k(t, 0, 1.8, Easing.linear)); }
  else if (t < 10.4) { const s = (t - 9.2) / 1.2; zoom = 1.25; focus = 200; const sw = Math.sin(s * Math.PI * 2.2); sci = { tip: [L(640, 188, k(t, 9.2, 9.55)), 150 + (t > 9.55 ? 90 + 80 * sw : 0)], kind: "chestnut" }; if (t > 9.75) ring = 0; }
  else if (t < 11.6) { const s = k(t, 10.4, 11.5); focus = L(200, 520, k(t, 10.4, 11.1)); zoom = 1.25; sci = { tip: [L(188, 535, s), L(280, 230, s) - 70 * Math.sin(s * Math.PI)], kind: "chestnut", leaf: true }; }
  else if (t < 14.1) { return null as unknown as React.ReactElement; }
  else if (t < 15.3) { focus = 520; zoom = 1.25; sci = { tip: [L(700, 535, k(t, 14.1, 14.5)), 170 + (t > 14.5 ? 80 * Math.sin((t - 14.5) * 7) : 0)], kind: "lacquer" }; if (t > 14.65) ring = 1; }
  else if (t < 16.2) { return null as unknown as React.ReactElement; }
  else if (t < 19.0) { focus = 200; zoom = L(1.15, 1.35, k(t, 16.2, 19, Easing.linear)); rest = { kind: "chestnut", p: LP, rot: 12 }; lr = k(t, 17.3, 18.6); lb = k(t, 17.9, 18.9); if (t > 18.5) scratch = [L(520, 262, k(t, 18.5, 18.8)) + Math.sin((t - 18.8) * 26) * 20 * k(t, 18.8, 18.9), L(60, 270, k(t, 18.5, 18.8)) + Math.cos((t - 18.8) * 26) * 16 * k(t, 18.8, 18.9)]; }
  else if (t < 21.6) { focus = L(200, 520, k(t, 19.0, 19.5)); zoom = L(1.2, 1.45, k(t, 19, 21.6, Easing.linear)); lr = 1; lb = 1; const lift = k(t, 20.75, 21.1); rest = { kind: "lacquer", p: [408, L(250, -160, lift)], rot: 6 }; if (t > 19.9 && t < 20.75) ring = 1; }
  else { // loop closure: hand lowers the leaf, then leaves
    const down = k(t, 26.5, 26.8), away = k(t, 26.85, 27.08); zoom = 1.2 - 0 * down; focus = 200;
    if (t < 27.08) sci = { tip: [L(L(640, LP[0] + 20, down), 780, away), L(110, LP[1] + 20, down)], dir: L(165, 172, down), kind: "chestnut", leaf: true };
    rest = down > 0.98 ? { kind: "chestnut", p: LP, rot: 12 } : null;
  }
  void loop;
  const wob = scratch ? Math.sin(t * 40) * 4 : 0;
  return <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: `${focus}px 560px` }}>
    <BG n="macro" />
    <Svg>
      <Forearm id="l" a={LA} rash={lr} bumps={lb} t={t} />
      <Forearm id="r" a={RA} rash={rr} bumps={rb} t={t} />
      {/* boy's sleeves (black gakuran cuffs rolled to the elbow) */}
      {[LA, RA].map((a, i) => <g key={i}><path d={`M${a.e[0] - 100},-30 L${a.e[0] + 100},-30 L${a.e[0] + 92},60 Q${a.e[0]},82 ${a.e[0] - 92},60 Z`} fill="#1f2230" stroke={INK} strokeWidth={10} strokeLinejoin="round" /><circle cx={a.e[0] + 60} cy={36} r={9} fill="#d8b040" stroke={INK} strokeWidth={3} /></g>)}
      {rest ? <g transform={`translate(${rest.p[0]} ${rest.p[1]}) rotate(${rest.rot - 8})`}><ellipse cx={120} cy={22} rx={110} ry={10} fill="rgba(0,0,0,.2)" /><Leaf kind={rest.kind} s={2.5} /></g> : null}
      {scratch ? <g><path d={tube([RA.e[0] + 40, -90], [scratch[0] + 20, scratch[1] - 40], 130, 100)} fill={SKIN} stroke={INK} strokeWidth={12} strokeLinejoin="round" /><Hand x={scratch[0]} y={scratch[1]} ang={-8 + wob * 4} side="r" u={MU} ink={11} skin={SKIN} grip="relaxed" /></g> : null}
      {sci ? <SciHand {...sci} /> : null}
      {ring !== null ? (() => { const g = TAG(ring === 1 ? 0.28 : -0.28), pulse = 0.5 + 0.5 * Math.sin(t * 14); return <g><rect x={g[0] - 66} y={g[1] - 28} width={132} height={56} rx={12} fill="none" stroke="#ffd23a" strokeWidth={8} opacity={0.5 + 0.5 * pulse} /></g>; })() : null}
    </Svg>
  </AbsoluteFill>;
};

/* ============ WIDE scenes ============ */
const BOYPOSE = (p: Who, t: number, over?: { la?: Seg; ra?: Seg; mood?: Pose["mood"]; rh?: Grip; lh?: Grip; sweat?: boolean }): Pose => {
  const u = p.h / 100, sL = shoulderAt(p, "l"), sR = shoulderAt(p, "r"), br = Math.sin(t * 2.2) * 0.35;
  return { la: over?.la ?? reachArm(p, "l", sL[0] - 24 * u, sL[1] + 27 * u, "v2.2", br), ra: over?.ra ?? reachArm(p, "r", sR[0] + 24 * u, sR[1] + 27 * u, "v2.2", br), mood: over?.mood ?? "worry", lh: over?.lh ?? "open", rh: over?.rh ?? "open", bob: br, look: [0, 0.2], sweat: over?.sweat };
};

// S3 2.5–6.2 "A blindfolded teenager says lacquer trees make his skin erupt." bubble with a lacquer tree (4.1), rash erupts on his forearm (5.5)
const S3 = ({ t }: { t: number }) => {
  const p = who("duo", 0, 1.9, SEAT, 1.58), u = p.h / 100, erupt = k(t, 5.5, 6.1), jit = erupt > 0 ? Math.sin(t * 30) * 0.8 : 0;
  const pose = BOYPOSE(p, t, { mood: erupt ? "scared" : "worry", sweat: t > 3.2, la: undefined });
  const arm = (side: "l" | "r") => ({ p, side, seg: (side === "l" ? pose.la : pose.ra) as Seg });
  return <Z t={t} a={2.5} b={6.2} z0={1.0} z1={1.1} fx={p.x} fy={p.y - p.h * 0.5}>
    <BG n="duo" /><Svg><Stick2D x={p.x + jit} y={p.y} h={p.h} o={{ ...BOY, blindfold: "#f6f3ea" }} pose={pose} shadow={false} /></Svg>
    <BG n="duo" clip={tableClip("duo", 1.7)} />
    <Svg><ArmOver {...arm("l")} skin={SKIN} grip="open" /><ArmOver {...arm("r")} skin={SKIN} grip="open" />
      <ArmRash p={p} side="l" seg={pose.la as Seg} on={erupt} /><ArmRash p={p} side="r" seg={pose.ra as Seg} on={k(t, 5.6, 6.2)} n={10} />
      {erupt > 0.3 ? <Itch x={p.x - 38 * u} y={p.y - 52 * u} t={t} u={u} /> : null}</Svg>
    {t > 4.0 && t < 5.5 ? <IconBubble x={p.x + 30} y={p.y - p.h * 1.4} tx={p.x + 4} ty={p.y - p.h * 1.0} on={k(t, 4.0, 4.25)}><TreeIcon s={2.0} /></IconBubble> : null}
    {t > 5.5 && t < 5.9 ? <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}><Spark x={p.x + 20} y={p.y - p.h * 1.5} t={t} t0={5.5} n={8} r={p.h * 0.35} /></svg> : null}
  </Z>;
};

// S4 6.2–9.2 "A scientist brushes one arm and warns him it is lacquer." he walks in (6.2–7.2), strokes the boy's right forearm with a chestnut leaf, bubble LACQUER! (8.6)
const S4 = ({ t }: { t: number }) => {
  const bp = who("duo", 0, 1.9, SEAT, 1.58), sx = L(2.05, 1.05, k(t, 6.2, 7.2, Easing.inOut(Easing.quad))), sp = who("duo", sx, 1.2, 0, 1.72), s0 = who("duo", 2.05, 1.2, 0, 1.72), u = sp.h / 100, bu = bp.h / 100;
  const walking = t < 7.2, br = BOYPOSE(bp, t, { mood: "worry", sweat: true });
  const bR = armGeom(bp, "r", br.ra as Seg), brush = k(t, 7.3, 8.5, Easing.linear), stroke = Math.sin(brush * Math.PI * 3);
  const tx = L(bR.w[0] + 12 * bu, bR.e[0] - 4 * bu, 0.5 + 0.5 * stroke), ty = L(bR.w[1], bR.e[1], 0.5 + 0.5 * stroke) - 1.5 * bu;
  const sL = shoulderAt(sp, "l"), reach = k(t, 7.0, 7.3);
  const armSeg = reachArm(sp, "l", L(sL[0] - 9 * u, tx + 10 * u, reach), L(sL[1] + 24 * u, ty - 4 * u, reach), "v2.2", 0, "down");
  const pose: Pose = walking ? { ...walk(sp.x - s0.x, u, -1, { la: armSeg, ra: [6, 3] }, LEG22), mood: "smile", lh: "fist" } : { la: armSeg, ra: [8, 4], lh: "fist", mood: t > 8.4 ? "smirk" : "smile", look: [-0.8, 0.2], blink: blink(t, 12) };
  const g = armGeom(sp, "l", armSeg), over = t > 7.0 && t < 9.2;
  return <Z t={t} a={6.2} b={9.2} z0={1.05} z1={1.12} fx={360} fy={p0(bp)}>
    <BG n="duo" /><Svg><Stick2D x={bp.x} y={bp.y} h={bp.h} o={{ ...BOY, blindfold: "#f6f3ea" }} pose={br} shadow={false} /></Svg>
    <BG n="duo" clip={tableClip("duo", 1.7)} />
    <Svg><Stick2D x={sp.x} y={sp.y} h={sp.h} o={DOC} pose={pose} /><ArmOver p={bp} side="l" seg={br.la as Seg} skin={SKIN} grip="open" /><ArmOver p={bp} side="r" seg={br.ra as Seg} skin={SKIN} grip="open" />
      {over ? <ArmOver p={sp} side="l" seg={armSeg} skin={SKIN} grip="fist"><g transform={`translate(${g.w[0]} ${g.w[1]}) rotate(${150 + stroke * 8})`}><ellipse cx={u * 4} cy={u * 2.6} rx={u * 6} ry={u * 1} fill="rgba(0,0,0,.15)" /><g transform={`translate(${u * 2} 0)`}><Leaf kind="chestnut" s={u * 0.13} /></g></g></ArmOver> : null}</Svg>
    <Bubble x={sp.x + 6} y={sp.y - sp.h * 1.3} tx={sp.x} ty={sp.y - sp.h * 1.0} text="LACQUER!" on={k(t, 8.6, 8.8)} size={38} color="#d81c2c" />
  </Z>;
};
const p0 = (p: Who) => p.y - p.h * 0.55;

// S7 11.6–14.1 "Just chestnut, the scientist says. Another lie." bubble CHESTNUT (11.8) turns into LIE (13.7); he holds up the lacquer leaf, smirking
const S7 = ({ t }: { t: number }) => {
  const bp = who("duo", 0, 1.9, SEAT, 1.58), sp = who("duo", 1.05, 1.2, 0, 1.72), u = sp.h / 100, up = k(t, 11.7, 12.1);
  const br = BOYPOSE(bp, t, { mood: "worry", sweat: true }), sL = shoulderAt(sp, "l");
  const armSeg = reachArm(sp, "l", L(sL[0] - 9 * u, sL[0] - 22 * u, up), L(sL[1] + 24 * u, sL[1] - 14 * u, up), "v2.2", 0, "down"), g = armGeom(sp, "l", armSeg);
  const pose: Pose = { la: armSeg, ra: [8, 4], lh: "fist", mood: t > 13.4 ? "smirk" : "smile", look: [-0.5, 0.2], blink: blink(t, 4) };
  return <Z t={t} a={11.6} b={14.1} z0={1.1} z1={1.2} fx={sp.x - 40} fy={sp.y - sp.h * 0.8}>
    <BG n="duo" /><Svg><Stick2D x={bp.x} y={bp.y} h={bp.h} o={{ ...BOY, blindfold: "#f6f3ea" }} pose={br} shadow={false} /></Svg>
    <BG n="duo" clip={tableClip("duo", 1.7)} />
    <Svg><Stick2D x={sp.x} y={sp.y} h={sp.h} o={DOC} pose={pose} /><ArmOver p={bp} side="l" seg={br.la as Seg} skin={SKIN} grip="open" /><ArmOver p={bp} side="r" seg={br.ra as Seg} skin={SKIN} grip="open" />
      <ArmOver p={sp} side="l" seg={armSeg} skin={SKIN} grip="fist"><g transform={`translate(${g.w[0]} ${g.w[1]}) rotate(-100)`}><g transform={`translate(${u * 2} 0)`}><Leaf kind="lacquer" s={u * 0.2} /></g></g></ArmOver></Svg>
    <Bubble x={sp.x - 20} y={sp.y - sp.h * 1.3} tx={sp.x - 4} ty={sp.y - sp.h * 1.0} text="CHESTNUT" on={k(t, 11.8, 12.0)} size={36} flip={-1} />
    {t > 13.7 ? <Bubble x={sp.x - 20} y={sp.y - sp.h * 1.3} tx={sp.x - 4} ty={sp.y - sp.h * 1.0} text="LIE" on={k(t, 13.7, 13.85)} size={46} color="#d81c2c" /> : null}
  </Z>;
};

// S9 15.3–16.2 "Minutes pass." the wall clock spins, the boy sweats, the light slides
const S9 = ({ t }: { t: number }) => {
  const bp = who("room", 0, 1.9, SEAT, 1.58), sp = who("room", 1.05, 1.2, 0, 1.72), c = pp("room", [0.45, 3.5, 2.72]);
  const br = BOYPOSE(bp, t, { mood: "worry", sweat: true }), spin = (t - 15.3) * 1500;
  return <Z t={t} a={15.3} b={16.2} z0={1.0} z1={1.5} fx={c[0]} fy={c[1] + 80}>
    <BG n="room" dim={0.12 * k(t, 15.3, 16.2)} /><Svg><WallClock c="room" spin={spin} />
      <Stick2D x={bp.x} y={bp.y} h={bp.h} o={{ ...BOY, blindfold: "#f6f3ea" }} pose={br} shadow={false} />
      <Stick2D x={sp.x} y={sp.y} h={sp.h} o={DOC} pose={{ la: [8, 4], ra: [8, 4], mood: "flat", look: [-0.9, -0.5], blink: blink(t, 9) }} /></Svg>
    <BG n="room" clip={tableClip("room", 1.7)} /><Svg><ArmOver p={bp} side="l" seg={br.la as Seg} skin={SKIN} grip="open" /><ArmOver p={bp} side="r" seg={br.ra as Seg} skin={SKIN} grip="open" /></Svg>
  </Z>;
};

// S13 21.6–25.0 "Most of the highly sensitive boys reacted to what they were told." five boys at a long desk, all scratching red forearms; scientist with a clipboard
const BOYS: Outfit[] = [{ ...BOY, hairColor: "#141414" }, { ...BOY, hairColor: "#3a2414" }, { ...BOY, hairColor: "#141414", glasses: true }, { ...BOY, hairColor: "#2a2a2a" }, { ...BOY, hair: "none" }];
const S13 = ({ t }: { t: number }) => {
  const xs = [-1.45, -0.95, -0.45, 0.05, 0.55], ps = xs.map((x) => who("class", x, 1.9, SEAT, 1.58)), sp = who("class", 0.7, 0.15, 0, 1.72), react = k(t, 23.3, 23.7);
  const poses = ps.map((p, i) => { const u = p.h / 100, sL = shoulderAt(p, "l"), br = Math.sin(t * 2.2 + i) * 0.35, ph = t * 22 + i * 2;
    const hand: [number, number] = [sL[0] - 22 * u + Math.sin(ph) * 4 * u, sL[1] + 26 * u + Math.cos(ph) * 3 * u];
    const ra = react ? reachArm(p, "r", L(shoulderAt(p, "r")[0] + 24 * u, hand[0], react), L(shoulderAt(p, "r")[1] + 27 * u, hand[1], react), "v2.2", br) : reachArm(p, "r", shoulderAt(p, "r")[0] + 24 * u, shoulderAt(p, "r")[1] + 27 * u, "v2.2", br);
    return { p, pose: { la: reachArm(p, "l", sL[0] - 22 * u, sL[1] + 27 * u, "v2.2", br), ra, mood: (react > 0.5 ? (i % 2 ? "angry" : "worry") : "flat") as Pose["mood"], lh: "open" as Grip, rh: (react > 0.5 ? "relaxed" : "open") as Grip, bob: br, sweat: t > 22.3 && i % 2 === 0, look: [0.3, 0.4] as [number, number] } }; });
  const sPose: Pose = { la: [10, 4], ra: [40, 95], mood: t > 24.1 ? "smirk" : "smile", rh: "flat", look: [-0.4, 0], blink: blink(t, 2) };
  return <Z t={t} a={21.6} b={25.0} z0={1.0} z1={1.1} fx={360} fy={620}>
    <BG n="class" /><Svg>{poses.map((q, i) => <Stick2D key={i} x={q.p.x} y={q.p.y} h={q.p.h} o={BOYS[i]} pose={q.pose} shadow={false} />)}</Svg>
    <BG n="class" clip={tableClip("class", 3.6)} />
    <Svg>{poses.map((q, i) => <g key={i}><ArmOver p={q.p} side="l" seg={q.pose.la as Seg} skin={SKIN} grip="open" /><ArmRash p={q.p} side="l" seg={q.pose.la as Seg} on={k(t, 23.3 + i * 0.05, 24.2)} n={12} />
      <ArmOver p={q.p} side="r" seg={q.pose.ra as Seg} skin={SKIN} grip={q.pose.rh} /></g>)}
      <Stick2D x={sp.x} y={sp.y} h={sp.h} o={DOC} pose={sPose} /></Svg>
    <Bubble x={sp.x - 30} y={sp.y - sp.h * 1.28} tx={sp.x - 4} ty={sp.y - sp.h * 1.0} text="LACQUER" on={k(t, 24.15, 24.35)} size={34} color="#d81c2c" />
  </Z>;
};

// S14 25.0–26.5 "This is the nocebo effect" blackboard: NOCEBO is chalked up while the voice says it (25.05–25.6), scientist points with a stick, the boy scratches
const S14 = ({ t }: { t: number }) => {
  const sp = who("board", 0.5, 2.5, 0, 1.72), bp = who("board", 2.15, 2.5, 0, 1.58), su = sp.h / 100, bu = bp.h / 100;
  const a = pp("board", [0.5, 3.48, 2.18]), b = pp("board", [2.4, 3.48, 1.38]), wipe = k(t, 25.05, 25.6, Easing.linear), cx = (a[0] + b[0]) / 2, cy = a[1] + (b[1] - a[1]) * 0.36;
  const bs = shoulderAt(bp, "l"), scr = Math.sin(t * 22) * 3 * bu, ls = reachArm(bp, "l", bs[0] - 16 * bu, bs[1] + 16 * bu), rs = reachArm(bp, "r", shoulderAt(bp, "r")[0] - 40 * bu + scr, bs[1] + 24 * bu + scr * 0.6);
  const ptr = reachArm(sp, "r", cx - 70, cy + 26, "v2.2", 0, "down"), pg = armGeom(sp, "r", ptr);
  return <Z t={t} a={25.0} b={26.5} z0={1.0} z1={1.1} fx={360} fy={560}>
    <BG n="board" /><Svg>
      <svg />
      <clipPath id="wp"><rect x={a[0] - 10} y={a[1] - 60} width={(b[0] - a[0] + 20) * wipe} height={200} /></clipPath>
      <text x={cx} y={cy} fontSize={Math.abs(b[0] - a[0]) / 5.4} textAnchor="middle" dominantBaseline="central" fill="#f2f2ea" fontWeight={900} fontFamily="'DejaVu Sans', Arial, sans-serif" letterSpacing={4} clipPath="url(#wp)" style={{ filter: "drop-shadow(0 0 1px rgba(255,255,255,.7))" }}>NOCEBO</text>
      <Stick2D x={sp.x} y={sp.y} h={sp.h} o={DOC} pose={{ la: [10, 4], ra: ptr, rh: "point", mood: "smile", look: [0.6, -0.3], blink: blink(t, 6) }} />
      <Stick2D x={bp.x} y={bp.y} h={bp.h} o={BOY} pose={{ la: ls, ra: rs, mood: t > 25.6 ? "sad" : "worry", lh: "open", rh: "relaxed", look: [-0.7, 0.2], sweat: true }} />
      <ArmRash p={bp} side="l" seg={ls} on={1} n={8} /><g><path d={`M${pg.w[0]},${pg.w[1]} L${pg.w[0] - 28 * su},${pg.w[1] - 12 * su}`} stroke="#c8a060" strokeWidth={2.2 * su} strokeLinecap="round" /></g>
    </Svg>
  </Z>;
};

/* ---------- Japan map beat (S2 1.8–2.5) ---------- */
const ISL: number[][][] = [
  [[139.8, 42.2], [140.3, 43.3], [141.4, 45.4], [142.0, 45.5], [143.3, 44.0], [145.3, 43.3], [145.5, 43.1], [144.0, 42.9], [143.3, 42.0], [141.9, 42.6], [141.0, 42.2], [140.3, 41.8]],
  [[141.4, 41.3], [141.9, 39.5], [141.5, 38.2], [141.0, 36.9], [140.8, 35.7], [139.9, 35.0], [139.0, 34.7], [138.2, 34.6], [137.0, 34.6], [136.9, 34.2], [135.8, 33.5], [135.1, 34.3], [134.0, 34.4], [133.0, 34.3], [131.0, 33.9], [131.2, 34.4], [132.5, 35.4], [134.0, 35.6], [135.5, 35.7], [136.0, 36.3], [136.8, 37.5], [137.3, 37.1], [138.5, 37.4], [139.5, 38.4], [140.0, 39.8], [140.0, 40.8], [140.8, 41.2]],
  [[130.9, 33.9], [131.7, 33.6], [131.9, 32.6], [131.4, 31.4], [130.7, 31.0], [130.2, 31.3], [129.8, 32.6], [129.7, 33.3], [130.3, 33.6]],
  [[132.4, 33.9], [134.2, 34.3], [134.6, 33.8], [134.0, 33.2], [133.0, 32.8], [132.5, 33.3]],
];
const MapJapan = ({ t }: { t: number }) => {
  const P = ([lo, la]: number[]) => [360 + (lo - 137.5) * 37, 600 - (la - 38) * 46] as [number, number], s = k(t, 1.8, 2.5, Easing.linear), pulse = ((t - 1.95) * 2.2) % 1;
  const c = P([137.5, 36.2]);
  return <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #2a6a94 0%, #123a5c 100%)", transform: `scale(${L(1.0, 1.12, s)})`, transformOrigin: "50% 45%" }}>
    <Svg>{Array.from({ length: 9 }, (_, i) => <path key={i} d={`M0,${i * 160} L720,${i * 160}`} stroke="rgba(255,255,255,.07)" strokeWidth={2} />)}{Array.from({ length: 5 }, (_, i) => <path key={i} d={`M${i * 180},0 L${i * 180},1280`} stroke="rgba(255,255,255,.07)" strokeWidth={2} />)}
      {ISL.map((poly2, i) => { const d = `M${poly2.map((q) => P(q).join(",")).join(" L")} Z`; return <g key={i}><path d={d} transform="translate(8 10)" fill="rgba(0,0,0,.28)" /><path d={d} fill="#efe2bb" stroke={INK} strokeWidth={7} strokeLinejoin="round" /></g>; })}
      {t > 1.95 ? <><circle cx={c[0]} cy={c[1]} r={22} fill="#e5262f" stroke={INK} strokeWidth={5} /><circle cx={c[0]} cy={c[1]} r={22 + pulse * 70} fill="none" stroke="#e5262f" strokeWidth={6} opacity={1 - pulse} /></> : null}</Svg>
  </AbsoluteFill>;
};

export const LQ_FRAMES = 816;
const CUTS = [0, 1.8, 2.5, 6.2, 9.2, 11.6, 14.1, 15.3, 16.2, 21.6, 25.0, 26.5, LQ_FRAMES / 30];
const SC: React.FC<{ t: number }>[] = [Macro, MapJapan, S3, S4, Macro, S7, Macro, S9, Macro, S13, S14, Macro];
export const Lacquer: React.FC<{ noCaps?: boolean; at?: number }> = ({ noCaps, at }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, CUTS.findIndex((c, j) => t >= c && t < CUTS[j + 1])), Sc = SC[i];
  const punch = i ? 1 - k(t, CUTS[i], CUTS[i] + 0.2, Easing.out(Easing.cubic)) : 0;
  return (
    <StickLook.Provider value="v2.2"><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("mix.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, filter: "contrast(1.05) saturate(1.1)" }}><Sc t={t} /></AbsoluteFill>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.4) 100%)" }} />
        {noCaps ? null : <Captions />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider>
  );
};
