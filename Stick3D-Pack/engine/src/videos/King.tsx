// "The bullet train that went boom" Short (JR West 500 Series, Eiji Nakatsu, the kingfisher). Style V1.2: filmed-looking Blender (Cycles) scenes, flat sheet characters drawn over them.
// Renders: blender-bg/kfshots.py (hook X, village, entrance ...) -> tools/king_seq.sh + king_seq_post.py -> public/kingfx/seq/<shot>/fNNNN.jpg + src/videos/king_cams.json (camera + anchors per frame, for the 2D characters).
// Captions come from public/king/words.json (1-2 words). No label tags: numbers appear only on in-world gauges/screens. The bird is not shown before "kingfisher".
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/king/words.json";
import SCRIPT from "../../public/king/script.json";
import { StickLook, InkScale, V2_INK, INK, Outfit, Pose, Mood, Grip, Cam, P3, proj } from "../style/flat2d";
import { FilmLook } from "./OreFx";
import { Svg, Who, arm, person, k, L, lin, out, inOut } from "./OreKit";
import CAMS from "./king_cams.json";

const W = words as { word: string; start: number; end: number }[];
export const KING_FRAMES = Math.round(47.0 * 30);                       // runs past the voice (46.34) so the kingfisher can be seen flying off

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
const YOUNG: Outfit = { shirt: "#9fb4c6", collar: true, sleeve: "rolled", pants: "#4b4f58", belt: "#2c2a26", shoes: "#2a2622", shoeStyle: "boot", hat: "cap", hatColor: "#3f5c7a", brows: "#2b2622" };
const ELDER: Outfit = { shirt: "#d9c9a8", collar: true, sleeve: "long", vest: "#6c4f3a", pants: "#55524a", belt: "#2c2a26", shoes: "#3a2f26", shoeStyle: "boot", hair: "slick", hairColor: "#2b2622", brows: "#2b2622" };
const VILL: Outfit[] = [FARMER, YOUNG, ELDER];
const LAB: Outfit = { shirt: "#dfe9f0", collar: true, sleeve: "long", jacket: "#f2f3ef", lapel: true, buttons: 3, buttonColor: "#bfc3c0", pants: "#3d4552", belt: "#2c2a26", shoes: "#2a2622", hair: "slick", hairColor: "#25201c", glasses: true, brows: "#25201c" };
const LAB2: Outfit = { ...LAB, hairColor: "#7a5b3a", glasses: false, brows: "#7a5b3a" };
const NAK: Outfit = { shirt: "#8fa4b8", collar: true, sleeve: "long", jacket: "#4e6b8f", lapel: true, buttons: 4, buttonColor: "#d8d2bd", pants: "#3a3f47", belt: "#2c2a26", shoes: "#2a2622", hair: "whiteSides", hairColor: "#8a8782", glasses: true, brows: "#6e6a63" };
const NAKH: Outfit = { ...NAK, hat: "cap", hatColor: "#6b7a4a" };
const DEPOT: Outfit = { shirt: "#e8e4d6", collar: true, sleeve: "long", jacket: "#2f5e8e", lapel: true, buttons: 4, buttonColor: "#c9c7bb", pants: "#2f3a4b", belt: "#2c2a26", shoes: "#2a2622", shoeStyle: "boot", hat: "hard", hatColor: "#f2f2ee", stripe: "#d8e04a", brows: "#25201c" };
const DEPOT2: Outfit = { ...DEPOT, hatColor: "#f0c93a", jacket: "#37506e" };
const Shadow: React.FC<{ p: Who }> = ({ p }) => <ellipse cx={p.x + p.h * 0.03} cy={p.y + p.h * 0.015} rx={p.h * 0.2} ry={p.h * 0.035} fill="rgba(0,0,0,.35)" style={{ filter: "blur(4px)" }} />;

/** pose from hand targets given in units of 1% of body height: x from the body centre, y up from the feet */
type P2 = [number, number];
type Sp = { l?: P2; r?: P2; look?: P2; mood?: Mood; bob?: number; lean?: number; lh?: Grip; rh?: Grip; talk?: boolean; ll?: P2; rl?: P2; el?: "down" | "up"; er?: "down" | "up" };
const REST_L: P2 = [-14, 40], REST_R: P2 = [14, 40];
const mk = (p: Who, s: Sp): Pose => {
  const u = p.h / 100, g = (v: P2): P2 => [p.x + v[0] * u, p.y - v[1] * u], l = g(s.l ?? REST_L), r = g(s.r ?? REST_R);
  return { mood: s.mood ?? "flat", look: s.look ?? [0, 0], bob: s.bob ?? 0, lean: s.lean ?? 0, la: arm(p, "l", l[0], l[1], 0, s.el ?? "down"), ra: arm(p, "r", r[0], r[1], 0, s.er ?? "down"), lh: s.lh ?? "relaxed", rh: s.rh ?? "relaxed", ll: s.ll ?? [2, 0], rl: s.rl ?? [2, 0], talk: s.talk, sweat: false };
};
const mix2 = (a: P2, b: P2, e: number): P2 => [L(a[0], b[0], e), L(a[1], b[1], e)];
const feetOf = (c: CamJ, i = 0): P3 => (Array.isArray((c.feet as P3[])[0]) ? (c.feet as P3[])[i] : (c.feet as P3));
/** a flat sheet person standing on feet point i of the shot's camera file */
const Pers: React.FC<{ shot: string; st: number; i?: number; o: Outfit; sp: (p: Who) => Pose; hm?: number; dx?: number; children?: (p: Who) => React.ReactNode }> = ({ shot, st, i = 0, o, sp, hm = 1.7, dx = 0, children }) => {
  const p = whoAt(shot, st, (c) => { const f = feetOf(c, i); return [f[0] + dx, f[1], f[2]] as P3; }, (c) => c.up as P3, hm); if (!p) return null;
  return <Svg><Shadow p={p} />{person(p, o, sp(p), `${shot}${i}`, false)}{children?.(p)}</Svg>;
};

/** villagers: calm, look at the hill; at `fl` (story time) the hands slam over the ears and the knees buckle; `calm` = relaxed and smiling (the boom is gone) */
const villagers = (shot: string, st: number, t: number, fl: number, idx: number[] = [0, 1, 2], calm = false) => idx.map((i) => {
  const e = k(t, fl + 0.04, fl + 0.2, out) * (1 - k(t, fl + 1.2, fl + 2.0, inOut)), hm = [1.7, 1.76, 1.62][i];
  return <Pers key={i} shot={shot} st={st} i={i} o={VILL[i]} hm={hm} dx={shot === "P" ? -1.6 : 0} sp={(p) => {
    const crouch = 2.2 * e, sway = Math.sin(t * 1.3 + i * 2) * 0.25 * (1 - e), both = i !== 2;
    return mk(p, { l: mix2(REST_L, [-15.8, 79 - crouch], e), r: both ? mix2(REST_R, [15.8, 79 - crouch], e) : REST_R, look: calm ? [-0.7, -0.05] : [-0.85, -0.05], mood: e > 0.5 ? "worry" : calm ? "smile" : "flat", bob: sway - crouch, lean: -3 * e, lh: e > 0.5 ? "flat" : "relaxed", rh: e > 0.5 && both ? "flat" : "relaxed", ll: [2 + 6 * e, 0], rl: [2 + 6 * e, 0] });
  }} />;
});

/* ---------- the driver's cab: gauges and the gloved hand are drawn over the render ---------- */
const DIAL1: [number, number, number] = [264, 662, 62], DIAL2: [number, number, number] = [507, 670, 45], KNOB: [number, number] = [124, 655];
const Dial: React.FC<{ c: [number, number, number]; v: number; zone?: [number, number, string] }> = ({ c: [cx, cy, r], v, zone }) => {
  const ang = (q: number) => ((135 + 270 * q) * Math.PI) / 180, P = (q: number, rr: number) => `${cx + Math.cos(ang(q)) * rr},${cy + Math.sin(ang(q)) * rr}`;
  return <g>
    <circle cx={cx} cy={cy} r={r + 5} fill="#9aa0a6" /><circle cx={cx} cy={cy} r={r} fill="#161b22" />
    {zone ? <path d={`M${P(zone[0], r * 0.86)} A${r * 0.86},${r * 0.86} 0 0 1 ${P(zone[1], r * 0.86)}`} stroke={zone[2]} strokeWidth={r * 0.09} fill="none" /> : null}
    {Array.from({ length: 21 }, (_, i) => <line key={i} x1={cx + Math.cos(ang(i / 20)) * r * (i % 5 ? 0.8 : 0.72)} y1={cy + Math.sin(ang(i / 20)) * r * (i % 5 ? 0.8 : 0.72)} x2={cx + Math.cos(ang(i / 20)) * r * 0.93} y2={cy + Math.sin(ang(i / 20)) * r * 0.93} stroke="#e8e8e0" strokeWidth={i % 5 ? 1.5 : 3} />)}
    <line x1={cx - Math.cos(ang(v)) * r * 0.16} y1={cy - Math.sin(ang(v)) * r * 0.16} x2={cx + Math.cos(ang(v)) * r * 0.82} y2={cy + Math.sin(ang(v)) * r * 0.82} stroke="#ff5a3c" strokeWidth={r * 0.07} strokeLinecap="round" />
    <circle cx={cx} cy={cy} r={r * 0.11} fill="#d8d8d0" />
  </g>;
};
const speedAt = (t: number) => t < 18.3 ? L(0.9, 0.58, k(t, 17.3, 18.2, inOut)) + 0.006 * Math.sin(t * 40) : t < 37.97 ? 0.58 : t < 39.5 ? L(0.58, 0.985, k(t, 38.05, 39.2, out)) + 0.01 * Math.sin(t * 45) : 0.985 + 0.008 * Math.sin(t * 50);
const powerAt = (t: number) => t < 39.5 ? 0.9 : L(0.9, 0.34, k(t, 40.55, 41.2, inOut)) + 0.008 * Math.sin(t * 30);
const leverAt = (t: number) => t < 18.3 ? L(0, 34, k(t, 17.3, 18.0, inOut)) : t < 39.5 ? L(34, -22, k(t, 38.05, 38.8, out)) : L(-22, -8, k(t, 40.6, 41.1, inOut));
const CabOverlay: React.FC<{ t: number }> = ({ t }) => {
  const lv = leverAt(t), hx = KNOB[0], hy = KNOB[1] + lv;
  return <Svg>
    <Dial c={DIAL1} v={speedAt(t)} zone={[0.86, 1, "#e0463a"]} /><Dial c={DIAL2} v={powerAt(t)} zone={[0.0, 0.35, "#5ac46a"]} />
    <line x1={KNOB[0] - 18} y1={KNOB[1] + 120 + lv * 0.4} x2={KNOB[0]} y2={hy + 16} stroke="#9aa0a6" strokeWidth={12} strokeLinecap="round" />
    <path d={`M${hx - 70},1300 L${hx - 30},${hy + 130} L${hx + 14},${hy + 140} L${hx + 6},1300 Z`} fill="#1d2a44" /><rect x={hx - 36} y={hy + 100} width={56} height={26} rx={8} fill="#e9e9e4" transform={`rotate(-10 ${hx} ${hy + 110})`} />
    <ellipse cx={hx} cy={hy + 40} rx={31} ry={34} fill="#f2f2ee" stroke="#3a3f47" strokeWidth={3} /><path d={`M${hx - 14},${hy + 20} v24 M${hx},${hy + 17} v28 M${hx + 14},${hy + 20} v24`} stroke="#cfcfc8" strokeWidth={2.5} />
    <rect x={hx - 36} y={hy + 62} width={62} height={34} rx={14} fill="#f2f2ee" stroke="#3a3f47" strokeWidth={3} />
  </Svg>;
};

/* ---------- shots ---------- */
type SH = React.FC<{ t: number; a: number; b: number }>;
type SQO = { s0?: number; z0?: number; z1?: number; fx?: number; fy?: number; shake?: (st: number, t: number) => number };
/** [first, last] story time of each rendered sequence (tools/king_seq_post.py: public/kingfx/seq/<n>/fNNNN.jpg, f0 = first time) */
const TT: Record<string, [number, number]> = { A: [0, 0.87], X: [0.87, 3.0], V: [2.4, 3.7], P: [3.73, 6.5], E: [6.56, 8.43], C1: [10.16, 13.04], C2: [13.04, 14.9], C3: [14.9, 16.53], K: [0, 4.7], T: [18.3, 20.9], LA: [20.89, 23.75], LB: [24.24, 25.75], LC: [25.75, 28.25], LN: [28.25, 29.95], S1: [30.08, 33.55], S2: [33.62, 34.45], S3: [34.53, 35.85], D: [35.91, 37.95], F: [43.98, 45.35], S4: [45.35, 47.0] };
const sq = (n: string, o: SQO = {}, kids?: (st: number, t: number) => React.ReactNode): SH => ({ t, a, b }) => {
  const st = (o.s0 ?? a) + (t - a);
  return <Shot n={n} still="" t0={TT[n][0]} t1={TT[n][1]} t={t} a={a} b={b} s0={o.s0} z0={o.z0} z1={o.z1} fx={o.fx} fy={o.fy} shake={o.shake ? o.shake(st, t) : 0}>{kids?.(st, t)}</Shot>;
};

// 0.87 the hook: the blast from the empty mouth; the villager on the dike slams his hands over his ears
const XH = sq("X", { z1: 1.0, shake: (st) => (st > 0.87 && st < 1.25 ? 4 * (1 - (st - 0.87) / 0.38) : 0) }, (st, t) => villagers("X", st, t, 0.87, [0]));
// 8.43 "the bang doesn't come from the train": the same blast, pushed in on the mouth (the villager is cropped out)
const XC = sq("X", { s0: 1.0, z0: 1.9, z1: 2.15, fx: 350, fy: 640 });
// 16.53 "Boom": the blast again, hard shake
const XB = sq("X", { s0: 0.87, z0: 1.0, z1: 1.1, shake: (st, t) => (t < 16.97 ? 8 * (1 - (t - 16.53) / 0.44) : 1.5) }, (st, t) => villagers("X", st, t, 16.53, [0]));
const PV = sq("P", { z1: 1.06 }, (st, t) => villagers("P", st, t, 6.16));
const Q1 = sq("P", { s0: 4.3 }, (st, t) => villagers("P", st, t, 41.7));
const Q3 = sq("P", { s0: 4.9 }, (st, t) => villagers("P", st, t, -9, [0, 1, 2], true));

// 20.89 the lab: two engineers at the bench ends watch the pipe; the ribbon flaps after each bullet (22.36 flat, 23.06 round, 23.71 cone)
const engA = (t: number, calm: boolean) => (p: Who) => { const w = [22.36, 23.06, 23.71].map((x) => k(t, x, x + 0.12, out) * (1 - k(t, x + 0.5, x + 0.9))).reduce((m, v) => Math.max(m, v), 0);
  return mk(p, calm ? { look: [0.8, -0.1], mood: "worry", l: [-6, 62], r: [10, 78], el: "up", er: "up", rh: "open", bob: Math.sin(t * 2) * 0.3 } : { look: [0.8, -0.1], mood: w > 0.5 ? "o" : "flat", lean: -2.5 * w, r: [8, 66], er: "up", rh: "fist", l: REST_L }); };
const engB = (t: number, calm: boolean) => (p: Who) => { const sc = k(t, 23.1, 23.3, out) * (1 - k(t, 23.9, 24.1));
  return mk(p, calm ? { look: [-0.8, -0.1], mood: "sad", l: mix2(REST_L, [-24, 52], 1), r: [24, 52], el: "up", er: "up", lh: "open", rh: "open" } : { look: [-0.8, -0.1], mood: sc > 0.5 ? "worry" : "flat", r: mix2(REST_R, [9, 86], sc), er: "up", rh: sc > 0.5 ? "open" : "relaxed", l: REST_L }); };
const LAB_SHOT = (s0: number | undefined, calm: boolean): SH => sq("LA", { s0, z0: 1.2, z1: 1.2, fx: 360, fy: 700 }, (st, t) => <>
  <Pers shot="LA" st={st} i={0} o={LAB} dx={0.25} sp={engA(t, calm)} /><Pers shot="LA" st={st} i={1} o={LAB2} dx={-0.25} hm={1.74} sp={engB(t, calm)} /></>);

// 28.25 Nakatsu: thinks with a hand at his chin, then his eyes go wide at "why"
const NAKA = sq("LN", {}, (st, t) => <Pers shot="LN" st={st} i={0} o={NAK} sp={(p) => { const w = k(t, 29.4, 29.6, out);
  return mk(p, { look: [-0.5, -0.05], mood: w > 0.5 ? "shock" : "flat", r: mix2([10, 66], [14, 40], w), er: "up", rh: "relaxed", l: [-18, 56], el: "down", bob: Math.sin(t * 1.6) * 0.3 }); }} />);
// 33.62 Nakatsu on the bank with binoculars (a birdwatcher), lowers them at "And"
const NAKB = sq("S2", {}, (st, t) => <Pers shot="S2" st={st} i={0} o={NAKH} sp={(p) => { const up = k(t, 33.62, 33.95, out) * (1 - k(t, 34.25, 34.5, inOut));
  return mk(p, { look: [0.6, -0.15], mood: "smile", l: mix2(REST_L, [-7, 84], up), r: mix2(REST_R, [7, 84], up), el: "up", er: "up", lh: "fist", rh: "fist" }); }}>
  {(p) => { const u = p.h / 100, up = k(t, 33.62, 33.95, out) * (1 - k(t, 34.25, 34.5, inOut)); if (up < 0.5) return null;
    return <g><rect x={p.x - 13 * u} y={p.y - 90 * u} width={11 * u} height={15 * u} rx={3 * u} fill="#1d1f23" /><rect x={p.x + 2 * u} y={p.y - 90 * u} width={11 * u} height={15 * u} rx={3 * u} fill="#1d1f23" /><rect x={p.x - 3 * u} y={p.y - 85 * u} width={6 * u} height={4 * u} fill="#33363c" /></g>; }}
</Pers>);

// 35.91 the depot: two engineers stretch a long tape along the nose of the beaked train
const DEP = sq("D", { z1: 1.12 }, (st, t) => {
  const f0 = whoAt("D", st, (c) => feetOf(c, 0)), f1 = whoAt("D", st, (c) => feetOf(c, 1)); if (!f0 || !f1) return null;
  const dir = Math.sign(f1.x - f0.x) || -1, pt = k(t, 37.55, 37.75, out) * (1 - k(t, 37.95, 38.2));
  const h0: P2 = [f0.x + dir * 24 * f0.h / 100, f0.y - 44 * f0.h / 100], h1: P2 = [f1.x - dir * 24 * f1.h / 100, f1.y - 44 * f1.h / 100];
  return <>
    <Pers shot="D" st={st} i={0} o={DEPOT} sp={(p) => mk(p, { look: [dir * 0.8, 0.05], mood: "smile", l: dir < 0 ? [-24, 44] : REST_L, r: dir > 0 ? [24, 44] : REST_R, er: "up", el: "up", rh: "fist", lh: "fist", bob: Math.sin(t * 1.5) * 0.3 })} />
    <Pers shot="D" st={st} i={1} o={DEPOT2} hm={1.74} sp={(p) => mk(p, { look: [-dir * 0.8, 0.05], mood: "flat", l: dir > 0 ? [-24, 44] : REST_L, r: dir < 0 ? [24, 44] : REST_R, er: "up", el: "up", rh: "fist", lh: "fist" })} />
    <Svg><path d={`M${h0[0]},${h0[1]} Q${(h0[0] + h1[0]) / 2},${(h0[1] + h1[1]) / 2 + 10} ${h1[0]},${h1[1]}`} stroke="#f0c020" strokeWidth={5} fill="none" /><path d={`M${h0[0]},${h0[1]} Q${(h0[0] + h1[0]) / 2},${(h0[1] + h1[1]) / 2 + 10} ${h1[0]},${h1[1]}`} stroke="#3a2f10" strokeWidth={1.5} strokeDasharray="2 14" fill="none" /></Svg>
    {pt > 0.05 ? <Pers shot="D" st={st} i={0} o={DEPOT} sp={(p) => mk(p, { look: [dir * 0.8, 0.05], mood: "grin", l: dir < 0 ? mix2([-24, 44], [-22, 70], pt) : REST_L, r: dir > 0 ? mix2([24, 44], [22, 70], pt) : REST_R, el: "up", er: "up", rh: "point", lh: "point" })} /> : null}
  </>;
});

// the driver's cab: three cuts out of one ride; speed needle falls (17.09), climbs past the old mark (37.97), the power gauge drops (39.47)
const cab = (s0: number): SH => sq("K", { s0, shake: () => 0.6 }, (st, t) => <CabOverlay t={t} />);

// [cut time, shot, film look]. Cuts sit just before the first word of each beat.
type LK = { motes?: number; streak?: number; sun?: [number, number] };
const OUT_: LK = { motes: 6, sun: [600, 110], streak: 0.3 }, IN_: LK = { motes: 3 }, DAWN: LK = { motes: 12, sun: [620, 230], streak: 0.3 };
const SHOTS: [number, SH, LK][] = [
  [0, sq("A", { z1: 1.06 }), OUT_], [0.87, XH, { motes: 8, sun: [600, 110], streak: 0.35 }], [2.4, sq("V", { z1: 1.09 }), OUT_], [3.73, PV, OUT_], [6.56, sq("E"), OUT_], [8.43, XC, OUT_],
  [10.16, sq("C1"), IN_], [13.04, sq("C2"), IN_], [14.9, sq("C3"), IN_], [16.53, XB, OUT_],
  [17.09, cab(0), IN_], [18.3, sq("T"), OUT_],
  [20.89, LAB_SHOT(undefined, false), IN_], [24.24, sq("LB"), IN_], [25.75, sq("LC"), IN_], [28.25, NAKA, IN_],
  [30.02, sq("S1", { z1: 1.14 }), DAWN], [33.59, NAKB, DAWN], [34.5, sq("S3"), DAWN],
  [35.88, DEP, OUT_], [37.97, cab(1.25), IN_], [39.47, cab(2.65), IN_],
  [41.5, Q1, OUT_], [42.05, LAB_SHOT(20.6, true), IN_], [43.36, Q3, OUT_],
  [43.96, sq("F"), OUT_], [45.35, sq("S4"), DAWN],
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
      <div style={{ fontSize: 80, color: "#fff", whiteSpace: "nowrap" }}>WHY DID THIS</div><div style={{ fontSize: 116, color: "#fff", whiteSpace: "nowrap" }}>TRAIN GO</div><div style={{ fontSize: 150, color: "#ffd23a", whiteSpace: "nowrap" }}>BOOM?</div></div>
    <FilmLook t={1} motes={5} sun={[620, 100]} streak={0.4} />
  </AbsoluteFill>
);
