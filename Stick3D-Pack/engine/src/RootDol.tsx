import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { Bill } from "./videos/DolBill";
import { DolCards, DolSheet, N_CARDS } from "./videos/DolCast";
import { Dollar, DolThumb, DOL_FRAMES } from "./videos/Dollar";

/** quick check: frame i shows the video at times[i]; stills[i] = picture to use instead of the rendered sequence */
const Pick: React.FC<{ times: number[]; stills?: string[]; noCaps?: boolean; noTitles?: boolean }> = ({ times, stills, noCaps, noTitles }) => { const i = Math.min(useCurrentFrame(), times.length - 1); return <Dollar at={times[i]} still={stills?.[i]} noCaps={noCaps} noTitles={noTitles} />; };
export const RootDol: React.FC = () => <>
  <Composition id="Dollar" component={Dollar} width={720} height={1280} fps={30} durationInFrames={DOL_FRAMES} />
  <Composition id="DolPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0] }} />
  <Composition id="DolThumb" component={DolThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="DolCards" component={DolCards} width={720} height={1280} fps={30} durationInFrames={Math.max(1, N_CARDS)} />
  <Composition id="DolSheet" component={DolSheet} width={1800} height={1000} fps={30} durationInFrames={1} />
  <Composition id="Bill" component={Bill} width={2000} height={850} fps={30} durationInFrames={1} defaultProps={{ kind: "wrong" as const }} />
</>;
