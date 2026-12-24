// "He refused to cast a solid steel cable" — suspension-bridge cable Short. Stickman Animation Style V2.2, 720x1280 30fps on Arghya's voiceover (69.15 s).
// Backgrounds: BridgeBg.tsx (three.js + Poly Haven) -> public/br/*; cameras shared via BridgeCams.ts; 2D parts BridgeParts.tsx; cast BridgeCast.ts; scenes BridgeScenes{1,2,3}.tsx.
// In-world text (proofread): gauge dial KNOTS 0-80, chalkboard 12 / 9,988 / labels.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, staticFile } from "remotion";
import { StickLook, InkScale, V2_INK } from "../style/flat2d";
import { Captions } from "../Main";
import { k } from "./BridgeKit";
import { S1a, S1b, S2, S3, S4, S5, S6a, S6b, S7, S8 } from "./BridgeScenes1";
import { S9a, S9b, S9c, S10, S11, S12, S13, S14 } from "./BridgeScenes2";
import { S15, S16, S17, S18, S19, S20, S21, S22, S23 } from "./BridgeScenes3";

export const BRIDGE_FRAMES = 2077;
const CUTS = [0, 2.06, 5.72, 7.95, 9.95, 11.9, 15.15, 17.3, 19.62, 21.7, 24.7, 26.5, 27.45, 30.4, 31.15, 32.85, 35.65, 38.2, 40.7, 44.45, 46.2, 49.85, 54.4, 57.7, 60.7, 62.95, 67.4, BRIDGE_FRAMES / 30];
const SC: React.FC<{ t: number }>[] = [S1a, S1b, S2, S3, S4, S5, S6a, S6b, S7, S8, S9a, S9b, S9c, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23];
export const Bridge: React.FC<{ noCaps?: boolean; at?: number }> = ({ noCaps, at }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, CUTS.findIndex((c, j) => t >= c && t < CUTS[j + 1])), Sc = SC[Math.min(i, SC.length - 1)];
  const punch = i ? 1 - k(t, CUTS[i], CUTS[i] + 0.2) : 0;
  return (
    <StickLook.Provider value="v2.2"><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("mix.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, filter: "contrast(1.05) saturate(1.08)" }}><Sc t={t} /></AbsoluteFill>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,.35) 100%)" }} />
        {noCaps ? null : <Captions />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider>
  );
};
