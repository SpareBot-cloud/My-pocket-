// "The bullet train that went boom" Short (JR West 500 Series, Eiji Nakatsu, the kingfisher). Style V1.2: filmed-looking Blender (Cycles) scenes, flat sheet characters drawn over them.
// Renders: blender-bg/kfshots.py (hook X, village, entrance ...) -> tools/king_seq.sh + king_seq_post.py -> public/kingfx/seq/<shot>/fNNNN.jpg + src/videos/king_cams.json (camera + anchors per frame, for the 2D characters).
// Captions come from public/king/words.json (1-2 words). No label tags: numbers appear only on in-world gauges/screens. The bird is not shown before "kingfisher".
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/king/words.json";
import SCRIPT from "../../public/king/script.json";
import { StickLook, InkScale, V2_INK, INK, Outfit, Pose, Cam, P3, proj } from "../style/flat2d";
import { FilmLook } from "./OreFx";
import { Svg, Who, arm, person, k, L, lin, out, inOut } from "./OreKit";
import CAMS from "./king_cams.json";

const W = words as { word: string; start: number; end: number }[];
export const KING_FRAMES = Math.ceil(W[W.length - 1].end * 30) + 12;

/* ---------- captions (white, one or two words) ---------- */
type G = { text: string; a: number };
const GROUPS: G[] = (() => {
  const g: G[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) { g.push({ text: cur.map((i) => String(SCRIPT[i]).replace(/["“”]/g, "").replace(/^\.+|[.,!?;:—]+$/g, "")).join(" "), a: W[cur[0]].start }); cur = []; } };
  W.forEach((_, i) => { cur.push(i); if (cur.length === 2 || /[.,!?;:—]["”']?$/.test(String(SCRIPT[i]))) flush(); });
  flush(); return g;
})();
export const KingCaptions: React.FC<{ t: number }> = ({ t }) => {
  const idx = GROUPS.findIndex((g, i) => t >= g.a - 0.02 && t < (GROUPS[i + 1]?.a ?? 99) - 0.02), g = GROUPS[Math.max(0, idx)];
  const sc = interpolate(t - g.a, [0, 0.12], [0.75, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  return <div style={{ position: "absolute", left: 30, right: 30, top: 900, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: Math.min(88, Math.floor(640 / (0.64 * g.text.length))), whiteSpace: "nowrap", lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 8px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};

/* ---------- rendered sequences ---------- */
const FX = "kingfx";
const SeqOn = React.createContext(true);
/** public/kingfx/seq/<n>/fNNNN.jpg, 30 fps, f0 = the frame at sequence time t0. s0 = sequence time shown at the cut time a (default a: shows the sequence in step; a different value re-uses part of a sequence). */
const Shot: React.FC<{ n: string; still: string; t0: number; t1: number; t: number; a: number; b: number; s0?: number; z0?: number; z1?: number; fx?: number; fy?: number; shake?: number; fg?: boolean; children?: React.ReactNode }> =
  ({ n, still, t0, t1, t, a, b, s0, z0 = 1, z1 = 1.04, fx = 360, fy = 640, shake = 0, fg, children }) => {
    const on = React.useContext(SeqOn), st = (s0 ?? a) + (t - a), f = Math.min(Math.round((t1 - t0) * 30), Math.max(0, Math.round((st - t0) * 30)));
    const sh = shake ? `translate(${Math.sin(t * 61) * shake}px, ${Math.sin(t * 47 + 1) * shake}px)` : "";
    return <AbsoluteFill style={{ transform: `${sh} scale(${L(z0, z1, k(t, a, b, lin))})`, transformOrigin: `${fx}px ${fy}px` }}>
      <Img src={staticFile(on ? `${FX}/seq/${n}/f${String(f).padStart(4, "0")}.jpg` : `${FX}/${still}`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />{children}
      {fg ? <Img src={staticFile(on ? `${FX}/seq/${n}/fg${String(f).padStart(4, "0")}.png` : `${FX}/${still.replace(".jpg", "_fg.png")}`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} /> : null}</AbsoluteFill>;
  };

/* ---------- per-frame camera + anchors written by the Blender scripts ---------- */
type CamJ = Cam & { t: number; feet?: P3 | P3[]; up?: P3 };
const camsOf = (s: string) => ((CAMS as unknown as Record<string, CamJ[]>)[s] ?? []);
/** project a world point (given per camera sample, so anchors can move) at sequence time t; lerps between the two samples around t */
const projAt = (shot: string, t: number, wp: (c: CamJ) => P3): [number, number, number] | undefined => {
  const a = camsOf(shot); if (!a.length) return undefined;
  let i = a.findIndex((c) => c.t > t); if (i < 0) i = a.length - 1; if (i === 0) i = Math.min(1, a.length - 1);
  const c0 = a[Math.max(0, i - 1)], c1 = a[i], u = c1.t === c0.t ? 0 : Math.min(1, Math.max(0, (t - c0.t) / (c1.t - c0.t))), p0 = proj(c0, wp(c0)), p1 = proj(c1, wp(c1));
  return [L(p0[0], p1[0], u), L(p0[1], p1[1], u), L(p0[2], p1[2], u)];
};
/** a standing person: feet point + pixel height of a 1.7 m person, from a world feet point (and up vector) */
const whoAt = (shot: string, t: number, feet: (c: CamJ) => P3, up: (c: CamJ) => P3 = () => [0, 0, 1], hm = 1.7): Who | undefined => {
  const f = projAt(shot, t, feet), h = projAt(shot, t, (c) => { const p = feet(c), u = up(c); return [p[0] + u[0] * hm, p[1] + u[1] * hm, p[2] + u[2] * hm]; });
  return f && h ? { x: f[0], y: f[1], h: Math.abs(f[1] - h[1]) } : undefined;
};

/* ---------- cast ---------- */
const FARMER: Outfit = { shirt: "#e6e1d2", collar: true, sleeve: "long", jacket: "#5f7a58", lapel: true, buttons: 4, buttonColor: "#cfc7ad", pants: "#3b4a63", belt: "#2c2a26", shoes: "#2a2622", shoeStyle: "boot", hair: "whiteSides", hairColor: "#bdb9b0", brows: "#8a867c" };
const Shadow: React.FC<{ p: Who }> = ({ p }) => <ellipse cx={p.x + p.h * 0.03} cy={p.y + p.h * 0.015} rx={p.h * 0.2} ry={p.h * 0.035} fill="rgba(0,0,0,.35)" style={{ filter: "blur(4px)" }} />;

/** the villager on the farm road: calm, looks at the hill; the boom (at `boom`) makes both hands slam over the ears and the knees buckle */
const Villager: React.FC<{ shot: string; st: number; boom: number; sh?: number }> = ({ shot, st, boom, sh = 0 }) => {
  const p = whoAt(shot, st, (c) => c.feet as P3, (c) => c.up as P3, 1.7); if (!p) return null;
  const u = p.h / 100, e = k(st, boom + 0.04, boom + 0.2, out), relax = k(st, boom + 1.0, boom + 1.9, inOut) * 0.0, calm = 1 - e;
  const sway = Math.sin(st * 1.3) * 0.25 * calm, crouch = 2.2 * e;
  const lear: [number, number] = [p.x - 15.8 * u, p.y - (79 - crouch) * u], rear: [number, number] = [p.x + 15.8 * u, p.y - (79 - crouch) * u];
  const lrest: [number, number] = [p.x - 14 * u, p.y - 40 * u], rrest: [number, number] = [p.x + 14 * u, p.y - 40 * u];
  const mix = (a: [number, number], b: [number, number]): [number, number] => [L(a[0], b[0], e), L(a[1], b[1], e)];
  const lt = mix(lrest, lear), rt = mix(rrest, rear);
  const pose: Pose = { mood: e > 0.5 ? "worry" : "flat", look: [-0.85, -0.05], bob: sway - crouch - relax, lean: -3 * e, la: arm(p, "l", lt[0], lt[1], 0, "down"), ra: arm(p, "r", rt[0], rt[1], 0, "down"), lh: e > 0.5 ? "flat" : "relaxed", rh: e > 0.5 ? "flat" : "relaxed", ll: [2 + 6 * e, 0], rl: [2 + 6 * e, 0], sweat: false };
  return <Svg><Shadow p={p} />{person(p, FARMER, pose, "vl", false)}</Svg>;
};

/* ---------- shots ---------- */
type SH = React.FC<{ t: number; a: number; b: number }>;
const X: SH = ({ t, a, b }) => <Shot n="X" still="X_001.400.jpg" t0={0.5} t1={2.5} t={t} a={a} b={b} s0={t < 0.87 ? 0.5 : undefined} z0={1} z1={1.0} shake={t > 0.87 && t < 1.25 ? 4 * (1 - (t - 0.87) / 0.38) : 0}><Villager shot="X" st={t} boom={0.87} /></Shot>;

// [cut time, shot, film look]. Cuts sit just before the first word of each beat.
type LK = { motes?: number; streak?: number; sun?: [number, number] };
const SHOTS: [number, SH, LK][] = [
  [0, X, { motes: 8, sun: [600, 110], streak: 0.35 }],
];
export const KING_CUTS = SHOTS.map(([c]) => c).concat(KING_FRAMES / 30);

export const King: React.FC<{ noCaps?: boolean; at?: number; seq?: boolean }> = ({ noCaps, at, seq = true }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, KING_CUTS.findIndex((c, j) => t >= c && t < KING_CUTS[j + 1])), idx = Math.min(i, SHOTS.length - 1), [, Sc, look] = SHOTS[idx];
  const punch = idx ? 1 - k(t, KING_CUTS[idx], KING_CUTS[idx] + 0.2) : 0;
  return (
    <SeqOn.Provider value={seq}><StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("king/voice.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.04})`, ["--rim" as string]: "rgba(255,236,190,.7)" }}><Sc t={t} a={KING_CUTS[idx]} b={KING_CUTS[idx + 1]} /></AbsoluteFill>
        <FilmLook t={t} {...look} />
        {noCaps ? null : <KingCaptions t={t} />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider></SeqOn.Provider>
  );
};

/** thumbnail = the opening 0.5 s of the video. Text inside y 240-1500 of 1920. Curiosity: no bird, no beak. */
export const KingThumb: React.FC = () => (
  <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <Img src={staticFile(`${FX}/thumb.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280 }} />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(4,10,24,.35), rgba(4,10,24,0) 30%, rgba(0,0,0,0) 45%, rgba(0,0,0,.55))" }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 165, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)", lineHeight: 1.04 }}>
      <div style={{ fontSize: 112, color: "#fff", whiteSpace: "nowrap" }}>WHY DID THIS</div><div style={{ fontSize: 112, color: "#fff", whiteSpace: "nowrap" }}>TRAIN GO</div><div style={{ fontSize: 150, color: "#ffd23a", whiteSpace: "nowrap" }}>BOOM?</div></div>
    <FilmLook t={1} motes={5} sun={[620, 100]} streak={0.4} />
  </AbsoluteFill>
);
