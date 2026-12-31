// People of the one dollar counterfeiter Short (Style V1.2 sheet characters, round white heads). blender-bg/dolshots.py writes every pose it needs to public/dollar/cards.json,
// DolCards renders them on a clear background (one picture per pose), and Blender stands the pictures in the 3D sets as cut-out cards, so windows, desks and shadows fall over them.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { StickLook, InkScale, V2_INK, Outfit, walk } from "../style/flat2d";
import { Sheet2D } from "../style/sheet2d";
import { Who } from "./OreKit";
import { mk } from "./TunCast";
import cards from "../../public/dollar/cards.json";

const W = "#fffaf2", BOOT = { shoes: "#2b2622", shoeStyle: "boot" as const, brows: "#2b2622", skin: W, sleeve: "long" as const, collar: true };
export const CAST: Record<string, Outfit> = {
  old: { ...BOOT, shirt: "#e9e2d0", coat: "#7a5333", patches: true, pants: "#4b463f", shoes: "#4a3424", hat: "flat", hatColor: "#8e9196", hair: "whiteSides", hairColor: "#f1eee6", glasses: true, mustache: "#f6f3ec", bushy: true, brows: "#d9d5ca" },
  tall: { ...BOOT, shirt: "#f4f1e8", coat: "#2b3140", suit: true, tie: "#7a1f22", pants: "#232836", shoes: "#1c1a19", hat: "fedora", hatColor: "#8b8f96" },
  short: { ...BOOT, shirt: "#f4f1e8", coat: "#3a3632", suit: true, tie: "#1f3f66", pants: "#2e2b28", shoes: "#1c1a19", hat: "fedora", hatColor: "#7a7d84", mustache: "#3a2e26" },
  boy1: { ...BOOT, shirt: "#e8e2d4", coat: "#36577d", scarf: "#c8281f", pants: "#4a3f36", hat: "beanie", hatColor: "#b3322a" },
  boy2: { ...BOOT, shirt: "#e8e2d4", coat: "#7b4a2a", scarf: "#2a62b8", pants: "#3b3f49", hat: "beanie", hatColor: "#2f7a55" },
  judge: { ...BOOT, shirt: "#f7f4ec", coat: "#1b1a1e", robe: true, pants: "#1b1a1e", top: "#f4f2ec", brows: "#d9d5ca" },
  shop: { ...BOOT, shirt: "#dfe6ea", vest: "#7d2f2a", apron: "#f6f2e6", pants: "#3a3a3d", hair: "slick", hairColor: "#4a3524", mustache: "#4a3524", bow: "#7d2f2a" },
  fire1: { ...BOOT, shirt: "#30302f", coat: "#26272b", turnout: "#e8d25a", pants: "#26272b", hat: "fire", hatColor: "#23242a", mustache: "#4a3524" },
  fire2: { ...BOOT, shirt: "#30302f", coat: "#2d2a26", turnout: "#e8d25a", pants: "#26272b", hat: "fire", hatColor: "#23242a" },
  boss: { ...BOOT, shirt: "#f6efe0", coat: "#d9c39a", suit: true, tie: "#c2571f", pants: "#e6d9bd", shoes: "#6a4226", top: "#3a2a20", shades: true, mustache: "#3a2a20" },
  crewA: { ...BOOT, shirt: "#c9d4da", vest: "#5a4a3a", sleeve: "rolled", pants: "#47505e", hat: "cap", hatColor: "#c7b48a" },
  crewB: { ...BOOT, shirt: "#e3d8bd", coat: "#5c6b58", pants: "#4a443c", top: "#5b4030", glasses: true },
  lady: { ...BOOT, shirt: "#f3e9da", coat: "#9a3d55", pants: "#3a2f3a", hat: "bowler", hatColor: "#9a3d55" },
  man1: { ...BOOT, shirt: "#efe9da", coat: "#6b5a43", suit: true, tie: "#3f5c44", pants: "#4d4234", top: "#33261d" },
  man2: { ...BOOT, shirt: "#efe9da", coat: "#4d5a6e", suit: true, tie: "#a8752a", pants: "#3a4352", hat: "fedora", hatColor: "#6d5a44" },
  man3: { ...BOOT, shirt: "#e9e4d6", vest: "#4a5a3c", pants: "#54483a", mustache: "#6b4a2e", top: "#6b4a2e" },
  clerk: { ...BOOT, shirt: "#f4f1e8", coat: "#54606a", suit: true, tie: "#2b2b30", pants: "#3b444c", hair: "slick", hairColor: "#8b8378", glasses: true },
};
type Spec = { o: string; s?: Parameters<typeof mk>[1] & { sweat?: boolean }; /** walking: distance in body-height % and direction */ walk?: number; dir?: 1 | -1 };
export const N_CARDS = (cards as unknown as Spec[]).length;
export const DolCards: React.FC = () => {
  const c = (cards as unknown as Spec[])[Math.min(useCurrentFrame(), N_CARDS - 1)], p: Who = { x: 360, y: 1235, h: 1000 }; let pose = mk(p, c.s ?? {});
  if (c.s?.sweat) pose = { ...pose, sweat: true };
  if (c.walk !== undefined) { const w = walk(c.walk * 10, 10, c.dir ?? 1, {}, 41); pose = { ...pose, ll: w.ll, rl: w.rl, bob: w.bob, lean: w.lean, feet: w.feet, ...(c.s?.l ? {} : { la: w.la }), ...(c.s?.r ? {} : { ra: w.ra }) }; }
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill><svg width={720} height={1280}><Sheet2D x={p.x} y={p.y} h={p.h} o={CAST[c.o]} pose={pose} /></svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
};
/** all people side by side (check picture) */
export const DolSheet: React.FC = () => <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill style={{ background: "#9fb0b8" }}><svg width={1800} height={1000}>
  {Object.entries(CAST).map(([n, o], i) => { const h = 380, p: Who = { x: 110 + (i % 9) * 198, y: 470 + Math.floor(i / 9) * 490, h }; return <Sheet2D key={n} x={p.x} y={p.y} h={h} o={o} pose={mk(p, { mood: i % 3 ? "smile" : "grin", l: [-14, 38], r: [14, 38] })} />; })}</svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
