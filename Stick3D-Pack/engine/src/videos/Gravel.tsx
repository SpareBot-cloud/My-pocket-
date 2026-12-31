// "Why do trains run on loose rocks instead of concrete?" Short (gravel track vs concrete slab). Style V1.2: filmed-looking Blender (Cycles) scenes, flat sheet characters
// as cut-out cards inside them (GravCast.tsx). Renders: blender-bg/grvplate.py -> tools/grv_post.py -> public/grvfx/seq/<shot>/fNNNN.jpg (30 a second).
// Words on screen: the five titles of the visual plan (ROCKS, NOT CONCRETE? / 65 MPH / 85 MPH / 100 MPH / WHAT WOULD YOU BUILD IT ON?) and the captions. Rain, drops on the glass
// and the lens look are laid over here.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate, random } from "remotion";
import words from "../../public/gravel/words.json";
import SCRIPT from "../../public/gravel/script.json";
import { StickLook, InkScale, V2_INK } from "../style/flat2d";
import { FilmLook } from "./OreFx";
import { k, L, lin, out } from "./OreKit";

const W = words as { word: string; start: number; end: number }[];
export const GRV_END = 57.5;
export const GRV_FRAMES = Math.round(GRV_END * 30);

/* ---------- captions (white, one or two words) ---------- */
type G = { text: string; a: number };
const GROUPS: G[] = (() => {
  const g: G[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) { g.push({ text: cur.map((i) => String(SCRIPT[i]).replace(/["“”]/g, "").replace(/^\.+|[.,!?;:—]+$/g, "")).join(" "), a: W[cur[0]].start }); cur = []; } };
  const LEAD = new Set(["one", "a", "an", "the", "of", "to", "in", "on", "at", "and", "or", "but", "so", "my", "his", "her", "your", "you", "did", "do", "is", "it", "its", "than", "that", "with", "for", "from", "into", "as", "by", "no"]);
  W.forEach((_, i) => {
    cur.push(i); const w = String(SCRIPT[i]), punct = /[.,!?;:—]["”']?$/.test(w), long = w.length > 12, nextLong = String(SCRIPT[i + 1] ?? "").length > 12;
    if (cur.length === 2 && !punct && !long && !nextLong && LEAD.has(w.toLowerCase().replace(/[^a-z']/g, ""))) { const keep = cur.pop() as number; flush(); cur.push(keep); return; }   // a little word starts the next group, it never ends one
    if (cur.length === 2 || long || punct || nextLong) flush();
  });
  flush(); return g;
})();
const Captions: React.FC<{ t: number }> = ({ t }) => {
  const idx = GROUPS.findIndex((g, i) => t >= g.a - 0.02 && t < (GROUPS[i + 1]?.a ?? 99) - 0.02), g = GROUPS[Math.max(0, idx)];
  if (t > W[W.length - 1].end + 0.35) return null;
  const sc = interpolate(t - g.a, [0, 0.12], [0.75, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  return <div style={{ position: "absolute", left: 30, right: 30, top: 1010, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: Math.min(88, Math.floor(640 / (0.64 * g.text.length))), whiteSpace: "nowrap", lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 6px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};

/* ---------- rendered sequences ---------- */
const FX = "grvfx";
const Pic: React.FC<{ n: string; t0: number; t: number }> = ({ n, t0, t }) => {
  const f = String(Math.max(0, Math.round((t - t0) * 30))).padStart(4, "0");
  return <Img src={staticFile(`${FX}/seq/${n}/f${f}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />;
};

/* ---------- shots: [start, end, name, 2D push-in, its focus point, rain, drops on the glass] ---------- */
type SH = { a: number; b: number; n: string; z?: [number, number]; f?: [number, number]; rain?: number; glass?: number; motes?: number; night?: boolean };
export const SHOTS: SH[] = [
  { a: 0.0, b: 1.95, n: "S1", z: [1, 1.04], f: [360, 700], rain: 1, night: true },
  { a: 1.95, b: 3.5, n: "S2", z: [1, 1.03] },
  { a: 3.5, b: 9.6, n: "S3" },
  { a: 9.6, b: 13.9, n: "S4", z: [1, 1.05], f: [330, 700] },
  { a: 13.9, b: 17.4, n: "S5", rain: 1, night: true },
  { a: 17.4, b: 21.0, n: "S6", rain: 1, night: true },
  { a: 21.0, b: 24.2, n: "S7", rain: 0.9, night: true },
  { a: 24.2, b: 28.8, n: "S8", rain: 0.6, night: true },
  { a: 28.8, b: 32.0, n: "S9a", rain: 1.3, night: true },
  { a: 32.0, b: 33.5, n: "S9b", rain: 0.5, glass: 1, night: true },
  { a: 33.5, b: 38.8, n: "S10", motes: 6 },
  { a: 38.8, b: 42.5, n: "S11a", z: [1, 1.04], motes: 6 },
  { a: 42.5, b: 44.2, n: "S11b", motes: 8 },
  { a: 44.2, b: 48.1, n: "S12", rain: 1.1, night: true, z: [1, 1.04], f: [300, 700] },
  { a: 48.1, b: 53.7, n: "S13", rain: 0.25, glass: 1, night: true, z: [1, 1.05], f: [360, 560] },
  { a: 53.7, b: GRV_END, n: "S14", motes: 10, z: [1, 1.03] },
];

/* ---------- rain streaks and drops on the glass ---------- */
const Rain: React.FC<{ t: number; amt: number }> = ({ t, amt }) => {
  const n = Math.round(110 * amt);
  return <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0, mixBlendMode: "screen" }}>
    {Array.from({ length: n }, (_, i) => {
      const r = (q: number) => random(`rain${i}-${q}`), sp = 1500 + r(1) * 900, x0 = r(2) * 900 - 100, y = ((r(3) * 1500 + t * sp) % 1500) - 150, len = 38 + r(4) * 70;
      const x = x0 - y * 0.2; return <line key={i} x1={x} y1={y} x2={x - len * 0.2} y2={y + len} stroke="#cfe0ff" strokeWidth={1.2 + r(5) * 1.6} opacity={0.16 + r(6) * 0.22} />;
    })}
  </svg>;
};
const Glass: React.FC<{ t: number }> = ({ t }) => <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>
  <defs><radialGradient id="drop" cx="0.38" cy="0.32" r="0.8"><stop offset="0" stopColor="#ffffff" stopOpacity={0.55} /><stop offset="0.45" stopColor="#bcd0e6" stopOpacity={0.12} /><stop offset="1" stopColor="#0b1018" stopOpacity={0.35} /></radialGradient></defs>
  {Array.from({ length: 46 }, (_, i) => {
    const r = (q: number) => random(`gl${i}-${q}`), x = r(1) * 720, rad = 5 + r(2) * 17, slide = (r(3) < 0.35 ? t * (10 + r(4) * 40) : 0), y0 = r(5) * 1280, y = (y0 + slide) % 1320 - 20, trail = r(3) < 0.35 ? 30 + r(4) * 90 : 0;
    return <g key={i}>{trail ? <rect x={x - rad * 0.28} y={y - trail} width={rad * 0.56} height={trail} rx={rad * 0.28} fill="#cfe0ff" opacity={0.1} /> : null}<ellipse cx={x} cy={y} rx={rad * 0.82} ry={rad} fill="url(#drop)" stroke="#9fb4cc" strokeOpacity={0.35} strokeWidth={1} /></g>;
  })}
</svg>;

/* ---------- big titles from the visual plan ---------- */
const Title: React.FC<{ t: number; a: number; b: number; lines: { s: string; size: number; col?: string }[]; top: number }> = ({ t, a, b, lines, top }) => {
  if (t < a || t > b) return null;
  const sc = interpolate(t - a, [0, 0.18], [0.6, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.4)) }), op = Math.min(1, (t - a) / 0.08) * Math.min(1, (b - t) / 0.15);
  return <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, lineHeight: 1.0, transform: `scale(${sc})`, opacity: op, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)" }}>
    {lines.map((l, i) => <div key={i} style={{ fontSize: l.size, color: l.col ?? "#fff", whiteSpace: "nowrap" }}>{l.s}</div>)}</div>;
};
const Titles: React.FC<{ t: number }> = ({ t }) => <>
  <Title t={t} a={0.15} b={1.95} top={190} lines={[{ s: "ROCKS, NOT", size: 92 }, { s: "CONCRETE?", size: 92, col: "#ffd23a" }]} />
  <Title t={t} a={17.76} b={20.6} top={230} lines={[{ s: "65 MPH", size: 120, col: "#ffd23a" }]} />
  <Title t={t} a={21.35} b={24.0} top={230} lines={[{ s: "85 MPH", size: 120, col: "#ff9a2e" }]} />
  <Title t={t} a={29.3} b={31.9} top={230} lines={[{ s: "100 MPH", size: 120, col: "#ff4a3a" }]} />
  <Title t={t} a={55.07} b={GRV_END} top={230} lines={[{ s: "WHAT WOULD", size: 80 }, { s: "YOU BUILD", size: 80 }, { s: "IT ON?", size: 100, col: "#ffd23a" }]} />
</>;

/* ---------- the finished video ---------- */
const Zoomed: React.FC<{ s: SH; t: number; children: React.ReactNode }> = ({ s, t, children }) => {
  const z = s.z ? L(s.z[0], s.z[1], k(t, s.a, s.b, lin)) : 1, punch = s.a > 0 ? 0.03 * (1 - k(t, s.a, s.a + 0.2)) : 0;
  return <AbsoluteFill style={{ transform: `scale(${z * (1 + punch)})`, transformOrigin: `${s.f?.[0] ?? 360}px ${s.f?.[1] ?? 640}px` }}>{children}</AbsoluteFill>;
};
export const Gravel: React.FC<{ noCaps?: boolean; at?: number; frame?: number }> = ({ noCaps, at: at0, frame }) => {
  const fr = useCurrentFrame(), t = at0 ?? (frame ?? fr) / 30, i = Math.max(0, SHOTS.findIndex((s) => t >= s.a && t < s.b)), s = SHOTS[i] ?? SHOTS[SHOTS.length - 1], tt = Math.min(t, GRV_END - 0.04);
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}>
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      {at0 === undefined ? <Audio src={staticFile("gravel/voice.wav")} /> : null}
      <Zoomed s={s} t={t}><Pic n={s.n} t0={s.a} t={tt} /></Zoomed>
      {s.rain ? <Rain t={t} amt={s.rain} /> : null}
      <FilmLook t={t} night={s.night} motes={s.motes ?? 0} streak={0} />
      {s.glass ? <Glass t={t} /> : null}
      {noCaps ? null : <Titles t={t} />}
      {noCaps ? null : <Captions t={t} />}
    </AbsoluteFill>
  </InkScale.Provider></StickLook.Provider>;
};
/** thumbnail = the opening 0.5 s of the video, made from a frame of the video itself. Text inside y 160-1000 of 1280 (the channel grid crops the edges). */
export const GravThumb: React.FC = () => (
  <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <Img src={staticFile(`${FX}/thumb.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(2,6,14,.5), rgba(2,6,14,0) 38%, rgba(0,0,0,0) 64%, rgba(0,0,0,.3))" }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 190, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)", lineHeight: 1.0 }}>
      <div style={{ fontSize: 92, color: "#fff", whiteSpace: "nowrap" }}>ROCKS, NOT</div><div style={{ fontSize: 92, color: "#ffd23a", whiteSpace: "nowrap" }}>CONCRETE?</div></div>
  </AbsoluteFill>
);
