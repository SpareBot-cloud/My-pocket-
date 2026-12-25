// Cameras + light moods for the suspension-bridge cable Short. The same numbers drive the three.js stills (BridgeBg.tsx) AND the 2D projection (Bridge.tsx).
// World = Blender convention (Z up, metres, water z=0).
import type { Cam } from "../style/flat2d";
export type V3 = [number, number, number];
export type Shot = { set: "w" | "k" | "b" | "m" | "cb" | "l"; loc: V3; tgt: V3; lens: number; tod?: string };
export const TOWER_H = 76, TOWER_W = 30, DECK_Z = 26, DECK_W = 12, CABLE_X = 8.4;
// bridges run along +Y (across the strait), portals face the camera. Hero's: towers H1, H2 at x=28. Rival's: R1, R2 at x=-30 (half-built deck ends at y=150).
export const H1: V3 = [28, 100, 0], H2: V3 = [28, 430, 0], R1: V3 = [-30, 16, 0], R2: V3 = [-30, 330, 0];
export const QUAY_Z = 1.6, TUG_DECK = 2.4, BARGE_DECK = 1.5;

export type Tod = { hdr: string; i: number; bgI: number; rot: number; fog: string; fogN: number; fogF: number; sun: string; sunI: number; sunV: V3; water: string; exp: number; hemi: [string, string, number] };
export const TODS: Record<string, Tod> = {
  day: { hdr: "kloofendal_43d_clear_puresky", i: 1.0, bgI: 1.0, rot: 0.15, fog: "#bcd2e0", fogN: 160, fogF: 2600, sun: "#fff0d8", sunI: 3.4, sunV: [0.591, 0.683, 0.43], water: "#24505c", exp: 1.0, hemi: ["#ffffff", "#b8a890", 0.35] },
  gale: { hdr: "kloofendal_overcast_puresky", i: 0.8, bgI: 0.78, rot: 0.15, fog: "#76848f", fogN: 80, fogF: 1500, sun: "#cdd8e2", sunI: 1.1, sunV: [0.802, 0.391, 0.451], water: "#1f3b46", exp: 0.95, hemi: ["#dfe8f0", "#4a5058", 0.5] },
  night: { hdr: "qwantani_night_puresky", i: 0.9, bgI: 1.0, rot: 0.3, fog: "#0b1626", fogN: 40, fogF: 1100, sun: "#a9c4ff", sunI: 1.5, sunV: [-0.3, 0.7, -0.5], water: "#08141f", exp: 1.0, hemi: ["#3a4c7a", "#10151f", 0.5] },
  dawn: { hdr: "qwantani_sunrise_puresky", i: 1.0, bgI: 0.6, rot: 2.56, fog: "#e8b894", fogN: 120, fogF: 2400, sun: "#ffb070", sunI: 3.4, sunV: [0.808, 0.034, 0.588], water: "#2a6070", exp: 1.0, hemi: ["#ffd6b0", "#4a5058", 0.45] },
};

export const SHOTS: Record<string, Shot> = {
  // wide strait
  w1: { set: "w", loc: [18, 30, 32], tgt: [28, 100, 52], lens: 24 },               // hero's tower close from the water, looking along his bridge (wire spinning)
  w2: { set: "w", loc: [0, -50, 12], tgt: [0, 80, 40], lens: 20 },               // both bridges run away from us: rival's (left, near tower) and hero's (right)
  w3: { set: "w", loc: [44, 48, 10], tgt: [28, 100, 40], lens: 22 },             // hero's tower from the east, gale sway
  w4: { set: "w", loc: [36, -20, 40], tgt: [28, 140, 27], lens: 30 },             // dawn: down the hero's deck, last section locks in
  // dock + tug
  k1: { set: "k", loc: [-1.0, -5.6, 2.9], tgt: [0.6, 0, 2.5], lens: 34 },           // dock crowd, tug at right behind
  k2: { set: "k", loc: [2.2, -1.0, 6.6], tgt: [5.4, 4.45, 6.1], lens: 55 },           // rival on the tug roof, low angle
  // rival's barge
  b1: { set: "b", loc: [-29.0, -7.4, 3.2], tgt: [-29, -3, 2.5], lens: 32 },
  b2: { set: "b", loc: [-30.4, -5.8, 3.9], tgt: [-31.2, -1, 4.7], lens: 40 },         // thick forged link close
  // workshop
  m: { set: "m", loc: [0, 0, 1.0], tgt: [0, 0, 0], lens: 50 },                    // top-down bench
  cb: { set: "cb", loc: [0, -2.85, 1.9], tgt: [0, 0, 1.9], lens: 50 },              // chalkboard
  // tug + launch
  l1: { set: "l", loc: [-0.9, -5.4, 3.9], tgt: [-1.1, 0.8, 2.4], lens: 42 },
};
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a: V3): V3 => { const l = Math.hypot(...a); return [a[0] / l, a[1] / l, a[2] / l]; };
/** Blender-convention camera as the Cam of style/flat2d.proj. Top-down shots (m) use up = +Y. */
export const camOf = (s: Shot): Cam => {
  const f = norm(sub(s.tgt, s.loc)), top = Math.abs(f[2]) > 0.99, r = top ? [1, 0, 0] as V3 : norm(cross(f, [0, 0, 1])), u = cross(r, f), L = s.loc;
  return { M: [[...r, -dot(r, L)], [...u, -dot(u, L)], [-f[0], -f[1], -f[2], dot(f, L)], [0, 0, 0, 1]], f: (s.lens / 36) * 720, w: 720, h: 1280 };
};
