// People of the night tunnel-signals Short (Style V1.2 sheet characters). TunCards renders them on a clear background: blender-bg/tunshots.py stands those
// pictures in the 3D scenes as cut-out cards, so lamps, barriers and shadows fall over them like over anything else.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { StickLook, InkScale, V2_INK, Outfit, Pose, Mood, Grip } from "../style/flat2d";
import { Sheet2D } from "../style/sheet2d";
import { Who, arm } from "./OreKit";

const BOOT = { shoes: "#2b2622", shoeStyle: "boot" as const, brows: "#2b2622" };
/** hero's crew: lime hi-vis jacket with silver bands, blue hard hat. rival's crew: orange hi-vis, red hard hat (the red train) */
const LIME = "#c6e000", ORANGE = "#ff7a14", SILVER = "#e6e9ec";
export const HERO: Outfit = { shirt: "#22304a", collar: true, sleeve: "long", jacket: LIME, stripe: SILVER, pants: "#222833", belt: "#16171a", ...BOOT, hat: "hard", hatColor: "#1d5fc4", brows: "#4a4a4a" };
export const MATE: Outfit = { shirt: "#3d4a5e", collar: true, sleeve: "long", jacket: LIME, stripe: SILVER, pants: "#2c313a", belt: "#16171a", ...BOOT, hat: "hard", hatColor: "#1d5fc4" };
export const MATE2: Outfit = { ...MATE, shirt: "#6a4a3a", pants: "#3a3f4a", glasses: true };
const FORE: Outfit = { shirt: "#cfd3d8", collar: true, sleeve: "long", jacket: ORANGE, stripe: SILVER, pants: "#3a3a3d", belt: "#16171a", ...BOOT, hat: "hard", hatColor: "#c8221b", mustache: "#b9b4aa", brows: "#9a968e" };
export const RC: Outfit = { shirt: "#7a2f1e", collar: true, sleeve: "long", jacket: ORANGE, stripe: SILVER, pants: "#2f3238", belt: "#16171a", ...BOOT, hat: "hard", hatColor: "#c8221b" };
const RC2: Outfit = { ...RC, shirt: "#2d4a3a", pants: "#453a2c", glasses: true };

type P2 = [number, number];
type Sp = { lie?: boolean; drop?: number; ll?: P2; rl?: P2; l?: P2; r?: P2; look?: P2; mood?: Mood; bob?: number; lean?: number; lh?: Grip; rh?: Grip; talk?: boolean; blink?: boolean; el?: "down" | "up"; er?: "down" | "up" };
/** pose from hand targets in 1 % of body height: x from the body centre, y up from the feet */
export const mk = (p: Who, s: Sp): Pose => {
  const u = p.h / 100, g = (v: P2): P2 => [p.x + v[0] * u, p.y - v[1] * u], l = g(s.l ?? [-14, 40]), r = g(s.r ?? [14, 40]);
  return { mood: s.mood ?? "flat", look: s.look ?? [0, 0], bob: s.bob ?? 0, lean: s.lean ?? 0, la: arm(p, "l", l[0], l[1], 0, s.el ?? "down"), ra: arm(p, "r", r[0], r[1], 0, s.er ?? "down"), lh: s.lh ?? "relaxed", rh: s.rh ?? "relaxed", ll: s.ll ?? [2, 0], rl: s.rl ?? [2, 0], talk: s.talk, blink: s.blink };
};
const br = (q: number, a = 0.5) => a * Math.sin(q * 2 * Math.PI);          // slow breathing, loops in 12 frames
/** every card: 12 frames that loop */
export const CARDS: [string, Outfit, (q: number) => Sp][] = [
  ["hero", HERO, (q) => ({ look: [0.6, 0.05], bob: br(q), r: [13, 36], rh: "fist" })],
  ["hero grin", HERO, (q) => ({ mood: "grin", look: [0.2, 0], bob: br(q), talk: false })],
  ["hero ear", HERO, (q) => ({ mood: "flat", look: [0.2, 0], bob: br(q), r: [13, 79], er: "up", rh: "open" })],
  ["mate up 1", MATE, (q) => ({ look: [0.3, 0.9], bob: br(q, 0.3) })],
  ["mate up 2", MATE2, (q) => ({ look: [0.1, 0.9], mood: "o", bob: br(q, 0.3) })],
  ["mate up 3", MATE, (q) => ({ look: [0.5, 0.8], bob: br(q, 0.4), l: [-12, 48], lh: "fist" })],
  ["foreman laugh", FORE, (q) => ({ mood: "laugh", look: [-0.3, -0.2], bob: br(q * 3, 1.0), l: [-9, 52], r: [9, 52], lh: "fist", rh: "fist", talk: true })],
  ["foreman bark", FORE, (q) => ({ mood: "angry", look: [-0.3, 0], bob: br(q * 2, 0.5), r: [13, 90], er: "up", rh: "fist", talk: q > 0.15 && q < 0.8 })],
  ["rival ear 1", RC, (q) => ({ mood: "grin", look: [0.1, 0], bob: br(q), r: [12, 79], er: "up", rh: "open" })],
  ["rival ear 2", RC2, (q) => ({ mood: "smirk", look: [0.1, 0], bob: br(q), l: [-12, 79], el: "up", lh: "open" })],
  ["spotter ear", RC2, (q) => ({ mood: "flat", look: [-0.5, 0], bob: br(q, 0.3), r: [13, 79], er: "up", rh: "open" })],
  ["spotter slam", RC2, (q) => ({ mood: "shock", look: [-0.4, 0.1], bob: br(q, 0.8), r: [14, 48], rh: "fist", l: [-12, 66] })],
  ["rival on rail", RC, (q) => ({ lie: true, mood: "o", look: [0.7, 0.1], bob: br(q, 0.4), l: [-12, 34], lh: "relaxed", r: [10, 34], rh: "relaxed" })],
  ["wall listen", MATE2, (q) => ({ mood: "worry", look: [-0.4, 0], bob: br(q, 0.3), l: [-12, 79], el: "up", lh: "open" })],
  ["wall call", MATE, (q) => ({ mood: "o", look: [0.4, 0.1], bob: br(q, 0.6), l: [-12, 70], r: [12, 70], el: "up", er: "up", lh: "open", rh: "open", talk: q < 0.7 })],
  ["rival brag", RC, (q) => ({ mood: "grin", look: [0.5, 0], bob: br(q), r: [34, 74], er: "up", rh: "point" })],
];
export const TunCards: React.FC = () => {
  const f = useCurrentFrame(), [, o, fn] = CARDS[Math.floor(f / 12) % CARDS.length], sp = fn((f % 12) / 12);
  /** a lying man is the standing sheet turned 90 degrees (feet left, head right, resting on his side) at 64 % size so that he fits the card; the 3D card is taller by 1/0.64 to make up */
  const H = sp.lie ? 640 : 1000, p: Who = { x: 360, y: sp.lie ? 1130 + H / 2 : 1235 + (sp.drop ?? 0) * 10, h: H };
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill><svg width={720} height={1280}><g transform={sp.lie ? "rotate(90 360 1130)" : undefined}><Sheet2D x={p.x} y={p.y} h={p.h} o={o} pose={mk(p, sp)} /></g></svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
};
