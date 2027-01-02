// Flat 2D stickman (ink outline, round head ~1/3 of height) with real layered garments, for realistic Blender backgrounds.
// Units: everything is in screen px; a person is placed by feet point (x,y) and pixel height h.
import React from "react";

export type Cam = { M: number[][]; f: number; w: number; h: number; /** lens shift in px (Blender shift_x/y * 720), default 0 */ ox?: number; oy?: number };
export type P3 = [number, number, number];
/** Blender world point -> composition px (720x1280) + depth */
export const proj = (c: Cam, p: P3): [number, number, number] => {
  const m = c.M, x = m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2] + m[0][3], y = m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2] + m[1][3], z = m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2] + m[2][3];
  return [c.w / 2 + (c.ox ?? 0) + (c.f * x) / -z, c.h / 2 + (c.oy ?? 0) - (c.f * y) / -z, -z];
};
/** feet point + pixel height of a person of height `hm` metres standing at world (x,y) */
export const stand = (c: Cam, x: number, y: number, hm = 1.75) => { const a = proj(c, [x, y, 0]), b = proj(c, [x, y, hm]); return { x: a[0], y: a[1], h: a[1] - b[1] }; };
/** polygon clip-path from world points */
export const poly = (c: Cam, pts: P3[]) => `polygon(${pts.map((p) => { const q = proj(c, p); return `${q[0].toFixed(1)}px ${q[1].toFixed(1)}px`; }).join(",")})`;

export const INK = "#141210";
/** Character look levels (Arghya): false = V1 cartoon person, true = V2 true stickman (2026-12-20), "v2.1" = V2 + real hands + story-fit shoes,
 *  "v2.2" = V2.1 + round egg head/body, dot eyes + strong brows (TalesInMotion-type figure, own clothes).
 *  "v1.1" (2026-12-24) = the V1 cartoon person + V2.x additions: real hands, story shoes, reaction brows + mood eyes, blush, cel shading.
 *  V1 (false) is kept unchanged. Wrap a scene in <StickLook.Provider value>. */
export type Look = boolean | "v1.1" | "v2.1" | "v2.2";
export const StickLook = React.createContext<Look>(false);
const lvOf = (l: Look) => (l === "v2.2" ? 3 : l === "v2.1" ? 2 : l === "v1.1" ? 0 : l ? 1 : 0);
/** total leg length (u = height/100) of a V2.2 figure; pass to walk() as its 5th argument (V1-V2.1 use 40) */
export const LEG22 = 30;
// V1.1 shares V2.2's shoulder points, so arm()/handAt() in scenes work for both
const wideSh = (l: Look) => l === "v1.1" || lvOf(l) >= 3, SHX = (l: Look) => (wideSh(l) ? 11 : 8), SHY = (l: Look) => (wideSh(l) ? 62 : 64);
/** outline weight multiplier for Stick2D (default 1); limbs grow 40% as much */
export const InkScale = React.createContext(1);
/** Arghya 2026-12-20: default outline weight for all new videos (wrap scenes in <InkScale.Provider value={V2_INK}>) */
export const V2_INK = 1.4;
type Seg = [number, number]; // [upper, lower] absolute angles in degrees, 0 = straight down, +90 = screen right
export type Grip = "relaxed" | "open" | "fist" | "point" | "shake" | "flat";
export type Pose = { /** frightened or shouting mouth, corners down; number = how wide open */ fear?: number; /** legs keep their length when the hips drop (kneeling) */ rigid?: boolean; /** feet raised, left and right (walking away from or toward the camera) */ lift?: [number, number]; /** tool in a hand and its angle (0 = head up) */ tool?: { kind: "shovel" | "pulaski"; side: "l" | "r"; a: number }; turn?: number; la?: Seg; ra?: Seg; ll?: Seg; rl?: Seg; look?: [number, number]; mood?: Mood; blink?: boolean; bob?: number; lean?: number; feet?: 1 | -1; lh?: Grip; rh?: Grip; sweat?: boolean; softElbow?: boolean; talk?: boolean /* mouth open this frame; lip flaps must NEVER change the mood */; fog?: number /* glasses steamed up 0..1 */; badgeAt?: [number, number, number] /* badge centre in body % + tilt */; noBadge?: boolean };
export type Mood = "smile" | "grin" | "o" | "shock" | "frown" | "smirk" | "flat" | "worry" | "angry" | "sad" | "laugh" | "scared";
export type ShoeStyle = "leather" | "sneaker" | "boot" | "sandal" | "geta" | "barefoot";
export type Outfit = {
  skin?: string;
  shirt: string; collar?: boolean; sleeve: "rolled" | "long" | "short"; tie?: string; bow?: string;
  vest?: string; jacket?: string; coat?: string; lapel?: boolean; buttons?: number;
  pants: string; belt?: string; shoes: string;
  hair?: "whiteSides" | "slick" | "none"; hairColor?: string; mustache?: string; glasses?: boolean; brows?: string;
  hat?: "fedora" | "cap" | "hard" | "beanie" | "trapper" | "bowler" | "naval" | "flat" | "fire" | "top" | "helmet" | "bonnet" | "knit" | "paper" | "none"; hatColor?: string; /** reflective band across a vest/jacket (hi-vis) */ stripe?: string; collarUp?: boolean; shade?: number;
  /** V2.1+: story-fit footwear (default leather) + accent colour (laces/stripe/strap) */
  shoeStyle?: ShoeStyle; shoeAccent?: string;
  /** V2.2: closed high-collar jacket (gakuran) instead of the V opening */
  closed?: boolean;
  /** V2.2: cloth band over the eyes (colour) and gold/black button colour for jackets */
  blindfold?: string; buttonColor?: string;
  /** V1.2: short beard (colour) around the jaw, neck scarf (colour) with a hanging tail */
  beard?: string; scarf?: string;
  /** escape fire Short: glove colour, canvas pack (colour), cloth on the upper arms (rolled = cuff above the elbow), work shirt (collar, placket, flap pockets, belt) */
  gloves?: string; pack?: string; armCloth?: "rolled" | "long"; work?: boolean; hairLow?: boolean;
  /** V1.2 sheet body only: notched lapels + long tie on a coat, sewn-on patches, judge's robe, shop apron, fire coat bands (colour), big bushy moustache, dark glasses, hair on top (colour) */
  suit?: boolean; patches?: boolean; robe?: boolean; apron?: string; turnout?: string; bushy?: boolean; shades?: boolean; top?: string;
  /** airport Short: pinstripes (colour), gold wristwatch, gold name badge (two lines), seen from behind, dress instead of coat + trousers, pearls, hair up with a bun (colour), close-cropped hair (colour), belted trench coat, country pin, fountain pen in a hand, thick round glasses, white of the eyes (dark skin) */
  stripes?: string; watch?: string; badge?: [string, string]; back?: boolean; dress?: string; pearls?: boolean; bun?: string; crop?: string; trench?: boolean; flag?: "BR" | "GB" | "NG" | "CH" | "US"; pen?: "l" | "r"; round?: string; eyeWhite?: boolean; /** low dress shoes instead of laced boots (sheet body) */ low?: boolean;
  /** Plimsoll line Short (1870s): long full beard (colour; add mustache), side whiskers (colour), shawl (colour), full judge's wig, monocle, load line mark printed on the shirt (colour), sideways stripes (colour), knitted jersey, constable's belt + collar */
  full?: string; chops?: string; shawl?: string; wig?: boolean; monocle?: boolean; mark?: string; hoops?: string; jersey?: boolean; police?: boolean; /** floor-length dress */ gown?: boolean;
};

const rad = (d: number) => (d * Math.PI) / 180;
const pt = (x: number, y: number, a: number, l: number): [number, number] => [x + Math.sin(rad(a)) * l, y + Math.cos(rad(a)) * l];
const Limb: React.FC<{ a: [number, number]; b: [number, number]; c: [number, number]; w: number; color: string; ink: number; to?: number }> = ({ a, b, c, w, color, ink, to = 1 }) => {
  const c2: [number, number] = [b[0] + (c[0] - b[0]) * to, b[1] + (c[1] - b[1]) * to];
  const d = `M${a[0]},${a[1]} L${b[0]},${b[1]} L${c2[0]},${c2[1]}`;
  return <><path d={d} stroke={INK} strokeWidth={w + ink * 2} fill="none" strokeLinecap="round" strokeLinejoin="round" /><path d={d} stroke={color} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" /></>;
};

/* ---------- V2.1: real hands + story-fit shoes ---------- */
const mix = (hex: string, k: number) => { // k>0 toward white, k<0 toward black
  const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.round(k >= 0 ? v + (255 - v) * k : v * (1 + k)));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
};
type FS = [number, number, number, number]; // finger: base x, angle deg (+ = toward thumb side), length, curl deg
const FG: Record<Grip, { fingers: FS[]; thumb: [number, number, number, number, number]; fist?: number; idx?: number; seam?: boolean }> = {
  open: { fingers: [[2.4, 20, 4.4, 0], [0.8, 7, 4.9, 0], [-0.8, -7, 4.4, 0], [-2.4, -20, 3.5, 0]], thumb: [2.8, 2.2, 55, 3.8, -8] },
  flat: { fingers: [[2.4, 4, 4.4, 0], [0.8, 1, 4.9, 0], [-0.8, -1, 4.4, 0], [-2.4, -4, 3.5, 0]], thumb: [2.8, 2.4, 22, 3.6, 0], seam: true },
  relaxed: { fingers: [[2.4, 10, 3.6, 30], [0.8, 4, 4.0, 32], [-0.8, -2, 3.6, 34], [-2.4, -8, 2.9, 36]], thumb: [2.8, 2.2, 28, 3.2, 14], seam: true },
  shake: { fingers: [[2.4, 4, 4.6, 40], [0.8, 0, 5.0, 42], [-0.8, -3, 4.6, 44], [-2.4, -6, 3.7, 46]], thumb: [2.6, 1.6, 78, 4.4, -12], seam: true },
  fist: { fingers: [], thumb: [2.6, 1.8, 20, 3.6, 40], fist: 6.2 },
  point: { fingers: [[1.8, 2, 5.4, 0]], thumb: [2.6, 1.8, 20, 3.6, 40], fist: 5.6, idx: 1 },
};
const dirv = (a: number): [number, number] => [Math.sin((a * Math.PI) / 180), Math.cos((a * Math.PI) / 180)];
/** a hand at wrist (x,y); ang = forearm direction (0 = down, +90 = screen right); fingers point that way. u = person height/100. */
export const HAND_K = 1.04; // hand size (was 1.18; owner asked for ~12% smaller, 2026-12-22)
export const Hand: React.FC<{ x: number; y: number; ang: number; side: "l" | "r"; u: number; ink: number; skin: string; grip?: Grip }> = ({ x, y, ang, side, u, ink, skin, grip = "relaxed" }) => {
  const g = FG[grip], th = -ang, K = HAND_K;
  let m = side === "l" ? 1 : -1;
  if ((grip === "shake" || grip === "point") && Math.abs(Math.sin((th * Math.PI) / 180)) > 0.35) m = Math.sin((th * Math.PI) / 180) > 0 ? -1 : 1; // thumb up
  const hi = Math.min(ink * 0.42, 0.9 * u) / (u * K), fw = 1.5;
  const fingers = g.fingers.map(([x0, a, len, curl], i) => { const p1 = dirv(a), p2 = dirv(a + curl), l1 = len * 0.55, l2 = len * 0.45, b: [number, number] = [x0, 4.6 - (g.fist ? 1.2 : 0)];
    const e1 = [b[0] + p1[0] * l1, b[1] + p1[1] * l1], e2 = [e1[0] + p2[0] * l2, e1[1] + p2[1] * l2];
    return { d: `M${b[0]},${b[1]} L${e1[0]},${e1[1]} L${e2[0]},${e2[1]}`, i }; });
  const [tx, ty, ta, tl, tc] = g.thumb, t1 = dirv(ta), t2 = dirv(ta + tc), te1 = [tx + t1[0] * tl * 0.55, ty + t1[1] * tl * 0.55], te2 = [te1[0] + t2[0] * tl * 0.45, te1[1] + t2[1] * tl * 0.45];
  const thumb = `M${tx},${ty} L${te1[0]},${te1[1]} L${te2[0]},${te2[1]}`;
  const f = g.fist, palm = f ? `M-3,-0.2 Q-3.6,${f * 0.55} -2.9,${f} Q0,${f + 0.7} 2.9,${f} Q3.6,${f * 0.55} 3,-0.2 Q0,-0.8 -3,-0.2 Z` : "M-2.9,-0.2 Q-3.5,2.4 -3,5.2 Q0,5.9 3,5.2 Q3.5,2.4 2.9,-0.2 Q0,-0.8 -2.9,-0.2 Z";
  const parts = <>{fingers.map((q) => <path key={q.i} d={q.d} />)}<path d={thumb} /></>;
  return <g transform={`translate(${x} ${y}) rotate(${th}) scale(${m * u * K} ${u * K})`} strokeLinecap="round" strokeLinejoin="round">
    <g stroke={INK} fill={INK} strokeWidth={fw + hi * 2}><path d={palm} strokeWidth={hi * 2} />{parts}</g>
    <g stroke={skin} fill="none" strokeWidth={fw}>{parts}</g>
    <path d={palm} fill={skin} stroke="none" />
    {g.seam ? g.fingers.slice(1).map((q, i) => { const a = dirv((g.fingers[i][1] + q[1]) / 2), l = Math.min(g.fingers[i][2], q[2]) * 0.62; return <path key={i} d={`M${(g.fingers[i][0] + q[0]) / 2},4.4 l${a[0] * l},${a[1] * l}`} stroke={INK} strokeWidth={0.28} fill="none" />; }) : null}
    {f ? [0.58, 0.8].map((k, i) => <path key={i} d={`M-2.5,${f * k} Q-0.4,${f * k + 0.5} 1.6,${f * k}`} stroke={INK} strokeWidth={0.3} fill="none" />) : null}
    {f ? <><path d={thumb} stroke={INK} strokeWidth={fw + hi * 2} fill="none" /><path d={thumb} stroke={skin} strokeWidth={fw} fill="none" /></> : null}
  </g>;
};

/** foot at ankle point (x,y) (the leg end), toe points to screen direction dir (+1 right / -1 left). */
export const Shoe: React.FC<{ x: number; y: number; dir: number; u: number; ink: number; color: string; style?: ShoeStyle; accent?: string; skin: string }> = ({ x, y, dir, u, ink, color, style = "leather", accent = "#e8e4dc", skin }) => {
  const w = Math.min(ink * 0.7, 1.4 * u) / u, S = { stroke: INK, strokeWidth: w, strokeLinejoin: "round" as const }, dk = mix(color, -0.45), lt = mix(color, 0.22);
  const sole = (c: string, t = 1.1) => <path d={`M-3,${2.6 - t} L8.6,${2.6 - t} Q9,${2.6 - t} 9,2.2 L9,2.6 L-3,2.6 Z`} fill={c} {...S} />;
  const shoe = {
    leather: <><path d="M-2.8,2.2 L-3,-2.6 Q-2.8,-4.4 -0.8,-4.4 L1.4,-3.4 Q4,-3 6.2,-1.4 Q8.8,0.2 8.8,2.2 Z" fill={color} {...S} /><path d="M3.8,-2.6 Q6.4,-1.2 5.6,2" fill="none" stroke={dk} strokeWidth={0.5} /><path d="M0.4,-3.5 l1.2,1.2 M1.8,-3.1 l1.2,1.2" stroke={lt} strokeWidth={0.5} /><path d="M-2.6,-0.4 Q3,-1.4 8,0.4" fill="none" stroke="rgba(255,255,255,.28)" strokeWidth={0.7} />{sole(dk)}</>,
    sneaker: <><path d="M-2.8,1.6 L-3.2,-4.8 Q-3,-6 -1.2,-5.8 L1,-4.2 Q4.2,-3.4 6.6,-1.4 Q9,0.2 9,1.6 Z" fill={color} {...S} /><path d="M5.2,-0.8 Q8.2,-0.6 9,1.4 L5.4,1.6 Z" fill="#f4f1ea" stroke={INK} strokeWidth={w * 0.7} strokeLinejoin="round" /><path d="M-0.4,-4.6 l2,0.9 M0.8,-3.7 l2.2,1 M2,-2.9 l2.2,1" stroke="#fff" strokeWidth={0.7} /><path d="M-2.6,-0.6 L3.6,-1 L-2.6,1" fill={accent} stroke="none" opacity={0.9} />{sole("#f4f1ea", 1.7)}</>,
    boot: <><path d="M-2.9,2.2 L-3.2,-10 L2.6,-10 L2.8,-3.2 Q6,-2.6 8,-0.6 Q9.2,0.4 9,2.2 Z" fill={color} {...S} /><path d="M-3.2,-8.2 L2.6,-8.2" stroke={dk} strokeWidth={0.7} /><path d="M-3.1,-5 L2.7,-5" stroke={dk} strokeWidth={0.5} /><path d="M-2.8,-1.2 Q3,-2.2 8.6,0.2" fill="none" stroke="rgba(255,255,255,.2)" strokeWidth={0.7} />{sole(dk, 1.3)}<path d="M-3,2.6 L-0.4,2.6 L-0.4,3.4 L-3,3.4 Z" fill={dk} {...S} /></>,
    sandal: <><ellipse cx={2.8} cy={0.8} rx={5.8} ry={1.9} fill={skin} {...S} /><path d="M-2.8,2.2 L8.4,2.2 L8.2,2.9 L-2.6,2.9 Z" fill={color} {...S} /><path d="M0.4,0.2 L3,-1.8 L5.2,0.4" fill="none" stroke={accent} strokeWidth={1.1} strokeLinecap="round" /></>,
    geta: <><ellipse cx={2.8} cy={-0.2} rx={5.8} ry={1.9} fill={skin} {...S} /><path d="M-3,1.2 L8.6,1.2 L8.6,2.3 L-3,2.3 Z" fill="#b88a58" {...S} /><path d="M-1.6,2.3 L0.4,2.3 L0.4,3.6 L-1.6,3.6 Z M5.4,2.3 L7.4,2.3 L7.4,3.6 L5.4,3.6 Z" fill="#9a6e40" {...S} /><path d="M1.6,1.2 L4.6,-1.6 L6.4,1.2" fill="none" stroke={accent} strokeWidth={1.1} strokeLinecap="round" /></>,
    barefoot: <><path d="M-2.4,2.4 L-2.6,-2 Q-2.2,-3.4 -0.6,-3.2 L1.8,-2.2 Q5.8,-1.6 8,0.4 Q8.6,1.4 8,2.4 Z" fill={skin} {...S} /><path d="M6.4,0.4 l1,1.8 M5,0 l1,2" stroke={INK} strokeWidth={0.35} /></>,
  }[style];
  return <g transform={`translate(${x} ${y - 1.6 * u}) scale(${dir * u} ${u})`}>{shoe}</g>;
};

/** Hand position helper so scenes can attach props. Same math as the drawing. */
export const handAt = (x: number, y: number, h: number, side: "l" | "r", seg: Seg = [8, 8], bob = 0, look: Look = false) => {
  const u = h / 100, sx = x + (side === "l" ? -1 : 1) * SHX(look) * u, sy = y - SHY(look) * u + bob * u;
  const e = pt(sx, sy, side === "l" ? -seg[0] : seg[0], 16 * u); return pt(e[0], e[1], side === "l" ? -seg[1] : seg[1], 15 * u);
};

export const Stick2D: React.FC<{ x: number; y: number; h: number; o: Outfit; pose?: Pose; flip?: boolean; shadow?: boolean; children?: React.ReactNode; front?: React.ReactNode }> = ({ x, y, h, o, pose = {}, shadow = true, children, front }) => {
  const look = React.useContext(StickLook), v11 = look === "v1.1", stick = v11 ? false : look, lv = lvOf(look), v21 = lv >= 2, v22 = lv >= 3;
  const hands = v21 || v11, emo = v22 || v11; // hands + shoes; peach skin, shading, blush, jacket/blindfold extras
  const ik = React.useContext(InkScale), limbK = 1 + (ik - 1) * 0.4;
  const u = h / 100, ink = (1.6 * u > 1.6 ? 1.6 * u : 1.6) * ik, bob = (pose.bob ?? 0);
  const skin = o.skin ?? (emo ? "#f4d8bc" : "#ffffff"), gid = React.useId().replace(/[^a-zA-Z0-9]/g, "");
  const la = pose.la ?? [8, 6], ra = pose.ra ?? [8, 6], ll = pose.ll ?? [3, 0], rl = pose.rl ?? [3, 0];
  const LG = (v22 ? LEG22 : 40) / 2 * u, SX = SHX(look) * u;
  const hipY = y - 2 * LG + bob * u, neckY = y - (v22 ? 67 : 70) * u + bob * u, shY = y - SHY(look) * u + bob * u;
  const lh: [number, number] = [x - (v22 ? 6 : 5) * u, hipY], rh: [number, number] = [x + (v22 ? 6 : 5) * u, hipY];
  const lk = pt(lh[0], lh[1], -ll[0], LG), lf = pt(lk[0], lk[1], -ll[1], LG - bob * u * 0.5);
  const rk = pt(rh[0], rh[1], rl[0], LG), rf = pt(rk[0], rk[1], rl[1], LG - bob * u * 0.5);
  const ls: [number, number] = [x - SX, shY], rs: [number, number] = [x + SX, shY];
  const le = pt(ls[0], ls[1], -la[0], 16 * u), lw = pt(le[0], le[1], -la[1], 15 * u);
  const re = pt(rs[0], rs[1], ra[0], 16 * u), rw = pt(re[0], re[1], ra[1], 15 * u);
  const headY = y - (v22 ? 83 : stick ? 88 : 85) * u + bob * u, hr = (v22 ? 17.5 : 15) * u, hx = v22 ? hr * 1.06 : hr; // hx = head half-width
  const lean = pose.lean ?? 0;
  // torso egg (shirt), width 22, from neck to hip+4
  const tw = (v22 ? 15.5 : stick ? 8 : 11) * u, tTop = neckY - 1 * u, tBot = hipY + (stick ? 2 : 5) * u, TH = tBot - tTop;
  const egg = v22 ? `M${x},${tTop} C${x + tw * 0.72},${tTop} ${x + tw},${tTop + TH * 0.3} ${x + tw},${tTop + TH * 0.62} C${x + tw},${tTop + TH * 0.9} ${x + tw * 0.55},${tBot} ${x},${tBot} C${x - tw * 0.55},${tBot} ${x - tw},${tTop + TH * 0.9} ${x - tw},${tTop + TH * 0.62} C${x - tw},${tTop + TH * 0.3} ${x - tw * 0.72},${tTop} ${x},${tTop} Z`
    : `M${x},${tTop} C${x + tw * 1.25},${tTop} ${x + tw},${tBot - 6 * u} ${x},${tBot} C${x - tw},${tBot - 6 * u} ${x - tw * 1.25},${tTop} ${x},${tTop} Z`;
  const gw = v22 ? tw * 1.18 : tw; // garment panel width (clipped to the egg in V2.2)
  const sleeveW = 5.2 * u, armW = 1.6 * u, legW = 6 * u;
  const outer = o.coat ?? o.jacket;
  const sleeveCol = outer ?? o.shirt;
  const sleeveTo = o.sleeve === "long" || outer ? 0.9 : o.sleeve === "rolled" ? 0.15 : v11 ? 0.05 : 0;
  const arm = (s: [number, number], e: [number, number], w: [number, number], sd: "l" | "r" = "l", ang = 0, grip?: Grip) => stick ? (<>
    <Limb a={s} b={e} c={w} w={2.4 * u * limbK} color={INK} ink={0} />
    {v21 ? <Hand x={w[0]} y={w[1]} ang={ang} side={sd} u={u} ink={ink} skin={skin} grip={grip ?? "relaxed"} />
      : <circle cx={w[0]} cy={w[1]} r={2.3 * u} fill={skin} stroke={INK} strokeWidth={ink * 0.9} />}
  </>) : (<>
    {v11 ? <Limb a={s} b={e} c={w} w={3.4 * u} color={skin} ink={ink} /> : <Limb a={s} b={e} c={w} w={armW} color={INK} ink={0} />}
    <Limb a={s} b={e} c={w} w={sleeveW} color={sleeveCol} ink={ink} to={sleeveTo} />
    {o.sleeve === "rolled" && !outer && !v11 ? <circle cx={e[0] + (w[0] - e[0]) * 0.1} cy={e[1] + (w[1] - e[1]) * 0.1} r={sleeveW * 0.62} fill={o.shirt} stroke={INK} strokeWidth={ink * 0.8} /> : null}
    {outer && !v11 ? <circle cx={e[0] + (w[0] - e[0]) * 0.9} cy={e[1] + (w[1] - e[1]) * 0.9} r={sleeveW * 0.45} fill={o.shirt} stroke={INK} strokeWidth={ink * 0.6} /> : null}
    {v11 ? <Hand x={w[0]} y={w[1]} ang={ang} side={sd} u={u} ink={ink} skin={skin} grip={grip ?? "relaxed"} />
      : <circle cx={w[0]} cy={w[1]} r={3 * u} fill={skin} stroke={INK} strokeWidth={ink} />}
  </>);
  const leg = (hp: [number, number], k: [number, number], f: [number, number], dir: number) => stick ? (<>
    <Limb a={[hp[0] * 0.6 + x * 0.4, hp[1]]} b={k} c={f} w={2.6 * u * limbK} color={INK} ink={0} />
    {v21 ? <Shoe x={f[0]} y={f[1]} dir={dir} u={u} ink={ink} color={o.shoes} style={o.shoeStyle} accent={o.shoeAccent} skin={skin} />
      : <ellipse cx={f[0] + dir * 2.2 * u} cy={f[1] - 0.2 * u} rx={3.6 * u} ry={1.9 * u} fill={o.shoes} stroke={INK} strokeWidth={ink * 0.9} />}
  </>) : (<>
    <Limb a={hp} b={k} c={v11 ? [f[0] + (k[0] - f[0]) * 0.2, f[1] + (k[1] - f[1]) * 0.2] : f} w={legW} color={o.pants} ink={ink} />
    {v11 ? <Shoe x={f[0]} y={f[1]} dir={dir} u={u} ink={ink} color={o.shoes} style={o.shoeStyle} accent={o.shoeAccent} skin={skin} />
      : <ellipse cx={f[0] + dir * 2.5 * u} cy={f[1] + 0.5 * u} rx={5 * u} ry={2.6 * u} fill={o.shoes} stroke={INK} strokeWidth={ink} />}
  </>);
  const mood = pose.mood ?? "smile";
  const [lx, ly] = pose.look ?? [0, 0];
  const ex = (v22 ? 6.8 : 5.5) * u, ey = headY - (v22 ? -0.3 : 1) * u, er = (v22 ? 3.3 : mood === "shock" ? 4.2 : 3.4) * u;
  const eyes0 = pose.blink ? [-1, 1].map((s) => <path key={s} d={`M${x + s * ex - er},${ey} q${er},${er * 0.6} ${er * 2},0`} stroke={INK} strokeWidth={ink} fill="none" />)
    : [-1, 1].map((s) => <g key={s}><circle cx={x + s * ex} cy={ey} r={er} fill="#fff" stroke={INK} strokeWidth={ink} /><circle cx={x + s * ex + lx * er * 0.45} cy={ey + ly * er * 0.45} r={er * (mood === "shock" ? 0.38 : 0.5)} fill={INK} /></g>);
  const browY = ey - er - 2.2 * u, bt = mood === "frown" || mood === "smirk" ? 1 : mood === "worry" || mood === "shock" ? -1 : 0;
  const brows0 = [-1, 1].map((s) => <path key={s} d={`M${x + s * (ex - 3.2 * u)},${browY + (bt > 0 ? 1.5 * u : bt < 0 ? -1.2 * u : 0)} L${x + s * (ex + 3.2 * u)},${browY + (bt > 0 ? -1 * u : bt < 0 ? 0.8 * u : 0) * (mood === "smirk" && s > 0 ? -1 : 1)}`} stroke={o.brows ?? INK} strokeWidth={ink * 1.2} strokeLinecap="round" />);
  const my = headY + (v22 ? 8.4 : 7.5) * u;
  const mouth0 = {
    smile: <path d={`M${x - 4 * u},${my - 0.5 * u} Q${x},${my + 3 * u} ${x + 4 * u},${my - 0.5 * u}`} stroke={INK} strokeWidth={ink} fill="none" strokeLinecap="round" />,
    grin: <path d={`M${x - 4.5 * u},${my - 1 * u} Q${x},${my + 5 * u} ${x + 4.5 * u},${my - 1 * u} Z`} stroke={INK} strokeWidth={ink} fill="#7a1a1a" strokeLinejoin="round" />,
    o: <ellipse cx={x} cy={my + 0.5 * u} rx={1.8 * u} ry={2.2 * u} fill="#5a1414" stroke={INK} strokeWidth={ink} />,
    shock: <ellipse cx={x} cy={my + 1.2 * u} rx={2.8 * u} ry={3.8 * u} fill="#5a1414" stroke={INK} strokeWidth={ink} />,
    frown: <path d={`M${x - 3.5 * u},${my + 1.5 * u} Q${x},${my - 1.5 * u} ${x + 3.5 * u},${my + 1.5 * u}`} stroke={INK} strokeWidth={ink} fill="none" strokeLinecap="round" />,
    worry: <path d={`M${x - 3.5 * u},${my + 1 * u} q${1.75 * u},${-1.4 * u} ${3.5 * u},0 t${3.5 * u},0`} stroke={INK} strokeWidth={ink} fill="none" strokeLinecap="round" />,
    smirk: <path d={`M${x - 3 * u},${my + 0.5 * u} Q${x + 1 * u},${my + 1.5 * u} ${x + 4.5 * u},${my - 1.5 * u}`} stroke={INK} strokeWidth={ink} fill="none" strokeLinecap="round" />,
    flat: <path d={`M${x - 3 * u},${my} L${x + 3 * u},${my}`} stroke={INK} strokeWidth={ink} strokeLinecap="round" />,
  }[mood === "angry" || mood === "sad" ? "frown" : mood === "laugh" ? "grin" : mood === "scared" ? "shock" : mood];
  // V1.1 eyes: V1's white eyes, with laugh arcs, wide shock and an angry lid
  const open11 = [-1, 1].map((s) => <g key={s}><circle cx={x + s * ex} cy={ey} r={er + (o.glasses ? -0.3 : 0.3) * u} fill="#fff" stroke={INK} strokeWidth={ink * (o.glasses ? 0.45 : 0.55)} /><circle cx={x + s * ex + lx * er * 0.45} cy={ey + ly * er * 0.45} r={er * 0.52} fill={INK} /><circle cx={x + s * ex + lx * er * 0.45 + 0.6 * u} cy={ey + ly * er * 0.45 - 0.6 * u} r={0.55 * u} fill="#fff" /></g>);
  const eyes11 = pose.blink || (mood !== "laugh" && mood !== "shock" && mood !== "scared") ? <>{pose.blink ? eyes0 : open11}{!pose.blink && mood === "angry" ? [-1, 1].map((s) => <path key={s} d={`M${x + s * (ex + er)},${ey - er * 0.8} L${x + s * (ex - er)},${ey - er * 0.15}`} stroke={INK} strokeWidth={ink * (o.glasses ? 0.8 : 1.3)} strokeLinecap="round" />) : null}</>
    : [-1, 1].map((s) => mood === "laugh" ? <path key={s} d={`M${x + s * ex - er},${ey + 1 * u} Q${x + s * ex},${ey - 3 * u} ${x + s * ex + er},${ey + 1 * u}`} stroke={INK} strokeWidth={ink * 1.1} fill="none" strokeLinecap="round" />
      : <g key={s}><circle cx={x + s * ex} cy={ey} r={4.4 * u} fill="#fff" stroke={INK} strokeWidth={ink} /><circle cx={x + s * ex + lx * u} cy={ey + ly * u} r={1.3 * u} fill={INK} /></g>);
  // V2.2 face (reference type): small dot eyes, thick brows that carry the reaction, rosy cheeks on happy moods
  const wide = mood === "shock" || mood === "scared";
  const eyes22 = [-1, 1].map((s) => { const cx = x + s * ex, gx = cx + lx * 1.3 * u, gy = ey + ly * 1.1 * u;
    if (pose.blink) return <path key={s} d={`M${cx - 2.6 * u},${ey} Q${cx},${ey + 1.8 * u} ${cx + 2.6 * u},${ey}`} stroke={INK} strokeWidth={ink} fill="none" strokeLinecap="round" />;
    if (mood === "laugh") return <path key={s} d={`M${cx - 3 * u},${ey + 1 * u} Q${cx},${ey - 3 * u} ${cx + 3 * u},${ey + 1 * u}`} stroke={INK} strokeWidth={ink * 1.1} fill="none" strokeLinecap="round" />;
    if (wide) return <g key={s}><circle cx={cx} cy={ey} r={4.7 * u} fill="#fff" stroke={INK} strokeWidth={ink} /><circle cx={cx + lx * 1.4 * u} cy={ey + ly * 1.4 * u} r={1.4 * u} fill={INK} /></g>;
    return <g key={s}><ellipse cx={gx} cy={gy} rx={2.1 * u} ry={(mood === "angry" ? 1.9 : 2.7) * u} fill={INK} /><circle cx={gx + 0.6 * u} cy={gy - 0.9 * u} r={0.6 * u} fill="#fff" /></g>; });
  const BR: Record<string, [number, number, number]> = { smile: [0, -0.5, 0.8], grin: [-1.2, -1.8, 1.4], laugh: [-1.8, -2.2, 1.6], o: [-2.2, -2.2, 1.2], shock: [-3.2, -3.4, 1.6], scared: [-3.6, -2, 1.2], frown: [2, -1, 0], angry: [2.8, -1.8, 0], worry: [-2.6, 0.6, 0.4], sad: [-3, 1.2, 0.2], smirk: [0, -0.5, 0.6], flat: [0, 0, 0] };
  const brows22 = [-1, 1].map((s) => { let [bi, bo, ar] = BR[mood] ?? BR.smile; if (mood === "smirk" && s > 0) { bi = 1.6; bo = -1.4; ar = 0; }
    const by = ey - (v11 ? 6.4 : 5.4) * u, ix = x + s * (ex - 4.6 * u), ox = x + s * (ex + 4.2 * u), mx = (ix + ox) / 2, my2 = by + ((bi + bo) / 2 - ar) * u;
    return <path key={s} d={`M${ix},${by + bi * u} Q${mx},${my2} ${ox},${by + bo * u}`} stroke={o.brows ?? INK} strokeWidth={Math.max(ink * 1.5, 2.3 * u)} fill="none" strokeLinecap="round" />; });
  const a22 = hx, t22 = headY - hr, b22 = headY + hr;
  const head22 = `M${x},${t22} C${x + a22 * 0.92},${t22} ${x + a22 * 1.1},${headY - hr * 0.35} ${x + a22 * 1.06},${headY + hr * 0.25} C${x + a22 * 1.02},${headY + hr * 0.75} ${x + a22 * 0.55},${b22} ${x},${b22} C${x - a22 * 0.55},${b22} ${x - a22 * 1.02},${headY + hr * 0.75} ${x - a22 * 1.06},${headY + hr * 0.25} C${x - a22 * 1.1},${headY - hr * 0.35} ${x - a22 * 0.92},${t22} ${x},${t22} Z`;
  const btn = o.buttons ?? 3;
  const shade = o.shade ?? 0;
  return (
    <g transform={lean ? `rotate(${lean} ${x} ${y})` : undefined}>
      {emo ? <defs><clipPath id={`e${gid}`}><path d={egg} /></clipPath>
        <radialGradient id={`hg${gid}`} cx="0.38" cy="0.32" r="0.78"><stop offset="0" stopColor={mix(skin, 0.28)} /><stop offset="0.6" stopColor={skin} /><stop offset="1" stopColor={mix(skin, -0.16)} /></radialGradient>
        <linearGradient id={`tg${gid}`} x1="0" x2="1" y1="0" y2="0.3"><stop offset="0" stopColor="rgba(255,255,255,.16)" /><stop offset="0.45" stopColor="rgba(255,255,255,0)" /><stop offset="1" stopColor="rgba(0,0,0,.22)" /></linearGradient></defs> : null}
      {shadow ? <ellipse cx={x} cy={y + 1 * u} rx={15 * u} ry={3.2 * u} fill="rgba(0,0,0,.38)" style={{ filter: `blur(${2 * u}px)` }} /> : null}
      {children}
      {leg(lh, lk, lf, pose.feet ?? -1)}{leg(rh, rk, rf, pose.feet ?? 1)}
      {/* long coat skirt over the thighs */}
      {o.coat ? <path d={`M${x - (v22 ? 14 : 12) * u},${hipY - 6 * u} L${x - (v22 ? 16.5 : 14) * u},${hipY + (v22 ? 14 : 18) * u} L${x + (v22 ? 16.5 : 14) * u},${hipY + (v22 ? 14 : 18) * u} L${x + (v22 ? 14 : 12) * u},${hipY - 6 * u} Z`} fill={o.coat} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /> : null}
      {o.coat ? <path d={`M${x},${hipY} L${x},${hipY + (v22 ? 14 : 18) * u}`} stroke={INK} strokeWidth={ink * 0.8} /> : null}
      {/* shirt body */}
      <path d={egg} fill={o.shirt} stroke={INK} strokeWidth={ink * 1.3} />
      <path d={`M${x - tw * 0.55},${tTop + 5 * u} Q${x - tw * 0.8},${(tTop + tBot) / 2} ${x - tw * 0.35},${tBot - 6 * u}`} stroke="rgba(0,0,0,.12)" strokeWidth={1.4 * u} fill="none" />
      {o.belt ? <path d={`M${x - tw * 0.78},${hipY - 1 * u} Q${x},${hipY + 2.2 * u} ${x + tw * 0.78},${hipY - 1 * u}`} stroke={o.belt} strokeWidth={2.4 * u} fill="none" /> : null}
      {o.belt ? <rect x={x - 1.6 * u} y={hipY - 0.6 * u} width={3.2 * u} height={2.6 * u} fill="#c8a040" stroke={INK} strokeWidth={ink * 0.5} /> : null}
      {/* shirt placket + buttons */}
      {!o.vest && !outer ? <path d={`M${x},${tTop + 4 * u} L${x},${hipY - 2 * u}`} stroke="rgba(0,0,0,.35)" strokeWidth={0.7 * u} /> : null}
      {!o.vest && !outer ? [0, 1, 2].map((i) => <circle key={i} cx={x + 1.2 * u} cy={tTop + (9 + i * 7) * u} r={0.8 * u} fill="#fff" stroke={INK} strokeWidth={0.4 * u} />) : null}
      {o.tie ? <path d={`M${x},${tTop + 3 * u} L${x - 2 * u},${tTop + 6 * u} L${x - 1.5 * u},${tTop + 19 * u} L${x},${tTop + 22 * u} L${x + 1.5 * u},${tTop + 19 * u} L${x + 2 * u},${tTop + 6 * u} Z`} fill={o.tie} stroke={INK} strokeWidth={ink * 0.7} /> : null}
      {/* vest / jacket / coat: front panels leaving a V opening */}
      {o.vest || outer ? (() => {
        const c = outer ?? o.vest!, v = outer ? (o.closed ? 0.06 : o.coat ? 0.25 : 0.55) : 0.6, bot = outer ? tBot + 2 * u : hipY + 1 * u;
        const left = `M${x},${tTop + (outer ? 0 : 2) * u + v * 18 * u} L${x - 4 * u},${tTop + 0.5 * u} C${x - gw * 1.3},${tTop + 1 * u} ${x - gw * 1.1},${bot - 6 * u} ${x - 1 * u},${bot} L${x},${bot} Z`;
        const right = `M${x},${tTop + (outer ? 0 : 2) * u + v * 18 * u} L${x + 4 * u},${tTop + 0.5 * u} C${x + gw * 1.3},${tTop + 1 * u} ${x + gw * 1.1},${bot - 6 * u} ${x + 1 * u},${bot} L${x},${bot} Z`;
        return <g clipPath={emo ? `url(#e${gid})` : undefined}>
          <path d={left} fill={c} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /><path d={right} fill={c} stroke={INK} strokeWidth={ink} strokeLinejoin="round" />
          {o.lapel || o.coat ? [-1, 1].map((s) => <path key={s} d={`M${x + s * 4 * u},${tTop + 0.5 * u} L${x + s * 7.5 * u},${tTop + 6 * u} L${x + s * 4.5 * u},${tTop + 8 * u} L${x + s * 1 * u},${tTop + v * 18 * u}`} fill="rgba(0,0,0,.18)" stroke={INK} strokeWidth={ink * 0.7} strokeLinejoin="round" />) : null}
          {Array.from({ length: btn }, (_, i) => <circle key={i} cx={x + (outer ? 1.6 : 0) * u} cy={tTop + v * 18 * u + 3 * u + i * ((bot - tTop - v * 18 * u - 6 * u) / Math.max(1, btn - 1))} r={0.95 * u} fill={outer ? (o.buttonColor ?? "#222") : "#d8c080"} stroke={INK} strokeWidth={0.4 * u} />)}
          {o.vest && !outer ? <path d={`M${x + 4 * u},${tTop + 12 * u} q${2 * u},${3 * u} ${5 * u},${2 * u}`} stroke="#d8b040" strokeWidth={0.6 * u} fill="none" /> : null}
          {o.stripe ? <rect x={x - gw * 1.4} y={tTop + 0.62 * TH} width={gw * 2.8} height={2.6 * u} fill={o.stripe} stroke={INK} strokeWidth={ink * 0.45} /> : null}
        </g>;
      })() : null}
      {emo ? <><path d={egg} fill={`url(#tg${gid})`} stroke="none" /><path d={egg} fill="none" stroke={INK} strokeWidth={ink * 1.3} strokeLinejoin="round" /></> : null}
      {o.bow ? <path d={`M${x},${tTop + 2.5 * u} l${-3.5 * u},${-2 * u} l0,${4 * u} Z M${x},${tTop + 2.5 * u} l${3.5 * u},${-2 * u} l0,${4 * u} Z`} fill={o.bow} stroke={INK} strokeWidth={ink * 0.6} strokeLinejoin="round" /> : null}
      {o.collar && !o.collarUp ? [-1, 1].map((s) => <path key={s} d={`M${x},${tTop + 2 * u} L${x + s * 5 * u},${tTop - 0.5 * u} L${x + s * 3 * u},${tTop + 4.5 * u} Z`} fill="#fff" stroke={INK} strokeWidth={ink * 0.6} strokeLinejoin="round" />) : null}
      {o.collarUp ? [-1, 1].map((s) => <path key={s} d={`M${x + s * 2 * u},${tTop + 3 * u} L${x + s * 9 * u},${tTop - 5 * u} L${x + s * 8 * u},${tTop + 2 * u} Z`} fill={o.coat ?? o.jacket} stroke={INK} strokeWidth={ink * 0.8} strokeLinejoin="round" />) : null}
      {v11 ? [["l", ls, le, lw, -1, pose.lh] as const, ["r", rs, re, rw, 1, pose.rh] as const].map(([sd, s, e, w, d, grip]) => {
        // thick V1 sleeves: an elbow that bends inward across the chest reads as a broken arm, so bend it outward instead
        const inward = (e[0] - s[0]) * d < -u && (e[0] - w[0]) * d < -u;
        const el: [number, number] = inward ? [(s[0] + w[0]) / 2 + d * 5 * u, (s[1] + w[1]) / 2 + 3 * u] : e;
        return <React.Fragment key={sd}>{arm(s, el, w, sd, (Math.atan2(w[0] - el[0], w[1] - el[1]) * 180) / Math.PI, grip)}</React.Fragment>;
      }) : <>{arm(ls, le, lw, "l", -la[1], pose.lh)}{arm(rs, re, rw, "r", ra[1], pose.rh)}</>}
      {/* head */}
      <g transform={lean ? `rotate(${-lean * 0.3} ${x} ${headY})` : undefined}>
        {o.hair === "whiteSides" ? [-1, 1].map((s) => <path key={s} d={`M${x + s * 12 * u},${headY - 8 * u} q${s * 6 * u},${4 * u} ${s * 4 * u},${11 * u} q${s * -2 * u},${2 * u} ${s * -4 * u},${1 * u} Z`} fill={o.hairColor ?? "#f4f4f0"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" />) : null}
        {stick && !v22 ? <path d={`M${x},${tTop + 1 * u} L${x},${headY + hr - 1 * u}`} stroke={INK} strokeWidth={2.2 * u * limbK} strokeLinecap="round" /> : null}
        {v22 ? <>{[-1, 1].map((s) => <g key={s}><path d={`M${x + s * hx * 0.96},${headY - 2.4 * u} q${s * 4.6 * u},${-0.6 * u} ${s * 3.8 * u},${4 * u} q${s * -0.6 * u},${4 * u} ${s * -3.8 * u},${3.4 * u} Z`} fill={skin} stroke={INK} strokeWidth={ink * 1.1} strokeLinejoin="round" /><path d={`M${x + s * hx * 1.08},${headY - 0.4 * u} q${s * 1.6 * u},${1.2 * u} ${s * 0.2 * u},${3 * u}`} stroke="rgba(120,60,30,.4)" strokeWidth={0.7 * u} fill="none" strokeLinecap="round" /></g>)}
          <path d={head22} fill={`url(#hg${gid})`} stroke={INK} strokeWidth={ink * 1.5} strokeLinejoin="round" /></>
          : v11 ? <circle cx={x} cy={headY} r={hr} fill={`url(#hg${gid})`} stroke={INK} strokeWidth={ink * 1.5} />
          : stick ? <path d={`M${x},${headY - hr * 1.02} C${x + hr * 1.18},${headY - hr * 1.02} ${x + hr * 1.12},${headY + hr * 0.98} ${x},${headY + hr * 0.98} C${x - hr * 1.12},${headY + hr * 0.98} ${x - hr * 1.18},${headY - hr * 1.02} ${x},${headY - hr * 1.02} Z`} fill={skin} stroke={INK} strokeWidth={ink * 1.5} />
          : <circle cx={x} cy={headY} r={hr} fill={skin} stroke={INK} strokeWidth={ink * 1.5} />}
        {shade ? <circle cx={x} cy={headY} r={hr - ink} fill={`rgba(0,0,0,${shade})`} /> : null}
        {o.hair === "slick" ? <path d={`M${x - hx},${headY - 1 * u} C${x - hx},${headY - hr * 1.35} ${x + hx},${headY - hr * 1.35} ${x + hx},${headY - 1 * u} C${x + hx * 0.6},${headY - 9 * u} ${x - hx * 0.2},${headY - 6 * u} ${x - hx},${headY - 1 * u} Z`} fill={o.hairColor ?? "#2a1a10"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /> : null}
        {o.hair === "whiteSides" ? <path d={`M${x - 6 * u},${headY - hr + 1.2 * u} q${3 * u},${-2.4 * u} ${6 * u},${-1 * u} q${3 * u},${-1.5 * u} ${6 * u},${1 * u}`} stroke={o.hairColor ?? "#f4f4f0"} strokeWidth={1.8 * u} fill="none" strokeLinecap="round" /> : null}
        {emo ? brows22 : brows0}{v22 ? eyes22 : v11 ? eyes11 : eyes0}
        {emo && o.blindfold ? <g><path d={`M${x - hx * 1.03},${ey - 4.6 * u} Q${x},${ey - 6.8 * u} ${x + hx * 1.03},${ey - 4.6 * u} L${x + hx * 1.03},${ey + 4.4 * u} Q${x},${ey + 2.2 * u} ${x - hx * 1.03},${ey + 4.4 * u} Z`} fill={o.blindfold} stroke={INK} strokeWidth={ink * 0.9} strokeLinejoin="round" />
          <path d={`M${x - hx * 0.9},${ey - 3.2 * u} Q${x},${ey - 5.2 * u} ${x + hx * 0.9},${ey - 3.2 * u}`} stroke="rgba(0,0,0,.12)" strokeWidth={1.2 * u} fill="none" />
          <path d={`M${x + hx * 1.0},${ey - 0.5 * u} q${5 * u},${1 * u} ${4.2 * u},${8 * u} l${-2.6 * u},${-0.6 * u} q${0.4 * u},${-3.4 * u} ${-2.4 * u},${-4.6 * u} Z`} fill={o.blindfold} stroke={INK} strokeWidth={ink * 0.7} strokeLinejoin="round" /></g> : null}
        {emo && (mood === "grin" || mood === "laugh" || mood === "worry" || mood === "sad") ? [-1, 1].map((s) => <ellipse key={s} cx={x + s * (v11 ? 10 : 11) * u} cy={ey + 5 * u} rx={2.8 * u} ry={1.9 * u} fill="rgba(255,110,110,.33)" />) : null}
        {o.glasses ? <g>{[-1, 1].map((s) => <circle key={s} cx={x + s * ex} cy={ey} r={er + (v11 ? 1.9 : 1.4) * u} fill="rgba(200,230,255,.15)" stroke={v11 ? "#8a6a3a" : "#3a2a1a"} strokeWidth={ink * (v11 ? 0.4 : 0.9)} />)}<path d={`M${x - ex + er + (v11 ? 1.9 : 1.4) * u},${ey} L${x + ex - er - (v11 ? 1.9 : 1.4) * u},${ey}`} stroke={v11 ? "#8a6a3a" : "#3a2a1a"} strokeWidth={ink * (v11 ? 0.4 : 0.9)} /></g> : null}
        <path d={`M${x + lx * 1.2 * u},${ey + 2.2 * u} q${-1.5 * u},${2.4 * u} ${0.6 * u},${2.6 * u}`} stroke={INK} strokeWidth={ink * 0.7} fill="none" strokeLinecap="round" />
        {pose.talk ? <ellipse cx={x} cy={my + 0.6 * u} rx={2.6 * u} ry={2.1 * u} fill="#7a1a1a" stroke={INK} strokeWidth={ink} /> : mouth0}
        {pose.sweat ? <path d={`M${x + hx * 0.78},${headY - 10 * u} q${2.6 * u},${3.8 * u} 0,${5.4 * u} q${-2.6 * u},${-1.6 * u} 0,${-5.4 * u} Z`} fill="#9fd8ff" stroke={INK} strokeWidth={ink * 0.6} /> : null}
        {o.mustache ? <path d={`M${x},${my - 2.2 * u} c${-2 * u},${-1.6 * u} ${-6 * u},${-1.2 * u} ${-7 * u},${1.8 * u} c${2 * u},${-0.8 * u} ${4 * u},${0.4 * u} ${7 * u},${-0.2 * u} c${3 * u},${0.6 * u} ${5 * u},${-0.6 * u} ${7 * u},${0.2 * u} c${-1 * u},${-3 * u} ${-5 * u},${-3.4 * u} ${-7 * u},${-1.8 * u} Z`} fill={o.mustache} stroke={INK} strokeWidth={ink * 0.8} strokeLinejoin="round" /> : null}
        {o.hat === "cap" ? <g><path d={`M${x - hx * 1.12},${headY - hr * 0.3} C${x - hx * 1.3},${headY - hr * 1.35} ${x + hx * 1.3},${headY - hr * 1.35} ${x + hx * 1.12},${headY - hr * 0.3} Q${x},${headY - hr * 0.5} ${x - hx * 1.12},${headY - hr * 0.3} Z`} fill={o.hatColor ?? "#5a4a3a"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /><path d={`M${x - hx * 0.85},${headY - hr * 0.42} Q${x},${headY - hr * 0.62} ${x + hx * 0.85},${headY - hr * 0.42} Q${x},${headY - hr * 0.05} ${x - hx * 0.85},${headY - hr * 0.42} Z`} fill={o.hatColor ?? "#5a4a3a"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /><path d={`M${x - hx * 0.7},${headY - hr * 0.9} Q${x},${headY - hr * 1.1} ${x + hx * 0.7},${headY - hr * 0.9}`} stroke="rgba(0,0,0,.25)" strokeWidth={ink * 0.8} fill="none" /></g> : null}
        {o.hat === "beanie" ? <g><path d={`M${x - hx * 1.04},${headY - hr * 0.42} C${x - hx * 1.08},${headY - hr * 1.5} ${x + hx * 1.08},${headY - hr * 1.5} ${x + hx * 1.04},${headY - hr * 0.42} Z`} fill={o.hatColor ?? "#d89a20"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" />
          <circle cx={x} cy={headY - hr * 1.26} r={3.4 * u} fill={mix(o.hatColor ?? "#d89a20", 0.3)} stroke={INK} strokeWidth={ink} />
          <path d={`M${x - hx * 1.1},${headY - hr * 0.66} Q${x},${headY - hr * 0.86} ${x + hx * 1.1},${headY - hr * 0.66} L${x + hx * 1.08},${headY - hr * 0.34} Q${x},${headY - hr * 0.54} ${x - hx * 1.08},${headY - hr * 0.34} Z`} fill={mix(o.hatColor ?? "#d89a20", -0.2)} stroke={INK} strokeWidth={ink} strokeLinejoin="round" />
          {[-0.75, -0.45, -0.15, 0.15, 0.45, 0.75].map((k) => <path key={k} d={`M${x + hx * k},${headY - hr * (0.76 - k * k * 0.18)} l0,${hr * 0.22}`} stroke="rgba(0,0,0,.35)" strokeWidth={ink * 0.6} />)}</g> : null}
        {o.hat === "hard" ? <g><path d={`M${x - hx * 1.1},${headY - hr * 0.36} C${x - hx * 1.2},${headY - hr * 1.62} ${x + hx * 1.2},${headY - hr * 1.62} ${x + hx * 1.1},${headY - hr * 0.36} Z`} fill={o.hatColor ?? "#f2c230"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" />
          <path d={`M${x - hx * 0.18},${headY - hr * 1.36} C${x - hx * 0.16},${headY - hr * 1.12} ${x - hx * 0.16},${headY - hr * 0.7} ${x - hx * 0.18},${headY - hr * 0.42} L${x + hx * 0.18},${headY - hr * 0.42} C${x + hx * 0.16},${headY - hr * 0.7} ${x + hx * 0.16},${headY - hr * 1.12} ${x + hx * 0.18},${headY - hr * 1.36} Z`} fill="rgba(0,0,0,.14)" stroke={INK} strokeWidth={ink * 0.6} strokeLinejoin="round" />
          <path d={`M${x - hx * 1.42},${headY - hr * 0.34} Q${x},${headY - hr * 0.1} ${x + hx * 1.42},${headY - hr * 0.34} Q${x + hx * 0.2},${headY - hr * 0.5} ${x - hx * 1.42},${headY - hr * 0.34} Z`} fill={o.hatColor ?? "#f2c230"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" />
          <path d={`M${x - hx * 0.82},${headY - hr * 1.02} Q${x - hx * 0.55},${headY - hr * 1.3} ${x - hx * 0.2},${headY - hr * 1.42}`} stroke="rgba(255,255,255,.55)" strokeWidth={1.8 * u} fill="none" strokeLinecap="round" /></g> : null}
        {o.hat === "fedora" ? <g><ellipse cx={x} cy={headY - hr * 0.55} rx={hr * 1.45} ry={hr * 0.22} fill={o.hatColor ?? "#2a2622"} stroke={INK} strokeWidth={ink} /><path d={`M${x - hx * 0.85},${headY - hr * 0.6} L${x - hx * 0.75},${headY - hr * 1.35} Q${x},${headY - hr * 1.15} ${x + hx * 0.75},${headY - hr * 1.35} L${x + hx * 0.85},${headY - hr * 0.6} Z`} fill={o.hatColor ?? "#2a2622"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /><path d={`M${x - hx * 0.83},${headY - hr * 0.78} L${x + hx * 0.83},${headY - hr * 0.78}`} stroke="#7a1a1a" strokeWidth={2.2 * u} /></g> : null}
      </g>
      {front}
    </g>
  );
};

/** walk: leg/arm swing from distance travelled (no foot sliding) */
export const walkPose = (dist: number, stride: number, base: Pose = {}): Pose => {
  const ph = (dist / stride) * Math.PI, s = Math.sin(ph), b = Math.abs(Math.cos(ph));
  return { ...base, ll: [-s * 22, -s * 22 + Math.max(0, s) * 18], rl: [s * 22, s * 22 + Math.max(0, -s) * 18], la: base.la ?? [s * 18 + 6, s * 18 + 10], ra: base.ra ?? [-s * 18 + 6, -s * 18 + 10], bob: -b * 1.2 };
};

/** natural walk (Arghya 2026-12-20): phase from screen distance so planted feet never slide; swing knee bends back,
 *  stance leg straight, hips drop when the legs are apart, arms swing opposite the legs, slight lean into travel. */
export const walk = (dx: number, u: number, dir: 1 | -1, base: Pose = {}, leg = 40): Pose => {
  const A = 22, step = 2 * leg * Math.sin(rad(A)) * u, ph = (Math.abs(dx) / step) * Math.PI;
  const th = A * Math.sin(ph), sw = Math.cos(ph); // leg A (left) forward angle, its swing direction
  const legA = [dir * th, dir * th - dir * 38 * Math.max(0, sw) * Math.abs(Math.sin(ph * 1))] as [number, number];
  const legB = [-dir * th, -dir * th - dir * 38 * Math.max(0, -sw) * Math.abs(Math.sin(ph))] as [number, number];
  const arm = (a: number): [number, number] => [a, a + dir * 14];
  return { ...base, ll: [-legA[0], -legA[1]], rl: legB, la: base.la ?? ([-arm(-dir * th * 0.9)[0], -arm(-dir * th * 0.9)[1]] as [number, number]), ra: base.ra ?? arm(dir * th * 0.9), bob: leg * (1 - Math.cos(rad(th))), lean: dir * 3, look: [dir * 0.9, 0], feet: dir };
};

/** arm geometry of a person {x,y,h} (feet point + px height): shoulder, elbow, wrist, forearm angle. Same math as Stick2D. */
export const armGeom = (p: { x: number; y: number; h: number }, side: "l" | "r", seg: Seg, bob = 0, look: Look = "v2.2") => {
  const u = p.h / 100, sd = side === "l" ? -1 : 1, s: [number, number] = [p.x + sd * SHX(look) * u, p.y - SHY(look) * u + bob * u];
  const e = pt(s[0], s[1], sd * seg[0], 16 * u), w = pt(e[0], e[1], sd * seg[1], 15 * u);
  return { s, e, w, ang: sd * seg[1], u, palm: pt(w[0], w[1], sd * seg[1], 3.6 * u * HAND_K) };
};
/** redraw one whole arm + hand on top of a furniture layer (same widths as Stick2D); children are drawn in the hand's frame (e.g. a held leaf) */
export const ArmOver: React.FC<{ p: { x: number; y: number; h: number }; side: "l" | "r"; seg: Seg; bob?: number; grip?: Grip; skin?: string; children?: React.ReactNode }> = ({ p, side, seg, bob = 0, grip, skin = "#f4d8bc", children }) => {
  const look = React.useContext(StickLook), ik = React.useContext(InkScale), g = armGeom(p, side, seg, bob, look), ink = Math.max(1.6 * g.u, 1.6) * ik;
  return <g><path d={`M${g.s[0]},${g.s[1]} L${g.e[0]},${g.e[1]} L${g.w[0]},${g.w[1]}`} stroke={INK} strokeWidth={2.4 * g.u * (1 + (ik - 1) * 0.4)} strokeLinecap="round" fill="none" />
    <Hand x={g.w[0]} y={g.w[1]} ang={g.ang} side={side} u={g.u} ink={ink} skin={skin} grip={grip ?? "relaxed"} />{children}</g>;
};
/** shoulder point of a person for the given look level */
export const shoulderAt = (p: { x: number; y: number; h: number }, side: "l" | "r", look: Look = "v2.2", bob = 0): [number, number] =>
  [p.x + (side === "l" ? -1 : 1) * SHX(look) * p.h / 100, p.y - SHY(look) * p.h / 100 + bob * p.h / 100];
/** arm angles that put the WRIST at screen point (tx,ty); elbow bends naturally */
export const reachArm = (p: { x: number; y: number; h: number }, side: "l" | "r", tx: number, ty: number, look: Look = "v2.2", bob = 0, elbow: "down" | "up" = "down"): Seg => {
  const [sx, sy] = shoulderAt(p, side, look, bob), len = p.h * 0.31, dx = tx - sx, dy = ty - sy, d = Math.hypot(dx, dy), a = (Math.atan2(dx, dy) * 180) / Math.PI;
  const b = (d >= len ? 0 : (Math.acos(Math.min(1, d / len)) * 180) / Math.PI) * (elbow === "down" ? -(Math.sign(a) || 1) : 1), sd = side === "l" ? -1 : 1;
  return [sd * (a + b), sd * (a - b)];
};
