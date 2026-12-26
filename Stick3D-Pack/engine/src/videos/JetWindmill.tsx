// "He refused to pack more batteries into his jet" — ram-air-turbine Short. Style V1.2: Sheet characters over Blender stills that look filmed.
// Backgrounds + cameras: blender-bg/jet*.py -> tools/jet_stills.sh -> tools/jet_assets.py (public/jetfx, jet_cams.json).
// Shots are cut by WORD INDEX in public/words.json, so re-running tools/prep_voice.py on a new recording re-times the whole video.
// Curiosity loop: a hole with a "?" in the blueprint opens at 0:05, the windmill is only seen at "Whirr", the piece clicks in at "turbine".
// The rival's spoken line (words 21-28) is captioned in yellow. In-world text is numbers only (screens).
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, interpolate } from "remotion";
import words from "../../public/words.json";
import SCRIPT from "../../public/script.json";
import { StickLook, InkScale, V2_INK, INK, Outfit, Pose, Cam, stand, proj } from "../style/flat2d";
import { FilmLook } from "./OreFx";
import { Beams, Flare } from "../style/filmfx";
import { BG, Bg, Svg, Z, Who, arm, person, talk, shake, lin, out, inOut, k, L } from "./OreKit";
import { BlueprintArt, HOLE, PIECE } from "./JetBlueprint";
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
const Seated: React.FC<{ p: Who & { cut: number }; o: Outfit; pose: Pose; id: string; belt: string }> = ({ p, o, pose, id, belt }) => {
  const u = p.h / 100, by = p.cut - 9 * u;
  return <Svg><defs><clipPath id={id}><rect x={0} y={0} width={720} height={p.cut - 7 * u} /></clipPath></defs>
    <ellipse cx={p.x} cy={p.cut - 2 * u} rx={17 * u} ry={3.4 * u} fill="rgba(0,0,0,.45)" style={{ filter: "blur(5px)" }} />
    {/* thighs and knees coming towards the camera over the cushion */}
    {[-1, 1].map((d) => [INK, o.pants, "rgba(255,255,255,.1)"].map((c, i) => <path key={`${d}${i}`} d={i === 2 ? `M${p.x + d * 6.4 * u - 2.6 * u},${p.cut + 3.4 * u} q${2.6 * u},${-2.6 * u} ${5.2 * u},0` : `M${p.x + d * 4.6 * u},${p.cut - 9 * u} L${p.x + d * 6.4 * u},${p.cut + 5 * u}`} stroke={c} strokeWidth={(i === 0 ? 12.6 : i === 1 ? 10.6 : 1.6) * u} strokeLinecap="round" fill="none" />))}
    <g clipPath={`url(#${id})`}>{person(p, o, pose, undefined, false)}</g>
    {[INK, belt].map((c, i) => <path key={i} d={`M${p.x - 5.6 * u},${p.y - 70 * u} L${p.x},${by} L${p.x + 5.6 * u},${p.y - 70 * u}`} fill="none" stroke={c} strokeWidth={(i ? 2.1 : 3.4) * u} strokeLinejoin="round" />)}
    <rect x={p.x - 2.8 * u} y={by - 2.6 * u} width={5.6 * u} height={5.2 * u} rx={1.2 * u} fill="#c9ced4" stroke={INK} strokeWidth={0.7 * u} /></Svg>;
};

/* ---------- in-world screens (units + numbers only), drawn on the four black glass screens of the Blender dashboard ---------- */
const SCR: [number, number][] = [[52, 336], [378, 336], [52, 606], [378, 606]];
const Glass: React.FC<{ i: number; on: number; tint?: string; children: React.ReactNode }> = ({ i, on, tint = "#7fd4ff", children }) => <g opacity={on} style={{ filter: `drop-shadow(0 0 14px ${tint}88)` }}>
  <svg x={SCR[i][0]} y={SCR[i][1]} width={290} height={238} viewBox="0 0 290 238"><rect x={3} y={3} width={284} height={232} rx={22} fill="#04080d" /><rect x={3} y={3} width={284} height={232} rx={22} fill={tint} opacity={0.1} />{children}
    <path d="M20,14 H150 L74,224 H20 Z" fill="#fff" opacity={0.05} /></svg></g>;
const Horizon: React.FC<{ t: number; i: number; on: number }> = ({ t, i, on }) => { const r = Math.sin(t * 0.9) * 5, y = 119 + Math.sin(t * 1.1) * 12; return <Glass i={i} on={on}><clipPath id="ai"><circle cx={145} cy={119} r={102} /></clipPath>
  <g clipPath="url(#ai)" transform={`rotate(${r} 145 119)`}><rect x={-60} y={-60} width={410} height={y + 60} fill="#3a8ae0" /><rect x={-60} y={y} width={410} height={260} fill="#7a5a36" /><path d={`M-60,${y} H350`} stroke="#fff" strokeWidth={5} />{[-40, 40].map((d) => <path key={d} d={`M110,${y + d} H180`} stroke="#fff" strokeWidth={3} opacity={0.7} />)}</g>
  <circle cx={145} cy={119} r={102} fill="none" stroke="#c8d4e0" strokeWidth={6} /><path d="M62,119 H120 L132,132 M228,119 H170 L158,132" stroke="#ffd23a" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" fill="none" /></Glass>; };
const Alt: React.FC<{ i: number; on: number; v?: number }> = ({ i, on, v = 41000 }) => <Glass i={i} on={on} tint="#ffd27a"><Txt x={145} y={54} s={34} c="#c8b890">FT</Txt><Txt x={145} y={142} s={78} c="#ffe08a">{v}</Txt>{[0, 1, 2, 3, 4].map((q) => <rect key={q} x={36 + q * 46} y={214 - 14 - q * 9} width={32} height={14 + q * 9} rx={4} fill="#ffe08a" opacity={0.75} />)}</Glass>;
const Gauges: React.FC<{ t: number; on: number; batt: number; ctrl: number; ras?: boolean }> = ({ t, on, batt, ctrl, ras }) => {
  const col = ras ? "#7fd4ff" : batt > 0.45 ? "#58e070" : batt > 0.2 ? "#ffc23a" : "#ff4a3a";
  return <Svg>
    <Glass i={0} on={on} tint={col}>{ras
      ? <g><g transform={`translate(145 104)`}><circle r={80} fill="none" stroke="#7fd4ff" strokeWidth={5} strokeDasharray="8 10" opacity={0.6} /><g transform={`rotate(${t * 900})`}>{[0, 180].map((r) => <path key={r} transform={`rotate(${r})`} d="M-7,-14 C-24,-44 -20,-70 -4,-78 C14,-70 16,-44 7,-14 Z" fill="#ff9a3a" stroke="#fff" strokeWidth={4} />)}</g><circle r={17} fill="#fff" /></g><Txt x={145} y={226} s={34} c="#7fd4ff">6 kW</Txt></g>
      : <g><Txt x={145} y={50} s={34} c="#9fb4c8">BATT</Txt><rect x={34} y={66} width={212} height={62} rx={10} fill="none" stroke="#9fb4c8" strokeWidth={6} /><rect x={249} y={84} width={12} height={26} rx={4} fill="#9fb4c8" /><rect x={41} y={73} width={Math.max(0, 198 * batt)} height={48} rx={5} fill={col} /><Txt x={145} y={210} s={74} c={col}>{Math.round(batt * 100)}%</Txt></g>}</Glass>
    <Horizon t={t} i={1} on={on} /><Alt i={2} on={on} />
    <Glass i={3} on={on} tint="#9affc8">{[0, 1, 2, 3].map((q) => { const v = Math.max(0.05, ctrl * (0.6 + 0.4 * Math.sin(t * (5 + q * 1.3) + q))); return <g key={q}><rect x={28 + q * 62} y={24} width={46} height={190} rx={9} fill="none" stroke="#a8d8c0" strokeWidth={4} /><rect x={33 + q * 62} y={209 - 180 * v} width={36} height={180 * v} rx={5} fill={ras ? "#7fd4ff" : "#ffc23a"} /></g>; })}</Glass>
  </Svg>;
};
/** airliner dashboard: the fuel needle falls to zero, high above the clouds */
const Fuel: React.FC<{ t: number; f: number }> = ({ t, f }) => { const red = f < 0.12 && Math.sin(t * 14) > -0.3, c = f < 0.12 ? "#ff4a3a" : "#ffc23a", an = -110 + 220 * f;
  const dial = (i: number) => <Glass i={i} on={1} tint={c}><path d="M58,186 A104,104 0 1 1 232,186" fill="none" stroke="#5a6570" strokeWidth={15} strokeLinecap="round" /><path d="M58,186 A104,104 0 0 1 42,104" fill="none" stroke="#ff4a3a" strokeWidth={15} strokeLinecap="round" />
    <g transform={`translate(145 124) rotate(${an})`}><path d="M-6,12 L0,-82 L6,12 Z" fill="#fff" /></g><circle cx={145} cy={124} r={13} fill="#fff" /><Txt x={145} y={214} s={58} c={c} o={red || f >= 0.12 ? 1 : 0.25}>{Math.round(f * 100)}</Txt></Glass>;
  return <Svg>{dial(0)}<Horizon t={t} i={1} on={1} /><Alt i={2} on={1} />
    <Glass i={3} on={1} tint={c}><g transform="translate(145 116)" opacity={red ? 1 : 0.35}><path d="M0,-86 L92,74 H-92 Z" fill="none" stroke="#ff4a3a" strokeWidth={16} strokeLinejoin="round" /><path d="M0,-28 V24" stroke="#ff4a3a" strokeWidth={18} strokeLinecap="round" /><circle cy={50} r={10} fill="#ff4a3a" /></g></Glass></Svg>; };

/* ---------- shots ---------- */
const Dust: React.FC<{ t: number; seed?: number }> = ({ t }) => <Beams t={t} x={110} y={-30} ang={-8} a={0.12} />;

/** soft mirror image on the polished hangar floor */
const Mirror: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => <><defs><linearGradient id="mfade" gradientUnits="userSpaceOnUse" x1={0} x2={0} y1={y} y2={y + 300}><stop offset="0" stopColor="#fff" /><stop offset="1" stopColor="#000" /></linearGradient><mask id="mmask" maskUnits="userSpaceOnUse" x={0} y={0} width={720} height={1280}><rect x={0} y={y} width={720} height={300} fill="url(#mfade)" /></mask></defs>
  <g mask="url(#mmask)"><g transform={`translate(0 ${2 * y}) scale(1 -1)`} opacity={0.24} style={{ filter: "blur(3.5px)" }}>{children}</g></g></>;
/** thin lines of air rushing past (the jet flies to the right) */
const Air: React.FC<{ t: number; ang: number; n?: number; a?: number }> = ({ t, ang, n = 9, a = 0.5 }) => <Svg><g transform={`rotate(${ang} 360 640)`} stroke="#fff" strokeLinecap="round">{Array.from({ length: n }, (_, i) => { const u = (t * (1.5 + (i % 3) * 0.35) + i * 0.381) % 1, y = 250 + ((i * 197) % 760), l = 120 + (i % 4) * 50; return <path key={i} d={`M${1000 - u * 1500},${y} h${l}`} strokeWidth={2.5 + (i % 3)} opacity={a * Math.sin(u * Math.PI)} />; })}</g></Svg>;
/** a battery pack in someone's hands */
const Pack: React.FC<{ x: number; y: number; w: number }> = ({ x, y, w }) => <g transform={`translate(${x} ${y}) scale(${w / 100})`} strokeLinejoin="round">
  <rect x={-50} y={-30} width={100} height={60} rx={8} fill="#24272c" stroke={INK} strokeWidth={5} /><rect x={-50} y={-30} width={100} height={16} rx={7} fill="#3a3f47" stroke={INK} strokeWidth={4} />
  <path d="M-34,-32 v-9 h16 v9 M18,-32 v-9 h16 v9" fill="#e8762a" stroke={INK} strokeWidth={4} /><path d="M6,-10 L-14,10 H0 L-6,26 L16,4 H2 Z" fill="#ffd23a" stroke={INK} strokeWidth={3} /></g>;
const Refuse: S = ({ t, a, b }) => {
  const c = "hangar_c", p = P(c, 0.5, -0.95), e = P(c, -0.62, -0.75), u = p.h / 100, v = e.h / 100, sh = wave(t, 1.7), off = k(t, a, a + 0.5, out), lean = Math.sin(t * 5) * 1.5;
  const bx = e.x + (12 + 7 * off) * v, by = e.y - (54 + 0.6 * lean) * v;
  return <Z t={t} a={a} b={b} z0={1.02} z1={1.09} fx={360} fy={760}><Bg n="hangar_c.jpg" /><Dust t={t} />
    <Svg>{[1, 0].map((m) => { const all = <>{person(e, ENG[0], { mood: t > 1.2 ? "worry" : "smile", look: [0.8, 0], la: arm(e, "l", bx - 13 * v, by + 2 * v), ra: arm(e, "r", bx + 13 * v, by + 2 * v) }, "e")}<Pack x={bx} y={by} w={30 * v} />
      {person(p, HERO, { la: arm(p, "l", p.x - (24 + 2 * sh) * u, p.y - 66 * u, 0, "down"), ra: arm(p, "r", p.x + 13 * u, p.y - 42 * u), lh: "open", mood: "frown", look: [-0.75 + sh * 0.5, 0.1] }, "h")}</>; return m ? <Mirror key={m} y={(p.y + e.y) / 2 + 4}>{all}</Mirror> : <g key={m}>{all}</g>; })}</Svg></Z>;
};
/** something wrapped in cloth: only one orange tip peeks out */
const Bundle: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => <g transform={`translate(${x} ${y}) scale(${s})`} strokeLinejoin="round" strokeLinecap="round">
  <path d="M52,-20 L86,-40 L92,-26 L60,-4 Z" fill="#f07a1a" stroke={INK} strokeWidth={5} />
  <path d="M-72,8 C-80,-22 -46,-40 -18,-34 C6,-48 52,-44 66,-18 C82,2 66,32 36,30 C10,42 -30,40 -48,30 C-62,30 -70,22 -72,8 Z" fill="#cbb894" stroke={INK} strokeWidth={6} />
  <path d="M-60,18 C-30,34 20,34 58,16" stroke="#9c8a68" strokeWidth={7} fill="none" /><path d="M-22,-34 C-14,-10 -16,20 -26,36 M26,-42 C36,-16 34,14 24,32" stroke="#6b4a2a" strokeWidth={7} fill="none" /><path d="M-6,-22 q10,10 4,22 M-46,-14 q8,8 4,20" stroke="#9c8a68" strokeWidth={4} fill="none" /></g>;
const Hide: S = ({ t, a, b }) => {
  const c = "hangar_a", up = k(t, T(12), T(14) + 0.42, inOut), shut = k(t, T(15) - 0.05, T(17) + 0.1, inOut), d = Math.round(shut * 8), shh = k(t, T(17) - 0.1, T(17) + 0.2, out);
  const p0 = P(c, -0.52, -1.95), u = p0.h / 100, p = { ...p0, y: p0.y + 20.5 * u }, door = proj(cam(c), [0, -0.36, 0.46]);
  const bx = L(p.x + 44 * u, door[0] - 20, up), by = L(p0.y - 13 * u, door[1] - 0.36 * 46 * u, up), free = up >= 1;
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.14} fx={270} fy={760}><Bg n={`hangar_a_d0${d}.jpg`} /><Dust t={t} />
    <Svg><defs><clipPath id="under"><rect x={0} y={door[1]} width={720} height={700} /></clipPath></defs><ellipse cx={p.x} cy={p0.y} rx={34 * u} ry={5 * u} fill="rgba(0,0,0,.4)" style={{ filter: "blur(7px)" }} />
      <g clipPath="url(#under)"><Bundle x={bx} y={by} s={u * 0.36} /></g>
      {person(p, HERO, { ll: [4, 84], rl: [86, 2], la: shh > 0 ? arm(p, "l", p.x - 13 * u, p.y - 44 * u) : arm(p, "l", bx - 20 * u, by + 9 * u), ra: shh > 0 ? arm(p, "r", L(bx, p.x + 5 * u, shh), L(by + 10 * u, p.y - 67.5 * u, shh), 0, "down") : arm(p, "r", free ? p.x + 30 * u : bx - 6 * u, free ? door[1] + 14 * u : by + 11 * u), rh: shh > 0.4 ? "point" : "open", mood: shh > 0 ? "smirk" : "smile", look: shh > 0 ? [0, 0] : [0.8, -0.3] }, "h", false)}</Svg></Z>;
};
const Laugh: S = ({ t, a, b }) => {
  const c = "hangar_e", pr = P(c, 0.42, -0.85), ph = P(c, 1.12, -0.55), ur = pr.h / 100, uh = ph.h / 100, sp = talk(t, T(21), W[28].end, 6), lau = t < T(21), q = proj(cam(c), [-0.5, 0.55, 1.48]), pul = 0.5 + 0.5 * Math.sin(t * 7);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.1} fx={300} fy={640}><Bg n="hangar_e.jpg" /><Dust t={t} />
    <Svg><circle cx={q[0]} cy={q[1]} r={46 + pul * 8} fill="none" stroke="#ffd23a" strokeWidth={5} opacity={lau ? 0 : 0.35 + 0.5 * pul} style={{ filter: "drop-shadow(0 0 10px #ffd23a)" }} />
      {[1, 0].map((m) => { const all = <>{person(ph, HERO, { la: arm(ph, "l", ph.x - 12 * uh, ph.y - 42 * uh), ra: arm(ph, "r", ph.x + 12 * uh, ph.y - 42 * uh), mood: lau ? "worry" : "smirk", look: [-0.7, 0.2] }, "h")}
      {person(pr, RIVAL, lau ? { bob: wave(t, 5, 1.3), la: arm(pr, "l", pr.x - 11 * ur, pr.y - 52 * ur + wave(t, 5, 3)), ra: arm(pr, "r", pr.x + 12 * ur, pr.y - 46 * ur), mood: "laugh" }
        : { talk: sp, mood: "smirk", la: arm(pr, "l", pr.x - 30 * ur, pr.y - 74 * ur + wave(t, 1.3, 5), 0, "down"), lh: "point", ra: arm(pr, "r", pr.x + 13 * ur, pr.y - 43 * ur), look: [-0.6, 0] }, "r")}</>; return m ? <Mirror key={m} y={(pr.y + ph.y) / 2 + 4}>{all}</Mirror> : <g key={m}>{all}</g>; })}</Svg></Z>;
};
const Nod: S = ({ t, a, b }) => {
  const c = "hangar_d", ps = [P(c, -0.78, 0.35), P(c, 0.5, 0.35), P(c, -0.16, 0.75)], ph = P(c, 1.22, 0.95);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.06} fx={360} fy={700}><Bg n="hangar_d.jpg" /><Dust t={t} />
    <Svg>{person(ph, HERO, { mood: "sad", look: [-0.6, 0.6] }, "h")}
      {[2, 0, 1].map((i) => { const p = ps[i], v = p.h / 100; return person(p, ENG[i], { bob: Math.max(0, wave(t - i * 0.12, 1.8, 2.6)), mood: "smile", la: arm(p, "l", p.x - 12 * v, p.y - 44 * v), ra: arm(p, "r", p.x + 12 * v, p.y - 44 * v) }, i); })}</Svg></Z>;
};
/** the blueprint torn down the middle; the half with the hole stays readable */
const Torn: React.FC<{ x: number; y: number; w: number; q: number }> = ({ x, y, w, q }) => { const h = w * 0.625, edge = "720,0 700,120 742,240 706,390 748,520 712,660 744,800 708,900 726,1000";
  return <>{[0, 1].map((i) => <g key={i} transform={`translate(${x + (i ? 1 : -1) * q * w * 0.17} ${y + q * w * 0.05}) rotate(${(i ? 1 : -1) * q * 13})`}><svg x={-w / 2} y={-h / 2} width={w} height={h} viewBox="0 0 1600 1000" style={{ overflow: "visible" }}>
    <clipPath id={`torn${i}`}><polygon points={i ? `${edge} 1600,1000 1600,0` : `0,0 ${edge} 0,1000`} /></clipPath><g clipPath={`url(#torn${i})`}><BlueprintArt /></g>
    <polyline points={edge} fill="none" stroke="#fff" strokeWidth={14} opacity={q > 0 ? 1 : 0} /><path d={i ? "M720,0 H1600 V1000 H726" : "M720,0 H0 V1000 H726"} fill="none" stroke={INK} strokeWidth={16} /></svg></g>)}</>; };
const Tear: S = ({ t, a, b }) => {
  const p = P("hangar_d", 0.05, 0.25), u = p.h / 100, q = k(t, T(33) - 0.02, T(34) + 0.35, out), w = 58 * u, y = p.y - 50 * u, jit = q > 0 && q < 1 ? Math.sin(t * 60) * 2 : 0;
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.1} fx={380} fy={680}><Bg n="hangar_d.jpg" /><Dust t={t} />
    <Svg><Mirror y={p.y + 3}>{person(p, HERO, { mood: q > 0 ? "sad" : "frown", look: [0.2, 0.8], la: arm(p, "l", p.x - (24 + q * 7) * u, y + 2 * u + jit), ra: arm(p, "r", p.x + (24 + q * 7) * u, y + 2 * u - jit) }, "h")}<Torn x={p.x} y={y} w={w} q={q} /></Mirror>{person(p, HERO, { mood: q > 0 ? "sad" : "frown", look: [0.2, 0.8], la: arm(p, "l", p.x - (24 + q * 7) * u, y + 2 * u + jit), ra: arm(p, "r", p.x + (24 + q * 7) * u, y + 2 * u - jit) }, "h")}<Torn x={p.x} y={y + jit} w={w} q={q} />
      {[-1, 1].map((d) => <g key={d} transform={`translate(${p.x + d * (28 + q * 9) * u} ${y + (1 + q * 8) * u}) rotate(${d * (8 + q * 12)})`}>{[0, 1, 2].map((i) => <rect key={i} x={-4.6 * u} y={(-4 + i * 2.9) * u} width={8 * u} height={2.7 * u} rx={1.3 * u} fill="#3b3b40" stroke={INK} strokeWidth={0.6 * u} />)}</g>)}
      {[0, 1, 2, 3, 4, 5, 6].map((i) => { const f = t - T(34) - i * 0.07; return f > 0 && f < 1.3 ? <path key={i} transform={`translate(${p.x + (i - 3) * 9 * u + Math.sin(i * 2 + t * 4) * 9} ${y + f * f * 160 + f * 60}) rotate(${i * 40 + f * 260})`} d={`M-${3 * u},-${2 * u} L${2.4 * u},-${2.6 * u} L${3 * u},${1.6 * u} L-${1.6 * u},${2.6 * u} Z`} fill="#2a5fae" stroke="#fff" strokeWidth={2} /> : null; })}</Svg></Z>;
};
const TestDay: S = ({ t, a, b }) => {
  const c = "ramp", ph = P(c, -2.35, -13.0), pr = P(c, -0.05, -13.0), u = ph.h / 100, v = pr.h / 100;
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.08} fx={360} fy={700}><Bg n="ramp.jpg" /><Flare x={600} y={120} a={0.5} />
    <Svg>{person(ph, HERO, { mood: "grin", ra: arm(ph, "r", ph.x + 24 * u, ph.y - 70 * u, 0, "down"), rh: "point", la: arm(ph, "l", ph.x - 12 * u, ph.y - 43 * u), look: [0.6, 0] }, "h")}{person(pr, RIVAL, { mood: "smirk", la: arm(pr, "l", pr.x + 6 * v, pr.y - 55 * v), ra: arm(pr, "r", pr.x - 6 * v, pr.y - 53 * v), look: [-0.6, 0] }, "r")}</Svg></Z>;
};
const SeqOn = React.createContext(true);
/** a rendered sky sequence (public/jetseq/<n>/fNNNN.jpg, 30 fps) or, for quick previews, its key still */
const Sky: React.FC<{ n: string; still: number; t0: number; f0?: number; max: number; t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; sun?: [number, number]; children?: React.ReactNode }> = ({ n, still, t0, f0 = 0, max, t, a, b, z0 = 1.0, z1 = 1.05, fx = 360, fy = 640, sun, children }) => {
  const on = React.useContext(SeqOn), f = Math.min(max, Math.max(f0, f0 + Math.round((t - t0) * 30)));
  return <Z t={t} a={a} b={b} z0={z0} z1={z1} fx={fx} fy={fy}>{on ? <Img src={staticFile(`jetseq/${n}/f${String(f).padStart(4, "0")}.jpg`)} style={{ position: "absolute", width: 720, height: 1280 }} /> : <Bg n={`${n}_${String(still).padStart(3, "0")}.jpg`} />}{sun ? <Flare x={sun[0]} y={sun[1]} a={0.6} /> : null}{children}</Z>;
};
const Climb: S = ({ t, a, b }) => <Sky n="climb" still={20} t0={13.8} max={104} t={t} a={a} b={b} z0={1.12} z1={1.24} fx={340} fy={610} />;

const RivalCock: S = ({ t, a, b }) => {
  const c = "cock_pilot_red", pr = sit(c, 0.56), pe = sit(c, -0.56), u = pr.h / 100, g = t > T(55);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.12} fx={470} fy={640}><Bg n={`${c}.jpg`} />
    <Seated id="s1" p={pe} o={ENG[1]} belt="#c8322a" pose={{ mood: g ? "grin" : "smile", look: [0.5, 0], la: arm(pe, "l", pe.x - 11 * u, pe.y - 52 * u), ra: arm(pe, "r", pe.x + 11 * u, pe.y - 52 * u) }} />
    <Seated id="s2" p={pr} o={RIVAL} belt="#c8322a" pose={{ mood: g ? "grin" : "smirk", bob: g ? Math.max(0, wave(t, 3, 0.9)) : 0, la: arm(pr, "l", pr.x - 11 * u, pr.y - 52 * u), ra: arm(pr, "r", pr.x + 11 * u, pr.y - 52 * u), look: g ? [0, 0] : [-0.4, 0.4] }} /></Z>;
};
const RivalExt: S = ({ t, a, b }) => <Sky n="rival_ext" still={36} t0={20.28} max={76} t={t} a={a} b={b} z0={1.14} z1={1.28} fx={400} fy={620} />;
const Panel: React.FC<{ t: number; a: number; b: number; red?: boolean; z1?: number; children: React.ReactNode; dim?: number }> = ({ t, a, b, red, z1 = 1.08, children, dim = 0 }) =>
  <Z t={t} a={a} b={b} z0={1.0} z1={z1} fx={360} fy={590}><Bg n={red ? "cock_panel_red.jpg" : "cock_panel.jpg"} /><AbsoluteFill style={{ background: "#02040a", opacity: dim }} />{children}</Z>;
const RivalScreens: S = ({ t, a, b }) => {
  const f = k(t, T(65), T(70) + 0.2), flick = t < T(67) ? 1 : t < T(70) + 0.05 ? (Math.sin(t * 46) + Math.sin(t * 73) > -0.35 ? 0.9 : 0.12) : 0, batt = L(0.31, 0.0, f);
  return <Panel t={t} a={a} b={b} red dim={0.35 * k(t, T(67), T(70) + 0.1)}><Gauges t={t} on={flick} batt={batt} ctrl={1 - f * 0.8} /></Panel>;
};
const Lever: S = ({ t, a, b }) => {
  const c = "cock_pilot", ph = sit(c, 0.56), u = ph.h / 100, pull = k(t, T(73), T(75) + 0.15, inOut), base = proj(cam(c), [0.12, 0.1, 0.68]), top = [L(base[0] - 22, base[0] + 40, pull), L(base[1] - 118, base[1] - 72, pull)];
  return <Z t={t} a={a} b={b} z0={1.02} z1={1.2} fx={430} fy={690}><Bg n={`${c}.jpg`} />
    <Svg><rect x={base[0] - 26} y={base[1] - 9} width={52} height={20} rx={9} fill="#0c0d0f" stroke={INK} strokeWidth={3} />{[INK, "#cfd3d8"].map((q, i) => <path key={i} d={`M${base[0]},${base[1]} L${top[0]},${top[1]}`} stroke={q} strokeWidth={i ? 11 : 18} strokeLinecap="round" />)}<circle cx={top[0]} cy={top[1]} r={23} fill="#d8362a" stroke={INK} strokeWidth={5} /><circle cx={top[0] - 7} cy={top[1] - 8} r={6} fill="#fff" opacity={0.6} /></Svg>
    <Seated id="s3" p={ph} o={HERO} belt="#3f8ae0" pose={{ mood: pull > 0.9 ? "smirk" : "frown", look: [-0.7, 0.6], ra: arm(ph, "r", ph.x + 11 * u, ph.y - 52 * u), la: arm(ph, "l", top[0] + 6, top[1] + 4, 0, "down"), lh: "fist" }} /></Z>;
};
const Whirr: S = ({ t, a, b }) => <Sky n="belly" still={50} t0={26.1} f0={0} max={43} t={t} a={a} b={b} z0={1.0} z1={1.14} fx={330} fy={600}><Air t={t} ang={-24} a={0.45} /></Sky>;
const Wake: S = ({ t, a, b }) => {
  const on = k(t, T(79) - 0.35, T(79) + 0.05), lit = t < T(78) - 0.05 ? 0 : on > 0.99 ? 1 : Math.sin(t * 50) > 0 ? 0.9 : 0.25;
  return <Panel t={t} a={a} b={b} dim={0.35 * (1 - on)}><Gauges t={t} on={lit} batt={0.62} ctrl={1} ras /></Panel>;
};
/** the bike, side-on, facing right and tilted to the road; the rider holds a spinning pinwheel */
const Bike: S = ({ t, a, b }) => {
  const near = t > T(91) - 0.05, t0b = near ? T(91) - 0.05 : a;
  const g = P("hill", 0.2, 0.0, 1), s = g.h, tilt = 7.4, roll = (t - a) * 7.5, cx = g.x - 40 + (t - a) * 6, cy = g.y + 10; // metres -> px via s
  const R = 0.34 * s, hubL: [number, number] = [-0.55 * s, -R], hubR: [number, number] = [0.55 * s, -R], seat: [number, number] = [-0.2 * s, -0.92 * s], bar: [number, number] = [0.36 * s, -1.0 * s];
  const kid: Who = { x: seat[0] + 0.05 * s, y: seat[1] + 0.432 * s, h: 1.25 * s };
  const u = kid.h / 100, spin = t * 700, arms = arm({ x: kid.x, y: kid.y, h: kid.h }, "l", bar[0] - 0.17 * s, bar[1] - 0.08 * s);
  const wheel = (c: [number, number]) => <g transform={`translate(${c[0]} ${c[1]})`}><circle r={R} fill="none" stroke={INK} strokeWidth={9} /><circle r={R} fill="none" stroke="#2a2d33" strokeWidth={5} />
    <g transform={`rotate(${roll * 57.3})`}>{[0, 1, 2, 3, 4, 5].map((i) => <line key={i} x1={0} y1={0} x2={R * Math.cos(i * 1.047)} y2={R * Math.sin(i * 1.047)} stroke="#c8ccd2" strokeWidth={1.6} />)}</g><circle r={5} fill="#c8ccd2" /></g>;
  const grip: [number, number] = [kid.x + 0.36 * s, kid.y - 0.98 * s + Math.sin(t * 3) * 0.01 * s], tip: [number, number] = [grip[0] + 0.12 * s, grip[1] - 0.46 * s]; // the stick stands in the right fist
  return <Z t={t} a={t0b} b={near ? b : T(91)} z0={near ? 1.75 : 1.0} z1={near ? 2.0 : 1.07} fx={near ? 610 : 360} fy={near ? 560 : 820}><Bg n="hill.jpg" style={near ? { filter: "blur(3px)" } : undefined} />
    <Svg><g transform={`translate(${cx} ${cy}) rotate(${tilt}) scale(1.28)`}>
      <ellipse cx={0} cy={4} rx={0.9 * s} ry={0.06 * s} fill="rgba(10,14,20,.4)" style={{ filter: "blur(6px)" }} />
      {wheel(hubL)}{wheel(hubR)}
      <path d={`M${hubL[0]},${hubL[1]} L${seat[0]},${seat[1]} L${bar[0] - 0.06 * s},${bar[1] + 0.04 * s} L${hubR[0]},${hubR[1]} M${hubL[0]},${hubL[1]} L${0.05 * s},${-0.42 * s} L${seat[0]},${seat[1]} M${0.05 * s},${-0.42 * s} L${bar[0] - 0.06 * s},${bar[1] + 0.04 * s}`} stroke={INK} strokeWidth={13} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <path d={`M${hubL[0]},${hubL[1]} L${seat[0]},${seat[1]} L${bar[0] - 0.06 * s},${bar[1] + 0.04 * s} L${hubR[0]},${hubR[1]} M${hubL[0]},${hubL[1]} L${0.05 * s},${-0.42 * s} L${seat[0]},${seat[1]} M${0.05 * s},${-0.42 * s} L${bar[0] - 0.06 * s},${bar[1] + 0.04 * s}`} stroke="#c8322a" strokeWidth={7} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <rect x={seat[0] - 0.12 * s} y={seat[1] - 0.05 * s} width={0.26 * s} height={0.06 * s} rx={8} fill="#1c1c20" /><path d={`M${bar[0] - 0.2 * s},${bar[1] - 0.1 * s} Q${bar[0] - 0.02 * s},${bar[1] - 0.12 * s} ${bar[0] + 0.02 * s},${bar[1] + 0.04 * s}`} stroke={INK} strokeWidth={10} strokeLinecap="round" fill="none" />
      {person(kid, KID, { ll: [-62, 14], rl: [-24, 40], la: arms, ra: arm(kid, "r", grip[0], grip[1]), rh: "fist", lh: "fist", mood: "laugh", look: [0.5, -0.3], bob: 0 }, "k", false)}
      <g transform={`translate(${tip[0]} ${tip[1] + 0.0 * s})`}><line x1={0} y1={0} x2={-0.14 * s} y2={0.54 * s} stroke="#8a6a40" strokeWidth={6} strokeLinecap="round" />
        <g transform={`rotate(${spin})`}>{[0, 1, 2, 3].map((i) => <path key={i} transform={`rotate(${i * 90})`} d={`M0,0 L${0.3 * s},${-0.05 * s} L${0.3 * s},${-0.3 * s} Z`} fill={["#e83a3a", "#ffd23a", "#3a8ae8", "#4acb6a"][i]} stroke={INK} strokeWidth={3} />)}<circle r={7} fill="#fff" stroke={INK} strokeWidth={3} /></g></g>
      <g opacity={0.8}>{Array.from({ length: 5 }, (_, i) => <line key={i} x1={-0.9 * s - i * 0.1 * s} y1={-0.2 * s * (i + 1) / 3} x2={-1.5 * s - i * 0.14 * s} y2={-0.2 * s * (i + 1) / 3} stroke="#fff" strokeWidth={4} strokeLinecap="round" opacity={0.5} />)}</g>
    </g></Svg></Z>;
};
const Glide: S = ({ t, a, b }) => <Sky n="glide" still={40} t0={34.3} max={66} t={t} a={a} b={b} z0={1.02} z1={1.16} fx={430} fy={640}><Air t={t} ang={-3} n={8} a={0.4} /></Sky>;
/** the answer: the missing piece clicks into the blueprint on the bench and its current wakes the wings and the tail */
const Click: S = ({ t, a, b }) => {
  const c = cam("desk"), p0 = proj(c, [-0.8, 0.5, 0]), p1 = proj(c, [0.8, -0.5, 0]), w = p1[0] - p0[0], h = p1[1] - p0[1], hit = T(110), put = 0.02 + 0.98 * k(t, T(107), hit, Easing.in(Easing.cubic)), done = t >= hit, hx = p0[0] + (HOLE.x / 1600) * w, hy = p0[1] + (HOLE.y / 1000) * h;
  const f = Math.max(0, t - hit), spin = 20 + (done ? 900 * f * Math.min(1, f * 2.2) : 0), z = 1 + 0.42 * k(t, a, hit, inOut) + 0.05 * k(t, hit, b), jolt = done ? Math.exp(-f * 14) * Math.sin(f * 90) * 5 : 0;
  return <AbsoluteFill style={{ transform: `translate(${(360 - hx) * 0.55 * k(t, a, hit, inOut)}px, ${(560 - hy) * 0.6 * k(t, a, hit, inOut) + jolt}px) scale(${z})`, transformOrigin: `${hx}px ${hy}px` }}><Bg n="desk.jpg" />
    <Svg><svg x={p0[0]} y={p0[1]} width={w} height={h} viewBox="0 0 1600 1000" style={{ overflow: "visible" }}><BlueprintArt paper={false} put={done ? 1 : put} spin={spin} wind={t - a} power={k(t, hit + 0.12, hit + 0.62, out)} pulse={done ? 0 : 0.5 + 0.5 * Math.sin(t * 9)} from={[560, 420, 26]} /></svg>
      {done && f < 0.4 ? <g opacity={1 - f / 0.4} stroke="#ffd23a" strokeWidth={7} strokeLinecap="round">{Array.from({ length: 12 }, (_, i) => { const an = i * 0.5236, r = 92 + f * 160; return <path key={i} d={`M${hx + Math.cos(an) * r},${hy + Math.sin(an) * r} L${hx + Math.cos(an) * (r + 26)},${hy + Math.sin(an) * (r + 26)}`} />; })}</g> : null}</Svg>
    <AbsoluteFill style={{ background: `radial-gradient(circle at ${hx}px ${hy}px, rgba(255,190,90,.55), transparent 32%)`, mixBlendMode: "screen", opacity: done ? 0.35 + Math.exp(-f * 6) * 0.65 : 0 }} /></AbsoluteFill>;
};
const Landing: S = ({ t, a, b }) => {
  const c = "ramp_b", ph = P(c, 0.5, 1.15), pr = P(c, 1.62, 1.35), u = ph.h / 100, v = pr.h / 100, near = t > T(118) - 0.06, sp = talk(t, T(118), W[120].end, 6) || talk(t, T(121), W[123].end, 6);
  return <Z t={t} a={near ? T(118) - 0.06 : a} b={near ? b : T(118)} z0={near ? 1.32 : 1.0} z1={near ? 1.42 : 1.08} fx={near ? 170 : 360} fy={near ? 640 : 760}><Bg n="ramp_b.jpg" /><Flare x={600} y={100} a={0.5} />
    <Svg>{person(pr, RIVAL, { mood: near ? "shock" : "worry", sweat: true, look: [-0.7, 0], la: arm(pr, "l", pr.x - 12 * v, pr.y - 42 * v), ra: arm(pr, "r", pr.x + 12 * v, pr.y - 42 * v) }, "r")}
      {person(ph, HERO, { mood: near ? "smirk" : "smile", talk: sp, look: [0.6, 0], ra: arm(ph, "r", ph.x + 25 * u, ph.y - (58 + (t > T(121) ? 8 : 0)) * u + wave(t, 1.2, 4), 0, "down"), rh: t > T(121) ? "point" : "open", la: arm(ph, "l", ph.x - 13 * u, ph.y - 42 * u) }, "h")}</Svg></Z>;
};
const AirBelly: S = ({ t, a, b }) => <Sky n="air_belly" still={40} t0={43.0} max={76} t={t} a={a} b={b} z0={1.0} z1={1.1} fx={330} fy={740} />;
const AirBelly2: S = ({ t, a, b }) => <Sky n="air_belly" still={40} t0={50.27} f0={14} max={76} t={t} a={a} b={b} z0={1.5} z1={1.7} fx={330} fy={800}><Air t={t} ang={-20} n={6} a={0.4} /></Sky>;
const AirGlide: S = ({ t, a, b }) => <Sky n="air_glide" still={20} t0={45.55} max={66} t={t} a={a} b={b} z0={1.0} z1={1.1} fy={600} />;
const AirGlide2: S = ({ t, a, b }) => <Sky n="air_glide" still={20} t0={52.35} f0={100} max={138} t={t} a={a} b={b} z0={1.35} z1={1.25} fx={420} fy={640} />;
const FuelOut: S = ({ t, a, b }) => <Panel t={t} a={a} b={b} red><Fuel t={t} f={0.16 * (1 - k(t, T(136), T(139) + 0.25))} /></Panel>;
const AirLanded: S = ({ t, a, b }) => {
  const c = "ramp_air", ps = [P(c, -3.7, -3.6), P(c, -2.85, -4.2), P(c, -1.95, -3.7), P(c, -1.1, -4.2), P(c, -0.1, -3.6)], end = k(t, b - 0.36, b, Easing.in(Easing.cubic));
  return <AbsoluteFill style={{ transform: `scale(${1 + end * 1.5})`, transformOrigin: "300px 720px", filter: end ? `blur(${end * 7}px)` : undefined }}><Z t={t} a={a} b={b} z0={1.08} z1={1.0} fx={360} fy={820}><Bg n="ramp_air.jpg" /><Flare x={650} y={520} a={0.6} />
    <Svg>{[0, 2, 4, 1, 3].map((i) => { const p = ps[i], u = p.h / 100, up = 0.5 + 0.5 * Math.sin(t * 7 + i * 1.9); return person(p, CROWD[i], { mood: "laugh", bob: Math.max(0, up) * 2, la: arm(p, "l", p.x - 20 * u, p.y - 100 * u + up * 8 * u, 0, "down"), ra: arm(p, "r", p.x + 20 * u, p.y - 102 * u - up * 8 * u, 0, "down"), lh: "open", rh: "open" }, i); })}</Svg></Z></AbsoluteFill>;
};

/* ---------- the edit ---------- */
// [first word of the shot, shot, film look]
type LK = { motes?: number; streak?: number };
const SUN: LK = { motes: 22, streak: 0 }, IN: LK = { motes: 26, streak: 0 };
const SHOTS: [number, S, LK][] = [
  [0, Refuse, IN], [9, Hide, IN], [18, Laugh, IN], [29, Nod, IN], [32, Tear, IN], [38, TestDay, SUN], [40, Climb, SUN],
  [50, RivalCock, IN], [57, RivalExt, SUN], [65, RivalScreens, IN], [71, Lever, IN], [76, Whirr, SUN], [77, Wake, IN], [81, Bike, SUN],
  [97, Glide, SUN], [105, Click, IN], [111, Landing, SUN], [124, AirBelly, SUN], [130, AirGlide, SUN], [136, FuelOut, IN], [143, AirBelly2, SUN], [149, AirGlide2, SUN], [153, AirLanded, SUN],
];
/** cut 0.04 s before the first word; "Whirr" cuts in the pause after "lever", so the doors open on the silence */
export const JET_CUTS = SHOTS.map(([i]) => (i === 76 ? W[75].end - 0.06 : i ? T(i) - 0.04 : 0)).concat(JET_FRAMES / 30);

export const JetWindmill: React.FC<{ noCaps?: boolean; at?: number; bg?: string; seq?: boolean }> = ({ noCaps, at, bg = "jetfx", seq = true }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, JET_CUTS.findIndex((c, j) => t >= c && t < JET_CUTS[j + 1])), idx = Math.min(i, SHOTS.length - 1), [, Sc, look] = SHOTS[idx];
  const punch = idx ? 1 - k(t, JET_CUTS[idx], JET_CUTS[idx] + 0.2) : 0;
  return (
    <SeqOn.Provider value={seq}><BG.Provider value={bg}><StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("voice.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, filter: "contrast(1.05) saturate(1.02)", ["--rim" as string]: "rgba(255,214,150,.8)" }}><Sc t={t} a={JET_CUTS[idx]} b={JET_CUTS[idx + 1]} /></AbsoluteFill>
        <FilmLook t={t} {...(look ?? {})} />
        {noCaps ? null : <JetCaptions t={t} />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider></BG.Provider></SeqOn.Provider>
  );
};
/** thumbnail = opening 0.5 s: what sits behind the puzzle-shaped hole in the belly? (text inside y 240-1500 of 1920) */
export const JetThumb: React.FC = () => {
  const c = "hangar_a", p0 = P(c, -0.5, -2.35), u = p0.h / 100, p = { ...p0, y: p0.y + 20.5 * u }, h: [number, number] = [520, 610];
  return <BG.Provider value="jetfx"><StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill style={{ background: "#000", overflow: "hidden", ["--rim" as string]: "rgba(255,214,150,.8)" }}>
    <AbsoluteFill style={{ transform: "scale(1.12)", transformOrigin: "420px 700px", filter: "saturate(1.12) contrast(1.06)" }}><Bg n="hangar_a_d08.jpg" /></AbsoluteFill>
    <AbsoluteFill style={{ background: `radial-gradient(circle at ${h[0]}px ${h[1]}px, rgba(255,205,70,.55), rgba(0,0,0,0) 34%), linear-gradient(rgba(6,10,20,.72), rgba(6,10,20,.25) 34%, rgba(0,0,0,0) 48%, rgba(0,0,0,.35))` }} />
    <Svg><g transform={`translate(${h[0]} ${h[1]}) rotate(-6) scale(.92)`}><path d={PIECE} fill="#0b1d3c" stroke="#ffd23a" strokeWidth={15} strokeLinejoin="round" style={{ filter: "drop-shadow(0 0 26px #ffc21f)" }} /><text x={26} y={106} textAnchor="middle" fontFamily="Inter, Arial" fontWeight={900} fontSize={262} fill="#ffd23a">?</text></g>
      <ellipse cx={p.x} cy={p0.y} rx={34 * u} ry={5 * u} fill="rgba(0,0,0,.45)" style={{ filter: "blur(7px)" }} />
      {person(p, HERO, { ll: [4, 84], rl: [86, 2], ra: arm(p, "r", p.x + 31 * u, p.y - 62 * u, 0, "down"), rh: "point", la: arm(p, "l", p.x - 13 * u, p.y - 44 * u), mood: "smirk", look: [0, 0] }, "h", false)}</Svg>
    {[["WHAT DID HE", 178, "#fff", 98], ["HIDE IN HERE?", 284, "#ffd21f", 90]].map(([s, y, col, fs]) => <div key={s as string} style={{ position: "absolute", left: 0, right: 0, top: y as number, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: fs as number, lineHeight: 1, letterSpacing: -2, color: col as string, WebkitTextStroke: "16px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.4)" }}>{s}</div>)}
    <FilmLook t={1} motes={18} streak={0} />
  </AbsoluteFill></InkScale.Provider></StickLook.Provider></BG.Provider>;
};
void shake; void lin; void inOut;
