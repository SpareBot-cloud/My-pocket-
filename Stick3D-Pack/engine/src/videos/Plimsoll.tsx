// "PLIMSOLL LINE" Short (England, 1870s). Style V1.2: filmed-looking Blender places (light layers), moving sea, people cards, put together by tools/pli_comp.py + tools/pli_scenes.py.
// Pictures: public/plifx/seq/fNNNN.jpg (30 a second, number = voice time * 30). Here: captions, the opening title and the thumbnail.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/plimsoll/words.json";

const W = words as { word: string; start: number; end: number }[];
export const PLI_END = 53.4, PLI_FRAMES = Math.round(PLI_END * 30);
/* ---------- captions: one or two words, grouped by hand; same words in the same order as the script ---------- */
const CUT = "Sailors were|going to|prison|for|refusing to|get on|a ship|England|the 1870s|Old ships|leaking|and loaded|so heavy|the sea|almost came|over|the side|Sailors|called them|coffin ships|Refuse|to sail|and you|got|twelve weeks|in prison|Sail|and you|might not|come back|And|the owners?|Many ships|were insured|for more|than they|were worth|A sinking|could pay|One man|Samuel|Plimsoll|had seen|enough|He stood|up in|Parliament|stamped|his foot|and called|the ship|owners|villains|Newspapers|printed|every word|The country|took|his side|His weapon|was|a line|of paint|A circle|with|a bar|through it|on the|side of|every ship|Load|the ship|and the|hull sinks|lower|When|the water|touches|the line|you stop|No arguing|Anyone|on|the dock|can|see it|Today|almost every|cargo ship|on Earth|still wears|his line|So|what's|one thing|in|your life|that needs|a Plimsoll|line?".split("|");
export const GROUPS: { text: string; a: number }[] = (() => {
  let k = 0; const bare = (x: string) => x.replace(/[.,!?]/g, "");
  const g = CUT.map((text) => { const a = W[k].start; for (const w of text.split(" ")) if (bare(W[k++].word) !== bare(w)) throw new Error(`caption "${text}" does not match the script at ${W[k - 1].word}`); return { text, a }; });
  if (k !== W.length) throw new Error("captions end before the script"); return g;
})();
const Captions: React.FC<{ t: number }> = ({ t }) => {
  const i = GROUPS.findIndex((g, j) => t >= g.a - 0.02 && t < (GROUPS[j + 1]?.a ?? 99) - 0.02), g = GROUPS[Math.max(0, i)];
  if (t > W[W.length - 1].end + 0.9) return null;
  const sc = interpolate(t - g.a, [0, 0.12], [0.75, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  return <div style={{ position: "absolute", left: 30, right: 30, top: 1016, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: Math.min(86, Math.floor(640 / (0.64 * g.text.length))), whiteSpace: "nowrap", lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 6px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};
/* ---------- the opening title, painted like an old poster; the same on the thumbnail ---------- */
const Title: React.FC<{ t: number }> = ({ t }) => {
  const out = interpolate(t, [3.06, 3.3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });
  if (out >= 1) return null;
  const L = (tx: string, y: number, size: number, fill: string, len: number) => <g key={tx} fontFamily="Alfa Slab One" fontSize={size} textAnchor="middle">{[9, 8, 7, 6, 5, 4, 3, 2, 1].map((k) => <text key={k} x={360} y={y + k} textLength={len} lengthAdjust="spacingAndGlyphs" fill="#14100e" stroke="#14100e" strokeWidth={15} strokeLinejoin="round">{tx}</text>)}<text x={360} y={y} textLength={len} lengthAdjust="spacingAndGlyphs" fill={fill}>{tx}</text></g>;
  return <svg width={720} height={480} style={{ position: "absolute", left: 0, top: 150 - 60 * out, opacity: 1 - out, overflow: "visible", filter: "drop-shadow(0 12px 12px rgba(0,0,0,.35))" }}>{L("JAILED", 142, 168, "#ffcf3f", 590)}{L("FOR REFUSING", 236, 84, "#fffaf0", 600)}{L("TO SAIL", 340, 112, "#fffaf0", 460)}</svg>;
};
export const Plimsoll: React.FC<{ noCaps?: boolean; noTitle?: boolean; at?: number; still?: string }> = ({ noCaps, noTitle, at, still }) => {
  const fr = useCurrentFrame(), t = at ?? fr / 30, f = String(Math.min(Math.round(t * 30), PLI_FRAMES - 1)).padStart(4, "0");
  return <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    {at === undefined ? <Audio src={staticFile("plimsoll/voice.wav")} /> : null}
    <Img src={staticFile(still ?? `plifx/seq/f${f}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    {noTitle ? null : <Title t={t} />}{noCaps ? null : <Captions t={t} />}
  </AbsoluteFill>;
};
/** thumbnail = opening 0.5 s, a frame of the video itself + the title; text inside y 160-1000 of 1280 */
export const PliThumb: React.FC = () => <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}><Img src={staticFile("plifx/thumb.jpg")} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} /><Title t={0} /></AbsoluteFill>;
/** all captions as text (check) */
export const PliCapList: React.FC = () => <AbsoluteFill style={{ background: "#333", color: "#fff", font: "700 24px Inter, Arial", columnCount: 5, padding: 20 }}>{GROUPS.map((g, i) => <div key={i}>{g.text}</div>)}</AbsoluteFill>;
