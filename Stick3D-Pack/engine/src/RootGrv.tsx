import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { GravCards, CARDS } from "./videos/GravCast";
import { Gravel, GravThumb, GRV_FRAMES } from "./videos/Gravel";

/** quick check: frame i shows the video at times[i] */
const Pick: React.FC<{ times: number[]; noCaps?: boolean }> = ({ times, noCaps }) => <Gravel at={times[Math.min(useCurrentFrame(), times.length - 1)]} noCaps={noCaps} />;

export const RootGrv: React.FC = () => <>
  <Composition id="Gravel" component={Gravel} width={720} height={1280} fps={30} durationInFrames={GRV_FRAMES} />
  <Composition id="GravPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0] }} />
  <Composition id="GravThumb" component={GravThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="GravCards" component={GravCards} width={720} height={1280} fps={30} durationInFrames={CARDS.length * 12} />
</>;
