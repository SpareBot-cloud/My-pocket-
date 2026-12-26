// "He refused to pack more batteries into his jet" — ram-air-turbine Short. Style V1.2: Sheet characters over Blender stills that look filmed.
// Backgrounds + cameras: blender-bg/jet*.py -> tools/jet_stills.sh -> tools/jet_assets.py (public/jetfx, jet_cams.json).
// Shots are cut by WORD INDEX in public/words.json, so re-running tools/prep_voice.py on a new recording re-times the whole video.
// The rival's spoken line (words 21-28) is captioned in yellow. In-world text is numbers only (screens).
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/words.json";
import SCRIPT from "../../public/script.json";
import { StickLook, InkScale, V2_INK, INK, Outfit, Pose, Cam, stand, proj } from "../style/flat2d";
import { FilmLook } from "./OreFx";
import { Beams, Flare } from "../style/filmfx";
import { BG, Bg, Svg, Z, Who, arm, person, talk, shake, lin, out, inOut, k, L } from "./OreKit";
import CAMS from "./jet_cams.json";

const W = words as { word: string; start: number; end: number }[];
export const JET_FRAMES = Math.ceil(W[W.length - 1].end * 30) + 12;
const T = (i: number) => W[i].start;
const RIVAL_WORDS: [number, number] = [21, 28]; // the rival speaks: yellow captions
const YELLOW = "#ffd21f";

/* ---------- captions (white; yellow while the rival speaks) ---------- */
type G = { text: string; a: number; idx: number[] };
const GROUPS: G[] = (() => {
  const g: G[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) { g.push({ text: cur.map((i) => String(SCRIPT[i]).replace(/["“”]/g, "").replace(/^\.+|[.,!?;:]+$/g, "")).join(" "), a: W[cur[0]].start, idx: cur }); cur = []; } };
  W.forEach((_, i) => { cur.push(i); if (cur.length === 2 || /[.,!?;:]["”']?$/.test(String(SCRIPT[i]))) flush(); });
  flush(); return g;
})();
export const JetCaptions: React.FC<{ t: number }> = ({ t }) => {
  const idx = GROUPS.findIndex((g, i) => t >= g.a - 0.02 && t < (GROUPS[i + 1]?.a ?? 99) - 0.02), g = GROUPS[Math.max(0, idx)];
  const yellow = g.idx.some((i) => i >= RIVAL_WORDS[0] && i <= RIVAL_WORDS[1]);
  const sc = interpolate(t - g.a, [0, 0.12], [0.75, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  return <div style={{ position: "absolute", left: 30, right: 30, top: 880, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: 88, lineHeight: 1.05, color: yellow ? YELLOW : "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", transform: `scale(${sc})`, textShadow: "0 8px 0 rgba(0,0,0,.35)" }}>{g.text}</div>;
};

/* ---------- cameras + cast ---------- */
const cam = (n: string) => (CAMS as unknown as Record<string, Cam>)[n];
const P = (n: string, x: number, y: number, hm = 1.75): Who => stand(cam(n), x, y, hm);
const HERO: Outfit = { shirt: "#dfe3e8", collar: true, sleeve: "rolled", vest: "#2f5fa8", pants: "#33415a", shoes: "#6a4a2c", shoeStyle: "boot", hair: "none", hat: "cap", hatColor: "#1f3f73" };
const RIVAL: Outfit = { shirt: "#f2f2ee", collar: true, sleeve: "long", coat: "#6b1f2a", lapel: true, buttons: 2, pants: "#2b2d36", shoes: "#17120e", shoeStyle: "leather", hair: "slick", hairColor: "#a8a8a6", mustache: "#b4b4b0", brows: "#8a8a88" };
const eng = (hat: string, coat = "#f0f2f4", pants = "#40454f"): Outfit => ({ shirt: "#8fb0d0", collar: true, sleeve: "long", coat, pants, shoes: "#2a2a2e", shoeStyle: "sneaker", hat: "hard", hatColor: hat, hair: "none" });
const ENG = [eng("#f2c230"), eng("#e8e8ea", "#e6eaf0", "#3a3f4a"), eng("#e86a2a", "#f4f4f2", "#4a4036")];
const KID: Outfit = { shirt: "#e8b030", collar: false, sleeve: "short", pants: "#3a5aa0", shoes: "#e0e0e0", shoeStyle: "sneaker", hair: "none", hat: "cap", hatColor: "#c8322a" };
const CROWD: Outfit[] = [
  { shirt: "#c8483a", sleeve: "short", pants: "#3a3f4a", shoes: "#2a2a2e", shoeStyle: "sneaker", hair: "none", hat: "beanie", hatColor: "#e8e8ea" },
  { shirt: "#e8e0c8", coat: "#3f6a4a", sleeve: "long", pants: "#2e2e36", shoes: "#3a2a1c", shoeStyle: "boot", hair: "slick", hairColor: "#2a1a10", hat: "none" },
  { shirt: "#cfe0ee", jacket: "#2f5d8a", sleeve: "long", pants: "#3a3a42", shoes: "#2a2a2e", shoeStyle: "sneaker", hair: "slick", hairColor: "#b86a24", hat: "cap", hatColor: "#c8322a" },
  { shirt: "#f0d8a0", sleeve: "short", pants: "#5a3a2a", shoes: "#2a1c12", shoeStyle: "boot", hair: "whiteSides", hairColor: "#d8d8d4", mustache: "#dcdcd8", hat: "fedora", hatColor: "#3a2c20" },
  { shirt: "#a8c8a0", coat: "#7a4a6a", sleeve: "long", pants: "#33303a", shoes: "#3a2a1c", shoeStyle: "boot", hair: "slick", hairColor: "#1a1210", hat: "beanie", hatColor: "#2f5fa8" },
];

type S = React.FC<{ t: number; a: number; b: number }>;
const sc = (p: Who, f: number): Who => ({ x: p.x, y: p.y, h: p.h * f });
const wave = (t: number, hz = 1, amp = 1) => Math.sin(t * Math.PI * 2 * hz) * amp;
const Txt: React.FC<{ x: number; y: number; s: number; c?: string; o?: number; children: React.ReactNode; anchor?: "start" | "middle" | "end" }> = ({ x, y, s, c = "#e8f4ff", o = 1, children, anchor = "middle" }) =>
  <text x={x} y={y} textAnchor={anchor} fontFamily="Arial Black, Arial" fontWeight={900} fontSize={s} fill={c} opacity={o}>{children}</text>;

/** a character seated at a cockpit seat, seen from the dash: body above the cushion, legs hidden behind it */
const sit = (camName: string, y: number, x = -0.1): Who & { cut: number } => {
  const c = cam(camName), w = proj(c, [x, y, 0.5]), top = proj(c, [x - 0.18, y, 1.58]), u = (w[1] - top[1]) / 60;
  return { x: w[0], y: w[1] + 40 * u, h: 100 * u, cut: w[1] + 6 * u };
};
const Seated: React.FC<{ p: Who & { cut: number }; o: Outfit; pose: Pose; id: string }> = ({ p, o, pose, id }) =>
  <Svg><defs><clipPath id={id}><rect x={0} y={0} width={720} height={p.cut} /></clipPath></defs><g clipPath={`url(#${id})`}>{person(p, o, pose, undefined, false)}</g></Svg>;

/* ---------- in-world screens (numbers only) ---------- */
const Screen: React.FC<{ x: number; y: number; w: number; h: number; on: number; children?: React.ReactNode; tint?: string }> = ({ x, y, w, h, on, children, tint = "#7fd4ff" }) =>
  <g><rect x={x - 8} y={y - 8} width={w + 16} height={h + 16} rx={22} fill="#15171b" stroke="#000" strokeWidth={5} />
    <rect x={x} y={y} width={w} height={h} rx={14} fill="#05070a" />
    <g opacity={on}><rect x={x} y={y} width={w} height={h} rx={14} fill={tint} opacity={0.1} /><svg x={x} y={y} width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ overflow: "hidden" }}>{children}</svg></g>
    <path d={`M${x + 10},${y + 10} L${x + w * 0.55},${y + 10} L${x + w * 0.25},${y + h - 10} L${x + 10},${y + h - 10} Z`} fill="#fff" opacity={0.05} /></g>;
const Gauges: React.FC<{ t: number; on: number; batt: number; ctrl: number; ras?: boolean }> = ({ t, on, batt, ctrl, ras }) => {
  const col = batt > 0.45 ? "#58e070" : batt > 0.2 ? "#ffc23a" : "#ff4a3a";
  return <Svg>
    <rect x={20} y={130} width={680} height={760} rx={34} fill="#1d2025" stroke="#000" strokeWidth={6} />
    <Screen x={52} y={170} w={290} h={330} on={on}>
      <Txt x={145} y={60} s={38} c="#9fb4c8">BATT</Txt><rect x={30} y={90} width={230} height={70} rx={10} fill="none" stroke="#9fb4c8" strokeWidth={6} />
      <rect x={36} y={96} width={Math.max(0, 218 * batt)} height={58} rx={6} fill={col} /><Txt x={145} y={238} s={78} c={col}>{Math.round(batt * 100)}</Txt><Txt x={145} y={290} s={36} c="#9fb4c8">%</Txt></Screen>
    <Screen x={378} y={170} w={290} h={330} on={on}>
      <clipPath id="ai"><circle cx={145} cy={165} r={118} /></clipPath><g clipPath="url(#ai)"><rect x={0} y={0} width={290} height={165 + Math.sin(t * 1.1) * 14} fill="#3a86d8" /><rect x={0} y={165 + Math.sin(t * 1.1) * 14} width={290} height={200} fill="#7a5a36" /></g>
      <circle cx={145} cy={165} r={118} fill="none" stroke="#c8d4e0" strokeWidth={7} /><path d="M65,165 H125 M165,165 H225 M145,165 v0" stroke="#ffd23a" strokeWidth={9} strokeLinecap="round" /></Screen>
    <Screen x={52} y={540} w={290} h={330} on={on} tint="#ffd27a">
      <Txt x={145} y={60} s={36} c="#c8b890">FT</Txt><Txt x={145} y={170} s={80} c="#ffe08a">41000</Txt>
      {[0, 1, 2, 3, 4].map((i) => <rect key={i} x={36 + i * 50} y={226} width={34} height={20 + i * 12} fill="#ffe08a" opacity={0.7} />)}</Screen>
    <Screen x={378} y={540} w={290} h={330} on={on} tint="#9affc8">
      <Txt x={145} y={56} s={34} c="#a8d8c0">kW</Txt>
      {[0, 1, 2, 3].map((i) => { const v = ctrl * (0.55 + 0.45 * Math.sin(t * (6 + i * 1.7) + i)); return <g key={i}><rect x={34 + i * 64} y={80} width={44} height={200} rx={8} fill="none" stroke="#a8d8c0" strokeWidth={4} /><rect x={38 + i * 64} y={276 - 192 * Math.max(0.05, v)} width={36} height={192 * Math.max(0.05, v)} rx={5} fill={ras ? "#7fd4ff" : "#ffc23a"} /></g>; })}
      <Txt x={145} y={322} s={34} c="#a8d8c0">{ras ? "6" : "9"}</Txt></Screen>
  </Svg>;
};

/* ---------- shots ---------- */
const Dust: React.FC<{ t: number; seed?: number }> = ({ t }) => <Beams t={t} x={110} y={-30} ang={-8} a={0.12} />;

const Refuse: S = ({ t, a, b }) => {
  const p = P("hangar_c", 0.55, -0.95), u = p.h / 100, sh = wave(t, 1.6, 1);
  return <Z t={t} a={a} b={b} z0={1.02} z1={1.08} fx={360} fy={820}><Bg n="hangar_c.jpg" /><Dust t={t} />
    <Svg>{person(p, HERO, { ra: arm(p, "r", p.x + 36 * u, p.y - 64 * u + sh * 4), la: arm(p, "l", p.x - 36 * u, p.y - 64 * u - sh * 4), rh: "open", lh: "open", mood: "frown", look: [sh * 0.9, 0] })}</Svg></Z>;
};
const Belly: S = ({ t, a, b }) => {
  const p = P("hangar_a", 0.3, -0.9), u = p.h / 100, tg = proj(cam("hangar_a"), [0.0, 0.0, 0.85]);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.07} fx={300} fy={700}><Bg n="hangar_a.jpg" /><Dust t={t} />
    <Svg>{person(p, HERO, { ra: arm(p, "r", tg[0] - 70, tg[1] + 20 + wave(t, 0.8, 5), 0, "up"), la: arm(p, "l", p.x - 26 * u, p.y - 48 * u), rh: "point", mood: "grin", look: [0.6, -0.6] })}</Svg></Z>;
};
const Laugh: S = ({ t, a, b }) => {
  const pr = P("hangar_c", -0.55, -0.6), ph = P("hangar_c", 0.85, -0.95), ur = pr.h / 100, uh = ph.h / 100, sp = talk(t, T(21), W[28].end, 6), lau = t < T(21);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.07} fx={360} fy={800}><Bg n="hangar_c.jpg" /><Dust t={t} />
    <Svg>{person(ph, HERO, { la: arm(ph, "l", ph.x - 14 * uh, ph.y - 40 * uh), ra: arm(ph, "r", ph.x + 14 * uh, ph.y - 40 * uh), mood: "worry", look: [-0.7, 0.5] })}
      {person(pr, RIVAL, lau ? { bob: wave(t, 5, 1.3), la: arm(pr, "l", pr.x - 30 * ur, pr.y - 60 * ur), ra: arm(pr, "r", pr.x + 32 * ur, pr.y - 48 * ur), mood: "laugh" }
        : { talk: sp, mood: "smirk", ra: arm(pr, "r", pr.x + 56 * ur, pr.y - 78 * ur + wave(t, 1.3, 6), 0, "up"), rh: "point", la: arm(pr, "l", pr.x - 14 * ur, pr.y - 44 * ur), look: [0.6, 0] })}</Svg></Z>;
};
const Nod: S = ({ t, a, b }) => {
  const ps = [P("hangar_d", -1.1, 0.3), P("hangar_d", 0.55, 0.3), P("hangar_d", -0.45, 0.85)], ph = P("hangar_d", 0.1, 1.7);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.05} fx={360} fy={800}><Bg n="hangar_d.jpg" /><Dust t={t} />
    <Svg>{person(ph, HERO, { mood: "sad", look: [0, 0.8] })}
      {ps.map((p, i) => person(p, ENG[i], { bob: Math.max(0, wave(t - i * 0.12, 1.8, 2.6)), mood: "smile", la: arm(p, "l", p.x - 12 * p.h / 100, p.y - 44 * p.h / 100), ra: arm(p, "r", p.x + 12 * p.h / 100, p.y - 44 * p.h / 100) }, i))}</Svg></Z>;
};
const Tear: S = ({ t, a, b }) => {
  const p = P("hangar_d", 0.1, 1.2), u = p.h / 100, q = k(t, a + 0.5, a + 1.2, out);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.06} fx={360} fy={820}><Bg n="hangar_d.jpg" /><Dust t={t} />
    <Svg>{person(p, HERO, { ra: arm(p, "r", p.x + (12 + q * 26) * u, p.y - 62 * u), la: arm(p, "l", p.x - (12 + q * 26) * u, p.y - 62 * u), mood: "frown", look: [0, 0.8] })}
      {[0, 1, 2, 3, 4, 5].map((i) => { const f = (t - a - 1.0 - i * 0.12), y = p.y - 60 * u + Math.max(0, f) * 220 + f * f * 0, x = p.x + (i - 2.5) * 22 * u + Math.sin(i + t * 3) * 10; return f > 0 && y < p.y + 20 ? <g key={i} transform={`translate(${x} ${y}) rotate(${i * 40 + f * 200})`}><path d={`M-${16 * u},-${11 * u} L${14 * u},-${9 * u} L${10 * u},${12 * u} L-${12 * u},${10 * u} Z`} fill="#bcd6f0" stroke={INK} strokeWidth={3} /><path d={`M-${8 * u},0 H${8 * u}`} stroke="#7aa8d8" strokeWidth={2} /></g> : null; })}</Svg></Z>;
};
const TestDay: S = ({ t, a, b }) => {
  const ph = P("ramp", -1.6, -5.0), pr = P("ramp", 1.6, -4.3);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.08} fx={360} fy={760}><Bg n="ramp.jpg" /><Flare x={560} y={110} a={0.8} />
    <Svg>{person(ph, HERO, { mood: "grin", ra: arm(ph, "r", ph.x + 22 * ph.h / 100, ph.y - 58 * ph.h / 100), look: [0.5, 0] }, "h")}{person(pr, RIVAL, { mood: "smirk", la: arm(pr, "l", pr.x - 16 * pr.h / 100, pr.y - 46 * pr.h / 100), look: [-0.5, 0] }, "r")}</Svg></Z>;
};
const Sky: React.FC<{ n: string; t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; sun?: [number, number]; children?: React.ReactNode }> = ({ n, t, a, b, z0 = 1.0, z1 = 1.08, fx = 360, fy = 640, sun, children }) =>
  <Z t={t} a={a} b={b} z0={z0} z1={z1} fx={fx} fy={fy}><Bg n={n} />{sun ? <Flare x={sun[0]} y={sun[1]} a={0.7} /> : null}{children}</Z>;

const Cockpit: React.FC<{ t: number; a: number; b: number; bgn: string; who: React.ReactNode }> = ({ t, a, b, bgn, who }) =>
  <Z t={t} a={a} b={b} z0={1.0} z1={1.06} fx={360} fy={640}><Bg n={bgn} />{who}</Z>;
const RivalCock: S = ({ t, a, b }) => {
  const c = "cock_pilot_red", pr = sit(c, 0.55), pe = sit(c, -0.55), u = pr.h / 100;
  return <Cockpit t={t} a={a} b={b} bgn={`${c}.jpg`} who={<>
    <Seated id="s1" p={pe} o={ENG[1]} pose={{ mood: "smile", look: [-0.5, 0] }} />
    <Seated id="s2" p={pr} o={RIVAL} pose={{ mood: t > T(55) ? "grin" : "smirk", la: arm(pr, "l", pr.x - 24 * u, pr.y - 22 * u), ra: arm(pr, "r", pr.x + 24 * u, pr.y - 22 * u), look: [0.3, 0.4] }} /></>} />;
};
const RivalExt: S = ({ t, a, b }) => <Sky n="rival_ext_030.jpg" t={t} a={a} b={b} z0={1.0} z1={1.07} sun={[600, 120]} />;
const RivalScreens: S = ({ t, a, b }) => {
  const f = k(t, T(65), T(70) + 0.2), flick = t < T(67) ? 1 : t < T(70) ? (Math.sin(t * 60) > -0.25 ? 1 : 0.1) * (1 - k(t, T(67), T(70))) : 0, batt = t < T(65) ? 0.5 : L(0.5, 0.0, f);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.05} fx={360} fy={560}><Bg n="cock_panel_red.jpg" style={{ filter: "blur(6px) brightness(.55)" }} /><Gauges t={t} on={t < T(70) + 0.1 ? Math.max(0, flick) : 0} batt={batt} ctrl={t < T(65) ? 1 : 1 - f} /></Z>;
};
const Lever: S = ({ t, a, b }) => {
  const c = "cock_pilot", ph = sit(c, 0.55), u = ph.h / 100, pull = k(t, T(73), T(75) + 0.4, out);
  return <Cockpit t={t} a={a} b={b} bgn={`${c}.jpg`} who={<>
    <Seated id="s3" p={ph} o={HERO} pose={{ mood: "angry", look: [-0.4, 0.5], la: arm(ph, "l", ph.x - 22 * u, ph.y - 20 * u), ra: arm(ph, "r", ph.x - 52 * u, ph.y - 34 * u + pull * 12 * u, 0, "down"), rh: "fist" }} />
    <Svg><g transform={`translate(${ph.x - 72 * u} ${ph.y - 20 * u}) rotate(${-24 + pull * 40})`}><rect x={-6} y={-70} width={12} height={74} rx={6} fill="#cfd3d8" stroke={INK} strokeWidth={3} /><circle cy={-78} r={16} fill="#d8362a" stroke={INK} strokeWidth={4} /></g></Svg></>} />;
};
const Whirr: S = ({ t, a, b }) => <Sky n="belly_050.jpg" t={t} a={a} b={b} z0={1.0} z1={1.1} fx={300} fy={420} sun={[640, 90]} />;
const Wake: S = ({ t, a, b }) => {
  const on = k(t, T(79) - 0.4, T(79) + 0.1), boot = 0.5 + 0.5 * Math.sin(t * 50) * (1 - on);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.05} fx={360} fy={560}><Bg n="cock_panel.jpg" style={{ filter: "blur(6px) brightness(.55)" }} /><Gauges t={t} on={t < T(78) ? 0 : (on > 0.99 ? 1 : boot)} batt={0.62} ctrl={1} ras /></Z>;
};
/** the bike, side-on, facing right and tilted to the road; the rider holds a spinning pinwheel */
const Bike: S = ({ t, a, b }) => {
  const g = P("hill", 0.2, 0.0, 1), s = g.h, tilt = 7.4, roll = (t - a) * 7.5, cx = g.x - 40 + (t - a) * 6, cy = g.y + 10; // metres -> px via s
  const R = 0.34 * s, hubL: [number, number] = [-0.55 * s, -R], hubR: [number, number] = [0.55 * s, -R], seat: [number, number] = [-0.2 * s, -0.92 * s], bar: [number, number] = [0.42 * s, -0.98 * s];
  const kid: Who = { x: seat[0], y: seat[1] + 0.58 * s * 0.4 + 0.2 * s, h: 1.25 * s };
  const u = kid.h / 100, spin = t * 700, arms = arm({ x: kid.x, y: kid.y, h: kid.h }, "l", bar[0], bar[1]);
  const wheel = (c: [number, number]) => <g transform={`translate(${c[0]} ${c[1]})`}><circle r={R} fill="none" stroke={INK} strokeWidth={9} /><circle r={R} fill="none" stroke="#2a2d33" strokeWidth={5} />
    <g transform={`rotate(${roll * 57.3})`}>{[0, 1, 2, 3, 4, 5].map((i) => <line key={i} x1={0} y1={0} x2={R * Math.cos(i * 1.047)} y2={R * Math.sin(i * 1.047)} stroke="#c8ccd2" strokeWidth={1.6} />)}</g><circle r={5} fill="#c8ccd2" /></g>;
  const tip: [number, number] = [bar[0] + 0.5 * s, bar[1] - 0.52 * s];
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.06} fx={360} fy={820}><Bg n="hill.jpg" />
    <Svg><g transform={`translate(${cx} ${cy}) rotate(${tilt}) scale(1.28)`}>
      <ellipse cx={0} cy={4} rx={0.9 * s} ry={0.06 * s} fill="rgba(10,14,20,.4)" style={{ filter: "blur(6px)" }} />
      {wheel(hubL)}{wheel(hubR)}
      <path d={`M${hubL[0]},${hubL[1]} L${seat[0]},${seat[1]} L${bar[0] - 0.06 * s},${bar[1] + 0.04 * s} L${hubR[0]},${hubR[1]} M${hubL[0]},${hubL[1]} L${0.05 * s},${-0.42 * s} L${seat[0]},${seat[1]} M${0.05 * s},${-0.42 * s} L${bar[0] - 0.06 * s},${bar[1] + 0.04 * s}`} stroke={INK} strokeWidth={13} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <path d={`M${hubL[0]},${hubL[1]} L${seat[0]},${seat[1]} L${bar[0] - 0.06 * s},${bar[1] + 0.04 * s} L${hubR[0]},${hubR[1]} M${hubL[0]},${hubL[1]} L${0.05 * s},${-0.42 * s} L${seat[0]},${seat[1]} M${0.05 * s},${-0.42 * s} L${bar[0] - 0.06 * s},${bar[1] + 0.04 * s}`} stroke="#c8322a" strokeWidth={7} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <rect x={seat[0] - 0.12 * s} y={seat[1] - 0.05 * s} width={0.26 * s} height={0.06 * s} rx={8} fill="#1c1c20" /><path d={`M${bar[0] - 0.02 * s},${bar[1]} h${0.16 * s}`} stroke={INK} strokeWidth={9} strokeLinecap="round" />
      {person(kid, KID, { ll: [-62, 14], rl: [-24, 40], la: arms, ra: arm(kid, "r", tip[0] - 0.12 * s, tip[1] + 0.5 * s), rh: "fist", lh: "fist", mood: "laugh", look: [0.5, -0.3], bob: 0 }, "k", false)}
      <g transform={`translate(${tip[0]} ${tip[1] + 0.0 * s})`}><line x1={0} y1={0} x2={-0.1 * s} y2={0.5 * s} stroke="#8a6a40" strokeWidth={6} strokeLinecap="round" />
        <g transform={`rotate(${spin})`}>{[0, 1, 2, 3].map((i) => <path key={i} transform={`rotate(${i * 90})`} d={`M0,0 L${0.3 * s},${-0.05 * s} L${0.3 * s},${-0.3 * s} Z`} fill={["#e83a3a", "#ffd23a", "#3a8ae8", "#4acb6a"][i]} stroke={INK} strokeWidth={3} />)}<circle r={7} fill="#fff" stroke={INK} strokeWidth={3} /></g></g>
      <g opacity={0.8}>{Array.from({ length: 5 }, (_, i) => <line key={i} x1={-0.9 * s - i * 0.1 * s} y1={-0.2 * s * (i + 1) / 3} x2={-1.5 * s - i * 0.14 * s} y2={-0.2 * s * (i + 1) / 3} stroke="#fff" strokeWidth={4} strokeLinecap="round" opacity={0.5} />)}</g>
    </g></Svg></Z>;
};
const Glide: S = ({ t, a, b }) => <Sky n="glide_040.jpg" t={t} a={a} b={b} z0={1.0} z1={1.07} sun={[620, 100]} />;
const Landing: S = ({ t, a, b }) => {
  const ph = P("ramp_b", 0.7, 1.3), pr = P("ramp_b", -0.8, 2.6), qq = sc(ph, 1), sp1 = talk(t, T(118), W[120].end, 6), sp2 = talk(t, T(121), W[123].end, 6);
  void qq;
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.06} fx={360} fy={800}><Bg n="ramp_b.jpg" /><Flare x={600} y={90} a={0.6} />
    <Svg>{person(pr, RIVAL, { mood: "worry", sweat: true, look: [-0.6, 0.3], la: arm(pr, "l", pr.x - 12 * pr.h / 100, pr.y - 42 * pr.h / 100), ra: arm(pr, "r", pr.x + 12 * pr.h / 100, pr.y - 42 * pr.h / 100) }, "r")}
      {person(ph, HERO, { mood: "smile", talk: sp1 || sp2, look: [0.6, 0], ra: arm(ph, "r", ph.x + 44 * ph.h / 100, ph.y - 60 * ph.h / 100 + wave(t, 1.2, 5)), rh: "open", la: arm(ph, "l", ph.x - 14 * ph.h / 100, ph.y - 42 * ph.h / 100) }, "h")}</Svg></Z>;
};
const AirBelly: S = ({ t, a, b }) => <Sky n="air_belly_040.jpg" t={t} a={a} b={b} z0={1.0} z1={1.08} fx={300} fy={500} sun={[600, 100]} />;
const AirGlide: S = ({ t, a, b }) => <Sky n="air_glide_020.jpg" t={t} a={a} b={b} z0={1.0} z1={1.08} sun={[560, 50]} />;
const AirLanded: S = ({ t, a, b }) => {
  const ps = [P("ramp_air", -1.7, -1.2), P("ramp_air", -0.4, -1.8), P("ramp_air", 0.9, -1.0), P("ramp_air", 2.0, -1.9), P("ramp_air", 3.1, -1.1)];
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.08} fx={360} fy={820}><Bg n="ramp_air.jpg" /><Flare x={610} y={80} a={0.6} />
    <Svg>{ps.map((p, i) => { const u = p.h / 100, up = 0.5 + 0.5 * Math.sin(t * 6 + i * 1.9); return person(p, CROWD[i], { mood: "laugh", bob: Math.max(0, up) * 2, la: arm(p, "l", p.x - 22 * u, p.y - 102 * u + up * 8 * u, 0, "down"), ra: arm(p, "r", p.x + 22 * u, p.y - 104 * u - up * 8 * u, 0, "down"), lh: "open", rh: "open" }, i); })}</Svg></Z>;
};

/* ---------- the edit ---------- */
// [first word of the shot, shot, film look]
type LK = { motes?: number; streak?: number };
const SUN: LK = { motes: 22, streak: 0 }, IN: LK = { motes: 26, streak: 0 };
const SHOTS: [number, S, LK][] = [
  [0, Refuse, IN], [9, Belly, IN], [18, Laugh, IN], [29, Nod, IN], [32, Tear, IN], [38, TestDay, SUN], [40, ({ t, a, b }) => <Sky n="climb_005.jpg" t={t} a={a} b={b} sun={[620, 80]} />, SUN],
  [50, RivalCock, IN], [57, RivalExt, SUN], [65, RivalScreens, IN], [71, Lever, IN], [76, Whirr, SUN], [77, Wake, IN], [81, Bike, SUN],
  [97, Glide, SUN], [111, Landing, SUN], [124, AirBelly, SUN], [130, AirGlide, SUN], [143, AirBelly, SUN], [149, AirLanded, SUN],
];
export const JET_CUTS = SHOTS.map(([i]) => (i ? T(i) - 0.04 : 0)).concat(JET_FRAMES / 30);

export const JetWindmill: React.FC<{ noCaps?: boolean; at?: number; bg?: string }> = ({ noCaps, at, bg = "jetfx" }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, JET_CUTS.findIndex((c, j) => t >= c && t < JET_CUTS[j + 1])), idx = Math.min(i, SHOTS.length - 1), [, Sc, look] = SHOTS[idx];
  const punch = idx ? 1 - k(t, JET_CUTS[idx], JET_CUTS[idx] + 0.2) : 0;
  return (
    <BG.Provider value={bg}><StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("voice.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, filter: "contrast(1.05) saturate(1.02)", ["--rim" as string]: "rgba(255,214,150,.8)" }}><Sc t={t} a={JET_CUTS[idx]} b={JET_CUTS[idx + 1]} /></AbsoluteFill>
        <FilmLook t={t} {...(look ?? {})} />
        {noCaps ? null : <JetCaptions t={t} />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider></BG.Provider>
  );
};
void shake; void lin; void inOut;
