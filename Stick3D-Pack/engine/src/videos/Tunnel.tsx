// "Trust the signals, not the silence" Short (night tunnel cutting, acoustic shadow). Style V1.2: filmed-looking Blender (Cycles) scenes, flat sheet characters.
// Renders: blender-bg/tunplate.py -> tools/tun_post.py -> public/tunfx/seq/<shot>/fNNNN.jpg. People are cards inside the 3D scenes (TunCast.tsx).
// Two shots are diagrams drawn here, upright: D7 (a curved wall bends the sound away from a blind pocket) and D11 (sound over a concrete wall, the shadow zone behind it).
// No floating label tags: the only words and numbers are in-world signs (speed boards, block board) and the captions.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/tunnel/words.json";
import SCRIPT from "../../public/tunnel/script.json";
import { StickLook, InkScale, V2_INK } from "../style/flat2d";
import { Sheet2D } from "../style/sheet2d";
import { FilmLook } from "./OreFx";
import { k, L, lin, out, inOut, Who } from "./OreKit";
import { CARDS, mk } from "./TunCast";

const W = words as { word: string; start: number; end: number }[];
export const TUN_FRAMES = Math.round(65.7 * 30);

/* ---------- captions (white, one or two words) ---------- */
type G = { text: string; a: number };
const GROUPS: G[] = (() => {
  const g: G[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) { g.push({ text: cur.map((i) => String(SCRIPT[i]).replace(/["“”]/g, "").replace(/^\.+|[.,!?;:—]+$/g, "")).join(" "), a: W[cur[0]].start }); cur = []; } };
  W.forEach((_, i) => { cur.push(i); if (cur.length === 2 || String(SCRIPT[i]).length > 12 || /[.,!?;:—]["”']?$/.test(String(SCRIPT[i])) || String(SCRIPT[i + 1] ?? "").length > 12) flush(); });
  flush(); return g;
})();
const Captions: React.FC<{ t: number }> = ({ t }) => {
  const idx = GROUPS.findIndex((g, i) => t >= g.a - 0.02 && t < (GROUPS[i + 1]?.a ?? 99) - 0.02), g = GROUPS[Math.max(0, idx)];
  if (t > W[W.length - 1].end + 0.35) return null;
  const sc = interpolate(t - g.a, [0, 0.12], [0.75, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  return <div style={{ position: "absolute", left: 30, right: 30, top: 930, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: Math.min(88, Math.floor(640 / (0.64 * g.text.length))), whiteSpace: "nowrap", lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 6px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};

/* ---------- rendered sequences ---------- */
const FX = "tunfx";
const Pic: React.FC<{ n: string; t0: number; t: number }> = ({ n, t0, t }) => {
  const f = String(Math.max(0, Math.round((t - t0) * 30))).padStart(4, "0");
  return <Img src={staticFile(`${FX}/seq/${n}/f${f}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />;
};

/* ---------- shots: [start, end, name, 2D push-in, its focus point, shake, look] ---------- */
type SH = { a: number; b: number; n: string; z?: [number, number]; f?: [number, number]; shake?: (t: number) => number; motes?: number; flare?: [number, number] };
const SHOTS: SH[] = [
  { a: 0.0, b: 3.54, n: "S1", z: [1, 1.06], f: [360, 760], motes: 8 },
  { a: 3.54, b: 7.38, n: "S2", z: [1, 1.05], f: [400, 640], motes: 8 },
  { a: 7.38, b: 13.47, n: "S3", z: [1, 1.06], f: [360, 780], motes: 8 },
  { a: 13.47, b: 16.05, n: "S4", z: [1, 1.05], f: [360, 640], motes: 5 },
  { a: 16.05, b: 19.12, n: "S5", z: [1, 1.05], f: [360, 760], motes: 8 },
  { a: 19.12, b: 23.88, n: "S6", z: [1, 1.03], motes: 8, flare: [300, 760] },
  { a: 23.88, b: 27.30, n: "D7" },
  { a: 27.30, b: 30.15, n: "S7", motes: 5 },
  { a: 30.15, b: 33.30, n: "S8a", motes: 4 },
  { a: 33.30, b: 36.35, n: "S8b", motes: 6, shake: (t) => 3.2 * k(t, 34.2, 34.3) * (1 - k(t, 35.2, 36.2)) * Math.max(0.2, Math.abs(Math.sin(t * 29))) },
  { a: 36.35, b: 42.62, n: "S9", z: [1, 1.03], motes: 8 },
  { a: 42.62, b: 46.02, n: "S10", z: [1, 1.06], f: [360, 760], motes: 8 },
  { a: 46.02, b: 49.40, n: "D11" },
  { a: 49.40, b: 52.00, n: "S11", z: [1, 1.05], f: [400, 700], motes: 8 },
  { a: 52.00, b: 57.22, n: "S12", z: [1, 1.05], f: [330, 760], motes: 8 },
  { a: 57.22, b: 61.27, n: "S13", z: [1, 1.07], f: [360, 560], motes: 8 },
  { a: 61.27, b: 65.70, n: "S14", z: [1, 1.06], f: [360, 640], motes: 8 },
];

/* ---------- the two sound diagrams (night blueprint; no words or numbers in them) ---------- */
const Panel: React.FC<{ t: number; children: React.ReactNode }> = ({ t, children }) => <AbsoluteFill style={{ background: "linear-gradient(#08131c, #0f2433 55%, #0a1822)" }}>
  <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>
    <defs>
      <pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0H0V48" fill="none" stroke="#2c5a7a" strokeWidth="1" opacity=".22" /></pattern>
      <pattern id="hatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="14" height="14" fill="#05080c" opacity=".55" /><path d="M0 0V14" stroke="#e0463c" strokeWidth="3.4" opacity=".5" /></pattern>
      <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3.2" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
    </defs>
    <rect width="720" height="1280" fill="url(#grid)" />
    {children}
  </svg></AbsoluteFill>;

const bez = (p: [number, number][], u: number): [number, number] => {
  const v = 1 - u, [a, b, c, d] = p; return [v ** 3 * a[0] + 3 * v * v * u * b[0] + 3 * v * u * u * c[0] + u ** 3 * d[0], v ** 3 * a[1] + 3 * v * v * u * b[1] + 3 * v * u * u * c[1] + u ** 3 * d[1]];
};
/** a point and heading `d` px along a cubic Bezier (arc length by sampling) */
const along = (p: [number, number][], d: number) => {
  let acc = 0, q = bez(p, 0);
  for (let i = 1; i <= 240; i++) { const r = bez(p, i / 240), seg = Math.hypot(r[0] - q[0], r[1] - q[1]); if (acc + seg >= d) { const f = (d - acc) / seg, x = L(q[0], r[0], f), y = L(q[1], r[1], f); return { x, y, ang: Math.atan2(r[1] - q[1], r[0] - q[0]) * 180 / Math.PI }; } acc += seg; q = r; }
  const e = bez(p, 1), e0 = bez(p, 0.99); return { x: e[0], y: e[1], ang: Math.atan2(e[1] - e0[1], e[0] - e0[0]) * 180 / Math.PI };
};
const TRACK: [number, number][] = [[300, 1190], [300, 960], [340, 820], [520, 760]];
const TRACKD = "M300,1190 C300,960 340,820 520,760";
const WALL = "M-30,420 Q360,800 750,420";
const wallOff = (d: number) => `M-30,${420 + d} Q360,${800 + d} 750,${420 + d}`;
const half = (d: number, dir: 1 | -1) => dir > 0 ? `M360,${610 + d} Q555,${610 + d} 750,${420 + d}` : `M360,${610 + d} Q165,${610 + d} -30,${420 + d}`;
const Person: React.FC<{ i: number; x: number; y: number; h: number; t: number; flip?: boolean }> = ({ i, x, y, h, t, flip }) => {
  const p: Who = { x: 0, y: 0, h }, q = (t * 1.4) % 1, [, o, sp] = CARDS[i];
  return <g transform={`translate(${x} ${y})${flip ? " scale(-1 1)" : ""}`}><Sheet2D x={0} y={0} h={h} o={o} pose={mk(p, sp(q))} /></g>;
};

/** D7: the rival's whistle meets a curved wall; the sound slides off to both sides and leaves a blind pocket behind it, where a crewman listens in vain */
const D7: React.FC<{ t: number }> = ({ t }) => {
  const u = t - 23.88, run = k(u, 0, 3.4, lin), D = L(250, 690, run), F = along(TRACK, D + 40), wall = k(u, 0.9, 1.5, out), bend = k(u, 1.5, 2.2, out), pocket = k(u, 2.7, 3.1, out);
  const rings = [0, 1, 2, 3, 4].map((j) => ({ r: ((u * 190 + j * 96) % 480), j }));
  return <Panel t={t}>
    <defs><clipPath id="below"><path d={`${WALL} L750,1280 L-30,1280 Z`} /></clipPath></defs>
    <g clipPath={wall > 0.5 ? "url(#below)" : undefined}>{rings.map(({ r, j }) => <circle key={j} cx={F.x} cy={F.y} r={r + 20} fill="none" stroke="#7fd0ff" strokeWidth={5 - r / 150} opacity={Math.max(0, 0.85 - r / 520)} filter="url(#glow)" />)}</g>
    <path d={TRACKD} stroke="#5b4630" strokeWidth={46} fill="none" strokeDasharray="7 12" />
    <path d={TRACKD} stroke="#aeb4bb" strokeWidth={34} fill="none" /><path d={TRACKD} stroke="#0c1218" strokeWidth={27} fill="none" />
    {[0, 1, 2].map((c) => { const P = along(TRACK, D - c * 124); return <g key={c} transform={`translate(${P.x} ${P.y}) rotate(${P.ang})`}>
      <rect x={-56} y={-31} width={112} height={62} rx={14} fill="#c8221b" stroke="#2a0a08" strokeWidth={4} /><rect x={-48} y={-24} width={96} height={48} rx={9} fill="#e0463c" opacity={0.5} />
      {c === 0 ? <><rect x={30} y={-22} width={18} height={44} rx={5} fill="#0c1218" /><circle cx={56} cy={-18} r={5} fill="#fff6df" /><circle cx={56} cy={18} r={5} fill="#fff6df" /></> : null}</g>; })}
    <path d={WALL} stroke="#16181b" strokeWidth={58} strokeLinecap="round" fill="none" strokeDasharray={900} strokeDashoffset={900 * (1 - wall)} />
    <path d={WALL} stroke="#a7a39a" strokeWidth={46} strokeLinecap="round" fill="none" strokeDasharray={900} strokeDashoffset={900 * (1 - wall)} />
    <g opacity={bend}>{[24, 50, 76].map((d, i) => [1, -1].map((dir) => <path key={`${i}${dir}`} d={half(d + 8, dir as 1 | -1)} fill="none" stroke="#7fd0ff" strokeWidth={5} strokeLinecap="round" strokeDasharray="22 26" strokeDashoffset={-u * 150 * (1 + i * 0.15)} opacity={0.9 - i * 0.2} filter="url(#glow)" />))}</g>
    <g opacity={pocket}><path d="M150,150 L570,150 L570,525 Q360,637 150,525 Z" fill="url(#hatch)" stroke="#e0463c" strokeWidth={3} strokeDasharray="12 9" opacity={0.95} />
      <Person i={8} x={360} y={500} h={230} t={t} /></g>
  </Panel>;
};

/** D11: a caller on one side of a concrete wall; the sound bends over it and drops, leaving a shadow zone right behind it where the listener hears nothing */
const D11: React.FC<{ t: number }> = ({ t }) => {
  const u = t - 46.02, over = k(u, 0.2, 1.0, out), drop = k(u, 1.0, 1.7, out), zone = k(u, 1.7, 2.3, out), G = 900;
  const rays = [[650, 560], [700, 620], [750, 700]], mouth: [number, number] = [150, 690];
  return <Panel t={t}>
    <rect x={0} y={G} width={720} height={380} fill="#171d22" /><rect x={0} y={G} width={720} height={7} fill="#3c4650" />
    {[0, 1, 2, 3, 4].map((j) => { const r = ((u * 150 + j * 84) % 420); return <circle key={j} cx={mouth[0]} cy={mouth[1]} r={r + 16} fill="none" stroke="#7fd0ff" strokeWidth={5 - r / 130} opacity={Math.max(0, 0.85 - r / 440)} filter="url(#glow)" clipPath="url(#left)" />; })}
    <defs><clipPath id="left"><rect x={0} y={0} width={330} height={G} /><rect x={330} y={0} width={390} height={500} /></clipPath></defs>
    <g opacity={over}>{rays.map(([x, y], i) => <path key={i} d={`M${mouth[0] + 40},${mouth[1] - 10 - i * 16} Q360,${300 - i * 60} ${x},${G}`} fill="none" stroke="#7fd0ff" strokeWidth={5} strokeLinecap="round" strokeDasharray="20 24" strokeDashoffset={-u * 150} opacity={0.9 - i * 0.12} filter="url(#glow)" />)}</g>
    <rect x={330} y={500} width={60} height={G - 500} fill="#a7a39a" stroke="#16181b" strokeWidth={5} /><path d="M330,500 H390" stroke="#d8d3c8" strokeWidth={5} />
    <g opacity={zone}><path d={`M390,500 L610,${G} L390,${G} Z`} fill="url(#hatch)" stroke="#e0463c" strokeWidth={3} strokeDasharray="12 9" /></g>
    <Person i={14} x={150} y={G} h={270} t={t} />
    <Person i={13} x={462} y={G} h={270} t={t} flip />
  </Panel>;
};

/* ---------- the finished video ---------- */
const Zoomed: React.FC<{ s: SH; t: number; children: React.ReactNode }> = ({ s, t, children }) => {
  const amp = s.shake?.(t) ?? 0, z = s.z ? L(s.z[0], s.z[1], k(t, s.a, s.b, lin)) : 1, punch = s.a > 0 ? 0.03 * (1 - k(t, s.a, s.a + 0.2)) : 0;
  return <AbsoluteFill style={{ transform: `translate(${Math.sin(t * 61) * amp}px, ${Math.sin(t * 47 + 1) * amp}px) scale(${z * (1 + punch) * (1 + amp / 300)})`, transformOrigin: `${s.f?.[0] ?? 360}px ${s.f?.[1] ?? 640}px` }}>{children}</AbsoluteFill>;
};
export const Tunnel: React.FC<{ noCaps?: boolean; at?: number }> = ({ noCaps, at: at0 }) => {
  const fr = useCurrentFrame(), t = at0 ?? fr / 30, i = Math.max(0, SHOTS.findIndex((s) => t >= s.a && t < s.b)), s = SHOTS[i] ?? SHOTS[SHOTS.length - 1], tt = Math.min(t, 65.69);
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}>
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      {at0 === undefined ? <Audio src={staticFile("tunnel/voice.wav")} /> : null}
      <Zoomed s={s} t={t}>{s.n === "D7" ? <D7 t={t} /> : s.n === "D11" ? <D11 t={t} /> : <Pic n={s.n} t0={s.a} t={tt} />}</Zoomed>
      <FilmLook t={t} night motes={s.motes ?? 6} sun={s.flare} streak={0} />
      {noCaps ? null : <Captions t={t} />}
    </AbsoluteFill>
  </InkScale.Provider></StickLook.Provider>;
};

/** thumbnail = the opening 0.5 s of the video, made from a frame of the video itself. Text inside y 160-1000 of 1280 (the channel grid crops the edges). */
export const TunThumb: React.FC = () => (
  <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <Img src={staticFile(`${FX}/thumb.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(2,6,14,.55), rgba(2,6,14,0) 40%, rgba(0,0,0,0) 62%, rgba(0,0,0,.35))" }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 150, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)", lineHeight: 1.0 }}>
      <div style={{ fontSize: 84, color: "#fff", whiteSpace: "nowrap" }}>WHY DIDN'T</div><div style={{ fontSize: 150, color: "#ffd23a", whiteSpace: "nowrap" }}>THEY</div><div style={{ fontSize: 112, color: "#ffd23a", whiteSpace: "nowrap" }}>HEAR IT?</div></div>
  </AbsoluteFill>
);
