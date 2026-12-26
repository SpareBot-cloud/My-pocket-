import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { IceRoad, IceThumb, ICE_FRAMES } from "./videos/IceRoad";

/** quick check: frame i shows the video at times[i] (rendered sequences unless seq is false): tools/ice_sheet.sh */
const Pick: React.FC<{ times: number[]; seq: boolean }> = ({ times, seq }) => <IceRoad at={times[Math.min(useCurrentFrame(), times.length - 1)]} seq={seq} />;

export const RootIce: React.FC = () => <>
  <Composition id="IceRoad" component={IceRoad} width={720} height={1280} fps={30} durationInFrames={ICE_FRAMES} />
  <Composition id="IcePick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0], seq: false }} />
  <Composition id="IceThumb" component={IceThumb} width={720} height={1280} fps={30} durationInFrames={1} />
</>;
