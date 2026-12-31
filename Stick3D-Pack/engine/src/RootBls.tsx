import React from "react";
import { Composition } from "remotion";
import { BlsCards, CARDS } from "./videos/BlsCast";
export const RootBls: React.FC = () => <>
  <Composition id="BlsCards" component={BlsCards} width={1080} height={1280} fps={30} durationInFrames={(CARDS.length + 2) * 12} />
</>;
