// "He refused to cast a solid steel cable" — suspension-bridge cable Short. Stickman Animation Style V2.2, 720x1280 30fps on Arghya's voiceover (69.15 s).
// V1.1 version (BridgeBl): same scenes, look="v1.1", backgrounds rendered by ../../../blender-bg/bridge.py -> public/br_bl -> still_fx -> br_blfx.
// Backgrounds: BridgeBg.tsx (three.js + Poly Haven) -> public/br/*; cameras shared via BridgeCams.ts; 2D parts BridgeParts.tsx; cast BridgeCast.ts; scenes BridgeScenes{1,2,3}.tsx.
// In-world text (proofread): gauge dial KNOTS 0-80, chalkboard 12 / 9,988 / labels.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, staticFile } from "remotion";
import { StickLook, InkScale, V2_INK, Look } from "../style/flat2d";
import { Captions } from "../Main";
import { k, Fx, BgDir } from "./BridgeKit";
import { Beams, Flare, Pollen } from "../style/filmfx";
import { S1a, S1b, S2, S3, S4, S5, S6a, S6b, S7, S8 } from "./BridgeScenes1";
import { S9a, S9b, S9c, S10, S11, S12, S13, S14 } from "./BridgeScenes2";
import { S15, S16, S17, S18, S19, S20, S21, S22, S23 } from "./BridgeScenes3";

export const BRIDGE_FRAMES = 2077;
const CUTS = [0, 2.06, 5.72, 7.95, 9.95, 11.9, 15.15, 17.3, 19.62, 21.7, 24.7, 26.5, 27.45, 30.4, 31.15, 32.85, 35.65, 38.2, 40.7, 44.45, 46.2, 49.85, 54.4, 57.7, 60.7, 62.95, 67.4, BRIDGE_FRAMES / 30];
const SC: React.FC<{ t: number }>[] = [S1a, S1b, S2, S3, S4, S5, S6a, S6b, S7, S8, S9a, S9b, S9c, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23];
/** film-effects version: which air/light effects each scene gets (index = SC). Gale and night shots stay clean. */
const fxLayer = (i: number, t: number) => {
  const dust = (n: number, seed: number) => <Pollen t={t} n={n} seed={seed} />, sun = (x: number, y: number, a: number) => <Flare x={x} y={y} a={a} />;
  if (i === 0) return <>{dust(36, 1)}{sun(640, 130, 0.8)}</>;                         // morning on the dock
  if (i === 1 || i === 7) return sun(80, 150, 0.55);                                    // wide sunny bridge
  if (i === 2 || i === 6) return dust(26, 2);
  if (i === 5) return sun(630, 140, 0.6);                                               // rival on the tug
  if (i === 3 || i === 4 || (i >= 16 && i <= 17)) return <><Beams t={t} x={-30} y={-60} ang={34} a={0.3} />{dust(18, 3)}</>; // workshop window light
  if (i >= 18 && i <= 22) return <><Beams t={t} x={-30} y={-60} ang={34} a={0.17} />{dust(14, 4)}</>;               // chalkboard
  if (i >= 24) { const up = k(t, 61.9, 62.7); return <><Beams t={t} x={60} y={180} ang={42} a={0.2 * up} />{sun(96, 300, 0.7 * up)}{dust(24, 5)}</>; } // dawn, fading in with the sunrise
  return null;
};
export const Bridge: React.FC<{ noCaps?: boolean; at?: number; fx?: boolean; look?: Look; bg?: string }> = ({ noCaps, at, fx, look = "v2.2", bg = "" }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, CUTS.findIndex((c, j) => t >= c && t < CUTS[j + 1])), Sc = SC[Math.min(i, SC.length - 1)];
  const punch = i ? 1 - k(t, CUTS[i], CUTS[i] + 0.2) : 0;
  return (
    <Fx.Provider value={!!fx}><BgDir.Provider value={bg}><StickLook.Provider value={look}><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("mix.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, filter: "contrast(1.05) saturate(1.08)" }}><Sc t={t} />{fx ? fxLayer(i, t) : null}</AbsoluteFill>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,.35) 100%)" }} />
        {noCaps ? null : <Captions />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider></BgDir.Provider></Fx.Provider>
  );
};
