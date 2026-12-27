// "Why speeding up sinks an ice-road truck" Short (frozen lake, hydroelastic wave). Style V1.2: filmed-looking Blender (Cycles) scenes, sheet-character driver drawn over the cab.
// Renders: blender-bg/icehook.py (hook + overhead), icecut.py (X-ray lake cutaway), icecab.py (cab + speedometer) -> tools/ice_assets.py -> public/icefx + ice_cams.json.
// The story (speed, wave, cracks, tints) is ice_state.py -> ice_timeline.json, a function of VIDEO time. Captions come from public/words.json.
// In-world text is numbers only (the speedometer). No floating label tags.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/words.json";
import SCRIPT from "../../public/script.json";
import { StickLook, InkScale, V2_INK, INK, Outfit, Pose, Cam, P3, proj } from "../style/flat2d";
import { FilmLook } from "./OreFx";
import { Beams, Flare } from "../style/filmfx";
import { Svg, Who, arm, person, k, L, lin, out, inOut } from "./OreKit";
import TL from "./ice_timeline.json";
import CAMS from "./ice_cams.json";

const W = words as { word: string; start: number; end: number }[];
export const ICE_FRAMES = Math.ceil(W[W.length - 1].end * 30) + 12;
const row = (t: number) => (TL as { t: number; mph: number; A: number; gap: number; heat: number; crack: number; red: number; teal: number }[])[Math.max(0, Math.min(TL.length - 1, Math.round(t * 30)))];

/* ---------- captions (white, one or two words) ---------- */
type G = { text: string; a: number };
const GROUPS: G[] = (() => {
  const g: G[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) { g.push({ text: cur.map((i) => String(SCRIPT[i]).replace(/["“”]/g, "").replace(/^\.+|[.,!?;:—]+$/g, "")).join(" "), a: W[cur[0]].start }); cur = []; } };
  W.forEach((_, i) => { cur.push(i); if (cur.length === 2 || /[.,!?;:—]["”']?$/.test(String(SCRIPT[i]))) flush(); });
  flush(); return g;
})();
export const IceCaptions: React.FC<{ t: number }> = ({ t }) => {
  const idx = GROUPS.findIndex((g, i) => t >= g.a - 0.02 && t < (GROUPS[i + 1]?.a ?? 99) - 0.02), g = GROUPS[Math.max(0, idx)];
  const sc = interpolate(t - g.a, [0, 0.12], [0.75, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  return <div style={{ position: "absolute", left: 30, right: 30, top: 900, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: 88, lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 8px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};

/* ---------- images ---------- */
const FX = "icefx";
const Pic: React.FC<{ n: string; style?: React.CSSProperties }> = ({ n, style }) => <Img src={staticFile(`${FX}/${n}`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280, ...style }} />;
const SeqOn = React.createContext(true);
const fmt = (t: number) => t.toFixed(3).padStart(7, "0");
/** a rendered sequence (public/icefx/seq/<n>/fNNNN.jpg, 30 fps, f0 = frame at t0) or, for quick previews, one key still */
const Shot: React.FC<{ n: string; still: string; t0: number; max: number; t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; children?: React.ReactNode }> =
  ({ n, still, t0, max, t, a, b, z0 = 1, z1 = 1.04, fx = 360, fy = 640, children }) => {
    const on = React.useContext(SeqOn), f = Math.min(max, Math.max(0, Math.round((t - t0) * 30)));
    return <AbsoluteFill style={{ transform: `scale(${L(z0, z1, k(t, a, b, lin))})`, transformOrigin: `${fx}px ${fy}px` }}>
      {on ? <Img src={staticFile(`${FX}/seq/${n}/f${String(f).padStart(4, "0")}.jpg`)} style={{ position: "absolute", width: 720, height: 1280 }} /> : <Pic n={still} />}{children}</AbsoluteFill>;
  };

/* ---------- cab ---------- */
const cam = (n: string) => (CAMS as unknown as Record<string, Cam>)[n];
const DIAL = (CAMS as unknown as { dial: { c: P3; u: P3; v: P3; n: P3; r: number; wheel: { c: P3; R: number; n: P3 } } }).dial;
const add = (a: P3, b: P3, s = 1): P3 => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s];
const sub = (a: P3, b: P3): P3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];

/** the red warning wash (storyboard #FF2E2E) pulsing with the engine, or the calm teal (#00D4FF) */
const Tint: React.FC<{ t: number }> = ({ t }) => {
  const r = row(t), pul = 0.55 + 0.45 * Math.max(0, Math.sin(t * Math.PI * 2 * 1.7)), red = r.red * (0.5 + 0.5 * pul);
  return <>
    <AbsoluteFill style={{ background: `rgba(255,46,46,${0.1 * red})`, mixBlendMode: "screen" }} />
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 70% at 50% 50%, rgba(255,46,46,0) 38%, rgba(215,20,20,${0.55 * red}) 100%)` }} />
    <AbsoluteFill style={{ background: `rgba(0,212,255,${0.12 * r.teal})`, mixBlendMode: "screen" }} />
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 70% at 50% 50%, rgba(0,212,255,0) 40%, rgba(0,212,255,${0.32 * r.teal}) 100%)`, mixBlendMode: "screen" }} /></>;
};

/** speedometer needle drawn in perspective on the dial of the Blender dash */
const Needle: React.FC<{ c: Cam; mph: number; shake?: number }> = ({ c, mph, shake = 0 }) => {
  const th = ((225 - (270 * mph) / 100 + shake) * Math.PI) / 180, { u, v, n } = DIAL, C = DIAL.c;
  const dir = (a: number, rho: number, lift: number): P3 => add(add(add(C, u, Math.cos(a) * rho), v, Math.sin(a) * rho), n, lift);
  const side = (a: number, w: number): P3 => add(add(C, u, -Math.sin(a) * w), v, Math.cos(a) * w);
  const q = (p: P3) => proj(c, p).slice(0, 2).join(","), lift = 0.006;
  const pts = (dx: number) => [dir(th, 0.077, lift), add(side(th, 0.0048), n, lift), dir(th + Math.PI, 0.02, lift), add(side(th, -0.0048), n, lift)].map((p) => proj(c, add(p, u, dx)).slice(0, 2).join(",")).join(" ");
  const hub = proj(c, add(C, n, lift)), hr = Math.hypot(...(proj(c, add(add(C, n, lift), u, 0.0105)).slice(0, 2).map((x, i) => x - hub[i]) as [number, number]));
  return <Svg><polygon points={pts(0.0035)} fill="rgba(0,0,0,.45)" style={{ filter: "blur(2px)" }} />
    <polygon points={pts(0)} fill="#ff5a1c" stroke="#3a1206" strokeWidth={1.4} strokeLinejoin="round" /><polyline points={`${q(dir(th, 0.074, lift * 1.1))} ${q(dir(th, 0.01, lift * 1.1))}`} stroke="#ffd2a8" strokeWidth={2} strokeLinecap="round" opacity={0.7} />
    <circle cx={hub[0]} cy={hub[1]} r={hr} fill="#15181c" stroke="#9aa3ad" strokeWidth={2} /></Svg>;
};

/* the driver: yellow insulated parka, fur-lined trapper hat, big gloves */
const DRIVER: Outfit = { shirt: "#5c6470", collar: false, sleeve: "long", coat: "#e9b21c", pants: "#2c3445", shoes: "#17120e", shoeStyle: "boot", hair: "none", hat: "trapper", hatColor: "#3d4a3a", mustache: "#3a2a1e" };
const HIP: P3 = [-2.5, 0.55, 1.95];
const rim = (sd: number, deg: number): P3 => { // a point on the steering-wheel rim: sd = +1 far side (driver's left), -1 near side; deg above the horizontal
  const { wheel: w } = DIAL, a = (deg * Math.PI) / 180, Y: P3 = [0, 1, 0], U: P3 = [0.423, 0, 0.906];
  return add(add(w.c, Y, sd * Math.cos(a) * w.R), U, Math.sin(a) * w.R);
};
const ik = (h: P3, f: P3, l1: number, l2: number): P3 => { // two-bone leg in the x-z plane (knee up)
  const dx = f[0] - h[0], dz = f[2] - h[2], d0 = Math.hypot(dx, dz), d = Math.min(d0, l1 + l2 - 1e-3), a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), hh = Math.sqrt(Math.max(0, l1 * l1 - a * a)), ex = dx / d0, ez = dz / d0;
  return [h[0] + ex * a - ez * hh, h[1], h[2] + ez * a + ex * hh];
};
const Glove: React.FC<{ x: number; y: number; r: number }> = ({ x, y, r }) => <g><ellipse cx={x} cy={y} rx={r * 1.05} ry={r * 0.9} fill="#1d1d21" stroke={INK} strokeWidth={r * 0.18} /><path d={`M${x - r * 0.5},${y - r * 0.2} q${r * 0.5},${-r * 0.35} ${r},0`} stroke="rgba(255,255,255,.22)" strokeWidth={r * 0.16} fill="none" strokeLinecap="round" /></g>;
const Cab: React.FC<{ t: number; a: number; b: number; mood: Pose["mood"]; sweat?: boolean; foot?: number; z1?: number; look?: [number, number] }> = ({ t, a, b, mood, sweat, foot = 0, z1 = 1.06, look = [0.9, 0.1] }) => {
  const c = cam("face"), r = row(t), p0 = proj(c, HIP), top = proj(c, add(HIP, [0, 0, 0.98])), u = (p0[1] - top[1]) / 60;
  const shake = Math.sin(t * 43) * 0.55 * r.heat + Math.sin(t * 29 + 1) * 0.4 * r.heat;
  const p: Who = { x: p0[0], y: p0[1] + 40 * u, h: 100 * u }, cut = p0[1] + 6 * u;
  const gl = proj(c, rim(1, 52)), gr = proj(c, rim(-1, -22));
  const pose: Pose = { mood, sweat, look, bob: shake * 0.5, la: arm(p, "l", gr[0], gr[1] + shake), ra: arm(p, "r", gl[0], gl[1] - shake), lh: "fist", rh: "fist" };
  // legs: knee tucked under the dash, ankle on the pedal (lifts with `foot`)
  const ank: P3 = [-2.0 - 0.02 * foot, 0.5, 1.52 + 0.09 * foot], hipL = add(HIP, [0.03, 0, -0.03]), kn = ik(hipL, ank, 0.36, 0.38), P = (q: P3) => proj(c, q);
  const leg = (dy: number) => { const h = P(add(hipL, [0, dy, 0])), kk = P(add(kn, [0, dy, 0])), an = P(add(ank, [0, dy, 0])), d = `M${h[0]},${h[1]} L${kk[0]},${kk[1]} L${an[0]},${an[1] - 5 * u}`;
    return <g key={dy}><path d={d} stroke={INK} strokeWidth={6.6 * u + 3} fill="none" strokeLinejoin="round" strokeLinecap="round" /><path d={d} stroke={DRIVER.pants} strokeWidth={6.6 * u} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <g transform={`translate(${an[0]} ${an[1] - 2.4 * u}) rotate(${-14 * foot}) scale(${u} ${u})`} strokeLinejoin="round"><path d="M-4,2 L-3.8,-8.8 Q-3.8,-10 -2.6,-10 L2.6,-10 Q3.8,-10 3.8,-8.8 L3.9,-4.4 Q8,-3.6 8.4,-0.2 L8.4,2 Z" fill={DRIVER.shoes} stroke={INK} strokeWidth={0.8} /><path d="M-4.3,1.4 L8.6,1.4 Q9.2,1.6 9.1,2.6 Q9,3.6 8,3.6 L-3.6,3.6 Q-4.6,3.6 -4.3,1.4 Z" fill="#14100c" stroke={INK} strokeWidth={0.8} /></g></g>; };
  return <AbsoluteFill style={{ transform: `scale(${L(1.0, z1, k(t, a, b, lin))}) translate(${shake * 1.6}px, ${-shake}px)`, transformOrigin: "400px 640px" }}>
    <Pic n="face.jpg" />
    <Svg><defs><clipPath id="seat"><rect x={0} y={0} width={720} height={cut - 7 * u} /></clipPath></defs>
      <ellipse cx={p.x + 18 * u} cy={cut + 10 * u} rx={24 * u} ry={5 * u} fill="rgba(0,0,0,.4)" style={{ filter: "blur(6px)" }} />
      {leg(0.12)}{leg(-0.1)}
      {/* seat of the trousers: joins the legs to the coat */}
      <ellipse cx={p.x + 2 * u} cy={cut - 6 * u} rx={9.5 * u} ry={5.2 * u} fill={DRIVER.pants} stroke={INK} strokeWidth={1.6} />
      <g clipPath="url(#seat)">{person(p, DRIVER, pose, "drv", false)}</g>
      <circle cx={gl[0]} cy={gl[1]} r={0} /></Svg>
    <Pic n="face_fg.png" />
    <Svg><Glove x={gr[0]} y={gr[1] + shake} r={3.4 * u} /></Svg>
    {/* daylight through the side window: dusty shafts and a faint flare on the glass */}
    <Beams t={t} x={190} y={330} ang={30} a={0.1} col="#fff2d8" /><Flare x={150} y={330} a={0.3} />
  </AbsoluteFill>;
};

/** exterior: the driver peeking out of the rolled-down window, arm resting on the sill (truck coords, window corners as in icehook.py) */
const WindowShot: React.FC<{ t: number; a: number; b: number }> = ({ t, a, b }) => {
  const c = cam("window"), r = row(t), P = (x: number, z: number) => proj(c, [x, 1.265, z]).slice(0, 2) as [number, number];
  const sf = P(-1.7, 2.08), sb = P(-2.86, 2.08), tb = P(-2.86, 2.74), tf = P(-1.7, 2.74); // screen left = front of the truck
  const u = 5.1, bob = Math.sin(t * 27) * 0.35 + Math.sin(t * 43) * 0.3 * r.heat, cx = L(sf[0], sb[0], 0.54), sill = (x: number) => L(sf[1], sb[1], (x - sf[0]) / (sb[0] - sf[0]));
  const p: Who = { x: cx, y: sill(cx) - 34 + 66 * u, h: 100 * u };
  const pose: Pose = { mood: t < 5.0 ? "worry" : "o", sweat: t > 4.2, look: [-0.9, 0.15], bob: bob * 0.6, la: [2, 0], ra: [2, 0] };
  const sh: [number, number] = [cx + 8.5 * u, p.y - 66 * u + bob], el: [number, number] = [cx + 15 * u, sill(cx + 15 * u) + 4], wr: [number, number] = [cx - 2 * u, sill(cx - 2 * u) + 2];
  const d = `M${sh[0]},${sh[1]} L${el[0]},${el[1]} L${wr[0]},${wr[1]}`;
  return <AbsoluteFill style={{ transform: `scale(${L(1.0, 1.09, k(t, a, b, lin))}) translate(${bob * 1.4}px, ${-bob}px)`, transformOrigin: `${cx}px ${sill(cx)}px` }}>
    <Pic n="window.jpg" />
    <Svg><defs><clipPath id="win"><polygon points={`${sf} ${sb} ${tb[0]},${tb[1] - 40} ${tf[0]},${tf[1] - 40}`} /></clipPath></defs>
      <g clipPath="url(#win)">{person(p, DRIVER, pose, "win", false)}</g>
      <path d={d} stroke="rgba(0,0,0,.45)" strokeWidth={4.6 * u} fill="none" strokeLinecap="round" strokeLinejoin="round" transform="translate(3 8)" style={{ filter: "blur(4px)" }} />
      <path d={d} stroke={INK} strokeWidth={4.4 * u + 4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} stroke={DRIVER.coat} strokeWidth={4.4 * u} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <Glove x={wr[0] - 6} y={wr[1]} r={3.6 * u} /></Svg>
  </AbsoluteFill>;
};

/** the glass cover over the speedometer: a soft sky reflection across the top and a thin bright rim, over the needle */
const DialGlass: React.FC<{ c: Cam }> = ({ c }) => {
  const o = proj(c, DIAL.c), e = proj(c, add(DIAL.c, DIAL.u, 0.086)), r = Math.hypot(e[0] - o[0], e[1] - o[1]), [x, y] = [o[0], o[1]];
  return <Svg><defs><clipPath id="glass"><circle cx={x} cy={y} r={r} /></clipPath><linearGradient id="glare" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stopColor="#dbeaff" stopOpacity={0.34} /><stop offset="0.45" stopColor="#dbeaff" stopOpacity={0.08} /><stop offset="0.46" stopColor="#dbeaff" stopOpacity={0} /></linearGradient></defs>
    <g clipPath="url(#glass)"><ellipse cx={x - r * 0.12} cy={y - r * 0.55} rx={r * 1.15} ry={r * 0.82} fill="url(#glare)" />
      <path d={`M${x - r * 0.7},${y + r * 0.45} Q${x},${y + r * 0.95} ${x + r * 0.72},${y + r * 0.4}`} stroke="rgba(220,235,255,.12)" strokeWidth={r * 0.06} fill="none" strokeLinecap="round" /></g>
    <circle cx={x} cy={y} r={r * 0.99} fill="none" stroke="rgba(230,240,255,.22)" strokeWidth={1.6} /></Svg>;
};

const Gauge: React.FC<{ t: number; a: number; b: number }> = ({ t, a, b }) => {
  const c = cam("gauge"), r = row(t), sh = (Math.sin(t * 61) + Math.sin(t * 37 + 2)) * 0.9 * Math.max(0, r.heat) * (r.mph > 28 ? 1 : 0.3);
  return <AbsoluteFill style={{ transform: `scale(${L(1.0, 1.1, k(t, a, b, lin))}) translate(${sh * 0.6}px, ${-sh * 0.5}px)`, transformOrigin: "360px 560px" }}><Pic n="gauge.jpg" /><Needle c={c} mph={r.mph} shake={sh * 0.7} /><DialGlass c={c} /></AbsoluteFill>;
};

/* ---------- the edit ---------- */
type S = React.FC<{ t: number; a: number; b: number }>;
const T = (i: number) => W[i].start;
const Hook: S = ({ t, a, b }) => <Shot n="hook" still="hook_001.200.jpg" t0={0} max={87} t={t} a={a} b={b} z0={1} z1={1.05} />;
const Window: S = ({ t, a, b }) => <><WindowShot t={t} a={a} b={b} /><Tint t={t} /></>;
const Face1: S = ({ t, a, b }) => <><Cab t={t} a={a} b={b} mood="worry" /><Tint t={t} /></>;
const GaugeUp: S = ({ t, a, b }) => <><Gauge t={t} a={a} b={b} /><Tint t={t} /></>;
const Face2: S = ({ t, a, b }) => <><Cab t={t} a={a} b={b} mood="o" sweat z1={1.12} look={[0.9, -0.1]} /><Tint t={t} /></>;
/** x-ray scan down the water during the dive (drawn here at 30 fps: baked into the 10 fps frames it broke into dashes) */
const Scan: React.FC<{ t: number }> = ({ t }) => { const u = k(t, 9.3, 11.3, inOut); return u > 0 && u < 1 ? <div style={{ position: "absolute", left: -20, width: 760, top: L(805, 1290, u), height: 4, background: "#b8f8ff", boxShadow: "0 0 16px 5px rgba(50,230,255,.7), 0 -34px 46px 8px rgba(50,230,255,.16)", opacity: Math.min(1, u * 9, (1 - u) * 4) }} /> : null; };
const Mech: S = ({ t, a, b }) => <Shot n="mech" still="mech_016.400.jpg" t0={9.04} max={228} t={t} a={a} b={b} z0={1} z1={1.04}><Scan t={t} /></Shot>;
const Split: S = ({ t, a, b }) => <Shot n="split" still={t < 23.2 ? "split_021.200.jpg" : "split_024.300.jpg"} t0={16.64} max={258} t={t} a={a} b={b} z0={1} z1={1.05} />;
const Relief: S = ({ t, a, b }) => <><Cab t={t} a={a} b={b} mood={t < 25.75 ? "o" : t < 26.1 ? "flat" : "smile"} foot={k(t, 25.45, 25.8, out)} z1={1.05} look={[0.9, 0.2]} sweat={t < 26} /><Tint t={t} /></>;
const GaugeDown: S = ({ t, a, b }) => <><Gauge t={t} a={a} b={b} /><Tint t={t} /></>;
const Wide: S = ({ t, a, b }) => <Shot n="wide" still="wide_030.300.jpg" t0={27.7} max={199} t={t} a={a} b={b} z0={1} z1={1.03} />;
const Over: S = ({ t, a, b }) => <Shot n="over" still="over_036.600.jpg" t0={34.34} max={100} t={t} a={a} b={b} z0={1} z1={1.0} />;

// [cut time, shot, film look]. Cuts sit 0.04 s before the first word of the beat.
type LK = { motes?: number; streak?: number; sun?: [number, number] };
const SHOTS: [number, S, LK][] = [
  [0, Hook, { motes: 12, sun: [640, 120], streak: 0.7 }], [2.9, Window, { motes: 8, sun: [660, 80], streak: 0.5 }], [T(25) - 0.04, Face1, { motes: 4 }], [6.5, GaugeUp, { motes: 5 }], [8.25, Face2, { motes: 4 }],
  [T(39) - 0.04, Mech, { motes: 6, sun: [660, 150], streak: 0.3 }], [T(66) - 0.04, Split, { motes: 8, sun: [660, 150], streak: 0.3 }], [T(99) - 0.04, Relief, { motes: 4 }], [26.4, GaugeDown, { motes: 5 }],
  [27.7, Wide, { motes: 6, sun: [660, 150], streak: 0.3 }], [T(134) - 0.04, Over, { motes: 10, sun: [600, 140], streak: 0.5 }],
];
export const ICE_CUTS = SHOTS.map(([c]) => c).concat(ICE_FRAMES / 30);

export const IceRoad: React.FC<{ noCaps?: boolean; at?: number; seq?: boolean }> = ({ noCaps, at, seq = true }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, ICE_CUTS.findIndex((c, j) => t >= c && t < ICE_CUTS[j + 1])), idx = Math.min(i, SHOTS.length - 1), [, Sc, look] = SHOTS[idx];
  const punch = idx ? 1 - k(t, ICE_CUTS[idx], ICE_CUTS[idx] + 0.2) : 0;
  return (
    <SeqOn.Provider value={seq}><StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("voice.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, ["--rim" as string]: "rgba(255,226,170,.75)" }}><Sc t={t} a={ICE_CUTS[idx]} b={ICE_CUTS[idx + 1]} /></AbsoluteFill>
        <FilmLook t={t} {...look} />
        {noCaps ? null : <IceCaptions t={t} />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider></SeqOn.Provider>
  );
};

/** thumbnail = opening 0.5 s of the video (curiosity: what is that glowing wave under the ice?). Text inside y 240-1500 of 1920. */
export const IceThumb: React.FC = () => (
  <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <AbsoluteFill style={{ transform: "scale(1.0)" }}><Pic n="split_024.300.jpg" /></AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(rgba(4,10,24,.35), rgba(4,10,24,0) 30%, rgba(0,0,0,0) 40%, rgba(0,0,0,.55))" }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 720, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)", lineHeight: 1.08 }}>
      <div style={{ fontSize: 84, color: "#fff", whiteSpace: "nowrap" }}>HIT THE GAS?</div><div style={{ fontSize: 124, color: "#ff5a1c", whiteSpace: "nowrap" }}>YOU SINK.</div></div>
    <FilmLook t={1} motes={6} sun={[640, 90]} streak={0.6} />
  </AbsoluteFill>
);
