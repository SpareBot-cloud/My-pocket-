import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { Boat, BoatThumb, BOAT_FRAMES } from "./videos/Boat";

/** quick check: frame i shows the video at times[i] (rendered sequences unless seq is false) */
const Pick: React.FC<{ times: number[]; seq: boolean }> = ({ times, seq }) => <Boat at={times[Math.min(useCurrentFrame(), times.length - 1)]} seq={seq} />;

export const RootBoat: React.FC = () => <>
  <Composition id="Boat" component={Boat} width={720} height={1280} fps={30} durationInFrames={BOAT_FRAMES} />
  <Composition id="BoatPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0], seq: false }} />
  <Composition id="BoatThumb" component={BoatThumb} width={720} height={1280} fps={30} durationInFrames={1} />
</>;
