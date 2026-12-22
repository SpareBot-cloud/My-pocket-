// Cameras for the lacquer Short: same numbers drive the three.js background still AND the 2D stickmen projection.
import type { Cam } from "../style/flat2d";
export type V3 = [number, number, number];
export type Shot = { set: "room" | "class" | "macro"; loc: V3; tgt: V3; lens: number };
export const SHOTS: Record<string, Shot> = {
  room: { set: "room", loc: [0.3, -1.9, 1.5], tgt: [0.3, 1.2, 1.0], lens: 40 },
  duo: { set: "room", loc: [0.55, -0.7, 1.4], tgt: [0.55, 1.2, 1.1], lens: 38 },
  board: { set: "room", loc: [1.3, 0.2, 1.5], tgt: [1.3, 3.5, 1.55], lens: 36 },
  class: { set: "class", loc: [0.0, -1.9, 1.45], tgt: [0.0, 1.2, 1.02], lens: 34 },
  macro: { set: "macro", loc: [0, -0.04, 1.3], tgt: [0, 0, 0], lens: 36 },
};
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a: V3): V3 => { const l = Math.hypot(...a); return [a[0] / l, a[1] / l, a[2] / l]; };
/** Blender-convention camera (looks along -Z, Z-up world) as the Cam of style/flat2d.proj */
export const camOf = (s: Shot): Cam => {
  const f = norm(sub(s.tgt, s.loc)), r = norm(cross(f, [0, 0, 1])), u = cross(r, f), L = s.loc;
  return { M: [[...r, -dot(r, L)], [...u, -dot(u, L)], [-f[0], -f[1], -f[2], dot(f, L)], [0, 0, 0, 1]], f: (s.lens / 36) * 720, w: 720, h: 1280 };
};
