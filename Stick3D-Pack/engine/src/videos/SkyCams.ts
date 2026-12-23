// Cameras for the skyscraper-with-a-hole Short. The same numbers drive the three.js background stills (SkyBg.tsx) AND the 2D stickman projection (Skyscraper.tsx).
// World = Blender convention (Z up, metres). Towers: R (rival, solid) x -13..13, y -37..-11, roof z=150.
// B (builder) x -13..13, y 11..37; open level z 140..164 = four 6 m corner piers, floor deck at z=140, crown z 164..176 on top.
import type { Cam } from "../style/flat2d";
export type V3 = [number, number, number];
export type Shot = { set: "w" | "t" | "d" | "o" | "m" | "bp"; loc: V3; tgt: V3; lens: number };
export const R_TOP = 150, B_DECK = 140, B_OPEN = 24, B_TOP = 176, TW = 26;
export const SHOTS: Record<string, Shot> = {
  w1: { set: "w", loc: [270, -24, 126], tgt: [0, 0, 121], lens: 100 },   // both towers from the east (R left, B right), tops in the upper half
  w2: { set: "w", loc: [120, 18, 154], tgt: [0, 24, 152], lens: 100 },   // B open level close
  w3: { set: "w", loc: [110, -30, 138], tgt: [0, -24, 134], lens: 90 },  // R top close (banner, offices)
  t: { set: "t", loc: [-8, -21, 151.8], tgt: [-1, 11, 152.4], lens: 35 }, // rival's roof terrace, B across the street
  d: { set: "d", loc: [-2.4, 24, 141.7], tgt: [-4.6, 8, 142.4], lens: 40 },  // builder on the open deck, R across the street
  o: { set: "o", loc: [7.0, -18.6, 147.7], tgt: [7.0, -11, 148.0], lens: 24 }, // office on R top floor (z 146.25): "in" layer = room, "out" layer = view through the windows
  tea: { set: "m", loc: [0, 0, 0.27], tgt: [0, 0, 0.08], lens: 50 },
  bp: { set: "bp", loc: [0, 0, 0.95], tgt: [0, 0, 0], lens: 50 },
};
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a: V3): V3 => { const l = Math.hypot(...a); return [a[0] / l, a[1] / l, a[2] / l]; };
/** Blender-convention camera (looks along -Z, Z-up world) as the Cam of style/flat2d.proj. Top-down shots (tea, bp) use up = +Y. */
export const camOf = (s: Shot): Cam => {
  const f = norm(sub(s.tgt, s.loc)), top = Math.abs(f[2]) > 0.99, r = top ? [1, 0, 0] as V3 : norm(cross(f, [0, 0, 1])), u = cross(r, f), L = s.loc;
  return { M: [[...r, -dot(r, L)], [...u, -dot(u, L)], [-f[0], -f[1], -f[2], dot(f, L)], [0, 0, 0, 1]], f: (s.lens / 36) * 720, w: 720, h: 1280 };
};
