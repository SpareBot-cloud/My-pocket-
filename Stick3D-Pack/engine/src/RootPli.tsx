import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { N_CARDS, PliCards, PliSheet } from "./videos/PliCast";
import { Plimsoll, PliCapList, PliThumb, PLI_FRAMES } from "./videos/Plimsoll";
/** scene pictures: frame i shows the video at times[i]; stills[i] = picture to use */
const Pick: React.FC<{ times: number[]; stills?: string[]; noCaps?: boolean; noTitle?: boolean }> = ({ times, stills, ...o }) => { const i = Math.min(useCurrentFrame(), times.length - 1); return <Plimsoll at={times[i]} still={stills?.[i]} {...o} />; };
export const RootPli: React.FC = () => <>
  <Composition id="Plimsoll" component={Plimsoll} width={720} height={1280} fps={30} durationInFrames={PLI_FRAMES} />
  <Composition id="PliPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0] }} />
  <Composition id="PliThumb" component={PliThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="PliCapList" component={PliCapList} width={1400} height={700} fps={30} durationInFrames={1} />
  <Composition id="PliCards" component={PliCards} width={920} height={1280} fps={30} durationInFrames={Math.max(1, N_CARDS)} />
  <Composition id="PliSheet" component={PliSheet} width={2000} height={1800} fps={30} durationInFrames={1} />
</>;
