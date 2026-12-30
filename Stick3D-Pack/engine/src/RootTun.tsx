import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { TunCards, CARDS } from "./videos/TunCast";
import { Tunnel, TunThumb, TUN_FRAMES } from "./videos/Tunnel";

/** quick check: frame i shows the video at times[i] */
const Pick: React.FC<{ times: number[]; noCaps?: boolean }> = ({ times, noCaps }) => <Tunnel at={times[Math.min(useCurrentFrame(), times.length - 1)]} noCaps={noCaps} />;

export const RootTun: React.FC = () => <>
  <Composition id="Tunnel" component={Tunnel} width={720} height={1280} fps={30} durationInFrames={TUN_FRAMES} />
  <Composition id="TunPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0] }} />
  <Composition id="TunThumb" component={TunThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="TunCards" component={TunCards} width={720} height={1280} fps={30} durationInFrames={CARDS.length * 12} />
</>;
