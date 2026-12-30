import React from "react";
import { Composition } from "remotion";
import { GravCards, CARDS } from "./videos/GravCast";

export const RootGrv: React.FC = () => <>
  <Composition id="GravCards" component={GravCards} width={720} height={1280} fps={30} durationInFrames={CARDS.length * 12} />
</>;
