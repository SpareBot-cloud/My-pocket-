import React from "react";
import { Composition } from "remotion";
import { TunCards, CARDS } from "./videos/TunCast";

export const RootTun: React.FC = () => <>
  <Composition id="TunCards" component={TunCards} width={720} height={1280} fps={30} durationInFrames={CARDS.length * 12} />
</>;
