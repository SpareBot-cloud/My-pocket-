import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { PilCards, CARDS } from "./videos/PilCast";
import { Pilatus, PilThumb, PIL_FRAMES } from "./videos/Pilatus";

/** quick check: frame i shows the video at times[i] (rendered sequences unless seq is false: then public/pilfx/still/<shot>.jpg) */
const Pick: React.FC<{ times: number[]; seq: boolean; noCaps?: boolean }> = ({ times, seq, noCaps }) => <Pilatus at={times[Math.min(useCurrentFrame(), times.length - 1)]} seq={seq} noCaps={noCaps} />;

export const RootPil: React.FC = () => <>
  <Composition id="Pilatus" component={Pilatus} width={720} height={1280} fps={30} durationInFrames={PIL_FRAMES} />
  <Composition id="PilPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0], seq: false }} />
  <Composition id="PilThumb" component={PilThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="PilCards" component={PilCards} width={720} height={1280} fps={30} durationInFrames={CARDS.length * 12} />
</>;
