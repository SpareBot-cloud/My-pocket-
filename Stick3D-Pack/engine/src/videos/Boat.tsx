// "The tiny boat the strongest navy could not catch" Short (Turbinia, Charles Parsons, Spithead 1897). Style V1.2: filmed-looking Blender (Cycles) scenes, flat sheet characters drawn over them.
// Renders: blender-bg/boatshots.py (A B D1 D2 G J), boatbay.py (C), boatunder.py (E G1), boatwork.py (F), boatbridge.py (H), boatlaunch.py (I) -> tools/boat_seq.sh + boat_seq_post.py
//   -> public/boatfx/seq/<shot>/fNNNN.jpg + src/videos/boat_cams.json (camera + anchor points per rendered frame, for the 2D characters).
// Captions come from public/boat/words.json (1-2 words). In-world text: the boat name, ship names are not shown; the closing question is the one requested on-screen text.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/boat/words.json";
import SCRIPT from "../../public/boat/script.json";
import { StickLook, InkScale, V2_INK, INK, Outfit, Pose, Cam, P3, proj } from "../style/flat2d";
import { FilmLook } from "./OreFx";
import { Svg, Who, arm, person, k, L, lin, out, inOut } from "./OreKit";
import CAMS from "./boat_cams.json";

const W = words as { word: string; start: number; end: number }[];
export const BOAT_FRAMES = Math.ceil(W[W.length - 1].end * 30) + 12;

/* ---------- captions (white, one or two words) ---------- */
type G = { text: string; a: number };
const GROUPS: G[] = (() => {
  const g: G[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) { g.push({ text: cur.map((i) => String(SCRIPT[i]).replace(/["“”]/g, "").replace(/^\.+|[.,!?;:—]+$/g, "")).join(" "), a: W[cur[0]].start }); cur = []; } };
  W.forEach((_, i) => { cur.push(i); if (cur.length === 2 || /[.,!?;:—]["”']?$/.test(String(SCRIPT[i]))) flush(); });
  flush(); return g;
})();
export const BoatCaptions: React.FC<{ t: number }> = ({ t }) => {
  const idx = GROUPS.findIndex((g, i) => t >= g.a - 0.02 && t < (GROUPS[i + 1]?.a ?? 99) - 0.02), g = GROUPS[Math.max(0, idx)];
  const sc = interpolate(t - g.a, [0, 0.12], [0.75, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  return <div style={{ position: "absolute", left: 30, right: 30, top: 900, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: Math.min(88, Math.floor(640 / (0.64 * g.text.length))), whiteSpace: "nowrap", lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 8px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};

/* ---------- rendered sequences ---------- */
const FX = "boatfx";
const SeqOn = React.createContext(true);
/** public/boatfx/seq/<n>/fNNNN.jpg, 30 fps, f0 = the frame at story time t0 (or one key still for quick previews) */
const Shot: React.FC<{ n: string; still: string; t0: number; t1: number; t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; fg?: boolean; children?: React.ReactNode }> =
  ({ n, still, t0, t1, t, a, b, z0 = 1, z1 = 1.04, fx = 360, fy = 640, fg, children }) => {
    const on = React.useContext(SeqOn), f = Math.min(Math.round((t1 - t0) * 30), Math.max(0, Math.round((t - t0) * 30)));
    return <AbsoluteFill style={{ transform: `scale(${L(z0, z1, k(t, a, b, lin))})`, transformOrigin: `${fx}px ${fy}px` }}>
      <Img src={staticFile(on ? `${FX}/seq/${n}/f${String(f).padStart(4, "0")}.jpg` : `${FX}/${still}`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />{children}
      {fg ? <Img src={staticFile(on ? `${FX}/seq/${n}/fg${String(f).padStart(4, "0")}.png` : `${FX}/${still.replace(".jpg", "_fg.png")}`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} /> : null}</AbsoluteFill>;
  };

/* ---------- per-frame camera + anchors written by the Blender scripts ---------- */
type CamJ = Cam & { t: number; feet?: P3 | P3[]; up?: P3; railtop?: number; wing_y?: number };
const camsOf = (s: string) => ((CAMS as unknown as Record<string, CamJ[]>)[s] ?? []);
/** project a world point (given per camera sample, so anchors can move with the boat) at story time t; lerps between the two samples around t */
const projAt = (shot: string, t: number, wp: (c: CamJ) => P3): [number, number, number] | undefined => {
  const a = camsOf(shot); if (!a.length) return undefined;
  let i = a.findIndex((c) => c.t > t); if (i < 0) i = a.length - 1; if (i === 0) i = Math.min(1, a.length - 1);
  const c0 = a[Math.max(0, i - 1)], c1 = a[i], u = c1.t === c0.t ? 0 : Math.min(1, Math.max(0, (t - c0.t) / (c1.t - c0.t))), p0 = proj(c0, wp(c0)), p1 = proj(c1, wp(c1));
  return [L(p0[0], p1[0], u), L(p0[1], p1[1], u), L(p0[2], p1[2], u)];
};
/** a standing person: feet point + pixel height of a 1.75 m man, from a world feet point (and up vector) */
const whoAt = (shot: string, t: number, feet: (c: CamJ) => P3, up: (c: CamJ) => P3 = () => [0, 0, 1], hm = 1.75): Who | undefined => {
  const f = projAt(shot, t, feet), h = projAt(shot, t, (c) => { const p = feet(c), u = up(c); return [p[0] + u[0] * hm, p[1] + u[1] * hm, p[2] + u[2] * hm]; });
  return f && h ? { x: f[0], y: f[1], h: Math.abs(f[1] - h[1]) } : undefined;
};
const sub2 = (a: [number, number], b: [number, number]): [number, number] => [a[0] - b[0], a[1] - b[1]];

/* ---------- cast ---------- */
const PARSONS: Outfit = { shirt: "#e9e4d3", collar: true, sleeve: "rolled", bow: "#2a2a30", vest: "#5a4632", pants: "#3d3b40", belt: "#2c2219", shoes: "#2a1b10", hair: "slick", hairColor: "#3d2c1e", mustache: "#3d2c1e", brows: "#3d2c1e" };
const TIMER: Outfit = { shirt: "#ece7d8", collar: true, sleeve: "long", tie: "#6b2a2a", jacket: "#5a5650", lapel: true, pants: "#38383d", belt: "#2a2118", shoes: "#1d1712", hair: "slick", hairColor: "#4a3a2a", hat: "bowler", hatColor: "#1e1e22", mustache: "#4a3a2a" };
const NAVY = (hair: Outfit["hair"], hairColor: string, must?: string): Outfit => ({ shirt: "#f1efe6", collar: true, sleeve: "long", tie: "#1c2a44", jacket: "#1d2a4a", lapel: true, buttons: 6, buttonColor: "#d8b34a", pants: "#1d2a4a", shoes: "#111114", hair, hairColor, hat: "naval", hatColor: "#f1efe6", mustache: must });

const Shadow: React.FC<{ p: Who }> = ({ p }) => <ellipse cx={p.x + p.h * 0.03} cy={p.y + p.h * 0.015} rx={p.h * 0.2} ry={p.h * 0.035} fill="rgba(0,0,0,.35)" style={{ filter: "blur(4px)" }} />;

/** the stopwatch man on Turbinia's deck: bowler hat, frowns at a brass stopwatch while the sweep hand crawls */
const Stopwatch: React.FC<{ x: number; y: number; r: number; t: number }> = ({ x, y, r, t }) => {
  const a = ((t * 21) % 360) * (Math.PI / 180);
  return <g><rect x={x - r * 0.16} y={y - r * 1.34} width={r * 0.32} height={r * 0.34} rx={r * 0.06} fill="#c9a44a" stroke={INK} strokeWidth={r * 0.09} />
    <circle cx={x} cy={y} r={r * 1.1} fill="#c9a44a" stroke={INK} strokeWidth={r * 0.1} /><circle cx={x} cy={y} r={r * 0.88} fill="#f4f1e6" stroke={INK} strokeWidth={r * 0.06} />
    {Array.from({ length: 12 }, (_, i) => <line key={i} x1={x + Math.sin((i * Math.PI) / 6) * r * 0.74} y1={y - Math.cos((i * Math.PI) / 6) * r * 0.74} x2={x + Math.sin((i * Math.PI) / 6) * r * 0.86} y2={y - Math.cos((i * Math.PI) / 6) * r * 0.86} stroke={INK} strokeWidth={r * 0.05} />)}
    <line x1={x} y1={y} x2={x + Math.sin(a) * r * 0.74} y2={y - Math.cos(a) * r * 0.74} stroke="#b02020" strokeWidth={r * 0.07} strokeLinecap="round" /><circle cx={x} cy={y} r={r * 0.07} fill={INK} />
    <path d={`M${x - r * 0.62},${y - r * 0.3} Q${x - r * 0.3},${y - r * 0.72} ${x + r * 0.1},${y - r * 0.74}`} stroke="rgba(255,255,255,.7)" strokeWidth={r * 0.07} fill="none" strokeLinecap="round" /></g>;
};
const Timer: React.FC<{ shot: string; t: number; a: number; b: number; small?: boolean }> = ({ shot, t, a, b, small }) => {
  const p = whoAt(shot, t, (c) => c.feet as P3, (c) => c.up as P3, 1.74); if (!p) return null;
  const u = p.h / 100, bob = Math.sin(t * 5.2) * 0.35, sweat = t > a + 0.9;
  const hand: [number, number] = [p.x - 14 * u, p.y - 66 * u] /* not at the shoulder: that folds the arm into a stick */, hip: [number, number] = [p.x + 11 * u, p.y - 46 * u];
  const pose: Pose = { mood: "frown", look: [-0.9, 0.7], bob, la: arm(p, "l", hand[0], hand[1]), ra: arm(p, "r", hip[0], hip[1]), sweat };
  return <Svg><Shadow p={p} />{person(p, TIMER, pose, "tm", false)}{small ? null : <Stopwatch x={hand[0] - 1 * u} y={hand[1] - 3.2 * u} r={5.2 * u} t={t - a} />}</Svg>;
};

/** brass-and-leather telescope pointing along `ang` (SVG degrees, 0 = right) from the eyepiece at (x, y); u = pixels per height unit */
const Telescope: React.FC<{ x: number; y: number; ang: number; u: number }> = ({ x, y, ang, u }) => <g transform={`translate(${x} ${y}) rotate(${ang}) scale(${u})`} strokeLinejoin="round" strokeLinecap="round">
  <rect x={0} y={-2.1} width={4.2} height={4.2} rx={0.8} fill="#1b1b1e" stroke={INK} strokeWidth={0.55} /><rect x={4} y={-2.5} width={1.3} height={5} fill="#c9a44a" stroke={INK} strokeWidth={0.45} />
  <rect x={5.3} y={-2.7} width={17} height={5.4} fill="#5b3a22" stroke={INK} strokeWidth={0.55} /><rect x={12.5} y={-2.9} width={1.6} height={5.8} fill="#c9a44a" stroke={INK} strokeWidth={0.4} />
  <rect x={22.3} y={-3.4} width={11.7} height={6.8} fill="#8a6a2e" stroke={INK} strokeWidth={0.55} /><rect x={27} y={-3.6} width={1.3} height={7.2} fill="#c9a44a" stroke={INK} strokeWidth={0.4} />
  <path d="M34,-3.4 L40,-4.9 L40,4.9 L34,3.4 Z" fill="#c9a44a" stroke={INK} strokeWidth={0.55} /><ellipse cx={40} cy={0} rx={0.95} ry={4.6} fill="#a8dcff" stroke={INK} strokeWidth={0.45} />
  <path d="M39.6,-3 L39.6,-0.6" stroke="#fff" strokeWidth={0.5} /><path d="M6,-1.7 L20,-1.7" stroke="rgba(255,255,255,.25)" strokeWidth={0.7} /></g>;

/** an officer on the bridge wing: raises a telescope to the right eye, lowers it when stunned (`low` 0..1 = progress of the lowering) */
const Officer: React.FC<{ p: Who; o: Outfit; low: number; mood: Pose["mood"]; id: string; clipY: [number, number]; blink?: boolean; sweat?: boolean }> = ({ p, o, low, mood, id, clipY, sweat }) => {
  const u = p.h / 100, e = (low < 0 ? 0 : low), eye: [number, number] = [p.x - 5.2 * u, p.y - 85 * u], rest: [number, number] = [p.x - 9 * u, p.y - 67 * u];
  const ep: [number, number] = [L(eye[0], rest[0], e), L(eye[1], rest[1], e)], ang = L(197, 160, e), dir: [number, number] = [Math.cos((ang * Math.PI) / 180), Math.sin((ang * Math.PI) / 180)];
  const hand: [number, number] = [ep[0] + dir[0] * 11 * u + 0.5 * u, ep[1] + dir[1] * 11 * u + 3.2 * u], railHand: [number, number] = [p.x + 12 * u, clipY[0] + (clipY[1] - clipY[0]) * 0.5 + 2 * u];
  const pose: Pose = { mood, look: [low < 0.3 ? -0.9 : -0.3, low < 0.3 ? -0.1 : 0.3], la: arm(p, "l", hand[0], hand[1]), ra: arm(p, "r", railHand[0], railHand[1]), sweat };
  return <g><defs><clipPath id={"cl" + id}><polygon points={`0,0 720,0 720,${clipY[1]} 0,${clipY[0]}`} /></clipPath></defs>
    <g clipPath={`url(#cl${id})`}>{person(p, o, pose, id, false)}<Telescope x={ep[0]} y={ep[1]} ang={ang} u={u * 0.74} /></g></g>;
};
const OFFICERS: Outfit[] = [NAVY("whiteSides", "#d9d6cf", "#d4d1ca"), NAVY("slick", "#5a4430", "#5a4430"), NAVY("slick", "#b79b5e")];
const Wing: React.FC<{ t: number; a: number }> = ({ t, a }) => {
  const cs = camsOf("H"); if (!cs.length) return null;
  const feetL = (j: number) => (c: CamJ) => (c.feet as P3[])[j];
  const yl = projAt("H", t, (c) => [(c.feet as P3[])[0][0] - 2.2, c.wing_y as number, c.railtop as number]), yr = projAt("H", t, (c) => [(c.feet as P3[])[2][0] + 2.2, c.wing_y as number, c.railtop as number]);
  if (!yl || !yr) return null; const cl: [number, number] = [yl[1] - 3, yr[1] - 3];
  const lows = [0, 1, 2].map((j) => k(t, a + 0.62 + j * 0.1, a + 1.22 + j * 0.1, inOut)), moods: Pose["mood"][] = [lows[0] > 0.45 ? "o" : "flat", lows[1] > 0.45 ? "shock" : "flat", lows[2] > 0.5 ? "o" : "flat"];
  return <Svg>{[0, 1, 2].map((j) => { const p = whoAt("H", t, feetL(j), () => [0, 0, 1], 1.75); return p ? <Officer key={j} p={p} o={OFFICERS[j]} low={lows[j]} mood={moods[j]} id={"of" + j} clipY={cl} sweat={lows[j] > 0.6} /> : null; })}</Svg>;
};

/** Parsons in the workshop: studies the bronze propeller with a hand at his chin, then jabs a finger at it and grins on "silly" */
const PARSONS_FEET: P3 = [0.5, 1.75, 0], PROP_C: P3 = [1.4, 2.7, 1.62];
const Parsons: React.FC<{ t: number; a: number }> = ({ t, a }) => {
  const f = projAt("F", t, () => PARSONS_FEET), h = projAt("F", t, () => [PARSONS_FEET[0], PARSONS_FEET[1], 1.72]), pc = projAt("F", t, () => PROP_C); if (!f || !h || !pc) return null;
  const p: Who = { x: f[0], y: f[1], h: Math.abs(f[1] - h[1]) }, u = p.h / 100, idea = k(t, 20.35, 20.75, out), bob = Math.sin(t * 2.3) * 0.25, chin: [number, number] = [p.x + 3.5 * u, p.y - 63 * u] /* wrist below the chin: the glove reaches up to it, not over the face */, belly: [number, number] = [p.x + 6 * u, p.y - 50 * u];
  const point: [number, number] = [L(p.x + 14 * u, p.x + 33 * u, idea), L(p.y - 82 * u, p.y - 88 * u, idea)];
  const tgt: [number, number] = [L(chin[0], point[0], idea), L(chin[1], point[1], idea)];
  const mood: Pose["mood"] = t < 20.55 ? "flat" : t < 21.0 ? "smirk" : "grin";
  const pose: Pose = { mood, look: [0.9, -0.25], bob, ra: arm(p, "r", tgt[0], tgt[1]), la: arm(p, "l", belly[0], belly[1]), blink: false };
  return <Svg><Shadow p={p} />{person(p, PARSONS, pose, "ps", false)}</Svg>;
};

/* ---------- shots ---------- */
type SH = React.FC<{ t: number; a: number; b: number }>;
const mk = (n: string, still: string, t0: number, t1: number, z0 = 1, z1 = 1.04, fx = 360, fy = 640): SH => ({ t, a, b }) => <Shot n={n} still={still} t0={t0} t1={t1} t={t} a={a} b={b} z0={z0} z1={z1} fx={fx} fy={fy} />;
const A = mk("A", "A_001.600.jpg", 0, 3.13, 1, 1.03), B = mk("B", "B_005.000.jpg", 3.13, 8.1, 1, 1.03), C = mk("C", "C_009.500.jpg", 8.1, 12.45, 1, 1.0), E = mk("E", "E_017.600.jpg", 15.25, 18.8, 1, 1.03);
const G1 = mk("G1", "G1_022.500.jpg", 21.67, 23.2, 1, 1.03), G = mk("G", "G_023.800.jpg", 23.2, 24.6, 1, 1.02);
const I: SH = ({ t, a, b }) => <Shot n="I" still={t >= 28.6 ? "I_029.000.jpg" : "I_027.200.jpg"} t0={26.02} t1={29.58} t={t} a={a} b={b} z0={1} z1={1.0} />;
const D1: SH = ({ t, a, b }) => <Shot fg n="D1" still="D1_013.000.jpg" t0={12.45} t1={13.45} t={t} a={a} b={b} z0={1} z1={1.02}><Timer shot="D1" t={t} a={a} b={b} small /></Shot>;
const D2: SH = ({ t, a, b }) => <Shot fg n="D2" still="D2_013.700.jpg" t0={13.45} t1={15.25} t={t} a={a} b={b} z0={1} z1={1.0}><Timer shot="D2" t={t} a={a} b={b} /></Shot>;
const F: SH = ({ t, a, b }) => <Shot n="F" still="F_020.500.jpg" t0={18.8} t1={21.67} t={t} a={a} b={b} z0={1} z1={1.0}><Parsons t={t} a={a} /></Shot>;
const H: SH = ({ t, a, b }) => <Shot n="H" still="H_025.200.jpg" t0={24.6} t1={26.02} t={t} a={a} b={b} z0={1} z1={1.0}><Wing t={t} a={a} /></Shot>;
/** the closing question: big in-world type over the sky, above the tiny boat (the owner asked for it on screen and pinned as the first comment) */
const Question: React.FC<{ t: number }> = ({ t }) => {
  const a = 29.6, o = k(t, a, a + 0.35, out), lines = ["WHAT SLOW", "THING WOULD", "YOU GIVE NINE", "PROPELLERS?"];   // 4 lines so the funnel and boat stay visible below
  return <div style={{ position: "absolute", left: 20, right: 20, top: 130, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: 106, lineHeight: 1.06, color: "#fff", WebkitTextStroke: "14px #000", paintOrder: "stroke fill", opacity: o, transform: `translateY(${(1 - o) * 30}px) scale(${L(0.94, 1, o)})`, textShadow: "0 8px 0 rgba(0,0,0,.35)" }}>
    {lines.map((s, i) => <div key={i} style={{ fontSize: 80, whiteSpace: "nowrap" }}>{s}</div>)}</div>;
};
const J: SH = ({ t, a, b }) => <Shot n="J" still="J_030.500.jpg" t0={29.58} t1={31.91} t={t} a={a} b={b} z0={1} z1={1.0}><Question t={t} /></Shot>;

// [cut time, shot, film look]. Cuts sit just before the first word of each beat.
type LK = { motes?: number; streak?: number; sun?: [number, number] };
const SHOTS: [number, SH, LK][] = [
  [0, A, { motes: 6, sun: [620, 110], streak: 0.5 }], [3.13, B, { motes: 4, sun: [640, 90], streak: 0.4 }], [8.1, C, { motes: 10, streak: 0 }], [12.45, D1, { motes: 4, sun: [640, 90], streak: 0.35 }], [13.45, D2, { motes: 4, sun: [650, 100], streak: 0.4 }],
  [15.25, E, { motes: 14, streak: 0 }], [18.8, F, { motes: 14, sun: [90, 420], streak: 0.5 }], [21.67, G1, { motes: 12, streak: 0 }], [23.2, G, { motes: 4, sun: [640, 90], streak: 0.35 }], [24.6, H, { motes: 3, sun: [640, 80], streak: 0.4 }],
  [26.02, I, { motes: 4, sun: [620, 90], streak: 0.35 }], [29.58, J, { motes: 4, sun: [620, 100], streak: 0.45 }],
];
export const BOAT_CUTS = SHOTS.map(([c]) => c).concat(BOAT_FRAMES / 30);

export const Boat: React.FC<{ noCaps?: boolean; at?: number; seq?: boolean }> = ({ noCaps, at, seq = true }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, BOAT_CUTS.findIndex((c, j) => t >= c && t < BOAT_CUTS[j + 1])), idx = Math.min(i, SHOTS.length - 1), [, Sc, look] = SHOTS[idx];
  const punch = idx ? 1 - k(t, BOAT_CUTS[idx], BOAT_CUTS[idx] + 0.2) : 0;
  return (
    <SeqOn.Provider value={seq}><StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("boat/voice.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.04})`, ["--rim" as string]: "rgba(255,236,190,.7)" }}><Sc t={t} a={BOAT_CUTS[idx]} b={BOAT_CUTS[idx + 1]} /></AbsoluteFill>
        <FilmLook t={t} {...look} />
        {noCaps || t >= 29.58 ? null : <BoatCaptions t={t} />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider></SeqOn.Provider>
  );
};

/** thumbnail = the opening 0.5 s of the video. Text inside y 240-1500 of 1920. (frame + words finalised once the sequences exist) */
export const BoatThumb: React.FC = () => (
  <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <Img src={staticFile(`${FX}/thumb.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(4,10,24,.35), rgba(4,10,24,0) 30%, rgba(0,0,0,0) 45%, rgba(0,0,0,.55))" }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 165, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)", lineHeight: 1.04 }}>
      <div style={{ fontSize: 112, color: "#fff", whiteSpace: "nowrap" }}>THE NAVY</div><div style={{ fontSize: 100, color: "#fff", whiteSpace: "nowrap" }}>COULD NOT</div><div style={{ fontSize: 112, color: "#ffd23a", whiteSpace: "nowrap" }}>CATCH IT.</div></div>
    <FilmLook t={1} motes={5} sun={[620, 100]} streak={0.4} />
  </AbsoluteFill>
);
