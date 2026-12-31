// People of the gravel-vs-concrete railroad Short (Style V1.2 sheet characters). GravCards renders them on a clear background (12 looping frames each):
// blender-bg/grvshots.py stands those pictures in the 3D scenes as cut-out cards, so lamps, rain light and shadows fall over them like over anything else.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { StickLook, InkScale, V2_INK, Outfit } from "../style/flat2d";
import { Sheet2D } from "../style/sheet2d";
import { Who } from "./OreKit";
import { mk } from "./TunCast";

const BOOT = { shoes: "#2b2622", shoeStyle: "boot" as const, brows: "#2b2622" };
const ORANGE = "#ff7a14", SILVER = "#e6e9ec";
/** engineer: orange hi-vis vest with silver bands, white hard hat, short grey beard */
export const ENG: Outfit = { shirt: "#46556b", collar: true, sleeve: "long", vest: ORANGE, stripe: SILVER, pants: "#2a2f3a", belt: "#16171a", ...BOOT, hat: "hard", hatColor: "#f1f1ec", beard: "#a2a29f", brows: "#9a9a97" };
/** rival: navy driver's cap, red neck scarf, thin moustache, navy uniform jacket */
export const RIV: Outfit = { shirt: "#e3e6ea", collar: true, sleeve: "long", coat: "#1b2a4a", lapel: true, buttons: 4, buttonColor: "#d4b24a", scarf: "#c8221b", pants: "#1b2132", belt: "#16171a", ...BOOT, hat: "cap", hatColor: "#14213d", mustache: "#2a2622", brows: "#2a2622" };
const CREW: Outfit = { ...RIV, scarf: undefined, coat: "#33405e", hatColor: "#3c4452", mustache: undefined, glasses: true };
const CREW2: Outfit = { ...RIV, scarf: undefined, coat: "#2b3a52", hatColor: "#14213d", mustache: undefined };
const MIXER: Outfit = { shirt: "#c9b04a", collar: true, sleeve: "short", vest: ORANGE, stripe: SILVER, pants: "#4a4f57", belt: "#16171a", ...BOOT, hat: "hard", hatColor: "#f2c200" };
const WORK: Outfit = { shirt: "#3a3f4a", collar: true, sleeve: "long", vest: ORANGE, stripe: SILVER, pants: "#23272f", belt: "#16171a", ...BOOT, hat: "hard", hatColor: "#f1f1ec", brows: "#2b2622" };

type P2 = [number, number];
type Sp = Parameters<typeof mk>[1];
const br = (q: number, a = 0.5) => a * Math.sin(q * 2 * Math.PI);          // slow breathing, loops in 12 frames
const wv = (q: number, a: number) => a * Math.sin(q * 2 * Math.PI);
/** every card: 12 frames that loop. Order = card id used by grvshots.py */
export const NAMES = ["eng calm", "eng wave", "eng grip", "eng lift1", "eng lift2", "eng lift3", "eng grin", "eng radio", "riv laugh", "riv shout", "riv grip", "riv slam", "crew smirk", "crew smirk2", "mixer driver", "worker", "riv listen"] as const;
export const CARDS: [string, Outfit, (q: number) => Sp][] = [
  ["eng calm", ENG, (q) => ({ mood: "smile", look: [0.4, 0.05], bob: br(q), l: [-13, 38], r: [13, 38] })],
  ["eng wave", ENG, (q) => ({ mood: "frown", look: [0.6, 0], bob: br(q * 2, 0.4), r: [23 + wv(q, 4), 76 + wv(q + 0.25, 3)], er: "up", rh: "open", l: [-13, 38] })],
  ["eng grip", ENG, (q) => ({ mood: "flat", look: [0.2, 0.5], bob: br(q, 0.3), lean: 4, l: [-17, 34], r: [17, 34], lh: "fist", rh: "fist", ll: [3, 0], rl: [3, 0] })],
  ["eng lift1", ENG, (q) => ({ mood: "flat", look: [0.2, 0.5], bob: br(q, 0.3), lean: 2, l: [-17, 44], r: [17, 44], lh: "fist", rh: "fist" })],
  ["eng lift2", ENG, (q) => ({ mood: "o", look: [0.2, 0.6], bob: br(q, 0.3), lean: -1, l: [-17, 54], r: [17, 54], lh: "fist", rh: "fist" })],
  ["eng lift3", ENG, (q) => ({ mood: "o", look: [0.3, 0.7], bob: br(q, 0.3), lean: -3, l: [-17, 64], r: [17, 64], lh: "fist", rh: "fist" })],
  ["eng grin", ENG, (q) => ({ mood: "grin", look: [0.3, 0], bob: br(q), l: [-13, 38], r: [13, 38] })],
  ["eng radio", ENG, (q) => ({ mood: "grin", look: [0.3, 0], bob: br(q, 0.4), r: [11, 79], er: "up", rh: "fist", l: [-13, 38], talk: (q * 3) % 1 < 0.55 })],
  ["riv laugh", RIV, (q) => ({ mood: "laugh", look: [0.8, 0.5], bob: br(q * 3, 1.0), r: [27, 58], er: "up", rh: "point", l: [-13, 40], talk: true })],
  ["riv shout", RIV, (q) => ({ mood: "angry", look: [-0.5, 0], bob: br(q * 2, 0.6), r: [11, 79], er: "up", rh: "fist", l: [-13, 38], talk: (q * 3) % 1 < 0.6 })],
  ["riv grip", RIV, (q) => ({ mood: "grin", look: [-0.5, 0.2], bob: br(q, 0.3), r: [16, 62], rh: "fist", l: [-13, 38] })],
  ["riv slam", RIV, (q) => ({ mood: "scared", look: [-0.6, 0.3], bob: br(q * 2, 0.8), r: [16, 40], rh: "fist", l: [-12, 66], lh: "fist" })],
  ["crew smirk", CREW, (q) => ({ mood: "smirk", look: [-0.6, 0.1], bob: br(q, 0.4), l: [-13, 38], r: [13, 38] })],
  ["crew smirk2", CREW2, (q) => ({ mood: "grin", look: [-0.6, 0.1], bob: br(q, 0.4), l: [-13, 38], r: [13, 38] })],
  ["mixer driver", MIXER, (q) => ({ mood: "o", look: [0.5, 0], bob: br(q, 0.3), l: [-13, 38], r: [13, 38] })],
  ["worker", WORK, (q) => ({ mood: "flat", look: [0.4, 0.4], bob: br(q, 0.3), r: [24, 52], rh: "point", l: [-13, 38] })],
  ["riv listen", RIV, (q) => ({ mood: "shock", look: [-0.6, 0], bob: br(q * 2, 0.5), r: [11, 79], er: "up", rh: "fist", l: [-13, 38] })],
];
export const GravCards: React.FC = () => {
  const f = useCurrentFrame(), [, o, fn] = CARDS[Math.floor(f / 12) % CARDS.length], sp = fn((f % 12) / 12), H = 1000, p: Who = { x: 360, y: 1235, h: H };
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill><svg width={720} height={1280}><Sheet2D x={p.x} y={p.y} h={p.h} o={o} pose={mk(p, sp)} /></svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
};
