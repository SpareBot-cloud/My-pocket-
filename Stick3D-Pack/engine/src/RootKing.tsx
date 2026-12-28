import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { King, KingThumb, KING_FRAMES } from "./videos/King";

/** quick check: frame i shows the video at times[i] (rendered sequences unless seq is false) */
const Pick: React.FC<{ times: number[]; seq: boolean; noCaps?: boolean }> = ({ times, seq, noCaps }) => <King at={times[Math.min(useCurrentFrame(), times.length - 1)]} seq={seq} noCaps={noCaps} />;

export const RootKing: React.FC = () => <>
  <Composition id="King" component={King} width={720} height={1280} fps={30} durationInFrames={KING_FRAMES} />
  <Composition id="KingPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0], seq: false }} />
  <Composition id="KingThumb" component={KingThumb} width={720} height={1280} fps={30} durationInFrames={1} />
</>;
