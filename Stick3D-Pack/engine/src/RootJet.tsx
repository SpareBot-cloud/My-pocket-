import React from "react";
import { Composition } from "remotion";
import { JetWindmill, JET_FRAMES } from "./videos/JetWindmill";
import { BlueprintSheet } from "./videos/JetBlueprint";

export const RootJet: React.FC = () => <>
  <Composition id="JetWindmill" component={JetWindmill} width={720} height={1280} fps={30} durationInFrames={JET_FRAMES} />
  <Composition id="JetBlueprint" component={BlueprintSheet} width={1600} height={1000} fps={30} durationInFrames={1} />
</>;
