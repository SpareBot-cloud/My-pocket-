// Wide strait shots: three.js stills (sky, sea, far towers) + stone-tower alpha layers, with the decks, cables and hangers of both bridges drawn in 2D from the same camera.
import React from "react";
import { AbsoluteFill } from "remotion";
import { proj } from "../style/flat2d";
import { TOWER_H, H1, R1 } from "./BridgeCams";
import { CAM, IM, Svg, Fx, BgDir } from "./BridgeKit";
import { Cables, DeckSegs, HS, RS } from "./BridgeParts";

type Fall = (y: number) => { dz: number; dx?: number };
export type WideProps = {
  cam: string; tod: string; t: number; showR?: boolean; showH?: boolean; rFall?: Fall; rCut?: number; hSway?: number; hSection?: { a: number; b: number; fall: Fall } | null; hDeck?: boolean; hStrands?: number; hHangers?: boolean; reflect?: boolean; rDeckTo?: number;
};
const ZT = TOWER_H + 1.6;
/** skew (deg) and pivot of the hero's tower layer for a top sway of dx metres */
export const swaySkew = (cam: string, dx: number) => {
  const c = CAM[cam], top = proj(c, [HS.x, HS.y1, TOWER_H]), top2 = proj(c, [HS.x + dx, HS.y1, TOWER_H]), base = proj(c, [HS.x, HS.y1, 0]);
  return { deg: -(Math.atan((top2[0] - top[0]) / (base[1] - top[1])) * 180) / Math.PI, ox: base[0], oy: base[1] };
};
export const Wide: React.FC<WideProps> = ({ cam, tod, t, showR = false, showH = true, rFall, rCut, hSway = 0, hSection = null, hDeck = true, hStrands = 1, hHangers = true, reflect = true, rDeckTo = 150 }) => {
  const c = CAM[cam], sk = swaySkew(cam, hSway), fx = React.useContext(Fx);
  const real = React.useContext(BgDir); // Blender stills carry ray-traced water reflections
  const mir = (n: string, tx: boolean, ox: number, oy: number, skew = 0) => reflect && !real ? <AbsoluteFill style={{ transform: `scaleY(-1) ${tx ? `skewX(${skew}deg)` : ""}`, transformOrigin: `${ox}px ${oy}px`, opacity: 0.22, filter: "blur(3px)", clipPath: `inset(0 0 ${1280 - oy}px 0)` }}><IM n={n} /></AbsoluteFill> : null;
  const baseH = proj(c, [HS.x, HS.y1, 0]), baseR = proj(c, [RS.x, RS.y1, 0]);
  void ZT; void H1; void R1;
  return <>
    <IM n={`${cam}_${tod}_bg.jpg`} />
    {showH ? mir(`${cam}_${tod}_twH.png`, true, sk.ox, baseH[1], sk.deg) : null}{showR ? mir(`${cam}_${tod}_twR.png`, false, baseR[0], baseR[1]) : null}
    <Svg>
      {showR ? <><DeckSegs cam={c} sp={RS} a={RS.y1 + 5} b={rDeckTo} col="#4a5058" topCol="#8a7f70" fall={rFall} /><Cables cam={c} sp={RS} ya={RS.y1} yb={RS.y2} kind="chain" fall={rFall} hangers={[RS.y1 + 8, rDeckTo - 2]} cut={rCut} /></> : null}
      {showH ? <>{hDeck ? (hSection ? <><DeckSegs cam={c} sp={HS} a={HS.y1 + 5} b={hSection.a} /><DeckSegs cam={c} sp={HS} a={hSection.a} b={hSection.b} fall={hSection.fall} /><DeckSegs cam={c} sp={HS} a={hSection.b} b={430} /></> : <DeckSegs cam={c} sp={HS} a={HS.y1 + 5} b={430} />) : null}<Cables cam={c} sp={HS} ya={HS.y1} yb={HS.y2} kind="wire" topDx={hSway} strands={hStrands} hangers={hDeck && hHangers ? [HS.y1 + 8, 428] : null} /></> : null}
    </Svg>
    {showR ? <IM n={`${cam}_${tod}_twR.png`} /> : null}
    {showH ? <AbsoluteFill style={{ transform: `skewX(${sk.deg}deg)`, transformOrigin: `${sk.ox}px ${sk.oy}px` }}><IM n={`${cam}_${tod}_twH.png`} /></AbsoluteFill> : null}
    <Svg>
      {showH ? <>{hDeck ? <DeckSegs cam={c} sp={HS} a={-40} b={HS.y1 - 5} /> : null}<Cables cam={c} sp={HS} ya={-40} yb={HS.y1} kind="wire" topDx={hSway} strands={hStrands} hangers={hDeck && hHangers ? [-30, 95] : null} /></> : null}
      {showR ? <><DeckSegs cam={c} sp={RS} a={-70} b={RS.y1 - 5} col="#4a5058" topCol="#8a7f70" /><Cables cam={c} sp={RS} ya={-70} yb={RS.y1} kind="chain" hangers={[-60, 10]} /></> : null}
    </Svg>
  </>;
};
