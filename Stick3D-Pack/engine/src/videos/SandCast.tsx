// People of the bucket-of-sand Short (Style V1.2 sheet characters): the old driver, his young fireman, the passengers. blender-bg/sndstage.py writes every pose it needs to
// public/sand/cards.json, SandCards draws them on a clear background, and they stand in the 3D scenes as cut-out cards, so lamps, rails and shadows fall over them like over anything else.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { StickLook, InkScale, V2_INK, Outfit, Pose, walk } from "../style/flat2d";
import { Sheet2D } from "../style/sheet2d";
import { Who } from "./OreKit";
import { mk } from "./TunCast";
import { run } from "./AirCast";
import cards from "../../public/sand/cards.json";

const BOOT = { shoes: "#3a2a1e", shoeStyle: "boot" as const }, GLV = "#6b4528";
export const DRIVER: Outfit = { shirt: "#d9cdb8", collar: true, sleeve: "rolled", armCloth: "rolled", vest: "#3f5f8c", pants: "#3f5f8c", ...BOOT, scarf: "#c3271f", gloves: GLV, hat: "cap", hatColor: "#4b5b70", hair: "whiteSides", hairColor: "#efece4", mustache: "#f3f0e8", bushy: true, brows: "#e9e6dd" };
export const FIREMAN: Outfit = { shirt: "#a8774c", collar: true, sleeve: "rolled", armCloth: "rolled", work: true, pants: "#5a4a38", belt: "#2a1d14", ...BOOT, gloves: GLV, hat: "flat", hatColor: "#6a4a2c", top: "#4a2c18", brows: "#4a2c18" };
const MAN = { collar: true, sleeve: "long" as const, suit: true, shoes: "#241b15" };
export const CAST: Record<string, Outfit> = {
  driver: DRIVER, fireman: FIREMAN,
  p1: { ...MAN, shirt: "#efe9dc", coat: "#4a4f5c", tie: "#8a2a22", pants: "#3a3d46", hat: "bowler", hatColor: "#2b2a2c", mustache: "#3a2618", brows: "#3a2618" },
  p2: { shirt: "#7c3f63", sleeve: "long", dress: "#7c3f63", pants: "#7c3f63", shoes: "#241b15", bun: "#6a3f22", brows: "#6a3f22", pearls: true },
  p3: { ...MAN, shirt: "#e6dcc6", coat: "#7a5f3e", tie: "#2f4a3a", pants: "#4b3d2a", hat: "flat", hatColor: "#6d5a3c", beard: "#b9b2a6", brows: "#b9b2a6", hair: "whiteSides", hairColor: "#c9c3b8" },
  p4: { shirt: "#2f6a64", sleeve: "long", dress: "#2f6a64", pants: "#2f6a64", shoes: "#241b15", bun: "#2a1b14", brows: "#2a1b14" },
  p5: { ...MAN, shirt: "#f0ece2", coat: "#2f3a52", tie: "#c08a2a", pants: "#2a3040", top: "#7a4a24", brows: "#7a4a24", glasses: true },
  p6: { shirt: "#b8562e", collar: true, sleeve: "long", pants: "#4a4034", shoes: "#241b15", top: "#1f1612", brows: "#1f1612" },
};
type Spec = { o: string; s?: Parameters<typeof mk>[1] & { sweat?: boolean; turn?: number; rigid?: boolean; lift?: [number, number]; feet?: 1 | -1; fear?: number }; walk?: number; dir?: 1 | -1; run?: 1 };
export const N_CARDS = (cards as unknown as Spec[]).length;
export const SandCards: React.FC = () => {
  const c = (cards as unknown as Spec[])[Math.min(useCurrentFrame(), Math.max(0, N_CARDS - 1))], p: Who = { x: 460, y: 1235, h: 1000 };
  if (!c) return null;
  // hand targets are where the glove must be SEEN: take the crouch (bob) and the lean of the body out of them first
  const w0 = c.walk !== undefined ? (c.run ? run(c.walk, c.dir ?? 1) : walk(c.walk * 10, 10, c.dir ?? 1, {}, 41)) : undefined, bob = w0?.bob ?? c.s?.bob ?? 0, ln = ((w0?.lean ?? c.s?.lean ?? 0) * Math.PI) / 180;
  const un = (v?: [number, number]): [number, number] | undefined => v && [v[0] * Math.cos(ln) - v[1] * Math.sin(ln), v[1] * Math.cos(ln) + v[0] * Math.sin(ln) + bob];
  const cs = { ...c.s, ...(c.s?.l ? { l: un(c.s.l) } : {}), ...(c.s?.r ? { r: un(c.s.r) } : {}) };
  let pose: Pose = { ...mk(p, cs), softElbow: true, sweat: !!c.s?.sweat, turn: c.s?.turn, rigid: c.s?.rigid, lift: c.s?.lift, feet: c.s?.feet, fear: c.s?.fear };
  if (c.walk !== undefined) { const w = c.run ? run(c.walk, c.dir ?? 1) : walk(c.walk * 10, 10, c.dir ?? 1, {}, 41); pose = { ...pose, ll: w.ll, rl: w.rl, bob: w.bob, lean: w.lean, feet: w.feet, ...(c.s?.l ? {} : { la: w.la }), ...(c.s?.r ? {} : { ra: w.ra }) }; }
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill><svg width={920} height={1280}><Sheet2D x={p.x} y={p.y} h={p.h} o={CAST[c.o]} pose={pose} /></svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
};
/** everybody side by side (check picture) */
export const SandSheet: React.FC = () => <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill style={{ background: "#9fb0a8" }}><svg width={1800} height={520}>
  {Object.entries(CAST).map(([n, o], i) => { const h = 400, p: Who = { x: 120 + i * 222, y: 480, h }; return <Sheet2D key={n} x={p.x} y={p.y} h={h} o={o} pose={{ ...mk(p, { mood: i === 1 ? "laugh" : i ? "worry" : "smile", l: [-14, 38], r: [14, 40], rh: i ? "relaxed" : "fist" }) }} />; })}</svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
