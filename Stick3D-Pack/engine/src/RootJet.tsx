import React from "react";
import { Composition } from "remotion";
import { JetWindmill, JET_FRAMES } from "./videos/JetWindmill";

export const RootJet: React.FC = () => <>
  <Composition id="JetWindmill" component={JetWindmill} width={720} height={1280} fps={30} durationInFrames={JET_FRAMES} />
</>;
