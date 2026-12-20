// Flat 2D stickman (ink outline, round head ~1/3 of height) with real layered garments, for realistic Blender backgrounds.
// Units: everything is in screen px; a person is placed by feet point (x,y) and pixel height h.
import React from "react";

export type Cam = { M: number[][]; f: number; w: number; h: number };
export type P3 = [number, number, number];
/** Blender world point -> composition px (720x1280) + depth */
export const proj = (c: Cam, p: P3): [number, number, number] => {
  const m = c.M, x = m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2] + m[0][3], y = m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2] + m[1][3], z = m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2] + m[2][3];
  return [c.w / 2 + (c.f * x) / -z, c.h / 2 - (c.f * y) / -z, -z];
};
/** feet point + pixel height of a person of height `hm` metres standing at world (x,y) */
export const stand = (c: Cam, x: number, y: number, hm = 1.75) => { const a = proj(c, [x, y, 0]), b = proj(c, [x, y, hm]); return { x: a[0], y: a[1], h: a[1] - b[1] }; };
/** polygon clip-path from world points */
export const poly = (c: Cam, pts: P3[]) => `polygon(${pts.map((p) => { const q = proj(c, p); return `${q[0].toFixed(1)}px ${q[1].toFixed(1)}px`; }).join(",")})`;

export const INK = "#141210";
/** true-stickman look (Arghya 2026-12-20): ink stick arms/legs, small narrow torso, thin neck, egg head. Wrap a scene in <StickLook.Provider value>. */
export const StickLook = React.createContext(false);
/** outline weight multiplier for Stick2D (default 1); limbs grow 40% as much */
export const InkScale = React.createContext(1);
/** Arghya 2026-12-20: default outline weight for all new videos (wrap scenes in <InkScale.Provider value={V2_INK}>) */
export const V2_INK = 1.4;
type Seg = [number, number]; // [upper, lower] absolute angles in degrees, 0 = straight down, +90 = screen right
export type Pose = { la?: Seg; ra?: Seg; ll?: Seg; rl?: Seg; look?: [number, number]; mood?: Mood; blink?: boolean; bob?: number; lean?: number; feet?: 1 | -1 };
export type Mood = "smile" | "grin" | "o" | "shock" | "frown" | "smirk" | "flat" | "worry";
export type Outfit = {
  skin?: string;
  shirt: string; collar?: boolean; sleeve: "rolled" | "long" | "short"; tie?: string; bow?: string;
  vest?: string; jacket?: string; coat?: string; lapel?: boolean; buttons?: number;
  pants: string; belt?: string; shoes: string;
  hair?: "whiteSides" | "slick" | "none"; hairColor?: string; mustache?: string; glasses?: boolean; brows?: string;
  hat?: "fedora" | "cap" | "none"; hatColor?: string; collarUp?: boolean; shade?: number;
};

const rad = (d: number) => (d * Math.PI) / 180;
const pt = (x: number, y: number, a: number, l: number): [number, number] => [x + Math.sin(rad(a)) * l, y + Math.cos(rad(a)) * l];
const Limb: React.FC<{ a: [number, number]; b: [number, number]; c: [number, number]; w: number; color: string; ink: number; to?: number }> = ({ a, b, c, w, color, ink, to = 1 }) => {
  const c2: [number, number] = [b[0] + (c[0] - b[0]) * to, b[1] + (c[1] - b[1]) * to];
  const d = `M${a[0]},${a[1]} L${b[0]},${b[1]} L${c2[0]},${c2[1]}`;
  return <><path d={d} stroke={INK} strokeWidth={w + ink * 2} fill="none" strokeLinecap="round" strokeLinejoin="round" /><path d={d} stroke={color} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" /></>;
};

/** Hand position helper so scenes can attach props. Same math as the drawing. */
export const handAt = (x: number, y: number, h: number, side: "l" | "r", seg: Seg = [8, 8], bob = 0) => {
  const u = h / 100, sx = x + (side === "l" ? -8 : 8) * u, sy = y - 64 * u + bob * u;
  const e = pt(sx, sy, side === "l" ? -seg[0] : seg[0], 16 * u); return pt(e[0], e[1], side === "l" ? -seg[1] : seg[1], 15 * u);
};

export const Stick2D: React.FC<{ x: number; y: number; h: number; o: Outfit; pose?: Pose; flip?: boolean; shadow?: boolean; children?: React.ReactNode; front?: React.ReactNode }> = ({ x, y, h, o, pose = {}, shadow = true, children, front }) => {
  const stick = React.useContext(StickLook);
  const ik = React.useContext(InkScale), limbK = 1 + (ik - 1) * 0.4;
  const u = h / 100, ink = (1.6 * u > 1.6 ? 1.6 * u : 1.6) * ik, bob = (pose.bob ?? 0);
  const skin = o.skin ?? "#ffffff";
  const la = pose.la ?? [8, 6], ra = pose.ra ?? [8, 6], ll = pose.ll ?? [3, 0], rl = pose.rl ?? [3, 0];
  const hipY = y - 40 * u + bob * u, neckY = y - 70 * u + bob * u, shY = y - 64 * u + bob * u;
  const lh: [number, number] = [x - 5 * u, hipY], rh: [number, number] = [x + 5 * u, hipY];
  const lk = pt(lh[0], lh[1], -ll[0], 20 * u), lf = pt(lk[0], lk[1], -ll[1], 20 * u - bob * u * 0.5);
  const rk = pt(rh[0], rh[1], rl[0], 20 * u), rf = pt(rk[0], rk[1], rl[1], 20 * u - bob * u * 0.5);
  const ls: [number, number] = [x - 8 * u, shY], rs: [number, number] = [x + 8 * u, shY];
  const le = pt(ls[0], ls[1], -la[0], 16 * u), lw = pt(le[0], le[1], -la[1], 15 * u);
  const re = pt(rs[0], rs[1], ra[0], 16 * u), rw = pt(re[0], re[1], ra[1], 15 * u);
  const headY = y - (stick ? 88 : 85) * u + bob * u, hr = 15 * u;
  const lean = pose.lean ?? 0;
  // torso egg (shirt), width 22, from neck to hip+4
  const tw = (stick ? 8 : 11) * u, tTop = neckY - 1 * u, tBot = hipY + (stick ? 2 : 5) * u;
  const egg = `M${x},${tTop} C${x + tw * 1.25},${tTop} ${x + tw},${tBot - 6 * u} ${x},${tBot} C${x - tw},${tBot - 6 * u} ${x - tw * 1.25},${tTop} ${x},${tTop} Z`;
  const sleeveW = 5.2 * u, armW = 1.6 * u, legW = 6 * u;
  const outer = o.coat ?? o.jacket;
  const sleeveCol = outer ?? o.shirt;
  const sleeveTo = o.sleeve === "long" || outer ? 0.9 : o.sleeve === "rolled" ? 0.15 : 0;
  const arm = (s: [number, number], e: [number, number], w: [number, number]) => stick ? (<>
    <Limb a={s} b={e} c={w} w={2.4 * u * limbK} color={INK} ink={0} />
    <circle cx={w[0]} cy={w[1]} r={2.3 * u} fill={skin} stroke={INK} strokeWidth={ink * 0.9} />
  </>) : (<>
    <Limb a={s} b={e} c={w} w={armW} color={INK} ink={0} />
    <Limb a={s} b={e} c={w} w={sleeveW} color={sleeveCol} ink={ink} to={sleeveTo} />
    {o.sleeve === "rolled" && !outer ? <circle cx={e[0] + (w[0] - e[0]) * 0.1} cy={e[1] + (w[1] - e[1]) * 0.1} r={sleeveW * 0.62} fill={o.shirt} stroke={INK} strokeWidth={ink * 0.8} /> : null}
    {outer ? <circle cx={e[0] + (w[0] - e[0]) * 0.9} cy={e[1] + (w[1] - e[1]) * 0.9} r={sleeveW * 0.45} fill={o.shirt} stroke={INK} strokeWidth={ink * 0.6} /> : null}
    <circle cx={w[0]} cy={w[1]} r={3 * u} fill={skin} stroke={INK} strokeWidth={ink} />
  </>);
  const leg = (hp: [number, number], k: [number, number], f: [number, number], dir: number) => stick ? (<>
    <Limb a={[hp[0] * 0.6 + x * 0.4, hp[1]]} b={k} c={f} w={2.6 * u * limbK} color={INK} ink={0} />
    <ellipse cx={f[0] + dir * 2.2 * u} cy={f[1] - 0.2 * u} rx={3.6 * u} ry={1.9 * u} fill={o.shoes} stroke={INK} strokeWidth={ink * 0.9} />
  </>) : (<>
    <Limb a={hp} b={k} c={f} w={legW} color={o.pants} ink={ink} />
    <ellipse cx={f[0] + dir * 2.5 * u} cy={f[1] + 0.5 * u} rx={5 * u} ry={2.6 * u} fill={o.shoes} stroke={INK} strokeWidth={ink} />
  </>);
  const mood = pose.mood ?? "smile";
  const [lx, ly] = pose.look ?? [0, 0];
  const ex = 5.5 * u, ey = headY - 1 * u, er = (mood === "shock" ? 4.2 : 3.4) * u;
  const eyes = pose.blink ? [-1, 1].map((s) => <path key={s} d={`M${x + s * ex - er},${ey} q${er},${er * 0.6} ${er * 2},0`} stroke={INK} strokeWidth={ink} fill="none" />)
    : [-1, 1].map((s) => <g key={s}><circle cx={x + s * ex} cy={ey} r={er} fill="#fff" stroke={INK} strokeWidth={ink} /><circle cx={x + s * ex + lx * er * 0.45} cy={ey + ly * er * 0.45} r={er * (mood === "shock" ? 0.38 : 0.5)} fill={INK} /></g>);
  const browY = ey - er - 2.2 * u, bt = mood === "frown" || mood === "smirk" ? 1 : mood === "worry" || mood === "shock" ? -1 : 0;
  const brows = [-1, 1].map((s) => <path key={s} d={`M${x + s * (ex - 3.2 * u)},${browY + (bt > 0 ? 1.5 * u : bt < 0 ? -1.2 * u : 0)} L${x + s * (ex + 3.2 * u)},${browY + (bt > 0 ? -1 * u : bt < 0 ? 0.8 * u : 0) * (mood === "smirk" && s > 0 ? -1 : 1)}`} stroke={o.brows ?? INK} strokeWidth={ink * 1.2} strokeLinecap="round" />);
  const my = headY + 7.5 * u;
  const mouth = {
    smile: <path d={`M${x - 4 * u},${my - 0.5 * u} Q${x},${my + 3 * u} ${x + 4 * u},${my - 0.5 * u}`} stroke={INK} strokeWidth={ink} fill="none" strokeLinecap="round" />,
    grin: <path d={`M${x - 4.5 * u},${my - 1 * u} Q${x},${my + 5 * u} ${x + 4.5 * u},${my - 1 * u} Z`} stroke={INK} strokeWidth={ink} fill="#7a1a1a" strokeLinejoin="round" />,
    o: <ellipse cx={x} cy={my + 0.5 * u} rx={1.8 * u} ry={2.2 * u} fill="#5a1414" stroke={INK} strokeWidth={ink} />,
    shock: <ellipse cx={x} cy={my + 1.2 * u} rx={2.8 * u} ry={3.8 * u} fill="#5a1414" stroke={INK} strokeWidth={ink} />,
    frown: <path d={`M${x - 3.5 * u},${my + 1.5 * u} Q${x},${my - 1.5 * u} ${x + 3.5 * u},${my + 1.5 * u}`} stroke={INK} strokeWidth={ink} fill="none" strokeLinecap="round" />,
    worry: <path d={`M${x - 3.5 * u},${my + 1 * u} q${1.75 * u},${-1.4 * u} ${3.5 * u},0 t${3.5 * u},0`} stroke={INK} strokeWidth={ink} fill="none" strokeLinecap="round" />,
    smirk: <path d={`M${x - 3 * u},${my + 0.5 * u} Q${x + 1 * u},${my + 1.5 * u} ${x + 4.5 * u},${my - 1.5 * u}`} stroke={INK} strokeWidth={ink} fill="none" strokeLinecap="round" />,
    flat: <path d={`M${x - 3 * u},${my} L${x + 3 * u},${my}`} stroke={INK} strokeWidth={ink} strokeLinecap="round" />,
  }[mood];
  const btn = o.buttons ?? 3;
  const shade = o.shade ?? 0;
  return (
    <g transform={lean ? `rotate(${lean} ${x} ${y})` : undefined}>
      {shadow ? <ellipse cx={x} cy={y + 1 * u} rx={15 * u} ry={3.2 * u} fill="rgba(0,0,0,.38)" style={{ filter: `blur(${2 * u}px)` }} /> : null}
      {children}
      {leg(lh, lk, lf, pose.feet ?? -1)}{leg(rh, rk, rf, pose.feet ?? 1)}
      {/* long coat skirt over the thighs */}
      {o.coat ? <path d={`M${x - 12 * u},${hipY - 6 * u} L${x - 14 * u},${hipY + 18 * u} L${x + 14 * u},${hipY + 18 * u} L${x + 12 * u},${hipY - 6 * u} Z`} fill={o.coat} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /> : null}
      {o.coat ? <path d={`M${x},${hipY} L${x},${hipY + 18 * u}`} stroke={INK} strokeWidth={ink * 0.8} /> : null}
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
        const c = outer ?? o.vest!, v = outer ? (o.coat ? 0.25 : 0.55) : 0.6, bot = outer ? tBot + 2 * u : hipY + 1 * u;
        const left = `M${x},${tTop + (outer ? 0 : 2) * u + v * 18 * u} L${x - 4 * u},${tTop + 0.5 * u} C${x - tw * 1.3},${tTop + 1 * u} ${x - tw * 1.1},${bot - 6 * u} ${x - 1 * u},${bot} L${x},${bot} Z`;
        const right = `M${x},${tTop + (outer ? 0 : 2) * u + v * 18 * u} L${x + 4 * u},${tTop + 0.5 * u} C${x + tw * 1.3},${tTop + 1 * u} ${x + tw * 1.1},${bot - 6 * u} ${x + 1 * u},${bot} L${x},${bot} Z`;
        return <g>
          <path d={left} fill={c} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /><path d={right} fill={c} stroke={INK} strokeWidth={ink} strokeLinejoin="round" />
          {o.lapel || o.coat ? [-1, 1].map((s) => <path key={s} d={`M${x + s * 4 * u},${tTop + 0.5 * u} L${x + s * 7.5 * u},${tTop + 6 * u} L${x + s * 4.5 * u},${tTop + 8 * u} L${x + s * 1 * u},${tTop + v * 18 * u}`} fill="rgba(0,0,0,.18)" stroke={INK} strokeWidth={ink * 0.7} strokeLinejoin="round" />) : null}
          {Array.from({ length: btn }, (_, i) => <circle key={i} cx={x + (outer ? 1.6 : 0) * u} cy={tTop + v * 18 * u + 3 * u + i * ((bot - tTop - v * 18 * u - 6 * u) / Math.max(1, btn - 1))} r={0.95 * u} fill={outer ? "#222" : "#d8c080"} stroke={INK} strokeWidth={0.4 * u} />)}
          {o.vest && !outer ? <path d={`M${x + 4 * u},${tTop + 12 * u} q${2 * u},${3 * u} ${5 * u},${2 * u}`} stroke="#d8b040" strokeWidth={0.6 * u} fill="none" /> : null}
          {o.coat && o.belt ? null : null}
        </g>;
      })() : null}
      {o.bow ? <path d={`M${x},${tTop + 2.5 * u} l${-3.5 * u},${-2 * u} l0,${4 * u} Z M${x},${tTop + 2.5 * u} l${3.5 * u},${-2 * u} l0,${4 * u} Z`} fill={o.bow} stroke={INK} strokeWidth={ink * 0.6} strokeLinejoin="round" /> : null}
      {o.collar && !o.collarUp ? [-1, 1].map((s) => <path key={s} d={`M${x},${tTop + 2 * u} L${x + s * 5 * u},${tTop - 0.5 * u} L${x + s * 3 * u},${tTop + 4.5 * u} Z`} fill="#fff" stroke={INK} strokeWidth={ink * 0.6} strokeLinejoin="round" />) : null}
      {o.collarUp ? [-1, 1].map((s) => <path key={s} d={`M${x + s * 2 * u},${tTop + 3 * u} L${x + s * 9 * u},${tTop - 5 * u} L${x + s * 8 * u},${tTop + 2 * u} Z`} fill={o.coat} stroke={INK} strokeWidth={ink * 0.8} strokeLinejoin="round" />) : null}
      {arm(ls, le, lw)}{arm(rs, re, rw)}
      {/* head */}
      <g transform={lean ? `rotate(${-lean * 0.3} ${x} ${headY})` : undefined}>
        {o.hair === "whiteSides" ? [-1, 1].map((s) => <path key={s} d={`M${x + s * 12 * u},${headY - 8 * u} q${s * 6 * u},${4 * u} ${s * 4 * u},${11 * u} q${s * -2 * u},${2 * u} ${s * -4 * u},${1 * u} Z`} fill={o.hairColor ?? "#f4f4f0"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" />) : null}
        {stick ? <path d={`M${x},${tTop + 1 * u} L${x},${headY + hr - 1 * u}`} stroke={INK} strokeWidth={2.2 * u * limbK} strokeLinecap="round" /> : null}
        {stick ? <path d={`M${x},${headY - hr * 1.02} C${x + hr * 1.18},${headY - hr * 1.02} ${x + hr * 1.12},${headY + hr * 0.98} ${x},${headY + hr * 0.98} C${x - hr * 1.12},${headY + hr * 0.98} ${x - hr * 1.18},${headY - hr * 1.02} ${x},${headY - hr * 1.02} Z`} fill={skin} stroke={INK} strokeWidth={ink * 1.5} />
          : <circle cx={x} cy={headY} r={hr} fill={skin} stroke={INK} strokeWidth={ink * 1.5} />}
        {shade ? <circle cx={x} cy={headY} r={hr - ink} fill={`rgba(0,0,0,${shade})`} /> : null}
        {o.hair === "slick" ? <path d={`M${x - hr},${headY - 1 * u} C${x - hr},${headY - hr * 1.35} ${x + hr},${headY - hr * 1.35} ${x + hr},${headY - 1 * u} C${x + hr * 0.6},${headY - 9 * u} ${x - hr * 0.2},${headY - 6 * u} ${x - hr},${headY - 1 * u} Z`} fill={o.hairColor ?? "#2a1a10"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /> : null}
        {o.hair === "whiteSides" ? <path d={`M${x - 6 * u},${headY - hr + 1.2 * u} q${3 * u},${-2.4 * u} ${6 * u},${-1 * u} q${3 * u},${-1.5 * u} ${6 * u},${1 * u}`} stroke={o.hairColor ?? "#f4f4f0"} strokeWidth={1.8 * u} fill="none" strokeLinecap="round" /> : null}
        {brows}{eyes}
        {o.glasses ? <g>{[-1, 1].map((s) => <circle key={s} cx={x + s * ex} cy={ey} r={er + 1.4 * u} fill="rgba(200,230,255,.15)" stroke="#3a2a1a" strokeWidth={ink * 0.9} />)}<path d={`M${x - ex + er + 1.4 * u},${ey} L${x + ex - er - 1.4 * u},${ey}`} stroke="#3a2a1a" strokeWidth={ink * 0.9} /></g> : null}
        <path d={`M${x + lx * 1.2 * u},${ey + 2.2 * u} q${-1.5 * u},${2.4 * u} ${0.6 * u},${2.6 * u}`} stroke={INK} strokeWidth={ink * 0.7} fill="none" strokeLinecap="round" />
        {mouth}
        {o.mustache ? <path d={`M${x},${my - 2.2 * u} c${-2 * u},${-1.6 * u} ${-6 * u},${-1.2 * u} ${-7 * u},${1.8 * u} c${2 * u},${-0.8 * u} ${4 * u},${0.4 * u} ${7 * u},${-0.2 * u} c${3 * u},${0.6 * u} ${5 * u},${-0.6 * u} ${7 * u},${0.2 * u} c${-1 * u},${-3 * u} ${-5 * u},${-3.4 * u} ${-7 * u},${-1.8 * u} Z`} fill={o.mustache} stroke={INK} strokeWidth={ink * 0.8} strokeLinejoin="round" /> : null}
        {o.hat === "cap" ? <g><path d={`M${x - hr * 1.12},${headY - hr * 0.3} C${x - hr * 1.3},${headY - hr * 1.35} ${x + hr * 1.3},${headY - hr * 1.35} ${x + hr * 1.12},${headY - hr * 0.3} Q${x},${headY - hr * 0.5} ${x - hr * 1.12},${headY - hr * 0.3} Z`} fill={o.hatColor ?? "#5a4a3a"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /><path d={`M${x - hr * 0.85},${headY - hr * 0.42} Q${x},${headY - hr * 0.62} ${x + hr * 0.85},${headY - hr * 0.42} Q${x},${headY - hr * 0.05} ${x - hr * 0.85},${headY - hr * 0.42} Z`} fill={o.hatColor ?? "#5a4a3a"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /><path d={`M${x - hr * 0.7},${headY - hr * 0.9} Q${x},${headY - hr * 1.1} ${x + hr * 0.7},${headY - hr * 0.9}`} stroke="rgba(0,0,0,.25)" strokeWidth={ink * 0.8} fill="none" /></g> : null}
        {o.hat === "fedora" ? <g><ellipse cx={x} cy={headY - hr * 0.55} rx={hr * 1.45} ry={hr * 0.22} fill={o.hatColor ?? "#2a2622"} stroke={INK} strokeWidth={ink} /><path d={`M${x - hr * 0.85},${headY - hr * 0.6} L${x - hr * 0.75},${headY - hr * 1.35} Q${x},${headY - hr * 1.15} ${x + hr * 0.75},${headY - hr * 1.35} L${x + hr * 0.85},${headY - hr * 0.6} Z`} fill={o.hatColor ?? "#2a2622"} stroke={INK} strokeWidth={ink} strokeLinejoin="round" /><path d={`M${x - hr * 0.83},${headY - hr * 0.78} L${x + hr * 0.83},${headY - hr * 0.78}`} stroke="#7a1a1a" strokeWidth={2.2 * u} /></g> : null}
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
export const walk = (dx: number, u: number, dir: 1 | -1, base: Pose = {}): Pose => {
  const A = 22, step = 2 * 40 * Math.sin(rad(A)) * u, ph = (Math.abs(dx) / step) * Math.PI;
  const th = A * Math.sin(ph), sw = Math.cos(ph); // leg A (left) forward angle, its swing direction
  const legA = [dir * th, dir * th - dir * 38 * Math.max(0, sw) * Math.abs(Math.sin(ph * 1))] as [number, number];
  const legB = [-dir * th, -dir * th - dir * 38 * Math.max(0, -sw) * Math.abs(Math.sin(ph))] as [number, number];
  const arm = (a: number): [number, number] => [a, a + dir * 14];
  return { ...base, ll: [-legA[0], -legA[1]], rl: legB, la: base.la ?? ([-arm(-dir * th * 0.9)[0], -arm(-dir * th * 0.9)[1]] as [number, number]), ra: base.ra ?? arm(dir * th * 0.9), bob: 40 * (1 - Math.cos(rad(th))), lean: dir * 3, look: [dir * 0.9, 0], feet: dir };
};
