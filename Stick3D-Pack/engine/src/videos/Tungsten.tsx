// "Fake gold that weighs exactly right" (tungsten-filled gold bars, New York) — 720x1280 30fps on Arghya's voiceover.
// NEW LOOK: realistic Blender backgrounds (blender-bg/tungsten.py -> public/tg/*.png + camera json) with flat 2D stickmen on top.
// In-world text only (stamps, certificate, scale LCD, density cards). Proofread: FINE GOLD, 999.9, 10 OZ, CERTIFICATE OF ASSAY, GOLD & COIN, EST. 1978, 311.03 g, Au 99.99%, GOLD 19.32, TUNGSTEN 19.25.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, staticFile, Img, Easing, interpolate } from "remotion";
import { StickLook, InkScale, V2_INK, walk, Stick2D, Outfit, Pose, proj, stand, poly, walkPose, handAt, Cam, P3, INK } from "../style/flat2d";
import { Captions } from "../Main";
import CAMS from "./tungsten-cams.json";

const C = CAMS as unknown as Record<string, Cam>;
const io = Easing.inOut(Easing.sin);
const k = (t: number, a: number, b: number, e = io) => interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
const L = (a: number, b: number, s: number) => a + (b - a) * s;
const deg = (dx: number, dy: number) => (Math.atan2(dx, dy) * 180) / Math.PI;

/* ---------- cast (designed from the script) ---------- */
// old New York gold dealer: white side hair, white mustache, round glasses, white shirt rolled sleeves, green waistcoat, bow tie
const DEALER: Outfit = { shirt: "#f4f1ea", collar: true, sleeve: "rolled", vest: "#1f4a36", bow: "#7a1420", buttons: 4, pants: "#4a4640", belt: "#2a1a10", shoes: "#4a2a14", hair: "whiteSides", hairColor: "#f2f2ee", mustache: "#f2f2ee", glasses: true, brows: "#d8d8d0" };
// trusted supplier: middle-aged, navy suit, white shirt, red tie, slick dark hair
const SUPPLIER: Outfit = { shirt: "#ffffff", collar: true, sleeve: "long", jacket: "#1e2a4a", lapel: true, tie: "#a81c24", buttons: 2, pants: "#1e2a4a", shoes: "#141414", hair: "slick", hairColor: "#2a1c12" };
// unknown thief in the alley: trench coat, collar up, fedora, face in shadow
const THIEF: Outfit = { shirt: "#3a3a3a", sleeve: "long", coat: "#6a5a40", collarUp: true, buttons: 4, belt: "#3a2a1a", pants: "#2a2a2e", shoes: "#141414", hat: "fedora", hatColor: "#2a2622", shade: 0.32 };

/* ---------- helpers ---------- */
// Poly Haven / three.js edition swaps the background folder and uses the natural walk (set by TungstenPH below)
let BGDIR = "tg", NATWALK = false;
const BG: React.FC<{ n: string; blur?: number; dim?: number; clip?: string }> = ({ n, blur = 0, dim = 0, clip }) => (
  <Img src={staticFile(`${BGDIR}/${n}.png`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280, filter: `${blur ? `blur(${blur}px) ` : ""}brightness(${1 - dim})`, clipPath: clip }} />);
/** zoom/pan everything in the scene around a focus point (keeps 2D actors glued to the background) */
const Z: React.FC<{ t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; children: React.ReactNode }> = ({ t, a, b, z0 = 1, z1 = 1.08, fx = 360, fy = 640, children }) => (
  <AbsoluteFill style={{ transform: `scale(${L(z0, z1, k(t, a, b, Easing.linear))})`, transformOrigin: `${fx}px ${fy}px` }}>{children}</AbsoluteFill>);
const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;
/** arm angles that put the hand at screen point (tx,ty) from shoulder (sx,sy); len = arm length px */
const reach = (sx: number, sy: number, tx: number, ty: number, len: number, side: "l" | "r", bend = 18): [number, number] => {
  const dx = tx - sx, dy = ty - sy, d = Math.hypot(dx, dy), a = deg(dx, dy), b = d >= len ? 0 : (Math.acos(Math.min(1, d / len)) * 180) / Math.PI;
  const s = side === "l" ? -1 : 1, bb = Math.max(b, 0) + (d >= len ? 0 : 0) + (b ? 0 : 0);
  void bend; return [s * (a + bb), s * (a - bb)];
};
const sh = (p: { x: number; y: number; h: number }, side: "l" | "r") => [p.x + (side === "l" ? -8 : 8) * p.h / 100, p.y - 64 * p.h / 100] as const;
const pp = (c: string, p: P3) => proj(C[c], p);

/* ---------- 2D props ---------- */
const Drill: React.FC<{ x: number; y: number; s: number; spin: number }> = ({ x, y, s, spin }) => (
  // (x,y) = bit tip; drill body above it, bit pointing down
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-1.2} y={-14} width={2.4} height={14} fill="#b8bcc4" stroke={INK} strokeWidth={0.8} />
    {[0, 1, 2].map((i) => <path key={i} d={`M-1.2,${-12 + i * 4 + (spin % 4)} L1.2,${-10 + i * 4 + (spin % 4)}`} stroke="#555" strokeWidth={0.7} />)}
    <rect x={-4} y={-22} width={8} height={8} rx={1.5} fill="#2a2a2a" stroke={INK} strokeWidth={1} />
    <rect x={-9} y={-40} width={18} height={18} rx={4} fill="#e8b818" stroke={INK} strokeWidth={1.4} />
    <rect x={-3} y={-58} width={9} height={20} rx={3} fill="#2a2a2a" stroke={INK} strokeWidth={1.2} transform="rotate(12 1 -40)" />
    <rect x={-4} y={-64} width={13} height={8} rx={2} fill="#e8b818" stroke={INK} strokeWidth={1.2} transform="rotate(12 1 -40)" />
  </g>);
const Chips: React.FC<{ x: number; y: number; t: number; t0: number; s: number; gray: number }> = ({ x, y, t, t0, s, gray }) => (<g>
  {Array.from({ length: 14 }, (_, i) => {
    const life = ((t - t0) * 2.2 + i / 14) % 1; if (t < t0) return null;
    const a = (i * 137.5) % 360, r = life * 22 * s, px = x + Math.cos((a * Math.PI) / 180) * r, py = y - Math.abs(Math.sin((a * Math.PI) / 180)) * r * 0.6 + life * life * 18 * s;
    const g = i / 14 < gray; return <circle key={i} cx={px} cy={py} r={1.3 * s} fill={g ? "#9a9ea6" : "#f0c050"} stroke={g ? "#555" : "#8a6010"} strokeWidth={0.3 * s} opacity={1 - life * 0.7} />;
  })}
</g>);
const Hole: React.FC<{ c: string; p: P3; r: number; grow: number; gray: number }> = ({ c, p, r, grow, gray }) => {
  if (grow <= 0) return null; const a = pp(c, p), b = pp(c, [p[0] + r, p[1], p[2]]), e = pp(c, [p[0], p[1] + r, p[2]]);
  const rx = Math.abs(b[0] - a[0]) * grow, ry = Math.max(Math.abs(e[1] - a[1]), rx * 0.45) * grow;
  return <g><ellipse cx={a[0]} cy={a[1]} rx={rx * 1.25} ry={ry * 1.25} fill="#c08a20" opacity={0.9} /><ellipse cx={a[0]} cy={a[1]} rx={rx} ry={ry} fill={gray > 0 ? "#8a8c8e" : "#7a5410"} stroke="#2a2016" strokeWidth={1} />
    {gray > 0 ? <ellipse cx={a[0] - rx * 0.2} cy={a[1] - ry * 0.25} rx={rx * 0.45} ry={ry * 0.35} fill="#b8bcc4" opacity={0.8 * gray} /> : null}</g>;
};
const Lcd: React.FC<{ c: string; p: P3; text: string; on: number }> = ({ c, p, text, on }) => {
  const a = pp(c, p), b = pp(c, [p[0] + 0.07, p[1], p[2]]), w = Math.abs(b[0] - a[0]) * 2;
  return <div style={{ position: "absolute", left: a[0] - w / 2, top: a[1] - w * 0.16, width: w, height: w * 0.3, background: "#a8c890", border: "2px solid #1a1a1a", borderRadius: 4, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "'Courier New', monospace", fontWeight: 900, fontSize: w * 0.2, color: "#1a2a14", opacity: on, boxShadow: "0 0 18px rgba(170,220,140,.5)" }}>{text}</div>;
};
const Tester: React.FC<{ x: number; y: number; s: number; on: number }> = ({ x, y, s, on }) => (
  // handheld analyser gun, (x,y) = grip (hand); nose points down-left at the bar
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-3} y={-2} width={7} height={16} rx={2} fill="#2a2a2a" stroke={INK} strokeWidth={1} transform="rotate(-10)" />
    <rect x={-22} y={-14} width={32} height={13} rx={3} fill="#e6e8ec" stroke={INK} strokeWidth={1.2} />
    <rect x={-27} y={-11} width={6} height={7} rx={1} fill="#3a3a3a" stroke={INK} strokeWidth={1} />
    <rect x={-16} y={-30} width={22} height={15} rx={2} fill="#1a1a1a" stroke={INK} strokeWidth={1.2} />
    <rect x={-14.5} y={-28.5} width={19} height={12} fill={on ? "#1c5a2a" : "#1a2a1a"} />
    {on ? <text x={-5} y={-20.5} fontSize={5.2} fontWeight={900} fill="#bff5c0" textAnchor="middle" fontFamily="Arial">Au 99.99%</text> : null}
  </g>);
const GoldBarSide: React.FC<{ t: number }> = ({ t }) => {
  // cutaway of one bar: gold shell, cavity hollowed, lid sealed, gray tungsten filling it
  const hol = k(t, 16.4, 17.0), seal = k(t, 17.1, 17.6), fill = k(t, 18.0, 18.9), cheap = k(t, 19.4, 19.9);
  const W = 520, H = 200, x0 = 100, y0 = 520, ins = 34;
  const outer = `M${x0},${y0 + H} L${x0 + W},${y0 + H} L${x0 + W - 46},${y0} L${x0 + 46},${y0} Z`;
  const cx0 = x0 + 46 + ins, cx1 = x0 + W - 46 - ins, cy0 = y0 + ins, cy1 = y0 + H - ins;
  return <svg width={720} height={1280} style={{ position: "absolute" }}>
    <defs><linearGradient id="gg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe08a" /><stop offset=".5" stopColor="#e8b040" /><stop offset="1" stopColor="#a87418" /></linearGradient>
      <linearGradient id="tg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#b4b8be" /><stop offset="1" stopColor="#6a6e74" /></linearGradient></defs>
    <path d={outer} fill="url(#gg)" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    {hol > 0 ? <rect x={cx0} y={cy0 - (1 - seal) * ins} width={(cx1 - cx0) * hol} height={cy1 - cy0 + (1 - seal) * ins} fill="#2a1a0a" stroke={INK} strokeWidth={3} /> : null}
    {fill > 0 ? <rect x={cx0 + 3} y={cy1 - (cy1 - cy0 - 3) * fill} width={cx1 - cx0 - 6} height={(cy1 - cy0 - 3) * fill} fill="url(#tg)" /> : null}
    {fill > 0 ? Array.from({ length: 6 }, (_, i) => <path key={i} d={`M${cx0 + 20 + i * 62},${cy1 - 4} L${cx0 + 20 + i * 62},${Math.max(cy0 + 6, cy1 - (cy1 - cy0) * fill)}`} stroke="rgba(255,255,255,.25)" strokeWidth={3} />) : null}
    {seal > 0 && seal < 1 ? Array.from({ length: 8 }, (_, i) => <circle key={i} cx={L(cx0, cx1, seal) + Math.sin(i * 7 + t * 40) * 10} cy={y0 + 4 + Math.cos(i * 5 + t * 33) * 10} r={3} fill="#fff4b0" />) : null}
    {seal > 0 ? <path d={`M${cx0 - 4},${cy0} L${L(cx0, cx1 + 4, seal)},${cy0}`} stroke="#ffe8a0" strokeWidth={4} strokeDasharray="10 6" opacity={0.85} /> : null}
    <path d={`M${x0 + 60},${y0 + 14} L${x0 + W - 60},${y0 + 14}`} stroke="rgba(255,255,255,.5)" strokeWidth={4} strokeLinecap="round" />
    {cheap > 0 ? <g opacity={cheap}>{[0, 1, 2].map((i) => <circle key={i} cx={260 + i * 100} cy={850 + Math.sin(t * 6 + i) * 4} r={22} fill="#b87333" stroke={INK} strokeWidth={3} />)}</g> : null}
  </svg>;
};

/* ================= scenes (times = voice seconds) ================= */
type S = { t: number };
// S1 0–2.45  "How do you fake gold that weighs exactly right?" — bar on the scale, reading climbs to an exact 311.03 g
const S1 = ({ t }: S) => {
  const v = k(t, 1.1, 1.95, Easing.out(Easing.cubic)) * 311.03;
  const q = pp("scale", [0.55, 0.5, 1.09]); return <Z t={t} a={0} b={2.5} z0={1.45} z1={1.7} fx={q[0]} fy={q[1]}><BG n="scale" /><Lcd c="scale" p={[0.55, 0.448, 1.088]} text={`${v.toFixed(2)} g`} on={1} /></Z>;
};
// S2 2.45–7.25 dealer + trusted supplier, handshake on "trusted supplier"
const S2 = ({ t }: S) => {
  const c = C.shop, wx = L(-1.7, -0.55, k(t, 2.5, 4.3, Easing.out(Easing.quad)));
  const sup = stand(c, wx, -0.25), dl = stand(c, 0.3, 1.3);
  const shake = k(t, 5.9, 6.4), hand = pp("shop", [-0.15, 0.45, 1.2]);
  const wig = Math.sin(t * 18) * 3 * (t > 6.4 && t < 7.0 ? 1 : 0);
  const [dsx, dsy] = sh(dl, "l"), [ssx, ssy] = sh(sup, "r");
  const dA = shake > 0 ? reach(dsx, dsy, L(dsx - 10, hand[0], shake), L(dsy + 40, hand[1] + wig, shake), dl.h * 0.31, "l") : ([10, 5] as [number, number]);
  const sA = shake > 0 ? reach(ssx, ssy, L(ssx + 10, hand[0], shake), L(ssy + 40, hand[1] + wig, shake), sup.h * 0.31, "r") : ([8, 4] as [number, number]);
  const walking = t < 4.3, wp = walking ? (NATWALK ? walk(sup.x - stand(c, -1.7, -0.25).x, sup.h / 100, 1, { la: [8, 4] }) : walkPose((wx + 1.7) * 100, 22, { la: [8, 4] })) : {};
  const supPose: Pose = { ...wp, ra: t > 3.4 && t < 5.6 ? [-2, -10] : sA, mood: t > 5.5 ? "grin" : "smile", look: [0.6, 0] };
  const dPose: Pose = { la: dA, ra: [12, 6], mood: t > 3.4 && t < 5.2 ? "o" : "smile", look: [-0.7, 0.1], blink: Math.floor(t * 30) % 70 < 3 };
  return <Z t={t} a={2.45} b={7.3} z0={1.12} z1={1.2} fy={720}>
    <BG n="shop" />
    <Svg><Stick2D x={dl.x} y={dl.y} h={dl.h} o={DEALER} pose={dPose} /></Svg>
    <BG n="shop" clip={poly(c, [[-1.6, 0.19, 0], [1.6, 0.19, 0], [1.6, 0.19, 1.035], [-1.6, 0.19, 1.035]])} />
    <Svg><Stick2D x={sup.x} y={sup.y} h={sup.h} o={SUPPLIER} pose={supPose} front={t > 3.4 && t < 5.6 ? null : null} />
      {t < 5.6 ? (() => { const [hx, hy] = handAt(sup.x, sup.y, sup.h, "l", supPose.la ?? [8, 6], supPose.bob ?? 0); return <g><rect x={hx - 22} y={hy + 5} width={44} height={32} rx={4} fill="#4a2a14" stroke={INK} strokeWidth={2.5} /><rect x={hx - 8} y={hy - 2} width={16} height={8} rx={3} fill="none" stroke={INK} strokeWidth={3} /></g>; })() : null}
    </Svg>
  </Z>;
};
// S3a 7.25–8.2 "Serial numbers." macro on the stamped bars
const S3a = ({ t }: S) => <Z t={t} a={7.2} b={8.25} z0={1.25} z1={1.45} fx={300} fy={560}><BG n="bars" /></Z>;
// S3b 8.2–8.95 "Paperwork." certificate of assay
const S3b = ({ t }: S) => { const p = pp("counter", [-0.15, 0.5, 1.04]); return <Z t={t} a={8.2} b={9.0} z0={1.6} z1={1.85} fx={p[0]} fy={p[1]}><BG n="counter" /></Z>; };
// S3c 8.95–9.8 "Perfect weight." scale holds 311.03 g
const S3c = ({ t }: S) => { const q = pp("scale", [0.55, 0.5, 1.09]); return <Z t={t} a={8.95} b={9.85} z0={1.55} z1={1.7} fx={q[0]} fy={q[1]}><BG n="scale" /><Lcd c="scale" p={[0.55, 0.448, 1.088]} text="311.03 g" on={1} /></Z>; };
// S4 9.8–11.2 "Every test says real." dealer tests a bar on the counter with a handheld analyser: Au 99.99%
const S4 = ({ t }: S) => {
  const c = C.shop, dl = stand(c, 0.3, 1.3), bar = pp("shop", [-0.5, 0.55, 1.1]);
  const [dsx, dsy] = sh(dl, "l"), on = t > 10.35, nod = on ? Math.sin((t - 10.35) * 9) * 1.5 : 0;
  const hx = L(dsx - 20, bar[0] + 40, k(t, 9.85, 10.2)), hy = L(dsy + 50, bar[1] - 30, k(t, 9.85, 10.2));
  return <Z t={t} a={9.8} b={11.25} z0={1.35} z1={1.45} fx={dl.x - 40} fy={dl.y - dl.h * 0.6}>
    <BG n="shop" />
    <Svg><Stick2D x={dl.x} y={dl.y} h={dl.h} o={DEALER} pose={{ la: reach(dsx, dsy, hx, hy, dl.h * 0.31, "l"), ra: [14, 4], mood: on ? "grin" : "flat", look: [-0.8, 0.6], bob: nod }} /></Svg>
    <BG n="shop" clip={poly(c, [[-1.6, 0.19, 0], [1.6, 0.19, 0], [1.6, 0.19, 1.035], [-1.6, 0.19, 1.035]])} />
    <Svg><Tester x={hx} y={hy} s={dl.h / 100 * 0.85} on={on ? 1 : 0} /></Svg>
  </Z>;
};
// S5 11.2–12.45 "Then he starts drilling." back-room bench, dealer drills bar 0
const BAR0: P3 = [-0.17, 0.45, 0.985];
const S5 = ({ t }: S) => {
  const c = C.bench, dl = stand(c, -0.55, 1.4), tip = pp("bench", BAR0), push = k(t, 11.5, 12.0) * 4, s = dl.h / 100 * 0.6;
  const grip: [number, number] = [tip[0] + 2 * s, tip[1] - 34 * s + push], [lsx, lsy] = sh(dl, "l"), [rsx, rsy] = sh(dl, "r");
  return <Z t={t} a={11.2} b={12.5} z0={1.75} z1={1.9} fx={tip[0]} fy={tip[1] - 60}>
    <BG n="bench" />
    <Svg><Stick2D x={dl.x} y={dl.y} h={dl.h} o={DEALER} pose={{ la: reach(lsx, lsy, grip[0] - 4, grip[1] - 18 * s, dl.h * 0.31, "l"), ra: reach(rsx, rsy, grip[0] + 4, grip[1], dl.h * 0.31, "r"), mood: "flat", look: [-0.3, 1], bob: push * 0.3 }} /></Svg>
    <BG n="bench" clip={poly(c, [[-1.3, 0.149, 0.885], [1.3, 0.149, 0.885], [1.3, 0.149, 0.955], [-1.3, 0.149, 0.955]])} />
    <BG n="bench" clip={poly(c, [[-1.2, 0.199, 0.23], [1.2, 0.199, 0.23], [1.2, 0.199, 0.27], [-1.2, 0.199, 0.27]])} />
    <Svg><Hole c="bench" p={BAR0} r={0.02} grow={k(t, 11.6, 12.3)} gray={0} /><Drill x={tip[0]} y={tip[1] + push * 0.2} s={s} spin={t > 11.5 ? t * 60 : 0} /><Chips x={tip[0]} y={tip[1]} t={t} t0={11.55} s={s * 1.4} gray={0} /></Svg>
  </Z>;
};
// bar tops in the macro shot (2 rows of 4) — fakes: 0, 2, 5, 7
const TOPS: P3[] = Array.from({ length: 8 }, (_, i) => [-0.17 + (i % 4) * 0.18, 0.45 + Math.floor(i / 4) * 0.17, 0.985] as P3);
const FAKE = [0, 2, 5, 7];
// S6 12.45–13.75 "Gray metal inside." macro: drill lifts, hole shows gray core, gray shavings
const S6 = ({ t }: S) => {
  const tip = pp("bars", TOPS[0]), lift = k(t, 12.5, 12.9) * 70;
  return <Z t={t} a={12.45} b={13.8} z0={1.0} z1={1.25} fx={tip[0]} fy={tip[1]}>
    <BG n="bars" />
    <Svg><Hole c="bars" p={TOPS[0]} r={0.03} grow={1} gray={k(t, 12.55, 12.9)} /><Chips x={tip[0]} y={tip[1]} t={t} t0={12.4} s={3.5} gray={k(t, 12.5, 12.8)} /><Drill x={tip[0]} y={tip[1] - lift} s={3.2} spin={t * 60} /></Svg>
  </Z>;
};
// S7 13.75–14.4 "Four bars are fake." four holes, gray, one by one; 14.4–15.0 dealer shocked
const S7 = ({ t }: S) => {
  if (t < 14.42) return <Z t={t} a={13.75} b={14.45} z0={1.0} z1={1.05}><BG n="bars" /><Svg>{FAKE.map((i, j) => <Hole key={i} c="bars" p={TOPS[i]} r={0.03} grow={k(t, 13.8 + j * 0.12, 13.9 + j * 0.12)} gray={1} />)}</Svg></Z>;
  const c = C.bench, dl = stand(c, -0.05, 1.45);
  return <Z t={t} a={14.4} b={15.05} z0={2.1} z1={2.3} fx={dl.x} fy={dl.y - dl.h * 0.8}>
    <BG n="bench" />
    <Svg><Stick2D x={dl.x} y={dl.y} h={dl.h} o={DEALER} pose={{ la: [150, 170], ra: [150, 170], mood: "shock", look: [0, 0.2], bob: -1.5 }} /></Svg>
    <BG n="bench" clip={poly(c, [[-1.3, 0.149, 0.885], [1.3, 0.149, 0.885], [1.3, 0.149, 0.955], [-1.3, 0.149, 0.955]])} />
  </Z>;
};
// S8 14.95–20.45 cutaway: gold shell, hollowed out, sealed shut, refilled with cheap gray metal
const S8 = ({ t }: S) => <Z t={t} a={14.95} b={20.5} z0={1.0} z1={1.08}><BG n="bars" blur={10} dim={0.55} /><GoldBarSide t={t} /></Z>;
// S9 20.45–21.95 "Someone pocketed the gold." alley at night: a figure slips a real gold bar into his coat and walks off
const S9 = ({ t }: S) => {
  const c = C.alley, wx = L(0.15, -1.6, k(t, 21.35, 22.2, Easing.in(Easing.quad))), th = stand(c, wx, 2.2);
  const [rsx, rsy] = sh(th, "r"), pk = k(t, 20.55, 21.1), hx = L(rsx + 18, th.x + 9 * th.h / 100, pk), hy = L(rsy + 6, th.y - 38 * th.h / 100, pk);
  const walking = t > 21.35, p: Pose = walking ? (NATWALK ? walk(th.x - stand(c, 0.15, 2.2).x, th.h / 100, -1) : walkPose((0.15 - wx) * 100, 22, {})) : { ra: reach(rsx, rsy, hx, hy, th.h * 0.31, "r"), la: [8, 4] };
  const u = th.h / 100;
  return <Z t={t} a={20.45} b={22} z0={1.5} z1={1.6} fx={360} fy={th.y - th.h * 0.55}>
    <BG n="alley" />
    <Svg><Stick2D x={th.x} y={th.y} h={th.h} o={THIEF} pose={{ ...p, mood: "smirk", look: walking ? [-1, 0] : [0.8, 0] }} front={!walking && pk < 0.95 ? <g transform={`translate(${hx} ${hy}) rotate(-20)`}><path d={`M${-7 * u},${-3 * u} L${7 * u},${-3 * u} L${6 * u},${-0.5 * u} L${-6 * u},${-0.5 * u} Z`} fill="#ffe08a" stroke={INK} strokeWidth={1.5} /><rect x={-7 * u} y={-0.5 * u} width={14 * u} height={3 * u} fill="#d8a030" stroke={INK} strokeWidth={1.5} /></g> : null} /></Svg>
  </Z>;
};
// S10 21.95–end "The metal is tungsten, and it weighs almost exactly the same as gold." balance sits level
const S10 = ({ t }: S) => <Z t={t} a={21.95} b={26.7} z0={1.0} z1={1.14} fy={560}><BG n="balance" /></Z>;

export const TG_FRAMES = 800;
const CUTS = [0, 2.45, 7.25, 8.2, 8.95, 9.8, 11.2, 12.45, 13.75, 14.95, 20.45, 21.95, TG_FRAMES / 30];
const SC = [S1, S2, S3a, S3b, S3c, S4, S5, S6, S7, S8, S9, S10];
// True-stickman remake (Arghya 2026-12-20): same video, stick look; old dealer also wears an everyday flat cap over his white hair.
export const TungstenStick: React.FC = () => <StickLook.Provider value={true}><Tungsten capDealer /></StickLook.Provider>;
// Poly Haven + three.js remake (Arghya 2026-12-21): backgrounds from TungstenPHBg stills in public/tgph, Style V2 stickmen, natural walk, 1.4x outline.
export const TungstenPH: React.FC = () => { BGDIR = "tgph"; NATWALK = true; return <StickLook.Provider value={true}><InkScale.Provider value={V2_INK}><Tungsten capDealer keepBg /></InkScale.Provider></StickLook.Provider>; };
export const Tungsten: React.FC<{ noCaps?: boolean; capDealer?: boolean; keepBg?: boolean }> = ({ noCaps, capDealer, keepBg }) => {
  DEALER.hat = capDealer ? "cap" : undefined;
  if (!keepBg) { BGDIR = "tg"; NATWALK = false; }
  const f = useCurrentFrame(), t = f / 30;
  const i = Math.max(0, CUTS.findIndex((c, j) => t >= c && t < CUTS[j + 1])), Sc = SC[i];
  const punch = i ? 1 - k(t, CUTS[i], CUTS[i] + 0.2, Easing.out(Easing.cubic)) : 0;
  const end = k(t, 26.0, 26.6);
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <Audio src={staticFile("mix.wav")} />
      <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, filter: "contrast(1.05) saturate(1.08)" }}><Sc t={t} /></AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.45) 100%)" }} />
      {end > 0 ? <AbsoluteFill style={{ background: "#000", opacity: end * 0.5 }} /> : null}
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
