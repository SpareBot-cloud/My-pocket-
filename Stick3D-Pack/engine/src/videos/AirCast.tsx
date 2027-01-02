// People of the invisible airport Short (Style V1.2 sheet characters; skin tones, suits and props from the written visual plan). blender-bg/airshots.py writes every pose it needs to
// public/airport/cards.json, AirCards renders them on a clear background and Blender stands the pictures in the 3D sets as cut-out cards.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { StickLook, InkScale, V2_INK, Outfit, Pose, walk } from "../style/flat2d";
import { Sheet2D } from "../style/sheet2d";
import { Who } from "./OreKit";
import { mk } from "./TunCast";
import cards from "../../public/airport/cards.json";

const BROWN = "#9a6340", BROWN2 = "#c08a5e", TAN = "#e6bd92", OLIVE = "#dfc295", FAIR = "#f7dcc4", FAIR2 = "#f3d0b0";
const B = { sleeve: "long" as const, collar: true, shirt: "#f6f4ee", shoes: "#1c1a19", low: true, brows: "#2b2622" };
const con: Outfit = { ...B, skin: BROWN, coat: "#1f2c50", suit: true, stripes: "#7f8fbb", tie: "#1f8a4c", pants: "#1b2646", crop: "#1c1715", watch: "#f0c040", brows: "#1c1715", eyeWhite: true, badge: ["GOVERNOR,", "CENTRAL BANK"] };
const suit: Outfit = { ...B, skin: OLIVE, coat: "#1d1e23", suit: true, tie: "#c3202a", pants: "#191a1e" };
const trench: Outfit = { ...B, coat: "#cfa873", trench: true, tie: "#3b3f4a", pants: "#4a4038", shoes: "#3a2a1e" };
export const CAST: Record<string, Outfit> = {
  con, conback: { ...con, back: true, badge: undefined },
  dir: { ...B, skin: TAN, coat: "#8b9199", suit: true, tie: "#2f6fd0", pants: "#6f757d", round: "#3a3f4a", top: "#5a4030", brows: "#4a3526", pen: "r" }, dirx: { ...B, skin: TAN, coat: "#8b9199", suit: true, tie: "#2f6fd0", pants: "#6f757d", round: "#3a3f4a", top: "#5a4030", brows: "#4a3526" },
  lead: { ...suit, top: "#2b1d14", brows: "#2b1d14" }, buyer: { ...suit, top: "#4a3020", mustache: "#4a3020", brows: "#4a3020" }, quest: { ...suit, top: "#b9bcc0", brows: "#8e9094" },
  owner: { ...B, skin: FAIR, coat: "#efe2c0", suit: true, tie: "#a9783a", pants: "#e6d7b2", shoes: "#8a5a34", hair: "whiteSides", hairColor: "#cdd1d4", mustache: "#cdd1d4", bushy: true, brows: "#dcd8cc" },
  lady: { ...B, skin: FAIR, dress: "#f3e6c6", pants: "#19171a", shoes: "#c9ac78", bun: "#e4e2dc", pearls: true, brows: "#a9a49a" },
  ownerback: { ...B, skin: FAIR, coat: "#efe2c0", suit: true, pants: "#e6d7b2", shoes: "#8a5a34", hair: "whiteSides", hairColor: "#b3b9be", back: true },
  ladyback: { ...B, skin: FAIR, dress: "#f3e6c6", pants: "#19171a", shoes: "#c9ac78", bun: "#b9bfc4", back: true },
  dBR: { ...trench, skin: BROWN2, flag: "BR", top: "#2b1d14" }, dGB: { ...trench, skin: FAIR2, flag: "GB", top: "#a8552a", brows: "#8a4522", mustache: "#a8552a" }, dNG: { ...trench, skin: BROWN, flag: "NG", crop: "#1c1715", eyeWhite: true, brows: "#1c1715" },
  dCH: { ...trench, skin: FAIR, flag: "CH", top: "#dcb765", brows: "#a8843c" }, dUS: { ...trench, skin: TAN, flag: "US", top: "#4a3324" },
};
type Spec = { o: string; s?: Parameters<typeof mk>[1] & { sweat?: boolean; fog?: number; turn?: number; badgeAt?: [number, number, number]; noBadge?: boolean }; walk?: number; dir?: 1 | -1; run?: 1 };
/** running: long steps, high heels, bent arms, a short flight between the steps; dx in % of body height */
export const run = (dx: number, dir: 1 | -1): Pose => {
  const ph = (Math.abs(dx) / 62) * Math.PI, R = Math.PI / 180, leg = (q: number): [number, number] => { const th = 8 + 36 * Math.sin(q), kn = 14 + 74 * Math.max(0, Math.cos(q - 0.35)); return [th, th - kn]; };
  const a = leg(ph), b = leg(ph + Math.PI), low = (l: [number, number]) => 20.5 * (Math.cos(l[0] * R) + Math.cos(l[1] * R)), sw = Math.sin(ph), fl = Math.max(0, Math.abs(sw) - 0.55) / 0.45, f = (v: number) => dir * v;
  const ua = -46 * sw, ub = 46 * sw;
  return { ll: [-f(a[0]), -f(a[1])], rl: [f(b[0]), f(b[1])], la: [-f(ua), -f(ua + 84)], ra: [f(ub), f(ub + 84)], bob: 41 - Math.max(low(a), low(b)) - 3.4 * fl, lean: dir * 7, feet: dir };
};
export const N_CARDS = (cards as unknown as Spec[]).length;
export const AirCards: React.FC = () => {
  const c = (cards as unknown as Spec[])[Math.min(useCurrentFrame(), N_CARDS - 1)], p: Who = { x: 460, y: 1235, h: 1000 }; let pose = mk(p, c.s ?? {});
  pose = { ...pose, softElbow: true, sweat: !!c.s?.sweat, fog: c.s?.fog, turn: c.s?.turn, badgeAt: c.s?.badgeAt, noBadge: c.s?.noBadge };
  if (c.walk !== undefined) { const w = c.run ? run(c.walk, c.dir ?? 1) : walk(c.walk * 10, 10, c.dir ?? 1, {}, 41); pose = { ...pose, ll: w.ll, rl: w.rl, bob: w.bob, lean: w.lean, feet: w.feet, ...(c.s?.l ? {} : { la: w.la }), ...(c.s?.r ? {} : { ra: w.ra }) }; }
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill><svg width={920} height={1280}><Sheet2D x={p.x} y={p.y} h={p.h} o={CAST[c.o]} pose={pose} /></svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
};
/** all people side by side (check picture) */
export const AirSheet: React.FC = () => <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill style={{ background: "#9fb0b8" }}><svg width={1800} height={1000}>
  {Object.entries(CAST).map(([n, o], i) => { const h = 380, p: Who = { x: 110 + (i % 9) * 198, y: 470 + Math.floor(i / 9) * 490, h }; return <Sheet2D key={n} x={p.x} y={p.y} h={h} o={o} pose={{ ...mk(p, { mood: n === "con" ? "smirk" : i % 3 ? "smile" : "grin", l: [-14, 38], r: n === "dir" ? [11, 52] : [14, 38] }), fog: n === "dirx" ? 1 : 0 }} />; })}</svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
