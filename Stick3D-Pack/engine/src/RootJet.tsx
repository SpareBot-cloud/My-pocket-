import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { JetWindmill, JetThumb, JET_FRAMES } from "./videos/JetWindmill";
import { BlueprintSheet } from "./videos/JetBlueprint";

/** quick check: frame i shows the video at times[i] (sky shots as stills unless seq): tools/jet_sheet.sh */
const Pick: React.FC<{ times: number[]; seq: boolean }> = ({ times, seq }) => <JetWindmill at={times[Math.min(useCurrentFrame(), times.length - 1)]} seq={seq} />;

export const RootJet: React.FC = () => <>
  <Composition id="JetWindmill" component={JetWindmill} width={720} height={1280} fps={30} durationInFrames={JET_FRAMES} />
  <Composition id="JetPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ times: [0], seq: false }} />
  <Composition id="JetThumb" component={JetThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="JetBlueprint" component={BlueprintSheet} width={1600} height={1000} fps={30} durationInFrames={1} />
</>;
