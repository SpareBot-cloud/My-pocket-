import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { SandCards, SandSheet, N_CARDS } from "./videos/SandCast";
import { Sand, SandThumb, SND_FRAMES } from "./videos/Sand";
/** scene pictures: frame i shows the video at times[i]; stills[i] = picture to use */
const Pick: React.FC<{ times: number[]; stills?: string[]; noCaps?: boolean }> = ({ times, stills, ...o }) => { const i = Math.min(useCurrentFrame(), times.length - 1); return <Sand at={times[i]} still={stills?.[i]} {...o} />; };
export const RootSnd: React.FC = () => <>
  <Composition id="Sand" component={Sand} width={720} height={1280} fps={30} durationInFrames={SND_FRAMES} />
  <Composition id="SandPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0] }} />
  <Composition id="SandThumb" component={SandThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="SandCards" component={SandCards} width={920} height={1280} fps={30} durationInFrames={Math.max(1, N_CARDS)} />
  <Composition id="SandSheet" component={SandSheet} width={1800} height={520} fps={30} durationInFrames={1} />
</>;
