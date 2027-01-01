import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { AirCards, AirSheet, N_CARDS } from "./videos/AirCast";
import { Airport, AirThumb, AIR_FRAMES } from "./videos/Airport";

/** quick check: frame i shows the video at times[i]; stills[i] = picture to use instead of the rendered sequence */
const Pick: React.FC<{ times: number[]; stills?: string[]; noCaps?: boolean; noTitles?: boolean }> = ({ times, stills, noCaps, noTitles }) => { const i = Math.min(useCurrentFrame(), times.length - 1); return <Airport at={times[i]} still={stills?.[i]} noCaps={noCaps} noTitles={noTitles} />; };
export const RootAir: React.FC = () => <>
  <Composition id="Airport" component={Airport} width={720} height={1280} fps={30} durationInFrames={AIR_FRAMES} />
  <Composition id="AirPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0] }} />
  <Composition id="AirThumb" component={AirThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="AirCards" component={AirCards} width={920} height={1280} fps={30} durationInFrames={Math.max(1, N_CARDS)} />
  <Composition id="AirSheet" component={AirSheet} width={1800} height={1000} fps={30} durationInFrames={1} />
</>;
