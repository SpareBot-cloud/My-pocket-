// "ONE DOLLAR COUNTERFEITER" Short (Mister 880, WAHSINGTON). Style V1.2: filmed-looking Blender (Cycles) scenes with the sheet characters standing in them as cut-out cards (DolCast.tsx).
// Renders: blender-bg/dolshots.py -> tools/dol_post.py -> public/dolfx/seq/<shot>/fNNNN.jpg (30 a second). Words on screen: the titles of the visual plan (spelled exactly as written there) + captions.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/dollar/words.json";
import SCRIPT from "../../public/dollar/script.json";
import { FilmLook } from "./OreFx";

const W = words as { word: string; start: number; end: number }[], FX = "dolfx";
export const DOL_END = 42.5, DOL_FRAMES = Math.round(DOL_END * 30);
/* ---------- captions: one or two words, a little word starts a group and never ends one ---------- */
const GROUPS: { text: string; a: number }[] = (() => {
  const g: { text: string; a: number }[] = []; let cur: number[] = []; const S = SCRIPT as string[];
  const flush = () => { if (cur.length) { g.push({ text: cur.map((i) => S[i].replace(/["“”]/g, "").replace(/^\.+|[.,!?;:—]+$/g, "")).join(" "), a: W[cur[0]].start }); cur = []; } };
  const LEAD = new Set("one a an the of to in on at and or but so my his her your you did do is it its than that with for from into as by no he him who ever".split(" "));
  W.forEach((_, i) => {
    cur.push(i); const w = S[i], punct = /[.,!?;:—]["”']?$/.test(w), long = w.length > 12, nextLong = (S[i + 1] ?? "").length > 12;
    if (cur.length === 2 && !punct && !long && !nextLong && LEAD.has(w.toLowerCase().replace(/[^a-z']/g, ""))) { const keep = cur.pop() as number; flush(); cur.push(keep); return; }
    if (cur.length === 2 || long || punct || nextLong) flush();
  });
  flush(); return g;
})();
const Captions: React.FC<{ t: number }> = ({ t }) => {
  const i = GROUPS.findIndex((g, j) => t >= g.a - 0.02 && t < (GROUPS[j + 1]?.a ?? 99) - 0.02), g = GROUPS[Math.max(0, i)];
  if (t > W[W.length - 1].end + 0.25) return null;
  const sc = interpolate(t - g.a, [0, 0.12], [0.75, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  return <div style={{ position: "absolute", left: 30, right: 30, top: 1010, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: Math.min(88, Math.floor(640 / (0.64 * g.text.length))), whiteSpace: "nowrap", lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 6px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};
/* ---------- shots: [start, end, name] (same times as SHOTS in blender-bg/dolshots.py) ---------- */
export const SHOTS: [number, number, string][] = [[0, 2.3, "S1"], [2.3, 5.25, "S2"], [5.25, 7.95, "S3"], [7.95, 9.0, "S4a"], [9.0, 11.3, "S4b"], [11.3, 14.6, "S5"], [14.6, 16.75, "S6"], [16.75, 20.4, "S7"], [20.4, 23.95, "S8"], [23.95, 27.05, "S9"], [27.05, 30.1, "S10"], [30.1, 33.3, "S11"], [33.3, 35.0, "S12"], [35.0, 38.8, "S13"], [38.8, 42.55, "S14"]];
const MOTES: Record<string, number> = { S1: 5, S2: 10, S3: 12, S4a: 4, S9: 8, S10: 8, S11: 12, S14: 6 };
/* ---------- big titles of the visual plan ---------- */
type LN = { s: string; size: number; col?: string };
const Title: React.FC<{ t: number; a: number; b: number; lines: LN[]; top: number }> = ({ t, a, b, lines, top }) => {
  if (t < a || t > b) return null;
  const sc = interpolate(t - a, [0, 0.18], [0.6, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.4)) }), op = Math.min(1, (t - a) / 0.08) * Math.min(1, (b - t) / 0.12);
  return <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, lineHeight: 1.0, transform: `scale(${sc})`, opacity: op, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)" }}>
    {lines.map((l, i) => <div key={i} style={{ fontSize: l.size, color: l.col ?? "#fff", whiteSpace: "nowrap" }}>{l.s}</div>)}</div>;
};
const YEL = "#ffd23a", RED = "#ff4a3a";
const TITLES: { a: number; b: number; top: number; lines: LN[] }[] = [
  { a: 0.1, b: 2.3, top: 150, lines: [{ s: "WAHSINGTON?", size: 92, col: RED }] },
  { a: 4.27, b: 5.25, top: 150, lines: [{ s: "10 YEARS", size: 122, col: YEL }] },
  { a: 12.34, b: 14.6, top: 130, lines: [{ s: "200,000", size: 124, col: YEL }, { s: "WARNINGS", size: 96 }] },
  { a: 24.35, b: 27.05, top: 130, lines: [{ s: "THE", size: 84 }, { s: "MASTERMIND?", size: 92, col: YEL }] },
  { a: 31.94, b: 33.3, top: 60, lines: [{ s: "$1 FINE", size: 128, col: YEL }] },
  { a: 38.95, b: DOL_END + 0.2, top: 130, lines: [{ s: "WHOSE FACE", size: 88 }, { s: "WOULD YOU", size: 88 }, { s: "PUT ON IT?", size: 98, col: YEL }] },
];
/* ---------- shot 5: little drawn notes rise from his moustache while he whistles (his head sits near x 453, y 673 at 13.2 s and slides slowly left) ---------- */
const NOTES = [11.5, 12.0, 12.55, 13.1, 13.6, 14.1];
const Whistle: React.FC<{ t: number }> = ({ t }) => t < 11.3 || t >= 14.6 ? null : <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>
  {NOTES.map((n, i) => { const k = (t - n) / 1.3; if (k < 0 || k > 1) return null; const mx = 453 + (13.2 - t) * 16;
    return <g key={i} transform={`translate(${mx + 78 + 70 * k + 12 * Math.sin(k * 7 + i)} ${655 - 190 * k}) rotate(${10 * Math.sin(k * 6 + i)}) scale(${0.55 + 0.6 * Math.min(1, k * 4)})`} opacity={Math.min(1, k * 8) * Math.min(1, (1 - k) * 4)} stroke="#17130f" strokeWidth={5} strokeLinejoin="round" strokeLinecap="round" fill="#fff6dc">
      {i % 2 ? <><path d="M -12 14 L -12 -34 L 24 -42 L 24 6 L 17 6 L 17 -26 L -5 -21 L -5 14 Z" /><ellipse cx={-16} cy={15} rx={12} ry={9} transform="rotate(-18 -16 15)" /><ellipse cx={13} cy={7} rx={12} ry={9} transform="rotate(-18 13 7)" /></>
        : <><path d="M 5 14 L 5 -38 L 11 -38 C 14 -24 30 -22 25 -2 C 22 -13 16 -15 11 -16 L 11 14 Z" /><ellipse cx={0} cy={15} rx={12} ry={9} transform="rotate(-18 0 15)" /></>}</g>; })}</svg>;
/* ---------- the finished video ---------- */
export const Dollar: React.FC<{ noCaps?: boolean; noTitles?: boolean; at?: number; still?: string }> = ({ noCaps, noTitles, at, still }) => {
  const fr = useCurrentFrame(), t = at ?? fr / 30, s = SHOTS.find(([a, b]) => t >= a && t < b) ?? SHOTS[SHOTS.length - 1], f = String(Math.max(0, Math.round((Math.min(t, DOL_END - 0.04) - s[0]) * 30))).padStart(4, "0");
  return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    {at === undefined ? <Audio src={staticFile("dollar/voice.wav")} /> : null}
    <Img src={staticFile(still ?? `${FX}/seq/${s[2]}/f${f}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    <FilmLook t={t} motes={MOTES[s[2]] ?? 0} streak={0} />
    <Whistle t={t} />
    {noTitles ? null : TITLES.map((q, i) => <Title key={i} t={t} {...q} />)}
    {noCaps ? null : <Captions t={t} />}
  </AbsoluteFill>;
};
/** thumbnail = opening 0.5 s, made from a frame of the video itself; text inside y 160-1000 of 1280 */
export const DolThumb: React.FC = () => <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
  <Img src={staticFile(`${FX}/thumb.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
  <div style={{ position: "absolute", left: 0, right: 0, top: 180, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)", lineHeight: 1.0, whiteSpace: "nowrap" }}>
    <div style={{ fontSize: 92, color: RED }}>WAHSINGTON?</div></div>
</AbsoluteFill>;
