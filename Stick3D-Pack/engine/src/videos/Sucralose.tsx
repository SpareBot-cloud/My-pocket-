// "Test" heard as "taste": the accidental discovery of sucralose (London, 1970s). Stickman Animation Style V2, 720x1280 30fps on Arghya's voiceover.
// Backgrounds: blender-bg/sucralose.py -> public/sq/*.png (+ *_fg.png = bench/table layer drawn over people, so nobody clips through furniture).
// Text on screen (proofread): DEPARTMENT OF CHEMISTRY, TELEPHONE, NO EATING / OR DRINKING / IN THE LAB, SUCRALOSE, TASTE PANEL, 1-8 (all in-world),
// speech bubbles TESTING / TASTING / TEST / TASTE, chalk OH, Cl, O, 1, 600.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, staticFile, Img, Easing, interpolate } from "remotion";
import { StickLook, InkScale, V2_INK, walk, Stick2D, Outfit, Pose, proj, stand, Cam, P3, INK } from "../style/flat2d";
import { Captions } from "../Main";
import CAMS from "./sucralose-cams.json";

const C = CAMS as unknown as Record<string, Cam>;
const io = Easing.inOut(Easing.sin);
const k = (t: number, a: number, b: number, e = io) => interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
const L = (a: number, b: number, s: number) => a + (b - a) * s;
const deg = (dx: number, dy: number) => (Math.atan2(dx, dy) * 180) / Math.PI;
const pp = (c: string, p: P3) => proj(C[c], p);
type Seg = [number, number];

/* ---------- cast (designed from the script, everyday 1970s clothes) ---------- */
// young chemist: dark slick hair, pale-blue shirt, brown tie, white lab coat, brown trousers
const CHEM: Outfit = { shirt: "#cfe0f0", collar: true, sleeve: "long", coat: "#f6f6f2", tie: "#7a4a1a", buttons: 3, pants: "#5a4a32", shoes: "#3a2414", hair: "slick", hairColor: "#2a1a0e" };
// same chemist outdoors: brown corduroy jacket instead of the lab coat
const CHEM_OUT: Outfit = { ...CHEM, coat: undefined, jacket: "#8a6a3a", lapel: true, buttons: 2 };
// older professor: grey side hair, grey mustache, glasses, tweed jacket, green tie
const PROF: Outfit = { shirt: "#ffffff", collar: true, sleeve: "long", jacket: "#7a5e3e", lapel: true, tie: "#2a5a3a", buttons: 2, pants: "#5a5a5a", shoes: "#2a1a10", hair: "whiteSides", hairColor: "#cfcfcf", mustache: "#bdbdbd", glasses: true, brows: "#a8a8a8" };
// taste panel: cardigan man, older bald man in navy suit, young ginger man in a sweater vest
const T1: Outfit = { shirt: "#f0e6d0", collar: true, sleeve: "long", vest: "#7a2a2a", buttons: 4, pants: "#3a3a4a", shoes: "#1a1a1a", hair: "slick", hairColor: "#141414" };
const T2: Outfit = { shirt: "#ffffff", collar: true, sleeve: "long", jacket: "#2a3a5a", lapel: true, tie: "#a83a2a", pants: "#2a3a5a", shoes: "#141414", hair: "none", mustache: "#e0e0e0", glasses: true, brows: "#d0d0d0" };
const T3: Outfit = { shirt: "#e8d890", collar: true, sleeve: "long", vest: "#3a6a3a", buttons: 3, pants: "#4a3a2a", shoes: "#3a2414", hair: "slick", hairColor: "#a8501a" };

/* ---------- helpers ---------- */
const BG: React.FC<{ n: string; blur?: number; dim?: number }> = ({ n, blur = 0, dim = 0 }) => (
  <Img src={staticFile(`sq/${n}.png`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280, filter: blur || dim ? `blur(${blur}px) brightness(${1 - dim})` : undefined }} />);
const Z: React.FC<{ t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; children: React.ReactNode }> = ({ t, a, b, z0 = 1, z1 = 1.08, fx = 360, fy = 640, children }) => (
  <AbsoluteFill style={{ transform: `scale(${L(z0, z1, k(t, a, b, Easing.linear))})`, transformOrigin: `${fx}px ${fy}px` }}>{children}</AbsoluteFill>);
const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;
const reach = (sx: number, sy: number, tx: number, ty: number, len: number, side: "l" | "r"): Seg => {
  const dx = tx - sx, dy = ty - sy, d = Math.hypot(dx, dy), a = deg(dx, dy), b = d >= len ? 0 : (Math.acos(Math.min(1, d / len)) * 180) / Math.PI;
  const s = side === "l" ? -1 : 1; return [s * (a + b), s * (a - b)];
};
type Who = { x: number; y: number; h: number };
const sh = (p: Who, side: "l" | "r", bob = 0) => [p.x + (side === "l" ? -8 : 8) * p.h / 100, p.y - 64 * p.h / 100 + bob * p.h / 100] as const;
const mouth = (p: Who, bob = 0): [number, number] => [p.x + 1 * p.h / 100, p.y - 80 * p.h / 100 + bob * p.h / 100];
/** arm of a person aimed at a screen point (stick look: ink line, round hand) */
const aim = (p: Who, side: "l" | "r", tx: number, ty: number, bob = 0): Seg => { const [sx, sy] = sh(p, side, bob); return reach(sx, sy, tx, ty, p.h * 0.31, side); };
/** redraw a stick arm on top of the furniture layer (same math as Stick2D) */
const rad = (d: number) => (d * Math.PI) / 180;
const INKK = V2_INK, LIMBK = 1 + (INKK - 1) * 0.4;
const ArmOver: React.FC<{ p: Who; side: "l" | "r"; seg: Seg; bob?: number; children?: React.ReactNode }> = ({ p, side, seg, bob = 0, children }) => {
  const u = p.h / 100, s = side === "l" ? -1 : 1, [sx, sy] = sh(p, side, bob);
  const e = [sx + Math.sin(rad(s * seg[0])) * 16 * u, sy + Math.cos(rad(s * seg[0])) * 16 * u], w = [e[0] + Math.sin(rad(s * seg[1])) * 15 * u, e[1] + Math.cos(rad(s * seg[1])) * 15 * u];
  return <g><path d={`M${e[0]},${e[1]} L${w[0]},${w[1]}`} stroke={INK} strokeWidth={2.4 * u * LIMBK} strokeLinecap="round" fill="none" />
    <circle cx={w[0]} cy={w[1]} r={2.3 * u} fill="#fff" stroke={INK} strokeWidth={Math.max(1.6, 1.6 * u) * 0.9 * INKK} />{children}</g>;
};
const handOf = (p: Who, side: "l" | "r", seg: Seg, bob = 0): [number, number] => {
  const u = p.h / 100, s = side === "l" ? -1 : 1, [sx, sy] = sh(p, side, bob);
  const e = [sx + Math.sin(rad(s * seg[0])) * 16 * u, sy + Math.cos(rad(s * seg[0])) * 16 * u]; return [e[0] + Math.sin(rad(s * seg[1])) * 15 * u, e[1] + Math.cos(rad(s * seg[1])) * 15 * u];
};
const blink = (t: number, o = 0) => Math.floor(t * 30 + o) % 83 < 3;

/** comic speech bubble; letter at index `flip` turns from `from` to `to` as s goes 0->1 */
export const Bubble: React.FC<{ x: number; y: number; tx: number; ty: number; text: string; on: number; size?: number; flip?: number; to?: string; s?: number; color?: string }> = ({ x, y, tx, ty, text, on, size = 46, flip = -1, to = "", s = 0, color = INK }) => {
  if (on <= 0) return null;
  const w = text.length * size * 0.72 + 50, h = size + 40, sc = Easing.out(Easing.back(2))(Math.min(1, on));
  const chars = text.split("").map((ch, i) => {
    if (i !== flip) return <span key={i}>{ch}</span>;
    const half = s < 0.5, sy = Math.abs(Math.cos(s * Math.PI));
    return <span key={i} style={{ display: "inline-block", transform: `scaleY(${sy})`, color: half ? color : "#d81c2c" }}>{half ? ch : to}</span>;
  });
  return <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, transform: `scale(${sc})`, transformOrigin: `${tx - x + w / 2}px ${ty - y + h / 2}px` }}>
    <svg width={w + 200} height={h + 200} style={{ position: "absolute", left: -100, top: -100, overflow: "visible" }}>
      <path d={`M${100 + w / 2 - 18},${100 + h - 4} L${tx - x + w / 2 + 100},${ty - y + h / 2 + 100} L${100 + w / 2 + 18},${100 + h - 4} Z`} fill="#fff" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
      <rect x={100} y={100} width={w} height={h} rx={h / 2} fill="#fff" stroke={INK} strokeWidth={5} />
    </svg>
    <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: size, color, letterSpacing: 2 }}>{chars}</div>
  </div>;
};
export const Spark: React.FC<{ x: number; y: number; t: number; t0: number; n?: number; r?: number }> = ({ x, y, t, t0, n = 8, r = 90 }) => t < t0 ? null : <g>
  {Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2 + 0.3, l = (t - t0) * 2.4 % 1, d = r * (0.4 + l * 0.8), s = 9 * (1 - l);
    return <path key={i} transform={`translate(${x + Math.cos(a) * d} ${y + Math.sin(a) * d}) rotate(${t * 90 + i * 40})`} d={`M0,${-s} L${s * 0.3},${-s * 0.3} L${s},0 L${s * 0.3},${s * 0.3} L0,${s} L${-s * 0.3},${s * 0.3} L${-s},0 L${-s * 0.3},${-s * 0.3} Z`} fill={i % 2 ? "#ffd23a" : "#ff7ab8"} stroke={INK} strokeWidth={1.5} />; })}</g>;
const Rain: React.FC<{ t: number }> = ({ t }) => <Svg>{Array.from({ length: 70 }, (_, i) => {
  const x = (i * 97.3) % 760 - 20, y = ((i * 211.7 + t * 1500) % 1400) - 100; return <path key={i} d={`M${x},${y} l-6,30`} stroke="rgba(220,230,240,.45)" strokeWidth={2} />; })}</Svg>;
/** chalk layer over the blackboard face (board shot); viewBox 150 x 185 */
const Chalk: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const a = pp("board", [-2.45, 2.33, 2.725]), b = pp("board", [-0.95, 2.33, 0.875]);
  return <svg style={{ position: "absolute", left: a[0], top: a[1], overflow: "visible" }} width={b[0] - a[0]} height={b[1] - a[1]} viewBox="0 0 150 185">
    <g stroke="#f2f2ea" fill="none" strokeWidth={1.3} strokeLinecap="round" strokeLinejoin="round" opacity={0.92} style={{ filter: "drop-shadow(0 0 0.6px rgba(255,255,255,.6))" }}>{children}</g></svg>;
};
const draw = (s: number) => ({ pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - s });
const CT: React.FC<{ x: number; y: number; s: number; on: number; c?: string; children: React.ReactNode }> = ({ x, y, s, on, c = "#f2f2ea", children }) => on <= 0 ? null :
  <text x={x} y={y} fontSize={s} fill={c} stroke="none" textAnchor="middle" dominantBaseline="central" fontFamily="'DejaVu Serif', Georgia, serif" fontWeight={700} opacity={Math.min(1, on)}>{children}</text>;

/* ---------- people positions ---------- */
const LAB_CHEM: P3 = [0.45, 1.38, 0];
const who = (c: string, x: number, y: number, z = 0): Who => { const a = pp(c, [x, y, z]), b = pp(c, [x, y, z + 1.75]); return { x: a[0], y: a[1], h: a[1] - b[1] }; };

/* ================= scenes (times = voice seconds) ================= */
type S = { t: number };
// S1 0–2.52 hook: "He tasted a chemical because he misheard one word." chemist licks a fingertip of the white powder; eyes pop; "?" on "one word"
const S1 = ({ t }: S) => {
  const p = who("bench", LAB_CHEM[0], LAB_CHEM[1]), d = pp("bench", [0.45, 0.5, 0.96]), m = mouth(p);
  const dip = k(t, 0.05, 0.35), up = k(t, 0.45, 0.85);
  const hx = up ? L(d[0], m[0], up) : L(p.x + 30, d[0], dip), hy = up ? L(d[1] - 4, m[1], up) : L(p.y - 40 * p.h / 100, d[1] - 4, dip);
  const seg = aim(p, "r", hx, hy), mood = t > 1.0 ? "shock" : up > 0.9 ? "o" : "flat";
  return <Z t={t} a={0} b={2.52} z0={1.15} z1={1.45} fx={p.x} fy={p.y - p.h * 0.7}>
    <BG n="bench" /><Svg><Stick2D x={p.x} y={p.y} h={p.h} o={CHEM} pose={{ ra: seg, la: [10, 6], mood, look: up > 0.5 ? [0, -0.2] : [-0.3, 1], blink: blink(t) }} /></Svg>
    <BG n="bench_fg" /><Svg><ArmOver p={p} side="r" seg={seg} />
      {t > 1.77 ? <text x={p.x - p.h * 0.36} y={p.y - p.h * 0.95} fontSize={p.h * 0.28 * Easing.out(Easing.back(3))(k(t, 1.77, 1.95, Easing.linear))} fontWeight={900} fill="#ffd23a" stroke={INK} strokeWidth={4} paintOrder="stroke" fontFamily="Inter, Arial">?</text> : null}</Svg>
  </Z>;
};
// S2 2.52–4.5 "London, the 1970s." rainy street, red phone box; the chemist (corduroy jacket, briefcase) walks to the chemistry building
const S2 = ({ t }: S) => {
  const wx = L(-1.0, 0.2, k(t, 2.52, 4.5, Easing.linear)), p = who("street", wx, 2.2, 0.12), p0 = who("street", -1.0, 2.2, 0.12), wp = walk(p.x - p0.x, p.h / 100, 1, { la: [6, 4] });
  const [hx, hy] = handOf(p, "l", [6, 4], wp.bob ?? 0), u = p.h / 100;
  return <Z t={t} a={2.52} b={4.5} z0={1.0} z1={1.1} fy={700}>
    <BG n="street" /><Svg><Stick2D x={p.x} y={p.y} h={p.h} o={CHEM_OUT} pose={{ ...wp, mood: "smile", blink: blink(t) }}
      front={<g><rect x={hx - 9 * u} y={hy + 1 * u} width={18 * u} height={13 * u} rx={1.5 * u} fill="#4a2a14" stroke={INK} strokeWidth={2} /><rect x={hx - 3 * u} y={hy - 1.5 * u} width={6 * u} height={3 * u} rx={1 * u} fill="none" stroke={INK} strokeWidth={2} /></g>} /></Svg>
    <Rain t={t} />
  </Z>;
};
// S3 4.5–8.07 lab wide: professor walks in, points at the dish: "prepare a sugar compound ... for testing" -> bubble TESTING
const S3 = ({ t }: S) => {
  const ch = who("lab", LAB_CHEM[0], LAB_CHEM[1]), px = L(-1.85, -0.45, k(t, 4.5, 5.85, Easing.inOut(Easing.quad))), pr = who("lab", px, 1.48);
  const walking = t < 5.85, d = pp("lab", [0.45, 0.5, 0.96]), point = k(t, 5.9, 6.3);
  const pSeg: Seg = point > 0 ? (() => { const r = aim(pr, "r", L(pr.x + 20, d[0] - 10, point), L(pr.y - pr.h * 0.4, d[1] - 30, point)); return r; })() : [8, 6];
  const prPose: Pose = walking ? { ...walk(pr.x - who("lab", -1.85, 1.48).x, pr.h / 100, 1), mood: "smile" } : { ra: pSeg, la: [10, 8], mood: t > 7.3 ? "grin" : "smile", look: [0.8, 0.2], blink: blink(t, 20) };
  const nod = t > 7.5 ? Math.sin((t - 7.5) * 12) * 1.2 : 0;
  return <Z t={t} a={4.5} b={8.07} z0={1.12} z1={1.26} fx={360} fy={620}>
    <BG n="lab" /><Svg>
      <Stick2D x={ch.x} y={ch.y} h={ch.h} o={CHEM} pose={{ mood: t > 7.5 ? "smile" : "flat", look: t < 5.8 ? [-0.8, 0] : [-0.6, 0.4], bob: nod, blink: blink(t, 5), la: [10, 6], ra: [10, 6] }} />
      <Stick2D x={pr.x} y={pr.y} h={pr.h} o={PROF} pose={prPose} /></Svg>
    <BG n="lab_fg" />
    {point > 0 ? <Svg><ArmOver p={pr} side="r" seg={pSeg} /></Svg> : null}
    <Bubble x={pr.x + 10} y={pr.y - pr.h * 1.45} tx={pr.x + 6} ty={pr.y - pr.h * 1.05} text="TESTING" on={k(t, 7.38, 7.6)} size={40} />
  </Z>;
};
// S4 8.07–9.94 bench: "He hears tasting." the bubble reaches his ear and the E flips to A; "So he tastes it." dip finger, finger to mouth
const S4 = ({ t }: S) => {
  const p = who("bench", LAB_CHEM[0], LAB_CHEM[1]), d = pp("bench", [0.45, 0.5, 0.96]), m = mouth(p);
  const dip = k(t, 9.05, 9.3), up = k(t, 9.32, 9.62);
  const rest: [number, number] = [p.x + 34, p.y - 38 * p.h / 100];
  const hx = up ? L(d[0], m[0], up) : L(rest[0], d[0], dip), hy = up ? L(d[1] - 4, m[1], up) : L(rest[1], d[1] - 4, dip);
  const seg = aim(p, "r", hx, hy);
  return <Z t={t} a={8.07} b={9.94} z0={1.05} z1={1.18} fx={p.x} fy={p.y - p.h * 0.6}>
    <BG n="bench" /><Svg><Stick2D x={p.x} y={p.y} h={p.h} o={CHEM} pose={{ ra: seg, la: t < 9.0 ? aim(p, "l", p.x - 17 * p.h / 100, p.y - 86 * p.h / 100) : [10, 6], mood: t < 9.0 ? "o" : up > 0.8 ? "o" : "smile", look: t < 9.0 ? [-0.9, -0.6] : [-0.2, 1], blink: blink(t) }} /></Svg>
    <BG n="bench_fg" /><Svg><ArmOver p={p} side="r" seg={seg} /></Svg>
    <Bubble x={p.x - p.h * 0.15 - 85} y={p.y - p.h * 0.88 - 70} tx={p.x - p.h * 0.17} ty={p.y - p.h * 0.88} text="TESTING" on={k(t, 8.07, 8.2)} size={32} flip={1} to="A" s={k(t, 8.4, 8.6, Easing.linear)} />
  </Z>;
};
// S5 9.94–12.15 "In a lab, that is a terrible idea." finger in mouth in front of the NO EATING sign; camera pushes to the sign
const S5 = ({ t }: S) => {
  const p = who("sign", 1.28, 1.42), m = mouth(p), seg = aim(p, "r", m[0] - 2, m[1] + 2), sg = pp("sign", [1.95, 2.36, 1.6]);
  const worry = t > 10.7;
  return <Z t={t} a={9.94} b={12.15} z0={1.0} z1={1.35} fx={L(p.x, sg[0], 0.6)} fy={sg[1] + 40}>
    <BG n="sign" /><Svg><Stick2D x={p.x} y={p.y} h={p.h} o={CHEM} pose={{ ra: seg, la: [12, 8], mood: worry ? "worry" : "o", look: worry ? [0.9, -0.5] : [0, 0], blink: blink(t, 9) }} /></Svg>
    <BG n="sign_fg" /><Svg><ArmOver p={p} side="r" seg={seg} />
      {t > 11.0 ? <rect x={sg[0] - 115} y={sg[1] - 82} width={230} height={164} rx={14} fill="none" stroke="#ff2a3d" strokeWidth={7} opacity={0.5 + 0.5 * Math.sin(t * 14)} /> : null}</Svg>
  </Z>;
};
// S6 12.15–13.59 "But it is shockingly sweet." close on his face: shock -> huge grin, hands to cheeks, sparkles
const S6 = ({ t }: S) => {
  const p = who("bench", LAB_CHEM[0], LAB_CHEM[1]), u = p.h / 100, hy = p.y - 76 * u, joy = k(t, 12.4, 12.7), hop = t > 12.99 ? -Math.abs(Math.sin((t - 12.99) * 9)) * 3 : 0;
  const la = aim(p, "l", p.x - 13 * u, hy + hop * u, hop), ra = aim(p, "r", p.x + 13 * u, hy + hop * u, hop);
  return <Z t={t} a={12.15} b={13.59} z0={1.7} z1={1.95} fx={p.x} fy={p.y - p.h * 0.85}>
    <BG n="bench" /><Svg><Stick2D x={p.x} y={p.y} h={p.h} o={CHEM} pose={{ la: joy ? la : [10, 6], ra: joy ? ra : [10, 6], mood: t < 12.4 ? "shock" : "grin", look: [0, -0.3], bob: hop }} /></Svg>
    <BG n="bench_fg" /><Svg><Spark x={p.x} y={p.y - p.h * 0.85} t={t} t0={12.95} n={10} r={p.h * 0.5} /></Svg>
  </Z>;
};
// S7 13.59–18.81 taste panel room: cups 1-8 of chlorinated sugars; chemist presents them (15.12), the panel tastes (17.91)
const S7 = ({ t }: S) => {
  const ps = [who("panel", -0.85, 1.4), who("panel", 0.0, 1.42), who("panel", 0.85, 1.4)], O = [T1, T2, T3];
  const ch = who("panel", 1.5, 1.42), sweep = k(t, 15.1, 16.3), cupA = pp("panel", [1.16, 0.5, 0.86]), cupB = pp("panel", [-1.15, 0.5, 0.86]);
  const chSeg = aim(ch, "l", L(ch.x - 10, L(cupA[0], cupB[0], 0.12), Math.min(1, sweep * 2)), L(ch.y - ch.h * 0.45, cupA[1] - 30, Math.min(1, sweep * 2)));
  const sip = k(t, 17.9, 18.25), moods = ["grin", "o", "frown"] as const;
  return <Z t={t} a={13.59} b={18.81} z0={1.12} z1={1.32} fx={400} fy={620}>
    <BG n="panel" /><Svg>{ps.map((p, i) => {
      const m = mouth(p), cup = pp("panel", [-0.85 + i * 0.85 + 0.1, 0.5, 0.86]), seg = aim(p, "r", L(cup[0], m[0] + 4, sip), L(cup[1] - 10, m[1] + 14, sip));
      return <Stick2D key={i} x={p.x} y={p.y} h={p.h} o={O[i]} pose={{ ra: t > 17.6 ? seg : [10, 6], la: [10, 6], mood: t > 18.3 ? moods[i] : "flat", look: t < 15.1 ? [0, 0.3] : t < 17.6 ? [0.8, 0.4] : [0, 0.8], blink: blink(t, i * 17) }} />;
    })}
      <Stick2D x={ch.x} y={ch.y} h={ch.h} o={CHEM} pose={{ la: t > 15.1 ? chSeg : [10, 6], ra: [10, 6], mood: "smile", look: [-0.9, 0.3], blink: blink(t, 40) }} />
    </Svg>
    <BG n="panel_fg" />
    <Svg>{t > 17.6 ? ps.map((p, i) => { const m = mouth(p), cup = pp("panel", [-0.85 + i * 0.85 + 0.1, 0.5, 0.86]), seg = aim(p, "r", L(cup[0], m[0] + 4, sip), L(cup[1] - 10, m[1] + 14, sip)), [hx, hy] = handOf(p, "r", seg), u = p.h / 100;
      return <ArmOver key={i} p={p} side="r" seg={seg}><g transform={`rotate(${-25 * sip} ${hx} ${hy})`}><path d={`M${hx - 4.5 * u},${hy - 8 * u} L${hx + 4.5 * u},${hy - 8 * u} L${hx + 3.5 * u},${hy + 2 * u} L${hx - 3.5 * u},${hy + 2 * u} Z`} fill="#fbfbf8" stroke={INK} strokeWidth={1.8} /><path d={`M${hx - 4.1 * u},${hy - 5 * u} L${hx + 4.1 * u},${hy - 5 * u}`} stroke="#2a6ab8" strokeWidth={1.4 * u} /></g></ArmOver>; }) : null}
      {t > 15.1 ? <ArmOver p={ch} side="l" seg={chSeg} /> : null}
    </Svg>
  </Z>;
};
// S8 18.81–21.52 blackboard: chalk sugar molecule; three OH turn into green Cl (Three / chlorine / atoms), "sweet spot" ring + star
const HEX = [[30, 70], [50, 58], [70, 70], [70, 94], [50, 106], [30, 94]], PEN = [[100, 82], [120, 74], [132, 92], [120, 110], [100, 104]];
const Molecule: React.FC<{ t: number; t0: number; cl: number[]; ring: number }> = ({ t, t0, cl, ring }) => {
  const s = k(t, t0, t0 + 0.6), sub = (i: number, x: number, y: number, lx: number, ly: number) => {
    const c = cl[i] ?? 0, flip = c > 0 ? Math.abs(Math.cos(Math.min(1, c) * Math.PI)) : 1;
    return <g key={i}><path d={`M${x},${y} L${lx},${ly}`} {...draw(s)} />
      <g transform={`translate(${lx + (lx - x) * 0.5} ${ly + (ly - y) * 0.5}) scale(1 ${flip})`}>
        {c >= 0.5 ? <><circle r={8} fill="rgba(90,220,110,.25)" stroke="#6ae07a" strokeWidth={1.2} /><CT x={0} y={0} s={9} on={1} c="#8af09a">Cl</CT></> : <CT x={0} y={0} s={7.5} on={s}>OH</CT>}</g></g>;
  };
  return <g>
    <path d={`M${HEX.map((p) => p.join(",")).join(" L")} Z`} {...draw(s)} /><path d={`M${PEN.map((p) => p.join(",")).join(" L")} Z`} {...draw(s)} />
    <path d="M70,82 L84,86 L100,82" {...draw(s)} /><CT x={84} y={90} s={7} on={s}>O</CT>
    {sub(0, 30, 70, 20, 60)}{sub(3, 50, 106, 50, 120)}{sub(4, 30, 94, 20, 104)}{sub(1, 120, 74, 124, 60)}{sub(2, 120, 110, 126, 124)}
    {ring > 0 ? <ellipse cx={78} cy={90} rx={68} ry={54} stroke="#ffd23a" strokeWidth={1.8} {...draw(ring)} /> : null}
  </g>;
};
const S8 = ({ t }: S) => <Z t={t} a={18.81} b={21.52} z0={1.0} z1={1.12} fy={560}><BG n="board" />
  <Chalk><Molecule t={t} t0={18.6} cl={[k(t, 18.81, 19.0, Easing.linear), k(t, 19.05, 19.25, Easing.linear), k(t, 19.46, 19.66, Easing.linear)]} ring={k(t, 20.55, 21.0)} /></Chalk>
  <Svg><Spark x={360} y={560} t={t} t0={20.95} n={8} r={150} /></Svg></Z>;
// S9a 21.52–23.15 "The result is sucralose" jar close-up, push to the label
const S9a = ({ t }: S) => { const q = pp("jar", [-0.55, 0.36, 1.0]); return <Z t={t} a={21.52} b={23.15} z0={1.0} z1={1.3} fx={q[0]} fy={q[1]}><BG n="jar" /><Svg><Spark x={q[0]} y={q[1] - 330} t={t} t0={22.1} n={6} r={130} /></Svg></Z>; };
// S9b 23.15–25.38 board: one pinch = 600 spoons of sugar (cubes fill up, counter 1 vs 600)
const S9b = ({ t }: S) => {
  const n = Math.round(600 * k(t, 23.2, 23.95, Easing.out(Easing.quad)));
  return <Z t={t} a={23.15} b={25.38} z0={1.0} z1={1.08} fy={560}><BG n="board" /><Chalk>
    <path d="M18,60 q8,-10 16,0 q-8,5 -16,0 Z M34,58 l14,-6" {...draw(k(t, 23.15, 23.4))} />
    <CT x={30} y={84} s={16} on={k(t, 23.15, 23.4)}>1</CT>
    <CT x={58} y={62} s={16} on={k(t, 23.3, 23.45)}>=</CT>
    <g stroke="none">{Array.from({ length: n }, (_, i) => <rect key={i} x={72 + (i % 20) * 3.3} y={26 + Math.floor(i / 20) * 3.3} width={2.6} height={2.6} fill="#f2f2ea" opacity={0.85} />)}</g>
    <CT x={105} y={140} s={22} on={k(t, 23.2, 23.4)}>{n}</CT>
    <path d="M78,152 L132,152" {...draw(k(t, 24.15, 24.6))} />
  </Chalk></Z>;
};
// S10 25.38–end lab wide: "All because test sounded like taste." prof's bubble TEST, chemist's bubble TASTE; chemist grins + shrugs, prof facepalms
const S10 = ({ t }: S) => {
  const ch = who("lab", LAB_CHEM[0], LAB_CHEM[1]), pr = who("lab", -0.45, 1.48), u = pr.h / 100, fp = k(t, 26.95, 27.2);
  const prRa = fp ? aim(pr, "r", pr.x + 2 * u, pr.y - 91 * u) : ([10, 6] as Seg), shrug = k(t, 26.9, 27.15);
  return <Z t={t} a={25.38} b={27.6} z0={1.26} z1={1.36} fx={360} fy={600}>
    <BG n="lab" /><Svg>
      <Stick2D x={ch.x} y={ch.y} h={ch.h} o={CHEM} pose={{ la: shrug ? aim(ch, "l", ch.x - 26 * ch.h / 100, ch.y - 70 * ch.h / 100) : [10, 6], ra: shrug ? aim(ch, "r", ch.x + 26 * ch.h / 100, ch.y - 70 * ch.h / 100) : [10, 6], mood: t > 26.9 ? "grin" : "smile", look: [-0.7, 0], blink: blink(t, 3) }} />
      <Stick2D x={pr.x} y={pr.y} h={pr.h} o={PROF} pose={{ ra: prRa, la: [10, 8], mood: fp ? "flat" : "smile", look: fp ? [0, 0.8] : [0.8, 0], blink: fp > 0.5 }} /></Svg>
    <BG n="lab_fg" />
    <Bubble x={pr.x - 10} y={pr.y - pr.h * 1.45} tx={pr.x} ty={pr.y - pr.h * 1.05} text="TEST" on={k(t, 25.85, 26.05)} size={42} />
    <Bubble x={ch.x + 95} y={ch.y - ch.h * 1.45} tx={ch.x + 6} ty={ch.y - ch.h * 1.05} text="TASTE" on={k(t, 26.9, 27.1)} size={42} color="#d81c2c" />
  </Z>;
};

export const SQ_FRAMES = 827;
const CUTS = [0, 2.52, 4.5, 8.07, 9.94, 12.15, 13.59, 18.81, 21.52, 23.15, 25.38, SQ_FRAMES / 30];
const SC = [S1, S2, S3, S4, S5, S6, S7, S8, S9a, S9b, S10];
export const Sucralose: React.FC<{ noCaps?: boolean; at?: number }> = ({ noCaps, at }) => {
  const f = useCurrentFrame(), t = at ?? f / 30;
  const i = Math.max(0, CUTS.findIndex((c, j) => t >= c && t < CUTS[j + 1])), Sc = SC[i];
  const punch = i ? 1 - k(t, CUTS[i], CUTS[i] + 0.2, Easing.out(Easing.cubic)) : 0;
  const end = k(t, 27.2, 27.55);
  return (
    <StickLook.Provider value={true}><InkScale.Provider value={INKK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("mix.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, filter: "contrast(1.05) saturate(1.1)" }}><Sc t={t} /></AbsoluteFill>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.42) 100%)" }} />
        {end > 0 ? <AbsoluteFill style={{ background: "#000", opacity: end * 0.5 }} /> : null}
        {noCaps ? null : <Captions />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider>
  );
};
