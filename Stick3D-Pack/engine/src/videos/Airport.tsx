// "INVISIBLE AIRPORT" Short (a conman sells a bank an airport that does not exist). Style V1.2: filmed-looking Blender (Cycles) scenes with the sheet characters standing in them as cut-out cards (AirCast.tsx).
// Renders: blender-bg/airshots.py -> tools/air_post.py -> public/dolfx/seq/<shot>/fNNNN.jpg (30 a second). Words on screen: the titles of the visual plan (spelled exactly as written there) + captions.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/airport/words.json";
import SCRIPT from "../../public/airport/script.json";
import { FilmLook } from "./OreFx";

const W = words as { word: string; start: number; end: number }[], FX = "airfx";
export const AIR_END = 43.6, AIR_FRAMES = Math.round(AIR_END * 30);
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
/* ---------- shots: [start, end, name] (same times as SHOTS in blender-bg/airshots.py) ---------- */
export const SHOTS: [number, number, string][] = [[0, 2.75, "S1"], [2.75, 5.0, "S2"], [5.0, 9.23, "S3"], [9.23, 15.0, "S4"], [15.0, 18.45, "S5"], [18.45, 22.15, "S6"], [22.15, 24.1, "S7"], [24.1, 25.3, "S8a"], [25.3, 27.65, "S8b"], [27.65, 31.55, "S9"], [31.55, 34.1, "S10"], [34.1, 39.05, "S11"], [39.05, 43.65, "S12"]];
const MOTES: Record<string, number> = { S2: 9, S3: 8, S4: 8, S5: 8, S7: 8, S11: 10 };
/* ---------- big titles of the visual plan ---------- */
type LN = { s: string; size: number; col?: string };
const Title: React.FC<{ t: number; a: number; b: number; lines: LN[]; top: number }> = ({ t, a, b, lines, top }) => {
  if (t < a || t > b) return null;
  const sc = interpolate(t - a, [0, 0.18], [0.6, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.4)) }), op = Math.min(1, (t - a) / 0.08) * Math.min(1, (b - t) / 0.12);
  return <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, lineHeight: 1.0, transform: `scale(${sc})`, opacity: op, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)" }}>
    {lines.map((l, i) => <div key={i} style={{ fontSize: l.size, color: l.col ?? "#fff", whiteSpace: "nowrap" }}>{l.s}</div>)}</div>;
};
const YEL = "#ffd23a";
const TITLES: { a: number; b: number; top: number; lines: LN[] }[] = [
  { a: -1, b: 2.75, top: 168, lines: [{ s: "AIRPORT", size: 128 }, { s: "FOR SALE?", size: 112, col: YEL }] },
  { a: 17.3, b: 18.45, top: 168, lines: [{ s: "$242 MILLION", size: 86, col: YEL }] },
  { a: 26.38, b: 27.65, top: 168, lines: [{ s: "CAYMAN", size: 118 }, { s: "ISLANDS?", size: 118, col: YEL }] },
  { a: 39.35, b: AIR_END + 0.2, top: 168, lines: [{ s: "WHAT WOULD", size: 84 }, { s: "YOU NAME IT?", size: 82, col: YEL }] },
];
/* ---------- the finished video ---------- */
export const Airport: React.FC<{ noCaps?: boolean; noTitles?: boolean; at?: number; still?: string }> = ({ noCaps, noTitles, at, still }) => {
  const fr = useCurrentFrame(), t = at ?? fr / 30, s = SHOTS.find(([a, b]) => t >= a && t < b) ?? SHOTS[SHOTS.length - 1], f = String(Math.max(0, Math.round((Math.min(t, AIR_END - 0.04) - s[0]) * 30))).padStart(4, "0");
  return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    {at === undefined ? <Audio src={staticFile("airport/voice.wav")} /> : null}
    <Img src={staticFile(still ?? `${FX}/seq/${s[2]}/f${f}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    <FilmLook t={t} motes={MOTES[s[2]] ?? 0} streak={0} />
    {noTitles ? null : TITLES.map((q, i) => <Title key={i} t={t} {...q} />)}
    {noCaps ? null : <Captions t={t} />}
  </AbsoluteFill>;
};
/** thumbnail = opening 0.5 s, made from a frame of the video itself; text inside y 160-1000 of 1280 */
export const AirThumb: React.FC = () => <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
  <Img src={staticFile(`${FX}/thumb.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
  <Title t={1} a={-1} b={9} top={168} lines={TITLES[0].lines} />
</AbsoluteFill>;
