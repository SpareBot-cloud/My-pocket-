// "BUCKET OF SAND" Short. Style V1.2: Blender pictures (blender-bg/sndsets.py) with steam, mist and film look (tools/snd_post.py).
// Pictures: public/sndfx/seq/fNNNN.jpg (30 a second, number = voice time * 30). Here: small captions of the voice + the thumbnail. No floating labels: the numbers are on the cab's own gauge.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/sand/words.json";
import SCRIPT from "../../public/sand/script.json";

const W = words as { word: string; start: number; end: number }[];
export const SND_END = 56.4, SND_FRAMES = Math.round(SND_END * 30);
/* (at the top of the hill the captions sit above the heads, so they never cover the bucket) */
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
  return <div style={{ position: "absolute", left: 30, right: 30, top: t >= 43.68 && t < 48.38 ? 602 : 1012, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: Math.min(88, Math.floor(640 / (0.64 * g.text.length))), whiteSpace: "nowrap", lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 6px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};
export const Sand: React.FC<{ noCaps?: boolean; at?: number; still?: string }> = ({ noCaps, at, still }) => {
  const fr = useCurrentFrame(), t = at ?? fr / 30, f = String(Math.min(Math.round(t * 30), SND_FRAMES - 1)).padStart(4, "0");
  return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    {at === undefined ? <Audio src={staticFile("sand/voice.wav")} /> : null}
    <Img src={staticFile(still ?? `sndfx/seq/f${f}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    {noCaps ? null : <Captions t={t} />}
  </AbsoluteFill>;
};
/** thumbnail = opening 0.5 s: a frame of the video itself, moved closer to the old man; all text inside y 160-1000 of 1280 */
const line = (s: string, top: number, size: number, col: string, rot: number) => <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: size, letterSpacing: -2, lineHeight: 1, color: col, WebkitTextStroke: "20px #0b0b0d", paintOrder: "stroke fill", transform: `rotate(${rot}deg)`, textShadow: "0 9px 0 rgba(0,0,0,.45)" }}>{s}</div>;
export const SandThumb: React.FC<{ zoom?: number; x?: number; y?: number }> = ({ zoom = 1, x = 0, y = 0 }) => <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
  {y > 0 && <Img src={staticFile("sndfx/thumb.jpg")} style={{ position: "absolute", left: x, top: y - 1280 * zoom + 90, width: 720 * zoom, height: 1280 * zoom, transform: "scaleY(-1)", filter: "blur(7px) brightness(1.1)" }} />}
  <Img src={staticFile("sndfx/thumb.jpg")} style={{ position: "absolute", left: x, top: y, width: 720 * zoom, height: 1280 * zoom, filter: "brightness(1.14) saturate(1.15)", maskImage: y > 0 ? "linear-gradient(transparent 4px, #000 84px)" : undefined }} />
  <div style={{ position: "absolute", inset: 0, background: "linear-gradient(rgba(12,10,12,.5), rgba(12,10,12,.16) 20%, rgba(12,10,12,0) 32%)" }} />
  {line("SAND STOPS", 164, 92, "#ffffff", -3)}{line("A TRAIN?", 256, 120, "#ffd21f", -3)}
</AbsoluteFill>;
