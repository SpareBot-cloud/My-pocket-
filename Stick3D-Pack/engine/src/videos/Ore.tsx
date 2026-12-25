// "He refused to burn fuel hauling iron down a mountain" — ore-train Short. Stickman Animation Style V1.1 on Arghya's voiceover.
// Cuts are found by spoken phrase in public/words.json, so re-running tools/prep_voice.py on a new recording re-times the whole video.
// In-world text (proofread): POWER, km/h, 8,600 t, 68 WAGONS, PORT & BACK / CHEAPEST TRIP WINS, REGEN, map names.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, Img, staticFile, Easing, random } from "remotion";
import words from "../../public/words.json";
import { StickLook, InkScale, V2_INK, INK, Outfit, Pose, Hand } from "../style/flat2d";
import { Captions } from "../Main";
import { Run3D, trainsAt } from "./Ore3D";
import { FilmLook, Look } from "./OreFx";
import { AN, BG, Bg, Svg, Z, Who, arm, person, talk, blink, Snow, Streaks, Smoke, Sparks, shake, lin, out, inOut, k, L } from "./OreKit";

/* ---------- timing ---------- */
const W = words as { word: string; start: number; end: number }[];
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
/** start time of the first place (at or after `after` s) where these words are spoken */
const cue = (phrase: string, after = 0) => {
  const q = phrase.split(" ").map(norm);
  const i = W.findIndex((w, j) => w.start >= after && q.every((x, m) => W[j + m] && norm(W[j + m].word) === x));
  if (i < 0) throw new Error(`Ore: phrase not found in words.json: ${phrase}`);
  return W[i].start;
};
export const ORE_FRAMES = Math.ceil(W[W.length - 1].end * 30) + 12;

/* ---------- cast ---------- */
// our man (electric): 40s, mustard beanie, navy work shirt, orange hi-vis vest, brown boots
const HERO: Outfit = { shirt: "#2f4668", collar: true, sleeve: "long", vest: "#f5821f", stripe: "#d6dbe0", buttons: 0, pants: "#314a6c", shoes: "#8a5a2c", shoeStyle: "boot", hair: "none", hat: "beanie", hatColor: "#e9a737" };
// rival (diesel): 60s, white hair + big white mustache, brown flat cap, red flannel, green bib overalls
const RIVAL: Outfit = { shirt: "#a8382c", collar: true, sleeve: "rolled", vest: "#34503a", buttons: 2, pants: "#34503a", belt: "#241a10", shoes: "#2a1c12", shoeStyle: "boot", hair: "whiteSides", hairColor: "#e8e8e4", mustache: "#f0f0ec", hat: "cap", hatColor: "#6a4a2e", brows: "#8a8a84" };
const TOWN: Outfit[] = [
  { shirt: "#d8c8e0", coat: "#5c3d72", sleeve: "long", pants: "#33303a", shoes: "#3a2a1c", shoeStyle: "boot", hair: "slick", hairColor: "#b86a24", hat: "beanie", hatColor: "#e8e8ea" },
  { shirt: "#cfe0ee", jacket: "#2f5d8a", sleeve: "long", pants: "#3a3a42", shoes: "#2a2a2e", shoeStyle: "sneaker", hair: "slick", hairColor: "#2a1a10", hat: "beanie", hatColor: "#c8352c" },
  { shirt: "#d8d0c0", coat: "#6a4a30", sleeve: "long", pants: "#3a3028", shoes: "#241a10", shoeStyle: "boot", hair: "whiteSides", hairColor: "#d8d8d4", mustache: "#dcdcd8", hat: "fedora", hatColor: "#3a2c20" },
];

/* ---------- shared bits ---------- */
type S = React.FC<{ t: number; a: number; b: number }>;
const Txt: React.FC<{ x: number; y: number; s: number; c?: string; o?: number; children: React.ReactNode; font?: string; ls?: number }> = ({ x, y, s, c = "#141210", o = 1, children, font = "Arial Black, Arial", ls = 0 }) =>
  <text x={x} y={y} textAnchor="middle" fontFamily={font} fontWeight={900} fontSize={s} fill={c} opacity={o} letterSpacing={ls}>{children}</text>;
/** in-world white plate on a train */
const Plate: React.FC<{ x: number; y: number; ang: number; text: string; s?: number }> = ({ x, y, ang, text, s = 1 }) =>
  <Svg><g transform={`translate(${x} ${y}) rotate(${ang}) scale(${s})`}><rect x={-66} y={-23} width={132} height={46} rx={8} fill="#f6f2e6" stroke={INK} strokeWidth={4} /><Txt x={0} y={11} s={30}>{text}</Txt></g></Svg>;
const Coin: React.FC<{ x: number; y: number; r?: number; spin: number }> = ({ x, y, r = 24, spin }) =>
  <g transform={`translate(${x} ${y}) scale(${Math.max(0.18, Math.abs(Math.cos(spin)))} 1)`}><circle r={r} fill="#ffcf3a" stroke={INK} strokeWidth={4} /><circle r={r * 0.68} fill="none" stroke="#c8901a" strokeWidth={3} /><Txt x={0} y={r * 0.34} s={r * 0.9} c="#9a6a0a">kr</Txt></g>;
/** dial face drawn over speedo.jpg */
const Dial: React.FC<{ v: number; label: string; unit: string; t: number; neg?: boolean }> = ({ v, label, unit, t, neg }) => {
  const [cx, cy] = AN.speedo.c, r = AN.speedo.r[0] - cx, ang = (val: number) => ((225 - val * 2.7) * Math.PI) / 180, at = (val: number, q: number) => [cx + Math.cos(ang(val)) * r * q, cy - Math.sin(ang(val)) * r * q];
  const nums = neg ? [-100, -60, -20, 20, 60, 100] : [0, 20, 40, 60, 80, 100], map = (n: number) => (neg ? (n + 100) / 2 : n);
  const jit = Math.sin(t * 38) * 0.5, [nx, ny] = at(map(v) + jit, 0.86), [tx, ty] = at(map(v) + jit + 37, 0.14);
  return <Svg>
    {nums.map((n) => { const [x, y] = at(map(n), 0.66); return <Txt key={n} x={x} y={y + 11} s={31} c={n >= 80 ? "#c0362c" : "#20242c"}>{n}</Txt>; })}
    <Txt x={cx} y={cy + r * 0.45} s={36} c="#20242c">{label}</Txt><Txt x={cx} y={cy + r * 0.64} s={26} c="#5a5f68">{unit}</Txt>
    <path d={`M${tx},${ty} L${nx},${ny}`} stroke="#d8362a" strokeWidth={12} strokeLinecap="round" /><circle cx={cx} cy={cy} r={24} fill="#2a2e36" stroke={INK} strokeWidth={4} /><circle cx={cx - 6} cy={cy - 6} r={6} fill="#fff" opacity={0.5} />
  </Svg>;
};
/** the chunky brake lever drawn at its base */
const Lever: React.FC<{ x: number; y: number; ang: number; s?: number; cob?: number }> = ({ x, y, ang, s = 1, cob = 0 }) =>
  <g transform={`translate(${x} ${y}) scale(${s})`}><g transform={`rotate(${ang})`}><rect x={-9} y={-116} width={18} height={120} rx={8} fill="#c9ccd2" stroke={INK} strokeWidth={4} /><circle cy={-126} r={27} fill="#d8362a" stroke={INK} strokeWidth={5} /><circle cx={-9} cy={-135} r={7} fill="#fff" opacity={0.55} /></g>
    {cob > 0 ? <g opacity={cob} stroke="#e8eef4" strokeWidth={1.6} fill="none"><path d="M-4,-96 L-64,-4 M-4,-62 L-44,-2 M-4,-124 L-84,-6 M-20,-24 Q-34,-44 -52,-18 M-26,-40 Q-44,-64 -66,-6 M-38,-58 Q-52,-78 -78,-7" /></g> : null}</g>;
const Mug: React.FC<{ x: number; y: number; t: number }> = ({ x, y, t }) =>
  <g transform={`translate(${x} ${y})`}><path d="M24,-8 q30,0 26,24 q-4,20 -28,16" fill="none" stroke={INK} strokeWidth={14} /><path d="M24,-8 q30,0 26,24 q-4,20 -28,16" fill="none" stroke="#c8473a" strokeWidth={7} /><rect x={-28} y={-24} width={54} height={66} rx={9} fill="#c8473a" stroke={INK} strokeWidth={5} />
    {[0, 1].map((i) => <path key={i} d={`M${-10 + i * 18},-34 q${Math.sin(t * 4 + i) * 12},-18 0,-34 q${-Math.sin(t * 4 + i) * 12},-18 0,-32`} fill="none" stroke="#fff" strokeWidth={5} strokeLinecap="round" opacity={0.65} />)}</g>;
/** electric pulses running along a polyline */
const Flow: React.FC<{ t: number; pts: [number, number][]; speed?: number; n?: number; a?: number; col?: string; wire?: boolean }> = ({ t, pts, speed = 0.7, n = 9, a = 1, col = "#7fe6ff", wire = true }) => {
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), tot = seg.reduce((x, y) => x + y, 0);
  const at = (q: number): [number, number] => { let d = q * tot, i = 0; while (i < seg.length - 1 && d > seg[i]) d -= seg[i++]; const f = d / seg[i]; return [L(pts[i][0], pts[i + 1][0], f), L(pts[i][1], pts[i + 1][1], f)]; };
  const d = "M" + pts.map((p) => p.join(",")).join(" L");
  return <Svg><g opacity={a}>{wire ? <><path d={d} stroke={col} strokeWidth={13} fill="none" opacity={0.28} style={{ filter: "blur(6px)" }} /><path d={d} stroke="#e8fbff" strokeWidth={3} fill="none" /></> : null}
    {Array.from({ length: n }, (_, i) => { const [x, y] = at((t * speed + i / n) % 1); return <g key={i}><circle cx={x} cy={y} r={17} fill={col} opacity={0.45} style={{ filter: "blur(5px)" }} /><circle cx={x} cy={y} r={7} fill="#fff" /></g>; })}</g></Svg>;
};

/** the mountain sliding past the cab window */
const View: React.FC<{ t: number; v: number }> = ({ t, v }) =>
  <Img src={staticFile("ore3dfx/a.jpg")} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280, transform: `translate(${((t * v) % 160) - 80}px, -150px) scale(1.6)` }} />;
/** reflections on the windscreen: clear straight on, a pale sheen across it (effect 6) */
const Glass: React.FC<{ w: { w0: number[]; w1: number[] }; t: number }> = ({ w: { w0, w1 }, t }) =>
  <Svg><clipPath id="glass"><rect x={w0[0]} y={w0[1]} width={w1[0] - w0[0]} height={w1[1] - w0[1]} /></clipPath>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#fff" stopOpacity={0.3} /><stop offset="0.35" stopColor="#bcd4ff" stopOpacity={0.05} /><stop offset="1" stopColor="#ffd9a8" stopOpacity={0.22} /></linearGradient>
    <g clipPath="url(#glass)"><rect x={w0[0]} y={w0[1]} width={w1[0] - w0[0]} height={w1[1] - w0[1]} fill="url(#sheen)" />
      {[0, 1].map((i) => <rect key={i} x={w0[0] + 90 + i * 190 + Math.sin(t * 1.3 + i) * 14} y={w0[1] - 80} width={i ? 16 : 46} height={700} fill="#fff" opacity={0.09} transform={`rotate(24 ${w0[0] + 200 + i * 190} ${w0[1] + 150})`} />)}</g></Svg>;

/* ================= 1. hook ================= */
const Hook1: S = ({ t, a, b }) => { // refused to burn fuel: a jerrycan is pushed away
  const p: Who = { x: 290, y: 1278, h: 590 }, u = p.h / 100, push = k(t, a + 0.45, a + 0.95, out), canX = L(490, 900, k(t, a + 0.62, b, Easing.in(Easing.quad)));
  const no = Math.sin(t * 13) * k(t, a + 0.2, a + 0.35) * (1 - k(t, b - 0.25, b));
  const pose: Pose = { la: arm(p, "l", p.x - 17 * u, p.y - 45 * u), ra: arm(p, "r", L(p.x + 18 * u, p.x + 29 * u, push), L(p.y - 46 * u, p.y - 58 * u, push)), rh: push > 0.3 ? "flat" : "relaxed", mood: "flat", look: [no, 0.1], lean: no * 1.5, blink: blink(t) };
  return <Z t={t} a={a} b={b} z0={1.02} z1={1.09} fx={360} fy={700}>
    <Run3D s="a" i={t * 30} t={t} />
    <Svg>{person(p, HERO, pose)}
      <g transform={`translate(${canX} 920) rotate(${(canX - 490) * 0.12})`}>
        <path d="M-70,-86 h96 l44,40 v150 a14,14 0 0 1 -14,14 h-126 a14,14 0 0 1 -14,-14 v-176 a14,14 0 0 1 14,-14 z" fill="#cc3a2c" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
        <rect x={-62} y={-116} width={64} height={24} rx={8} fill="#2a2a2e" stroke={INK} strokeWidth={6} /><path d="M28,-86 l30,-28 20,20 -26,32" fill="#2a2a2e" stroke={INK} strokeWidth={6} />
        <path d="M-4,-40 c34,40 44,58 30,84 c-10,20 -46,22 -58,2 c-12,-22 2,-40 12,-52 c2,14 8,20 14,20 c-4,-20 -4,-36 2,-54 z" fill="#ffd23a" stroke={INK} strokeWidth={5} /></g>
    </Svg>
  </Z>;
};
const Hook2: S = ({ t, a, b }) => <Z t={t} a={a} b={b} z0={1.12} z1={1.0} fx={430} fy={820}><Run3D s="d" i={12 + (t - a) * 30} t={t} spray={0.8} /></Z>; // hauling iron down a mountain: the view along the line
const Hook3: S = ({ t, a, b }) => { // made the mountain pay him: coins fly from the train's pantograph into his hands
  const p: Who = { x: 200, y: 1225, h: 570 }, u = p.h / 100, f = t * 30, [px, py] = trainsAt("a", f)[0].panto;
  const hx = p.x + 2 * u, hy = p.y - 47 * u, pose: Pose = { la: arm(p, "l", hx - 9 * u, hy), ra: arm(p, "r", hx + 11 * u, hy), lh: "open", rh: "open", mood: t > a + 0.6 ? "grin" : "o", look: [0.7, -0.4], bob: Math.abs(Math.sin(t * 10)) * 0.6, blink: blink(t, 9) };
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.07} fx={340} fy={700}>
    <Run3D s="a" i={f} t={t} />
    <Svg>{person(p, HERO, pose)}
      {Array.from({ length: 16 }, (_, i) => { const q = k(t, a + 0.1 + i * 0.095, a + 0.75 + i * 0.095, Easing.in(Easing.quad)); if (q <= 0 || q >= 1) return null;
        const ex = hx + (random(`c${i}`) - 0.5) * 80, ey = hy - 6;
        return <Coin key={i} x={L(px, ex, q) + Math.sin(q * Math.PI) * 120} y={L(py, ey, q) - Math.sin(q * Math.PI) * 40} spin={t * 12 + i} />; })} {/* round the right of his face */}
      {Array.from({ length: Math.min(7, Math.floor(k(t, a + 0.75, b, lin) * 9)) }, (_, i) => <Coin key={"h" + i} x={hx - 42 + (i % 4) * 28} y={hy - 8 - Math.floor(i / 4) * 17} r={17} spin={0.2 * i} />)}
    </Svg></Z>;
};
/* ================= 2. the doubters ================= */
const Dreamer: S = ({ t, a, b }) => {
  const laugh = k(t, a + 0.25, a + 0.5), hz = AN.yard_a.horizon[1];
  const spot: [number, number, number, number][] = [[118, hz + 430, 462, 0], [278, hz + 330, 360, 1], [612, hz + 420, 456, 2]];
  const hero: Who = { x: 450, y: hz + 510, h: 540 }, hu = hero.h / 100;
  const hp: Pose = { la: arm(hero, "l", hero.x - 22 * hu, hero.y - 56 * hu), ra: arm(hero, "r", hero.x + 22 * hu, hero.y - 56 * hu), lh: "open", rh: "open", mood: "smirk", look: [-0.6, 0], blink: blink(t, 4), bob: Math.sin(t * 3) * 0.3 };
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.07} fx={360} fy={760}><Bg n="yard_a.jpg" />
    <Svg>{spot.map(([x, y, h, i]) => { const p: Who = { x, y, h }, u = h / 100, bob = laugh * Math.abs(Math.sin(t * 11 + i * 2)) * 1.2, d = x < 450 ? 1 : -1, pt = d > 0 ? "r" : "l", ot = d > 0 ? "l" : "r";
      const pose: Pose = { [pt === "r" ? "ra" : "la"]: arm(p, pt as "l" | "r", x + d * 27 * u, y - 58 * u, bob), [ot === "l" ? "la" : "ra"]: arm(p, ot as "l" | "r", x - d * 8 * u, y - 44 * u, bob), [pt === "r" ? "rh" : "lh"]: "point", mood: laugh > 0.3 ? "laugh" : "smirk", look: [d * 0.7, 0], bob, lean: laugh * Math.sin(t * 9 + i) * 2.5, talk: talk(t + i * 0.13, a, b, 4) };
      return person(p, TOWN[i], pose, i); })}
      {person(hero, HERO, hp)}</Svg>
    <Snow t={t} n={50} seed={2} /></Z>;
};
const Power: S = ({ t, a, b }) => { // heavy trains eat power
  const v = L(8, 96, k(t, a + 0.15, b - 0.2, inOut));
  return <AbsoluteFill style={{ transform: shake(t, k(t, a, b) * 4) }}><Z t={t} a={a} b={b} z0={1.0} z1={1.14} fx={360} fy={580}><Bg n="speedo.jpg" /><Dial t={t} v={v} label="POWER" unit="%" />
    <Sparks t={t} x={590} y={420} a={k(t, b - 0.7, b - 0.5)} n={16} /><Sparks t={t + 3} x={130} y={440} a={k(t, b - 0.6, b - 0.4)} n={16} dir={-1} /></Z></AbsoluteFill>;
};
const Wagons: S = ({ t, a, b }) => {
  const [s0, s1, s2] = [AN.yard_b.s0, AN.yard_b.s1, AN.yard_b.s2], cx = (s0[0] + s1[0]) / 2, cy = (s0[1] + s2[1]) / 2, sc = (s1[0] - s0[0]) / 210;
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.2} fx={cx + 130} fy={cy}><Bg n="yard_b.jpg" />
    <Svg><g transform={`translate(${cx} ${cy}) scale(${sc})`}><Txt x={0} y={-2} s={56} c="#f4f2e8" font="Inter, Arial">68</Txt><Txt x={0} y={35} s={31} c="#f4f2e8" font="Inter, Arial">WAGONS</Txt></g></Svg>
    <Snow t={t} n={60} seed={3} /></Z>;
};

/* ================= 3. the rival and the bet ================= */
const Buy: S = ({ t, a, b }) => { // "Buy a real engine," his diesel rival laughs.
  const hz = AN.diesel.horizon?.[1] ?? AN.yard_a.horizon[1], p: Who = { x: 185, y: hz + 455, h: 520 }, u = p.h / 100, hit = AN.diesel.hit, slap = Math.max(0, Math.sin((t - a) * 9)) * (t < cue("his diesel") ? 1 : 0);
  const lau = k(t, cue("laughs") - 0.1, cue("laughs") + 0.1);
  const pose: Pose = { ra: arm(p, "r", hit[0] - 40 - slap * 26, hit[1] + 40 - slap * 14), rh: "flat", la: lau > 0.5 ? arm(p, "l", p.x - 5 * u, p.y - 43 * u) : arm(p, "l", p.x - 21 * u, p.y - 50 * u), mood: lau > 0.5 ? "laugh" : "smirk", talk: talk(t, a, cue("his diesel"), 4.5), look: [0.5, -0.2], bob: lau * Math.abs(Math.sin(t * 12)) * 1.1, lean: -lau * 3 };
  const hero: Who = { x: 580, y: hz + 505, h: 500 }, hu = hero.h / 100;
  const hp: Pose = { la: arm(hero, "l", hero.x + 8 * hu, hero.y - 50 * hu), ra: arm(hero, "r", hero.x - 8 * hu, hero.y - 52 * hu), lh: "fist", rh: "fist", mood: "flat", look: [-0.9, 0], blink: blink(t, 12) };
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.08} fx={320} fy={640}><Bg n="diesel.jpg" />
    <Smoke t={t} x={AN.diesel.stack[0]} y={AN.diesel.stack[1]} col="#38383f" size={44} rise={400} a={0.75} wind={150} n={11} />
    <Svg>{person(hero, HERO, hp)}{person(p, RIVAL, pose)}</Svg><Snow t={t} n={45} seed={4} /></Z>;
};
const Bet: S = ({ t, a, b }) => { // "Port and back. Cheapest trip wins."
  const [b0, , b2] = [AN.board.b0, AN.board.b1, AN.board.b2], cx = (b0[0] + b2[0]) / 2, top = b0[1], hz = AN.board.horizon[1];
  const w1 = k(t, a + 0.05, a + 0.75, lin), w2 = k(t, cue("Cheapest") - 0.05, cue("Cheapest") + 0.95, lin);
  const l: Who = { x: 175, y: hz + 490, h: 520 }, r: Who = { x: 545, y: hz + 490, h: 520 }, meet = k(t, cue("trip") - 0.2, cue("trip") + 0.15, out), sh = Math.sin(t * 17) * 7 * meet, hx = 360, hy = hz + 172 + sh;
  const lp: Pose = { ra: meet > 0 ? arm(l, "r", L(l.x + 60, hx - 8, meet), L(l.y - 250, hy, meet)) : arm(l, "r", l.x + 100, l.y - 250), la: arm(l, "l", l.x - 90, l.y - 240), rh: "shake", mood: "smile", look: [0.8, meet ? 0 : -0.5], blink: blink(t) };
  const rp: Pose = { la: meet > 0 ? arm(r, "l", L(r.x - 60, hx + 8, meet), L(r.y - 250, hy, meet)) : arm(r, "l", r.x - 100, r.y - 250), ra: arm(r, "r", r.x + 90, r.y - 240), lh: "shake", mood: "grin", look: [-0.8, meet ? 0 : -0.5], blink: blink(t, 30) };
  const chalk = (id: string, y: number, p: number, s: number, text: string) => <><clipPath id={id}><rect x={b0[0]} y={y - s} width={(b2[0] - b0[0]) * p} height={s * 1.4} /></clipPath><g clipPath={`url(#${id})`}><Txt x={cx} y={y} s={s} c="#f4f2e8" font="Inter, Arial">{text}</Txt></g></>;
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.07} fx={360} fy={560}><Bg n="board.jpg" />
    <Svg>{chalk("c1", top + 85, w1, 52, "PORT & BACK")}<path d={`M${cx - 165},${top + 112} q165,-10 330,0`} stroke="#f4d86a" strokeWidth={6} fill="none" opacity={w1} />
      {chalk("c2", top + 188, k(w2, 0, 0.55), 46, "CHEAPEST TRIP")}{chalk("c3", top + 250, k(w2, 0.55, 1), 62, "WINS")}
      {person(l, HERO, lp)}{person(r, RIVAL, rp)}</Svg><Snow t={t} n={35} seed={5} /></Z>;
};

/* ================= 4. the descent ================= */
/** flat gauge faces over the three dome gauges of the cab render (they read as bowls) */
const CabDials: React.FC<{ t: number; v: number }> = ({ t, v }) => <Svg><clipPath id="cabdials"><rect x={167} y={700} width={300} height={100} /></clipPath><g clipPath="url(#cabdials)">
  {[170, 270, 368].map((x, i) => { const an = -120 + 240 * Math.min(1, v + i * 0.07) + Math.sin(t * 9 + i * 2) * 3;
    return <g key={x} transform={`translate(${x} 757)`}><circle r={39} fill="#1b1d24" stroke="#5a5f6c" strokeWidth={5} /><circle r={31} fill="#e9e4d4" />
      {Array.from({ length: 9 }, (_, j) => <line key={j} x1={0} y1={-29} x2={0} y2={-23} stroke={j > 6 ? "#d8362a" : "#222"} strokeWidth={2.6} transform={`rotate(${-120 + j * 30})`} />)}
      <line x1={0} y1={5} x2={0} y2={-24} stroke="#d8362a" strokeWidth={4} strokeLinecap="round" transform={`rotate(${an})`} /><circle r={5} fill="#222" /></g>; })}</g></Svg>;
const Dawn: S = ({ t, a, b }) => <Z t={t} a={a} b={b} z0={1.45} z1={1.36} fx={352} fy={600}>
  <Run3D s="b" i={(t - a) * 30} t={t} /></Z>;
const Tip: S = ({ t, a, b }) => { // two giant trains, 8,600 tons each, tip over the top
  const f = 34 + (t - a) * 29, show = t > cue("8600") - 0.1; // starts closer so the trains read as giants
  return <Z t={t} a={a} b={b} z0={1.38} z1={1.04} fx={360} fy={610}><Run3D s="b" i={f} t={t} />
    {show ? trainsAt("b", f).map((tr, i) => { const [x, y, d] = tr.panto, sc = Math.max(0.8, Math.min(1.25, 46 / d));
      return <Plate key={i} x={Math.max(150, Math.min(590, x + (i ? -92 : 46)))} y={y - 40 - i * 14} ang={0} text="8,600 t" s={sc} />; }) : null}</Z>;
};
const Speed: S = ({ t, a, b }) => { // twenty, forty, sixty
  const t2 = cue("Forty", a), t3 = cue("Sixty", a), v = L(L(L(4, 20, k(t, a, a + 0.25, out)), 40, k(t, t2 - 0.05, t2 + 0.2, out)), 60, k(t, t3 - 0.05, t3 + 0.2, out));
  return <AbsoluteFill style={{ transform: shake(t, k(t, a, b) * 6) }}><Z t={t} a={a} b={b} z0={1.02} z1={1.16} fx={360} fy={580}><Bg n="speedo.jpg" /><Dial t={t} v={v} label="SPEED" unit="km/h" /></Z></AbsoluteFill>;
};
const Runaway: S = ({ t, a, b }) => // all that weight wants to run away
  <AbsoluteFill style={{ transform: shake(t, 3 + 6 * k(t, a, b)) }}><Z t={t} a={a} b={b} z0={1.12} z1={1.3} fx={450} fy={620}><Run3D s="a" i={50 + (t - a) * 45} t={t} spray={1.6} />
    <Streaks t={t} a={0.45} y0={330} y1={900} /></Z><Snow t={t} n={90} seed={7} wind={420} /></AbsoluteFill>;
const RivalBrake: S = ({ t, a, b }) => { // the rival slams on his brakes
  const [w0, w1] = [AN.cab.w0, AN.cab.w1], lv = AN.cab.lever, pull = k(t, a + 0.35, a + 0.6, Easing.in(Easing.cubic)), ang = L(-40, 20, pull);
  const p: Who = { x: 360, y: 1190, h: 560 }, u = p.h / 100, kx = lv[0] + Math.sin((ang * Math.PI) / 180) * 150, ky = lv[1] - Math.cos((ang * Math.PI) / 180) * 150;
  const pose: Pose = { ra: arm(p, "r", kx - 6, ky + 6), rh: "fist", la: arm(p, "l", p.x - 20 * u, p.y - 48 * u), mood: pull > 0.6 ? "shock" : "worry", look: [0.6, 0.1], lean: L(0, 7, pull), sweat: true };
  return <AbsoluteFill style={{ transform: shake(t, t > a + 0.55 ? 9 * (1 - k(t, a + 0.55, b)) + 2 : 2) }}><Z t={t} a={a} b={b} z0={1.02} z1={1.1} fx={440} fy={700}>
    <AbsoluteFill style={{ clipPath: `polygon(${w0[0]}px ${w0[1]}px, ${w1[0]}px ${w0[1]}px, ${w1[0]}px ${w1[1]}px, ${w0[0]}px ${w1[1]}px)` }}><View t={t} v={190} /><Streaks t={t} a={0.7} y0={w0[1]} y1={w1[1]} ang={0} /></AbsoluteFill>
    <Glass w={AN.cab} t={t} /><Bg n="cab.png" style={{ filter: "brightness(1.35)" }} /><CabDials t={t} v={k(t, a, b)} /><Svg>{person(p, RIVAL, pose)}<Lever x={lv[0]} y={lv[1]} ang={ang} s={1.2} /></Svg></Z></AbsoluteFill>;
};
const Hiss: S = ({ t, a, b }) => { // ...Hiss.
  const c = AN.brake_cold.c, r = AN.brake_cold.r[0] - c[0], bite = k(t, a + 0.05, a + 0.3, out), shoe = AN.brake_cold.shoe;
  return <AbsoluteFill style={{ transform: shake(t, 4 * bite) }}><Z t={t} a={a} b={b} z0={1.08} z1={1.14} fx={420} fy={740}><Bg n="brake_cold.jpg" />
    <AbsoluteFill style={{ opacity: k(t, a + 0.3, b + 0.2) * 0.6 }}><Bg n="brake_hot.jpg" /></AbsoluteFill>
    <Svg><g transform={`translate(${c[0]} ${c[1]}) rotate(${-L(0, 900, k(t, a, b + 1.5, out))})`} stroke="#fff" strokeWidth={5} opacity={0.35} fill="none">{[0, 120, 240].map((d) => <path key={d} transform={`rotate(${d})`} d={`M${r * 0.86},0 A${r * 0.86},${r * 0.86} 0 0 1 ${r * 0.6},${r * 0.62}`} />)}</g></Svg>
    <Smoke t={t} x={shoe[0]} y={shoe[1] - 60} col="#fff" size={52} rise={300} wind={150} a={0.75 * bite} seed={3} n={12} />
    <Sparks t={t} x={shoe[0]} y={shoe[1]} a={bite} /></Z></AbsoluteFill>;
};
const Gone: S = ({ t, a, b }) => { // the whole drop turns into heat. Gone.
  const shoe = AN.brake_hot.shoe, gone = k(t, cue("Gone", a) - 0.05, b, lin), c = AN.brake_hot.c, r = AN.brake_hot.r[0] - c[0];
  return <Z t={t} a={a} b={b} z0={1.14} z1={1.0} fx={420} fy={740}><Bg n="brake_hot.jpg" />
    <Svg><g transform={`translate(${c[0]} ${c[1]}) rotate(${-(t - a) * 260})`} stroke="#ffe0a0" strokeWidth={5} opacity={0.5} fill="none">{[0, 120, 240].map((d) => <path key={d} transform={`rotate(${d})`} d={`M${r * 0.86},0 A${r * 0.86},${r * 0.86} 0 0 1 ${r * 0.6},${r * 0.62}`} />)}</g>
      <g stroke="#ffb45a" strokeWidth={7} fill="none" strokeLinecap="round" opacity={0.6}>{[0, 1, 2, 3, 4].map((i) => { const x = 180 + i * 95, y = c[1] - r - 30 - ((t * 190 + i * 70) % 260); return <path key={i} d={`M${x},${y} q22,-26 0,-52 q-22,-26 0,-52`} opacity={1 - ((t * 190 + i * 70) % 260) / 260} />; })}</g>
      {[0, 1, 2, 3].map((i) => <g key={i} opacity={(1 - gone) * k(t, a + 0.4 + i * 0.12, a + 0.6 + i * 0.12)}><Coin x={200 + i * 108} y={420 - i % 2 * 46 - gone * 190 - (t - a) * 22} r={30} spin={t * 3 + i} /></g>)}</Svg>
    <Sparks t={t} x={shoe[0]} y={shoe[1]} a={0.9 * (1 - gone * 0.7)} />
    <Smoke t={t} x={shoe[0] - 30} y={shoe[1] - 90} col="#2a2a30" size={60} rise={520} wind={-90} a={0.55 + 0.3 * gone} seed={5} n={14} />
    <AbsoluteFill style={{ background: "#000", opacity: 0.38 * gone }} /></Z>;
};

/* ================= 5. our man ================= */
const Relax: S = ({ t, a, b }) => { // our man never touches his brakes
  const [w0, w1] = [AN.cab.w0, AN.cab.w1], lv = AN.cab.lever, p: Who = { x: 285, y: 1210, h: 590 }, u = p.h / 100;
  const sip = k(t, a + 0.9, a + 1.25, inOut) * (1 - k(t, b - 0.35, b - 0.05, inOut)), mx = L(p.x - 22 * u, p.x - 6 * u, sip), my = L(p.y - 50 * u, p.y - 73 * u, sip);
  const pose: Pose = { la: arm(p, "l", mx - 8, my + 6), lh: "fist", ra: arm(p, "r", p.x + 19 * u, p.y - 47 * u), mood: "smile", look: [sip > 0.5 ? -0.5 : 0.4, 0], lean: -3, blink: sip > 0.6 || blink(t, 3), bob: Math.sin(t * 2.4) * 0.35 };
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.09} fx={360} fy={700}>
    <AbsoluteFill style={{ clipPath: `polygon(${w0[0]}px ${w0[1]}px, ${w1[0]}px ${w0[1]}px, ${w1[0]}px ${w1[1]}px, ${w0[0]}px ${w1[1]}px)` }}><View t={t} v={120} /><Snow t={t} n={120} seed={8} wind={500} /></AbsoluteFill>
    <Glass w={AN.cab} t={t} /><Bg n="cab.png" style={{ filter: "brightness(1.35)" }} /><CabDials t={t} v={0.45} /><Svg><Lever x={lv[0]} y={lv[1]} ang={-32} s={1.2} cob={k(t, a + 0.3, a + 0.9)} />{person(p, HERO, pose)}<Mug x={mx} y={my} t={t} /></Svg></Z>;
};
const Faster: S = ({ t, a, b }) => // his train keeps speeding up: riding behind the engine as the line rushes past
  <AbsoluteFill style={{ transform: shake(t, 2 + 7 * k(t, a, b)) }}><Z t={t} a={a} b={b} z0={1.0} z1={1.16} fx={380} fy={720}><Run3D s="d" i={14 + (t - a) * 30 * L(1, 1.6, k(t, a, b, lin))} t={t} spray={1.5} />
    <Streaks t={t} a={0.35} y0={700} y1={1150} /></Z><Snow t={t} n={70} seed={11} wind={380} />
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, transparent 40%, rgba(220,30,20,.4) 100%)", opacity: k(t, a + 0.3, b) * (0.6 + 0.4 * Math.sin(t * 14)) }} /></AbsoluteFill>;
const Crowd: S = ({ t, a, b }) => { // everyone waits for the crash
  const hz = AN.yard_a.horizon[1], spot: [number, number, number, number][] = [[120, hz + 450, 480, 0], [365, hz + 360, 390, 1], [600, hz + 460, 500, 2]];
  return <AbsoluteFill style={{ transform: shake(t, 2 + 5 * k(t, a, b)) }}><Z t={t} a={a} b={b} z0={1.02} z1={1.12} fx={360} fy={760}><Bg n="yard_a.jpg" />
    <Svg>{spot.map(([x, y, h, i]) => { const p: Who = { x, y, h }, u = h / 100, up = k(t, a + 0.15 + i * 0.1, a + 0.45 + i * 0.1, out);
      const hand = (s: -1 | 1) => arm(p, s < 0 ? "l" : "r", L(x + s * 16 * u, x + s * (i === 1 ? 19 : 13) * u, up), L(y - 44 * u, y - (i === 1 ? 82 : 68) * u, up), 0, "down");
      const pose: Pose = { la: hand(-1), ra: hand(1), lh: "open", rh: "open", mood: "scared", look: [Math.sin(t * 5 + i) * 0.4, -0.2], sweat: true, lean: Math.sin(t * 17 + i) * 0.8 };
      return person(p, TOWN[i], pose, i); })}</Svg><Snow t={t} n={50} seed={9} /></Z></AbsoluteFill>;
};
const Switch: S = ({ t, a, b }) => { // then he flips one switch
  const base = AN.switch.base, flipT = cue("flips", a), on = k(t, flipT + 0.05, flipT + 0.2, out), ang = L(150, 32, on), r = (ang * Math.PI) / 180;
  const kx = base[0] + Math.sin(r) * 190, ky = base[1] - Math.cos(r) * 190, lab = AN.switch.label, lamp = AN.switch.lamp, come = k(t, a, flipT, out);
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.13} fx={360} fy={640}><Bg n="switch.jpg" />
    <Svg><Txt x={lab[0]} y={lab[1] + 18} s={52} c="#f2f4f6" ls={6}>REGEN</Txt>
      <path d={`M${base[0]},${base[1]} L${kx},${ky}`} stroke={INK} strokeWidth={46} strokeLinecap="round" /><path d={`M${base[0]},${base[1]} L${kx},${ky}`} stroke="#d4d8de" strokeWidth={34} strokeLinecap="round" /><circle cx={kx} cy={ky} r={40} fill={on > 0.5 ? "#2fae5a" : "#d8362a"} stroke={INK} strokeWidth={6} /><circle cx={kx - 12} cy={ky - 12} r={10} fill="#fff" opacity={0.6} />
      <circle cx={lamp[0]} cy={lamp[1]} r={26} fill={on > 0.5 ? "#5aff8a" : "#2a3a2e"} stroke={INK} strokeWidth={4} />{on > 0.5 ? <circle cx={lamp[0]} cy={lamp[1]} r={70} fill="#5aff8a" opacity={0.3} style={{ filter: "blur(14px)" }} /> : null}
      {/* his arm comes in from the lower right */}
      <g transform={`translate(${L(760, kx + 24, come)} ${L(1300, ky + 34, come)})`}><path d="M24,40 L330,520" stroke="#19171a" strokeWidth={46} strokeLinecap="round" />
        <Hand x={44} y={72} ang={212} side="r" u={17} ink={7} skin="#38383e" grip="point" /></g></Svg></Z>;
};
const Hum: S = ({ t, a, b }) => { // ...Hum.
  const f = 112 + (t - a) * 14, tr = trainsAt("a", f)[0], [x, y] = tr.lamps[0], cx = (tr.panto[0] + x) / 2, cy = (tr.panto[1] + y) / 2, on = k(t, a, a + 0.25);
  const up = tr.wire.filter((q) => q[2] > tr.panto[2] + 3).sort((p, q) => p[2] - q[2]);
  return <Z t={t} a={a} b={b} z0={1.45} z1={1.6} fx={cx + 40} fy={cy}><Run3D s="a" i={f} t={t} spray={0.7} />
    <Flow t={t} pts={[[tr.panto[0], tr.panto[1]], ...up.map((q) => [q[0], q[1]] as [number, number])]} speed={0.9} a={on} />
    <Svg>{[0, 1, 2].map((i) => { const q = ((t - a) * 1.7 + i / 3) % 1; return <ellipse key={i} cx={cx} cy={cy} rx={90 + q * 170} ry={50 + q * 100} fill="none" stroke="#bff2ff" strokeWidth={6 * (1 - q)} opacity={(1 - q) * on} />; })}</Svg>
  </Z>;
};

/* ================= 6. the dynamo bike ================= */
const Wheel: React.FC<{ x: number; y: number; r: number; a: number }> = ({ x, y, r, a }) =>
  <g transform={`translate(${x} ${y})`}><circle r={r} fill="none" stroke={INK} strokeWidth={r * 0.17} /><circle r={r} fill="none" stroke="#34363e" strokeWidth={r * 0.1} /><circle r={r * 0.87} fill="none" stroke="#d8dce4" strokeWidth={r * 0.045} />
    <g transform={`rotate(${a})`} stroke="#c4c8d0" strokeWidth={Math.max(1.5, r * 0.018)}>{Array.from({ length: 12 }, (_, i) => <line key={i} x1={0} y1={0} x2={r * 0.86 * Math.cos(i * Math.PI / 6)} y2={r * 0.86 * Math.sin(i * Math.PI / 6)} />)}</g><circle r={r * 0.1} fill="#8a8e96" stroke={INK} strokeWidth={4} /></g>;
const BulbGlow: React.FC<{ x: number; y: number; a: number; r?: number; dir?: number }> = ({ x, y, a, r = 26, dir = 1 }) =>
  <g><path d={`M${x},${y - r * 0.6} L${x + dir * r * 12},${y - r * 3.4} L${x + dir * r * 12},${y + r * 5} L${x},${y + r * 0.6} Z`} fill="#ffe9a0" opacity={0.22 * a} style={{ filter: "blur(10px)" }} /><circle cx={x} cy={y} r={r * 3} fill="#ffe27a" opacity={0.35 * a} style={{ filter: "blur(16px)" }} />
    <path d={`M${x},${y - r} C${x - dir * r * 2},${y - r} ${x - dir * r * 2},${y + r} ${x},${y + r} Z`} fill="#c2c7d0" stroke={INK} strokeWidth={5} /><ellipse cx={x} cy={y} rx={r * 0.48} ry={r} fill={a > 0.5 ? "#fff6c0" : "#8fa0b8"} stroke={INK} strokeWidth={5} /></g>;
const Bike: S = ({ t, a, b }) => { // ever ride a bike with a dynamo lamp?
  const gy = AN.bike.g0[1] + 30, q = k(t, a, b, lin), x = L(150, 430, q), r = 112, back = x - 150, front = x + 165, spin = ((x - 150) / r) * 57.3, on = k(t, cue("dynamo", a), cue("dynamo", a) + 0.25);
  const rider: Who = { x: x - 20, y: gy - 66, h: 420 }, u = rider.h / 100, ped = (x / 40) % (Math.PI * 2), bar: [number, number] = [front - 38, gy - 2 * r - 46];
  const pose: Pose = { la: arm(rider, "l", bar[0] - 14, bar[1]), ra: arm(rider, "r", bar[0], bar[1]), lh: "fist", rh: "fist", ll: [-30 - Math.sin(ped) * 24, 22 - Math.cos(ped) * 20], rl: [46 + Math.sin(ped) * 24, -10 + Math.cos(ped) * 20], lean: 9, mood: "grin", look: [0.8, 0], feet: 1 };
  const frame = `M${back},${gy - r} L${x - 40},${gy - r - 4} L${x - 72},${gy - 2 * r - 8} L${bar[0] - 8},${gy - 2 * r - 18} L${x - 40},${gy - r - 4} M${back},${gy - r} L${x - 72},${gy - 2 * r - 8} M${front},${gy - r} L${bar[0]},${bar[1]} M${x - 72},${gy - 2 * r - 8} l-6,-26`;
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.08} fx={360} fy={620}><Bg n="bike.jpg" />
    <Svg><Wheel x={back} y={gy - r} r={r} a={spin} /><Wheel x={front} y={gy - r} r={r} a={spin} />
      <path d={frame} stroke={INK} strokeWidth={22} fill="none" strokeLinecap="round" strokeLinejoin="round" /><path d={frame} stroke="#2f8a6a" strokeWidth={13} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      {person(rider, TOWN[1], pose, 1, false)}
      <BulbGlow x={front + 24} y={gy - 2 * r - 6} a={on} r={22} />
      <path d={`M${front - 62},${gy - 2 * r + 20} q40,-40 86,-26`} stroke={INK} strokeWidth={4} fill="none" /><rect x={front - 82} y={gy - 2 * r + 12} width={26} height={52} rx={11} fill="#b9bec8" stroke={INK} strokeWidth={5} transform={`rotate(-30 ${front - 69} ${gy - 2 * r + 38})`} /></Svg><Snow t={t} n={70} seed={10} /></Z>;
};
const Dynamo: S = ({ t, a, b }) => { // it drags on the wheel and lights the bulb
  const press = k(t, a + 0.05, a + 0.4, out), lit = k(t, cue("lights", a) - 0.05, cue("lights", a) + 0.15), slow = L(420, 190, k(t, a + 0.3, b, lin));
  const cx = 300, cy = 1010, R = 440, dynAng = -62, px = cx + Math.cos((dynAng * Math.PI) / 180) * (R + 70 - press * 22), py = cy + Math.sin((dynAng * Math.PI) / 180) * (R + 70 - press * 22);
  return <AbsoluteFill style={{ transform: shake(t, press * 1.6) }}><Z t={t} a={a} b={b} z0={1.0} z1={1.07} fx={450} fy={600}><Bg n="bike.jpg" style={{ transform: "scale(1.5)", filter: "blur(5px) brightness(.85)" }} />
    <Svg><Wheel x={cx} y={cy} r={R} a={(t - a) * slow} />
      <g transform={`translate(${px} ${py}) rotate(${dynAng + 90})`}><rect x={-46} y={-76} width={92} height={132} rx={30} fill="#c2c7d0" stroke={INK} strokeWidth={8} /><rect x={-30} y={-66} width={18} height={108} rx={9} fill="#fff" opacity={0.5} />
        <rect x={-30} y={52} width={60} height={36} rx={10} fill="#3a3c44" stroke={INK} strokeWidth={7} />{[0, 1, 2, 3].map((i) => <line key={i} x1={-24 + ((i * 16 + t * 190) % 56)} y1={54} x2={-24 + ((i * 16 + t * 190) % 56)} y2={86} stroke="#c2c7d0" strokeWidth={5} />)}</g>
      <path d={`M${px - 10},${py - 70} C${px - 40},${py - 230} ${px + 60},${py - 260} 566,${262}`} stroke={INK} strokeWidth={9} fill="none" />
      <BulbGlow x={586} y={262} a={lit} r={56} dir={-1} />
      {press > 0.9 ? [0, 1, 2].map((i) => <path key={i} d={`M${px - 110 - i * 8},${py + 40 + i * 36} q-26,14 -52,6`} stroke="#fff" strokeWidth={8} fill="none" strokeLinecap="round" opacity={0.5 + 0.5 * Math.sin(t * 22 + i * 2)} />) : null}</Svg>
    {lit > 0.5 ? <Flow t={t} pts={[[px - 10, py - 70], [px - 12, py - 190], [px + 30, py - 232], [566, 262]]} speed={1.3} n={5} col="#ffd86a" wire={false} /> : null}</Z></AbsoluteFill>;
};

/* ================= 7. motors become generators ================= */
const Motors: S = ({ t, a, b }) => { // his motors do the same
  const f = 124 + (t - a) * 6, tr = trainsAt("a", f)[0], [wx, wy] = tr.wheels[0], cx = 300, cy = 735, spin = (t - a) * 420, xray = k(t, a + 0.2, a + 0.55);
  return <Z t={t} a={a} b={b} z0={1.12} z1={1.22} fx={wx - 60} fy={wy}><Run3D s="a" i={f} t={t} spray={0.6} />
    <Svg><g opacity={xray}><path d={`M${wx},${wy} L${cx + 92},${cy - 92}`} stroke="#8fe8ff" strokeWidth={6} /><circle cx={wx} cy={wy} r={24} fill="none" stroke="#8fe8ff" strokeWidth={6} />
      <circle cx={cx} cy={cy} r={130} fill="rgba(10,30,54,.92)" stroke="#8fe8ff" strokeWidth={7} />
      <circle cx={cx} cy={cy} r={90} fill="none" stroke="#e0a04a" strokeWidth={23} strokeDasharray="23 12" />
      <g transform={`translate(${cx} ${cy}) rotate(${spin})`}><circle r={66} fill="#b9c0cc" stroke={INK} strokeWidth={6} />{[0, 45, 90, 135].map((d) => <rect key={d} x={-61} y={-8} width={122} height={16} rx={8} fill="#6a7280" transform={`rotate(${d})`} />)}<circle r={21} fill="#e8ecf2" stroke={INK} strokeWidth={5} /></g>
      {[0, 1, 2, 3].map((i) => { const an = i * 1.57 + t * 7; const x = cx + Math.cos(an) * 110, y = cy + Math.sin(an) * 110; return <path key={i} d={`M${x - 8},${y - 26} l20,0 l-12,22 l15,0 l-30,34 l9,-25 l-13,0 z`} fill="#ffe25a" stroke={INK} strokeWidth={3.5} opacity={k(t, a + 0.55, a + 0.75) * (0.55 + 0.45 * Math.sin(t * 19 + i * 2))} />; })}</g></Svg>
  </Z>;
};
const Regen: S = ({ t, a, b }) => { // they slow the train and make electricity
  const f = 40 + (t - a) * 20, tr = trainsAt("a", f)[0], on = k(t, cue("make", a) - 0.1, cue("make", a) + 0.2), v = Math.round(L(78, 48, k(t, a, b, lin)));
  const up = tr.wire.filter((q) => q[2] > tr.panto[2] + 3).sort((p, q) => p[2] - q[2]);
  return <Z t={t} a={a} b={b} z0={1.05} z1={1.13} fx={360} fy={600}><Run3D s="a" i={f} t={t} />
    <Flow t={t} pts={[[tr.panto[0], tr.panto[1]], ...up.map((q) => [q[0], q[1]] as [number, number])]} speed={0.8} a={on} />
    <Svg><g transform="translate(150 230)"><rect x={-110} y={-62} width={220} height={132} rx={22} fill="#1c222c" stroke={INK} strokeWidth={6} /><Txt x={0} y={20} s={74} c={v < 60 ? "#7fe6a0" : "#f2f4f6"}>{v}</Txt><Txt x={0} y={54} s={27} c="#9aa4b4">km/h</Txt></g></Svg>
  </Z>;
};
/* ================= 8. payday ================= */
const Paid: S = ({ t, a, b }) => { // our man gets paid to brake
  const hz = AN.yard_a.horizon[1], p: Who = { x: 225, y: hz + 520, h: 560 }, u = p.h / 100, r: Who = { x: 575, y: hz + 455, h: 500 }, ru = r.h / 100;
  const pose: Pose = { la: arm(p, "l", p.x - 12 * u, p.y - 47 * u), ra: arm(p, "r", p.x + 14 * u, p.y - 47 * u), lh: "open", rh: "open", mood: "laugh", bob: Math.abs(Math.sin(t * 8)) * 0.9, talk: false };
  const rp: Pose = { la: arm(r, "l", r.x - 22 * ru, r.y - 55 * ru), ra: arm(r, "r", r.x + 8 * ru, r.y - 80 * ru, 0, "down"), lh: "open", rh: "flat", mood: "sad", look: [-0.8, 0.1], sweat: true, blink: blink(t, 8) };
  return <Z t={t} a={a} b={b} z0={1.02} z1={1.1} fx={300} fy={720}><Bg n="yard_a.jpg" />
    <Smoke t={t} x={r.x + 90} y={r.y - 90} col="#3a3a40" size={34} rise={330} a={0.6} seed={8} />
    <Svg>{person(r, RIVAL, rp)}{person(p, HERO, pose)}
      {Array.from({ length: 22 }, (_, i) => { const q = ((t - a) * 1.05 + i * 0.137) % 1.3, x = (i % 2 ? 30 + random(`pay${i}`) * 90 : 340 + random(`pay${i}`) * 90), y = -60 + q * 880; return y < p.y - 46 * u ? <Coin key={i} x={x} y={y} r={22} spin={t * 9 + i} /> : null; })}
      {Array.from({ length: Math.min(12, Math.floor((t - a) * 14)) }, (_, i) => <Coin key={"h" + i} x={p.x - 62 + (i % 5) * 34} y={p.y - 48 * u - Math.floor(i / 5) * 19} r={19} spin={0.17 * i} />)}</Svg>
    <Snow t={t} n={30} seed={11} /></Z>;
};
const MapShot: S = ({ t, a, b }) => { // that part is real
  const pts: [number, number][] = AN.map.route, q = k(t, a + 0.05, b - 0.45, inOut), n = q * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(n)), f = n - i;
  const head: [number, number] = [L(pts[i][0], pts[i + 1][0], f), L(pts[i][1], pts[i + 1][1], f)], d = "M" + [...pts.slice(0, i + 1), head].map((p) => p.join(",")).join(" L");
  const pin = (p: number[], name: string, s: number, dy: number, dx = 0) => <g transform={`translate(${p[0]} ${p[1]}) scale(${s})`}><path d="M0,0 C-26,-34 -26,-62 0,-62 C26,-62 26,-34 0,0 Z" fill="#d8362a" stroke={INK} strokeWidth={5} /><circle cy={-42} r={10} fill="#fff" />
    <g transform={`translate(${dx} ${dy})`}><rect x={-98} y={-30} width={196} height={52} rx={10} fill="#fff" stroke={INK} strokeWidth={5} /><Txt x={0} y={9} s={32}>{name}</Txt></g></g>;
  const country = (x: number, y: number, name: string, o: number) => <text x={x} y={y} textAnchor="middle" fontFamily="Arial Black, Arial" fontWeight={900} fontSize={54} letterSpacing={8} fill="#fff" stroke={INK} strokeWidth={9} paintOrder="stroke" opacity={o}>{name}</text>;
  return <Z t={t} a={a} b={b} z0={1.05} z1={1.0} fx={360} fy={640}><Bg n="map.jpg" />
    <Svg><path d={d} stroke={INK} strokeWidth={22} fill="none" strokeLinecap="round" strokeLinejoin="round" /><path d={d} stroke="#ffd23a" strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M135,690 C220,610 340,490 650,200" stroke="#fff" strokeWidth={5} strokeDasharray="18 16" fill="none" opacity={0.75} />
      {country(500, 545, "SWEDEN", k(t, a, a + 0.25))}{country(205, 290, "NORWAY", k(t, a + 0.25, a + 0.5))}
      {pin(pts[0], "KIRUNA", 1, -100, -130)}{q > 0.93 ? pin(pts[pts.length - 1], "NARVIK", k(q, 0.93, 1), 55, 26) : null}
      <circle cx={head[0]} cy={head[1]} r={15} fill="#fff" stroke={INK} strokeWidth={5} /></Svg></Z>;
};
const Home: S = ({ t, a, b }) => { // loaded train goes down, its power hauls the empty one back up
  const f = (t - a) * 30, [down, climb] = trainsAt("c", f), on = k(t, a + 0.35, a + 0.7);
  const far = (tr: typeof down) => tr.wire.filter((q) => q[2] > tr.panto[2] + 3 && q[2] < 62).sort((p, q) => p[2] - q[2]).map((q) => [q[0], q[1]] as [number, number]);
  const wave = k(t, b - 1.5, b - 1.1, out), p: Who = { x: 175, y: L(1900, 1275, wave), h: 600 }, u = p.h / 100;
  return <Z t={t} a={a} b={b} z0={1.1} z1={1.0} fx={360} fy={700}><Run3D s="c" i={f} t={t} />
    <Flow t={t} pts={[[down.panto[0], down.panto[1]], ...far(down), ...far(climb).reverse(), [climb.panto[0], climb.panto[1]]]} speed={0.55} n={15} a={on} />
    <Svg>{wave > 0 ? person(p, HERO, { ra: arm(p, "r", p.x + 30 * u + Math.sin(t * 9) * 26, p.y - 92 * u, 0, "down"), la: arm(p, "l", p.x - 17 * u, p.y - 45 * u), rh: "open", mood: "grin", look: [0.5, -0.3] }) : null}</Svg>
    <Snow t={t} n={45} seed={12} /></Z>;
};
/* ---------- the edit ---------- */
// [phrase that starts the shot, shot, optional sun flare x, y, strength]
// no painted-on sun flare: in the photo-real shots the sun stands behind the camera
const SUN: Look = { motes: 28 }, LOW: Look = { motes: 24 }, PEAK: Look = { motes: 28 }, NIGHT: Look = { night: true, motes: 26 };
const SHOTS: [string, S, Look?][] = [
  ["", Hook1, SUN], ["hauling", Hook2, SUN], ["and instead", Hook3, SUN], ["Everyone calls", Dreamer, LOW], ["Heavy trains", Power], ["Sixtyeight", Wagons, LOW], ["Buy", Buy, LOW], ["Port and", Bet, LOW],
  ["Dawn", Dawn, PEAK], ["Two giant", Tip, PEAK], ["Twenty", Speed], ["All that", Runaway, SUN], ["The rival slams", RivalBrake], ["Hiss", Hiss], ["The whole", Gone], ["Our man never", Relax],
  ["His train", Faster], ["Everyone waits", Crowd, LOW], ["Then", Switch], ["Hum", Hum], ["Ever ride", Bike, NIGHT], ["It drags", Dynamo, NIGHT], ["His motors", Motors, SUN], ["They slow", Regen, SUN],
  ["Our man gets", Paid, LOW], ["That part", MapShot, { motes: 14 }], ["Swedens", Home, SUN],
];
export const CUTS = SHOTS.map(([p]) => (p ? cue(p) - 0.04 : 0)).concat(ORE_FRAMES / 30);

export const Ore: React.FC<{ noCaps?: boolean; at?: number; bg?: string }> = ({ noCaps, at, bg = "orefx" }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, CUTS.findIndex((c, j) => t >= c && t < CUTS[j + 1])), idx = Math.min(i, SHOTS.length - 1), [, Sc, look] = SHOTS[idx];
  const punch = idx ? 1 - k(t, CUTS[idx], CUTS[idx] + 0.2) : 0;
  return (
    <BG.Provider value={bg}><StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("mix.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, filter: "contrast(1.05) saturate(1.02)", ["--rim" as string]: look?.night ? "rgba(150,190,255,.85)" : undefined }}><Sc t={t} a={CUTS[idx]} b={CUTS[idx + 1]} /></AbsoluteFill>
        <FilmLook t={t} {...look} />
        {noCaps ? null : <Captions />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider></BG.Provider>
  );
};
