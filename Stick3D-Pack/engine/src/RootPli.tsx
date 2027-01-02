import React from "react";
import { Composition } from "remotion";
import { N_CARDS, PliCards, PliSheet } from "./videos/PliCast";
export const RootPli: React.FC = () => <>
  <Composition id="PliCards" component={PliCards} width={920} height={1280} fps={30} durationInFrames={Math.max(1, N_CARDS)} />
  <Composition id="PliSheet" component={PliSheet} width={2000} height={1800} fps={30} durationInFrames={1} />
</>;
