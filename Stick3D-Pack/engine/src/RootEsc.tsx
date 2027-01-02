import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { EscCards, EscFlames, EscSheet, N_CARDS } from "./videos/EscCast";
import { Escape, EscThumb, ESC_FRAMES } from "./videos/Escape";
/** scene pictures: frame i shows the video at times[i]; stills[i] = picture to use */
const Pick: React.FC<{ times: number[]; stills?: string[]; noCaps?: boolean; noSigns?: boolean }> = ({ times, stills, ...o }) => { const i = Math.min(useCurrentFrame(), times.length - 1); return <Escape at={times[i]} still={stills?.[i]} {...o} />; };
export const RootEsc: React.FC = () => <>
  <Composition id="Escape" component={Escape} width={720} height={1280} fps={30} durationInFrames={ESC_FRAMES} />
  <Composition id="EscPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0] }} />
  <Composition id="EscThumb" component={EscThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="EscCards" component={EscCards} width={920} height={1280} fps={30} durationInFrames={Math.max(1, N_CARDS)} />
  <Composition id="EscSheet" component={EscSheet} width={1800} height={1000} fps={30} durationInFrames={1} />
  <Composition id="EscFlames" component={EscFlames} width={2760} height={1280} fps={30} durationInFrames={1} />
</>;
