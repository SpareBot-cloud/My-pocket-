// "MANN GULCH ESCAPE FIRE" Short. Style V1.2: filmed-looking Blender places (light layers), people cards, simulated fire and smoke, put together by tools/esc_comp.py + tools/esc_scenes.py.
// Pictures: public/escfx/seq/fNNNN.jpg (30 a second, number = voice time * 30). Here: the floating 3D signs of the visual plan (Blender, blender-bg/escprops.py) + captions + thumbnail.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/escape/words.json";
import SCRIPT from "../../public/escape/script.json";
import SIZE from "../../public/escape/signs.json";

const W = words as { word: string; start: number; end: number }[];
export const ESC_END = 67.3, ESC_FRAMES = Math.round(ESC_END * 30);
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
/* ---------- floating 3D signs of the plan: [picture, from, to, top, width] in 720 x 1280 ---------- */
type Sign = { n: string; a: number; b: number; top: number; w: number; sway?: number };
export const SIGNS: Sign[] = [{ n: "another", a: 1.25, b: 4.7, top: 150, w: 620 }, { n: "montana", a: 4.9, b: 8.9, top: 150, w: 520 }, { n: "clock545", a: 11.05, b: 15.9, top: 140, w: 330 }, { n: "yards", a: 16.3, b: 17.7, top: 150, w: 430 }, { n: "hell", a: 28.15, b: 29.75, top: 150, w: 590 }, { n: "clock555", a: 37.85, b: 40.35, top: 140, w: 300 }, { n: "twice", a: 48.25, b: 50.1, top: 150, w: 600 }, { n: "thirteen", a: 50.55, b: 54.2, top: 165, w: 560 }, { n: "food", a: 65.05, b: 99, top: 150, w: 610 }];
const SignView: React.FC<Sign & { t: number }> = ({ n, a, b, top, w, t }) => {
  if (t < a || t > b) return null;
  const u = t - a, pop = interpolate(u, [0, 0.26], [0.35, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.9)) }), op = Math.min(1, u / 0.07) * (b > 90 ? 1 : Math.min(1, (b - t) / 0.1)), [pw, ph] = (SIZE as unknown as Record<string, [number, number]>)[n], h = (w * ph) / pw, turn = -26 * Math.exp(-u * 5) + 7 * Math.sin(u * 1.5), nod = 9 * Math.exp(-u * 4) + 3 * Math.sin(u * 1.9 + 1);
  return <div style={{ position: "absolute", left: (720 - w) / 2, top: top + 5 * Math.sin(u * 2.1), width: w, height: h, perspective: 1100, opacity: op }}><Img src={staticFile(`escape/signs/${n}.png`)} style={{ width: w, height: h, transform: `scale(${pop}) rotateY(${turn}deg) rotateX(${nod}deg)`, filter: "brightness(1.13) drop-shadow(0 10px 14px rgba(0,0,0,.45))" }} /></div>;
};
export const Escape: React.FC<{ noCaps?: boolean; noSigns?: boolean; at?: number; still?: string }> = ({ noCaps, noSigns, at, still }) => {
  const fr = useCurrentFrame(), t = at ?? fr / 30, f = String(Math.min(Math.round(t * 30), ESC_FRAMES - 1)).padStart(4, "0");
  return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    {at === undefined ? <Audio src={staticFile("escape/voice.wav")} /> : null}
    <Img src={staticFile(still ?? `escfx/seq/f${f}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    {noSigns ? null : SIGNS.map((q) => <SignView key={q.n} {...q} t={t} />)}
    {noCaps ? null : <Captions t={t} />}
  </AbsoluteFill>;
};
/** thumbnail = opening 0.5 s, a frame of the video itself + its sign; text inside y 160-1000 of 1280 */
export const EscThumb: React.FC = () => <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
  <Img src={staticFile("escfx/thumb.jpg")} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
  <SignView n="another" a={-3.2} b={9} top={165} w={630} t={0} />
</AbsoluteFill>;
