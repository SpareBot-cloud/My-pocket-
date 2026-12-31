// "Why would a train driver choke his own chimney?" Short (the steam engine's blastpipe). Style V1.2: filmed-looking Blender (Cycles) scenes, flat sheet characters as cut-out cards
// inside them (BlsCast.tsx). Pictures: blender-bg/blsshots.py -> tools/bls_post.py (mist, steam, fire, arrows, water, film look) -> public/blsfx/seq/<shot>/fNNNN.jpg (30 a second).
// Words on screen: the titles of Arghya's visual plan and the captions. Rain, dust, sun beams and the lens look are laid over here.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate, random } from "remotion";
import words from "../../public/blastpipe/words.json";
import SCRIPT from "../../public/blastpipe/script.json";
import { Beams, Pollen } from "../style/filmfx";
import { k, L, lin } from "./OreKit";

const W = words as { word: string; start: number; end: number }[];
export const BLS_END = 55.6;
export const BLS_FRAMES = Math.round(BLS_END * 30);
const FX = "blsfx", FONT = { fontFamily: "Inter, Arial", fontWeight: 900 } as const, YEL = "#ffd23a";

/* ---------- captions (white, one or two words) ---------- */
const LEAD = new Set(["one", "a", "an", "the", "of", "to", "in", "on", "at", "and", "or", "but", "so", "my", "his", "her", "your", "you", "did", "do", "is", "it", "its", "than", "that", "with", "for", "from", "into", "as", "by", "no", "he", "why", "what"]);
const GROUPS: { text: string; a: number }[] = (() => {
  const g: { text: string; a: number }[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) { g.push({ text: cur.map((i) => String(SCRIPT[i]).replace(/["“”]/g, "").replace(/^\.+|[.,!?;:—]+$/g, "")).join(" "), a: W[cur[0]].start }); cur = []; } };
  W.forEach((_, i) => {
    cur.push(i); const w = String(SCRIPT[i]), punct = /[.,!?;:—]["”']?$/.test(w), long = w.length > 12, nextLong = String(SCRIPT[i + 1] ?? "").length > 12;
    if (cur.length === 2 && !punct && !long && !nextLong && LEAD.has(w.toLowerCase().replace(/[^a-z']/g, ""))) { const keep = cur.pop() as number; flush(); cur.push(keep); return; }   // a little word starts the next group, it never ends one
    if (cur.length === 2 || long || punct || nextLong) flush();
  });
  flush(); return g;
})();
const pop = (dt: number, d: number, from: number) => interpolate(dt, [0, d], [from, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.5)) });
const Captions: React.FC<{ t: number }> = ({ t }) => {
  const idx = GROUPS.findIndex((g, i) => t >= g.a - 0.02 && t < (GROUPS[i + 1]?.a ?? 99) - 0.02), g = GROUPS[Math.max(0, idx)];
  if (t > W[W.length - 1].end + 0.35) return null;
  return <div style={{ ...FONT, position: "absolute", left: 30, right: 30, top: 1010, textAlign: "center", fontSize: Math.min(88, Math.floor(640 / (0.64 * g.text.length))), whiteSpace: "nowrap", lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${pop(t - g.a, 0.12, 0.75)})`, textShadow: "0 6px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};

/* ---------- shots: [start, end, name, 2D push-in, its focus point (720 x 1280), rain, dust, sun] ---------- */
type SH = { a: number; b: number; n: string; z?: [number, number]; f?: [number, number]; rain?: number; motes?: number; sun?: boolean };
export const SHOTS: SH[] = [
  { a: 0.0, b: 2.85, n: "S1", rain: 1.1 },
  { a: 2.85, b: 7.6, n: "S2", z: [1, 1.09], f: [409, 760], motes: 26 },
  { a: 7.6, b: 11.85, n: "S3", z: [1, 1.07], f: [560, 660] },
  { a: 11.85, b: 17.15, n: "S4", rain: 0.7 },
  { a: 17.15, b: 19.9, n: "S5", rain: 1 },
  { a: 19.9, b: 22.2, n: "S6a", rain: 1 },
  { a: 22.2, b: 24.0, n: "S6b", z: [1, 1.05], f: [480, 480] },
  { a: 24.0, b: 26.25, n: "S7", z: [1, 1.05], f: [360, 700], rain: 0.35 },
  { a: 26.25, b: 30.75, n: "S8", rain: 0.8 },
  { a: 30.75, b: 33.5, n: "S9a", rain: 0.6 },
  { a: 33.5, b: 36.05, n: "S9b", rain: 0.5 },
  { a: 36.05, b: 38.15, n: "S10", rain: 1.2 },
  { a: 38.15, b: 41.75, n: "S11", z: [1, 1.04], f: [300, 660], motes: 22, sun: true },
  { a: 41.75, b: 46.4, n: "S12", z: [1, 1.07], f: [600, 720], rain: 1 },
  { a: 46.4, b: 51.85, n: "S13", z: [1, 1.05], f: [360, 560], motes: 8 },
  { a: 51.85, b: BLS_END, n: "S14", motes: 14, sun: true },
];

/* ---------- rain: a fine far veil, falling streaks, a few big soft drops near the lens ---------- */
const Rain: React.FC<{ t: number; amt: number }> = ({ t, amt }) => {
  const layer = (n: number, sp0: number, len0: number, w: number, op: number, seed: string, sl: number) => Array.from({ length: Math.round(n * amt) }, (_, i) => {
    const r = (q: number) => random(`${seed}${i}-${q}`), sp = sp0 * (0.8 + 0.5 * r(1)), len = len0 * (0.7 + 0.6 * r(4)), y = ((r(3) * 1600 + t * sp) % 1600) - 200, x = r(2) * 1000 - 40 - y * sl;
    return <line key={seed + i} x1={x} y1={y} x2={x - len * sl} y2={y + len} stroke={i % 3 ? "#eef4f8" : "#aebbc6"} strokeWidth={w * (0.7 + 0.6 * r(5))} strokeLinecap="round" opacity={op * (0.6 + 0.8 * r(6))} />;
  });
  return <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>{layer(170, 1150, 30, 0.8, 0.20, "rf", 0.13)}{layer(80, 1900, 66, 1.5, 0.26, "rm", 0.15)}<g style={{ filter: "blur(2.2px)" }}>{layer(11, 3000, 170, 4.6, 0.20, "rn", 0.17)}</g></svg>;
};

/* ---------- words of the visual plan ---------- */
type Ln = { s: string; size: number; col?: string };
const Title: React.FC<{ t: number; a: number; b: number; lines: Ln[]; top: number }> = ({ t, a, b, lines, top }) => t < a || t > b ? null :
  <div style={{ ...FONT, position: "absolute", left: 0, right: 0, top, textAlign: "center", lineHeight: 1.0, transform: `scale(${pop(t - a, 0.18, 0.6)})`, opacity: Math.min(1, (t - a) / 0.08) * Math.min(1, (b - t) / 0.15 + (b >= BLS_END ? 1 : 0)), WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)" }}>
    {lines.map((l) => <div key={l.s} style={{ fontSize: l.size, color: l.col ?? "#fff", whiteSpace: "nowrap" }}>{l.s}</div>)}</div>;
const HOOK: Ln[] = [{ s: "HE CHOKED", size: 86 }, { s: "HIS CHIMNEY?", size: 86, col: YEL }];
/** the word BLASTPIPE with an arrow to the narrow steel nozzle (its place on the picture comes from the 3D scene) */
const Label: React.FC<{ t: number }> = ({ t }) => {
  const a = 5.44, b = 7.6; if (t < a || t >= b) return null;
  const u = Math.min(1, (t - a - 0.08) / 0.3), z = L(1, 1.09, k(t, 2.85, 7.6, lin)), px = (x: number, y: number) => [409 + (x - 409) * z, 760 + (y - 760) * z], [nx, ny] = px(432, 776), d = `M566,478 C590,600 545,715 ${nx + 26},${ny - 6}`;
  return <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}><g transform={`translate(570 425) scale(${pop(t - a, 0.18, 0.6)})`}><text textAnchor="middle" y={22} style={{ ...FONT, fontSize: 46, paintOrder: "stroke fill" }} fill={YEL} stroke="#000" strokeWidth={12} strokeLinejoin="round">BLASTPIPE</text></g>
    {[["#000", 17], [YEL, 8]].map(([c, w]) => <path key={c as string} d={d} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - Math.max(0, u)} fill="none" stroke={c as string} strokeWidth={w as number} strokeLinecap="round" />)}
    {u > 0.95 ? <path d={`M${nx},${ny} l34,-24 l3,34 z`} fill={YEL} stroke="#000" strokeWidth={5} strokeLinejoin="round" /> : null}</svg>;
};
const Titles: React.FC<{ t: number }> = ({ t }) => <>
  <Title t={t} a={0.12} b={2.85} top={180} lines={HOOK} /><Label t={t} />
  <Title t={t} a={17.35} b={19.75} top={210} lines={[{ s: "MILE 10", size: 124, col: YEL }]} />
  <Title t={t} a={20.0} b={22.1} top={210} lines={[{ s: "MILE 25", size: 124, col: "#ff9a2e" }]} />
  <Title t={t} a={26.4} b={30.6} top={210} lines={[{ s: "MILE 40", size: 124, col: "#ff4a3a" }]} />
  <Title t={t} a={52.24} b={BLS_END} top={190} lines={[{ s: "WHAT WOULD YOU", size: 62 }, { s: "STICK UP YOUR", size: 62 }, { s: "CHIMNEY?", size: 104, col: YEL }]} />
</>;

/* ---------- the finished video. pic = a single still for every shot (scene pictures before the long render) ---------- */
export const Blastpipe: React.FC<{ noCaps?: boolean; at?: number; pic?: string }> = ({ noCaps, at: at0, pic }) => {
  const fr = useCurrentFrame(), t = at0 ?? fr / 30, s = SHOTS.find((q) => t >= q.a && t < q.b) ?? SHOTS[SHOTS.length - 1], tt = Math.min(t, BLS_END - 0.04);
  const z = (s.z ? L(s.z[0], s.z[1], k(t, s.a, s.b, lin)) : 1) * (1 + (s.a > 0 ? 0.03 * (1 - k(t, s.a, s.a + 0.2)) : 0)), file = pic ?? `seq/${s.n}/f${String(Math.max(0, Math.round((tt - s.a) * 30))).padStart(4, "0")}`;
  return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    {at0 === undefined ? <Audio src={staticFile("blastpipe/voice.wav")} /> : null}
    <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: `${s.f?.[0] ?? 360}px ${s.f?.[1] ?? 640}px` }}><Img src={staticFile(`${FX}/${file}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} /></AbsoluteFill>
    {s.rain ? <Rain t={t} amt={s.rain} /> : null}
    {s.sun ? <Beams t={t} x={-30} y={-70} ang={34} a={0.12} /> : null}{s.motes ? <Pollen t={t} n={s.motes} seed={3} col={s.sun ? "#fff3c9" : "#ffe9c8"} /> : null}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 82% 72% at 50% 46%, rgba(6,8,18,0) 30%, rgba(6,8,18,.015) 45%, rgba(6,8,18,.05) 60%, rgba(6,8,18,.105) 75%, rgba(6,8,18,.185) 90%, rgba(6,8,18,.29) 108%)" }} />
    {noCaps ? null : <Titles t={t} />}{noCaps ? null : <Captions t={t} />}
  </AbsoluteFill>;
};
/** thumbnail = the opening 0.5 s of the video, made from a frame of the video itself. Text inside y 160-1000 of 1280 (the channel grid crops the edges). */
export const BlsThumb: React.FC = () => <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
  <Img src={staticFile(`${FX}/thumb.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} /><Rain t={1.8} amt={0.8} />
  <AbsoluteFill style={{ background: "linear-gradient(rgba(2,6,14,.35), rgba(2,6,14,0) 40%)" }} /><Title t={1} a={0} b={BLS_END} top={190} lines={HOOK} />
</AbsoluteFill>;
