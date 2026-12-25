// Ore-train Short: stills, train sprites on rail lines, snow and small shared helpers.
// Backgrounds, sprites and ore_anchors.json come from blender-bg/ore.py (then tools/still_fx.py -> public/orefx).
import React from "react";
import { AbsoluteFill, Img, staticFile, Easing, random } from "remotion";
import { Pose, Outfit } from "../style/flat2d";
import { Sheet2D, sheetReach } from "../style/sheet2d";
import { k, L } from "./SkyParts";
import A from "./ore_anchors.json";

export type Pt = [number, number];
export const AN = A as any;
export const BG = React.createContext("orefx");
export const Bg: React.FC<{ n: string; style?: React.CSSProperties }> = ({ n, style }) =>
  <Img src={staticFile(`${React.useContext(BG)}/${n}`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280, ...style }} />;
export const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;
export const lin = Easing.linear, out = Easing.out(Easing.cubic), inOut = Easing.inOut(Easing.quad);
/** slow push-in / pull-out around a focus point */
export const Z: React.FC<{ t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; dx?: number; children: React.ReactNode }> = ({ t, a, b, z0 = 1, z1 = 1.08, fx = 360, fy = 640, dx = 0, children }) =>
  <AbsoluteFill style={{ transform: `translateX(${dx}px) scale(${L(z0, z1, k(t, a, b, lin))})`, transformOrigin: `${fx}px ${fy}px` }}>{children}</AbsoluteFill>;
export const shake = (t: number, amp: number) => `translate(${Math.sin(t * 61) * amp}px, ${Math.sin(t * 47 + 1) * amp}px)`;

/* ---------- characters ---------- */
export type Who = { x: number; y: number; h: number };
export const arm = (p: Who, side: "l" | "r", tx: number, ty: number, bob = 0, elbow: "down" | "up" = "down") => sheetReach(p, side, tx, ty, bob, elbow);
export const person = (p: Who, o: Outfit, pose: Pose, key?: React.Key, ground = true) => <g key={key}>
  {ground ? <ellipse cx={p.x + p.h * 0.05} cy={p.y + p.h * 0.004} rx={p.h * 0.19} ry={p.h * 0.03} fill="rgba(16,20,48,.45)" style={{ filter: "blur(7px)" }} /> : null}
  <g style={{ filter: "drop-shadow(-3px -2px 0 var(--rim, rgba(255,190,112,.8))) drop-shadow(10px 8px 12px rgba(10,12,34,.4))" }}><Sheet2D x={p.x} y={p.y} h={p.h} o={o} pose={pose} /></g></g>;
export const talk = (t: number, a: number, b: number, hz = 7) => t > a && t < b && Math.floor(t * hz * 2) % 2 === 0;
export const blink = (t: number, o = 0) => Math.floor(t * 30 + o) % 83 < 3;

/* ---------- rail lines and vehicles ---------- */
/** straight drawn track from anchors A/B (world x = -30 and +30 m). ang in degrees (CSS, clockwise), s = px per metre along it */
export const rail = (a: Pt, b: Pt) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy);
  return { at: (wx: number): Pt => [a[0] + ((wx + 30) * dx) / 60, a[1] + ((wx + 30) * dy) / 60], ang: (Math.atan2(dy, dx) * 180) / Math.PI, s: len / 60, cos: dx / len };
};
export type Rail = ReturnType<typeof rail>;
export type Kind = "loco" | "loco_hi" | "diesel" | "wagon" | "wagon_e";
/** one vehicle with its rail point (under its centre) at (x,y); s = screen px per metre; dist = metres rolled (spins the wheels) */
export const Car: React.FC<{ kind: Kind; x: number; y: number; s: number; ang?: number; flip?: boolean; dist?: number }> = ({ kind, x, y, s, ang = 0, flip, dist = 0 }) => {
  const m = AN["s_" + kind], q = s / m.ppm, bg = React.useContext(BG), ox = m.origin[0] * q, oy = m.origin[1] * q;
  if (x + m.w * q < -40 || x - m.w * q > 760) return null;
  return <div style={{ position: "absolute", left: x - ox, top: y - oy, width: m.w * q, height: m.h * q, transformOrigin: `${ox}px ${oy}px`, transform: `rotate(${ang}deg) scaleX(${flip ? -1 : 1})` }}>
    <Img src={staticFile(`${bg}/s_${kind}.png`)} style={{ position: "absolute", width: "100%", height: "100%" }} />
    <svg viewBox={`0 0 ${m.w} ${m.h}`} style={{ position: "absolute", width: "100%", height: "100%" }}>
      {m.wheels.map(([wx, wy, r]: number[], i: number) => <g key={i} transform={`translate(${wx} ${wy}) rotate(${(-dist / (r / m.ppm)) * 57.3})`}>
        <path d={`M${-r * 0.64},0 H${r * 0.64} M0,${-r * 0.64} V${r * 0.64}`} stroke="rgba(215,220,230,.6)" strokeWidth={4} strokeLinecap="round" /></g>)}
    </svg>
  </div>;
};
/** loco + wagons on a line. x = world x of the loco centre; the loco faces downhill (left) and wagons trail uphill; up = mirrored, climbing right */
export const Train: React.FC<{ ln: Rail; x: number; n?: number; kind?: "loco" | "diesel"; load?: boolean; up?: boolean; gap?: number; dist?: number; dy?: number }> = ({ ln, x, n = 5, kind = "loco", load = true, up, gap = 0, dist, dy = 0 }) => {
  const d = up ? -1 : 1, roll = dist ?? (up ? x : -x), first = (kind === "loco" ? 17.3 : 16.4) + gap;
  const cars = Array.from({ length: n }, (_, i) => x + d * (first + i * (11.0 + gap)) * ln.cos);
  return <>{cars.map((wx, i) => { const p = ln.at(wx); return <Car key={i} kind={load ? "wagon" : "wagon_e"} x={p[0]} y={p[1] + dy} s={ln.s} ang={ln.ang} flip={up} dist={roll} />; })}
    <Car kind={kind} x={ln.at(x)[0]} y={ln.at(x)[1] + dy} s={ln.s} ang={ln.ang} flip={up} dist={roll} /></>;
};

/* ---------- air ---------- */
export const Snow: React.FC<{ t: number; n?: number; seed?: number; wind?: number; a?: number }> = ({ t, n = 70, seed = 1, wind = -35, a = 1 }) =>
  <Svg>{Array.from({ length: n }, (_, i) => { const r = (j: number) => random(`sn${seed}-${i}-${j}`), big = i % 11 === 0;
    const y = ((r(2) * 1340 + t * (50 + r(3) * 90)) % 1340) - 30, x = ((((r(1) * 820 + t * wind * (0.5 + r(4))) % 820) + 820) % 820) - 50;
    return <circle key={i} cx={x + Math.sin(t * (1 + r(5)) + i) * 7} cy={y} r={big ? 4.5 + r(6) * 4 : 1.2 + r(6) * 2} fill="#fff" opacity={(big ? 0.35 : 0.75) * a} />; })}</Svg>;
/** horizontal speed lines */
export const Streaks: React.FC<{ t: number; a?: number; y0?: number; y1?: number; ang?: number; n?: number }> = ({ t, a = 0.5, y0 = 150, y1 = 820, ang = -17, n = 14 }) =>
  <Svg><g transform={`rotate(${ang} 360 640)`}>{Array.from({ length: n }, (_, i) => { const r = (j: number) => random(`st${i}-${j}`), len = 90 + r(2) * 160;
    const x = ((t * (900 + r(3) * 700) + r(1) * 1300) % 1300) - 300; return <rect key={i} x={x} y={y0 + r(4) * (y1 - y0)} width={len} height={2 + r(5) * 3} rx={2} fill="#fff" opacity={a * (0.35 + 0.65 * r(6))} />; })}</g></Svg>;
/** puffs rising from (x,y) */
export const Smoke: React.FC<{ t: number; x: number; y: number; col?: string; n?: number; rise?: number; size?: number; a?: number; seed?: number; wind?: number }> = ({ t, x, y, col = "#4a4a52", n = 9, rise = 260, size = 40, a = 0.7, seed = 1, wind = 40 }) =>
  <Svg><g style={{ filter: "blur(5px)" }}>{Array.from({ length: n }, (_, i) => { const ph = (t * 0.75 + i / n) % 1, r = (j: number) => random(`sm${seed}-${i}-${j}`);
    return <circle key={i} cx={x + wind * ph * ph + Math.sin(ph * 9 + i) * 10 * ph} cy={y - rise * ph} r={size * (0.3 + ph) * (0.8 + r(1) * 0.4)} fill={col} opacity={a * (1 - ph)} />; })}</g></Svg>;
export const Sparks: React.FC<{ t: number; x: number; y: number; a?: number; n?: number; dir?: number }> = ({ t, x, y, a = 1, n = 34, dir = 1 }) =>
  <Svg>{Array.from({ length: n }, (_, i) => { const r = (j: number) => random(`sk${i}-${j}`), ph = (t * (1.6 + r(1)) + r(2)) % 1, vx = dir * (60 + r(3) * 300), vy = -40 - r(4) * 260;
    const px = x + vx * ph, py = y + vy * ph + 520 * ph * ph; return <line key={i} x1={px} y1={py} x2={px - vx * 0.05} y2={py - (vy + 1040 * ph) * 0.05} stroke={i % 3 ? "#ffc14a" : "#fff0c0"} strokeWidth={3.5} strokeLinecap="round" opacity={a * (1 - ph)} />; })}</Svg>;
export { k, L };
