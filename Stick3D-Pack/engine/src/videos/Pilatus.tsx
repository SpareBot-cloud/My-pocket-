// "Sideways-gripping mountain train" Short (Pilatus Railway, Eduard Locher, 1889). Style V1.2: filmed-looking Blender (Cycles) scenes, flat sheet characters.
// Renders: blender-bg/pilatusshots.py -> public/pilfx/seq/<shot>/fNNNN.jpg + src/videos/pil_cams.json (camera per frame). Train and platform people are cards
// inside the 3D scenes; Locher at his bench is drawn live between the picture and its front layer (fgNNNN.png). No label tags: 48% and 1889 are real signs.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate, random } from "remotion";
import words from "../../public/pilatus/words.json";
import SCRIPT from "../../public/pilatus/script.json";
import { StickLook, InkScale, V2_INK, Cam, P3, proj } from "../style/flat2d";
import { FilmLook } from "./OreFx";
import { Svg, Who, person, blink, k, L, lin, out, inOut } from "./OreKit";
import { LOCHER, mk } from "./PilCast";
import CAMS from "./pil_cams.json";

const W = words as { word: string; start: number; end: number }[];
export const PIL_FRAMES = Math.round(33.0 * 30);                       // a breath after the voice (31.54) so the question can be read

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
  const sc = interpolate(t - g.a, [0, 0.12], [0.75, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  return <div style={{ position: "absolute", left: 30, right: 30, top: 930, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: Math.min(88, Math.floor(640 / (0.64 * g.text.length))), whiteSpace: "nowrap", lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 6px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};

/* ---------- rendered sequences ---------- */
const FX = "pilfx", SeqOn = React.createContext(true);
const TT: Record<string, [number, number]> = { A: [0, 1.5], G: [1.46, 2.76], B: [2.72, 4.36], B2: [4.32, 5.92], C: [5.88, 8.84], D: [8.8, 11.06], E: [11.02, 13.6], F: [13.56, 15.24], H: [15.2, 18.38], W: [18.34, 21.24], I: [21.2, 23.7], J: [23.66, 26.4], K: [26.36, 29.42], L: [29.38, 29.9] };
const Pic: React.FC<{ n: string; t: number; fg?: boolean }> = ({ n, t, fg }) => {
  const on = React.useContext(SeqOn), [t0, t1] = TT[n], f = String(Math.min(Math.round((t1 - t0) * 30), Math.max(0, Math.round((t - t0) * 30)))).padStart(4, "0");
  return <Img src={staticFile(on ? `${FX}/seq/${n}/${fg ? "fg" : "f"}${f}.${fg ? "png" : "jpg"}` : `${FX}/still/${n}${fg ? "_fg.png" : ".jpg"}`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />;
};
type CamJ = Cam & { t: number };
const projAt = (shot: string, t: number, p: P3): [number, number] | undefined => {
  const a = (CAMS as unknown as Record<string, CamJ[]>)[shot] ?? []; if (!a.length) return undefined;
  let i = a.findIndex((c) => c.t > t); if (i < 0) i = a.length - 1; if (i === 0) i = Math.min(1, a.length - 1);
  const c0 = a[Math.max(0, i - 1)], c1 = a[i], u = c1.t === c0.t ? 0 : Math.min(1, Math.max(0, (t - c0.t) / (c1.t - c0.t))), p0 = proj(c0, p), p1 = proj(c1, p); return [L(p0[0], p1[0], u), L(p0[1], p1[1], u)];
};

/* ---------- Locher at his bench: x right, y away from us, z up (metres, frame of pilatuswork.py) ---------- */
const PIV: P3 = [0.06, 0.74, 1.205], RIM = 0.03 + 0.2046 + 0.19;
const tip = (t: number) => k(t, 13.95, 14.85, (v) => v * v * (3 - 2 * v)) + (t > 14.85 ? 0.035 * Math.sin((t - 14.85) * 16) * Math.exp(-(t - 14.85) * 7) : 0);
const rim = (t: number, dx: number, r = RIM): P3 => { const a = (Math.PI / 2) * tip(t); return [PIV[0] + dx, PIV[1] + r * Math.sin(a) + 0.02, PIV[2] + r * Math.cos(a)]; };
const Locher: React.FC<{ shot: "E" | "F"; t: number }> = ({ shot, t }) => {
  const X = shot === "E" ? -0.58 : -0.44, Y = 1.62, HM = 1.76, f = projAt(shot, t, [X, Y, 0]), h = projAt(shot, t, [X, Y, HM]); if (!f || !h) return null;
  const p: Who = { x: h[0], y: h[1] + Math.abs(f[1] - h[1]), h: Math.abs(f[1] - h[1]) }, u = p.h / 100, to = (q?: [number, number]): [number, number] => q ? [(q[0] - p.x) / u, (p.y - q[1]) / u] : [14, 40];
  if (shot === "E") {                                                    // thinks, hand at his chin; an idea at "another way"
    const idea = k(t, 12.75, 12.95, out), nod = Math.sin(t * 1.7) * 0.35;
    return <Svg>{person(p, LOCHER, mk(p, { look: [0.55 - 0.3 * idea, 0.55 - 0.75 * idea], mood: idea > 0.5 ? "o" : "flat", bob: nod + 0.8 * idea, l: [-17, 55], lh: "flat", r: [L(4.5, 20, idea), L(69, 80, idea)], er: "up", rh: idea > 0.5 ? "point" : "relaxed", blink: blink(t, 20) }), "loc", false)}</Svg>;
  }
  const g = to(projAt("F", t, [PIV[0] - 0.50, PIV[1], PIV[2] + 0.03])), g2 = to(projAt("F", t, rim(t, -0.20, 0.30))), done = k(t, 14.95, 15.1, out);
  return <Svg>{person(p, LOCHER, mk(p, { look: [0.25, 0.7], mood: done > 0.5 ? "grin" : "smile", bob: -0.6 * tip(t) + 0.8 * done, l: g, r: g2, lh: "fist", rh: "fist", el: "down", er: "down", blink: blink(t, 50) }), "loc", false)}</Svg>;
};

/* ---------- the question, word by word, over the frozen train ---------- */
const at = (i: number) => W[W.length - 8 + i].start;
const LINES: [string, number, string, number[]][] = [["WHAT WOULD YOU", 65, "#fff", [0, 1, 2]], ["NICKNAME THIS", 74, "#fff", [3, 4]], ["SIDEWAYS-GRIPPING", 58, "#ffd23a", [5]], ["TRAIN?", 116, "#ffd23a", [6]]];
const Question: React.FC<{ t: number }> = ({ t }) => <div style={{ position: "absolute", left: 0, right: 0, top: 112, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, WebkitTextStroke: "13px #000", paintOrder: "stroke fill", textShadow: "0 7px 0 rgba(0,0,0,.38)", lineHeight: 1.06 }}>
  {LINES.map(([s, size, color, ids], j) => <div key={j} style={{ fontSize: size, color, whiteSpace: "nowrap" }}>{s.split(" ").map((w, q) => { const e = k(t, at(Math.min(ids[Math.min(q, ids.length - 1)], 6)) - 0.02, at(Math.min(ids[Math.min(q, ids.length - 1)], 6)) + 0.12, out);
    return <span key={q} style={{ display: "inline-block", opacity: e, transform: `scale(${0.6 + 0.4 * e})`, marginLeft: q ? "0.24em" : 0 }}>{w}</span>; })}</div>)}</div>;

/* ---------- the gale: snow streaks driven out of the rock side toward us (left to right), same gust curve as the rocking car and the sound ---------- */
const gust = (t: number) => 0.35 + 0.65 * Math.max(0, Math.sin((t - 20.21) * 4.0)) ** 1.5 * k(t, 18.45, 19.2, inOut);
const gustSum = (t: number) => { let a = 0; for (let x = 18.3; x < t; x += 1 / 60) a += gust(x) / 60; return a; };
const Gale: React.FC<{ t: number }> = ({ t }) => { const D = gustSum(t), g = gust(t); return <>
  <AbsoluteFill style={{ background: "linear-gradient(#54616f, #8b97a3 45%, #7d8a92)", mixBlendMode: "multiply", opacity: 0.5 }} />
  <Svg><defs><filter id="soft" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="34" /></filter></defs>
  {Array.from({ length: 9 }, (_, i) => { const r = (q: number) => random(`m${i}-${q}`), w = 260 + 260 * r(1), x = ((r(2) * 1700 + D * (620 + 380 * r(3))) % 1700) - 500; return <ellipse key={i} cx={x} cy={120 + r(4) * 1100 + x * 0.16} rx={w} ry={34 + 40 * r(5)} fill="#e9eff5" opacity={(0.10 + 0.26 * g) * (0.5 + 0.5 * r(6))} filter="url(#soft)" transform={`rotate(9 ${x} ${120 + r(4) * 1100 + x * 0.16})`} />; })}
  {Array.from({ length: 300 }, (_, i) => {
  const r = (q: number) => random(`g${i}-${q}`), z = 0.3 + r(1) * r(1) * 1.7, x = ((r(2) * 1100 + D * 1500 * z) % 1100) - 190, y = r(3) * 1340 - 30 + (x - 360) * 0.16 + Math.sin(t * 5 + i) * 6, len = (18 + 84 * g) * z, wd = 0.5 + 1.1 * z, a = (0.3 + 0.45 * g) * (0.95 - 0.22 * z);      // a streak = a flake smeared by its own speed: thin tail, round head, near ones fainter
  return <path key={`l${i}`} d={`M${x} ${y - wd} a${wd} ${wd} 0 0 1 0 ${2 * wd} L${x - len} ${y - len * 0.16} Z`} fill="#fff" opacity={a} />; })}</Svg></>; };

/* ---------- shots ---------- */
type LK = { motes?: number; streak?: number; sun?: [number, number] };
type SH = { n: string; z?: [number, number]; f?: [number, number]; shake?: (t: number) => number; look: LK };
const OUT_: LK = { motes: 6 }, IN_: LK = { motes: 12 }, UNDER: LK = { motes: 5 };
const SHOTS: [number, SH][] = [
  [0, { n: "A", look: { motes: 6, sun: [640, 60], streak: 0.25 } }], [1.48, { n: "G", look: UNDER, shake: (t) => 2.2 * k(t, 1.95, 2.05) * (1 - k(t, 2.5, 2.72)) }], [2.74, { n: "B", look: OUT_ }], [4.34, { n: "B2", look: OUT_ }],
  [5.9, { n: "C", look: UNDER }], [8.82, { n: "D", look: UNDER, shake: (t) => 3 * k(t, 10.35, 10.42) * (1 - k(t, 10.8, 11.05)) }], [11.04, { n: "E", look: IN_ }], [13.58, { n: "F", look: IN_ }], [15.22, { n: "H", look: UNDER }],
  [18.36, { n: "W", look: { motes: 0 }, shake: (t) => 2.2 * Math.max(0, Math.sin((t - 20.21) * 4.0)) }], [21.22, { n: "I", look: UNDER, shake: (t) => 5 * k(t, 22.05, 22.1) * (1 - k(t, 22.12, 22.5)) }], [23.68, { n: "J", look: OUT_ }], [26.38, { n: "K", look: OUT_ }],
  [29.4, { n: "L", look: { motes: 0 }, z: [1, 1.07], f: [330, 600] }],
];
export const PIL_CUTS = SHOTS.map(([c]) => c).concat(PIL_FRAMES / 30);
const FREEZE = 29.9;

export const Pilatus: React.FC<{ noCaps?: boolean; at?: number; seq?: boolean }> = ({ noCaps, at: at0, seq = true }) => {
  const fr = useCurrentFrame(), t = at0 ?? fr / 30, i = Math.min(SHOTS.length - 1, Math.max(0, PIL_CUTS.findIndex((c, j) => t >= c && t < PIL_CUTS[j + 1]))), [a, s] = SHOTS[i], b = PIL_CUTS[i + 1];
  const amp = s.shake?.(t) ?? 0, last = s.n === "L", z = s.z ? L(s.z[0], s.z[1], k(t, last ? FREEZE : a, b, last ? out : lin)) : 1, punch = i && !last ? 0.03 * (1 - k(t, a, a + 0.2)) : 0, flash = last ? 0.75 * k(t, FREEZE - 0.03, FREEZE) * (1 - k(t, FREEZE, FREEZE + 0.3)) : 0;
  return <SeqOn.Provider value={seq}><StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}>
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      {at0 === undefined ? <Audio src={staticFile("pilatus/voice.wav")} /> : null}
      <AbsoluteFill style={{ transform: `translate(${Math.sin(t * 61) * amp}px, ${Math.sin(t * 47 + 1) * amp}px) scale(${z * (1 + punch) * (1 + amp / 300)})`, transformOrigin: `${s.f?.[0] ?? 360}px ${s.f?.[1] ?? 640}px`, ["--rim" as string]: "rgba(255,226,170,.7)" }}>
        <Pic n={s.n} t={t} />{s.n === "E" || s.n === "F" ? <><Locher shot={s.n} t={t} /><Pic n={s.n} t={t} fg /></> : s.n === "W" ? <Gale t={t} /> : null}
      </AbsoluteFill>
      <FilmLook t={t} {...s.look} />
      {last ? <><AbsoluteFill style={{ background: "linear-gradient(rgba(6,12,28,.55), rgba(6,12,28,0) 42%)", opacity: k(t, FREEZE - 0.4, FREEZE) }} /><AbsoluteFill style={{ background: "#fff", opacity: flash }} />{noCaps ? null : <Question t={t} />}</> : noCaps ? null : <Captions t={t} />}
    </AbsoluteFill>
  </InkScale.Provider></StickLook.Provider></SeqOn.Provider>;
};

/** thumbnail = the opening 0.5 s of the video, made from a frame of the video itself. Text inside y 240-1500 of 1920. */
export const PilThumb: React.FC = () => (
  <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <Img src={staticFile(`${FX}/thumb.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(4,10,24,.35), rgba(4,10,24,0) 34%, rgba(0,0,0,0) 55%, rgba(0,0,0,.4))" }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 170, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)", lineHeight: 1.04 }}>
      <div style={{ fontSize: 84, color: "#fff", whiteSpace: "nowrap" }}>WHY DOESN'T</div><div style={{ fontSize: 128, color: "#ffd23a", whiteSpace: "nowrap" }}>IT FALL?</div></div>
  </AbsoluteFill>
);
