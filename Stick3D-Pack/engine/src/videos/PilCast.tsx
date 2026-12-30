// People of the mountain rack-railway Short (Style V1.2 sheet characters). PilCards renders them on a clear background: blender-bg/pilatusshots.py stands
// those pictures inside the train and on the platform as cut-out cards, so windows, railings and shadows fall over them correctly.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { StickLook, InkScale, V2_INK, Outfit, Pose, Mood, Grip } from "../style/flat2d";
import { Sheet2D } from "../style/sheet2d";
import { Who, arm } from "./OreKit";

const BOOT = { shoes: "#3a2f28", shoeStyle: "boot" as const, brows: "#2b2622" };
export const LOCHER: Outfit = { shirt: "#f1ece0", collar: true, sleeve: "long", tie: "#5b2230", vest: "#4a4f58", jacket: "#6a5440", lapel: true, buttons: 3, buttonColor: "#d8c8a4", pants: "#54432f", belt: "#1d1b19", shoes: "#1f1a17", hair: "slick", hairColor: "#5a4a3c", mustache: "#5a4a3c", brows: "#43372d" };
const DRIVER: Outfit = { shirt: "#eef1f4", collar: true, sleeve: "long", tie: "#8f1a20", jacket: "#24344f", lapel: true, buttons: 3, buttonColor: "#d8b24a", pants: "#24344f", belt: "#15161a", ...BOOT, hat: "naval", hatColor: "#24344f", mustache: "#6a5646", hair: "slick", hairColor: "#6a5646" };
const A: Outfit = { shirt: "#e9eef2", collar: true, sleeve: "long", jacket: "#f0b429", lapel: true, buttons: 3, buttonColor: "#7a5a12", pants: "#3c4a5e", belt: "#2c2a26", ...BOOT, hat: "beanie", hatColor: "#2f6fa8" };
const B: Outfit = { shirt: "#2f8f8a", collar: true, sleeve: "rolled", pants: "#6d5a44", belt: "#2c2a26", ...BOOT, hat: "cap", hatColor: "#f2f2ee", glasses: true };
const C: Outfit = { shirt: "#f4efe4", collar: true, sleeve: "long", vest: "#3f6b46", pants: "#4b4f58", belt: "#2c2a26", ...BOOT, hair: "whiteSides", hairColor: "#e8e8e4", brows: "#b9b6ae", mustache: "#dedbd2", hat: "fedora", hatColor: "#7a6a4c" };
const D: Outfit = { shirt: "#dfe7ee", collar: true, sleeve: "long", jacket: "#5a6fb0", lapel: true, buttons: 3, buttonColor: "#d8dbe6", pants: "#2f3a4b", belt: "#2c2a26", ...BOOT, hair: "slick", hairColor: "#a5662f", brows: "#7a4a22" };
const E_: Outfit = { shirt: "#f28a3c", collar: true, sleeve: "short", pants: "#3f5b3a", belt: "#2c2a26", ...BOOT, hat: "cap", hatColor: "#3f5b3a" };

type P2 = [number, number];
type Sp = { l?: P2; r?: P2; look?: P2; mood?: Mood; bob?: number; lean?: number; lh?: Grip; rh?: Grip; talk?: boolean; blink?: boolean; el?: "down" | "up"; er?: "down" | "up" };
/** pose from hand targets in 1 % of body height: x from the body centre, y up from the feet */
export const mk = (p: Who, s: Sp): Pose => {
  const u = p.h / 100, g = (v: P2): P2 => [p.x + v[0] * u, p.y - v[1] * u], l = g(s.l ?? [-14, 40]), r = g(s.r ?? [14, 40]);
  return { mood: s.mood ?? "flat", look: s.look ?? [0, 0], bob: s.bob ?? 0, lean: s.lean ?? 0, la: arm(p, "l", l[0], l[1], 0, s.el ?? "down"), ra: arm(p, "r", r[0], r[1], 0, s.er ?? "down"), lh: s.lh ?? "relaxed", rh: s.rh ?? "relaxed", ll: [2, 0], rl: [2, 0], talk: s.talk, blink: s.blink, sweat: false };
};
const wave = (q: number, side = 1): Sp => ({ [side > 0 ? "r" : "l"]: [side * (20 + 5 * Math.sin(q * 2 * Math.PI)), 82], [side > 0 ? "er" : "el"]: "up", [side > 0 ? "rh" : "lh"]: "open" }) as Sp;
/** every card: 12 frames that loop (only wavers move) */
export const CARDS: [Outfit, (q: number) => Sp][] = [
  [DRIVER, () => ({ l: [-12, 58], r: [12, 58], lh: "fist", rh: "fist", look: [0, 0.05] })],
  [DRIVER, () => ({ l: [-12, 58], r: [12, 58], lh: "fist", rh: "fist", mood: "worry", look: [0.5, -0.1] })],
  [A, (q) => ({ mood: "grin", ...wave(q) })], [B, () => ({ mood: "smile", look: [-0.5, 0], l: [-20, 66], el: "up", lh: "point" })], [C, () => ({ mood: "smile", look: [-0.4, 0] })],
  [D, (q) => ({ mood: "laugh", ...wave(q + 0.4, -1) })], [E_, () => ({ mood: "o", look: [0.5, -0.2] })], [D, () => ({ mood: "worry", l: [-20, 60], r: [20, 60], el: "up", er: "up", lh: "open", rh: "open", look: [0.4, -0.2] })], [A, () => ({ mood: "scared", look: [0.5, -0.1] })],
];
export const PilCards: React.FC = () => {
  const f = useCurrentFrame(), [o, sp] = CARDS[Math.floor(f / 12) % CARDS.length], p: Who = { x: 360, y: 1235, h: 1000 };
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill><svg width={720} height={1280}><Sheet2D x={p.x} y={p.y} h={p.h} o={o} pose={mk(p, sp((f % 12) / 12))} /></svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
};
