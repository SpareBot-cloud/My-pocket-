import React from "react";
import { Composition } from "remotion";
import { Bill } from "./videos/DolBill";
import { DolCards, DolSheet, N_CARDS } from "./videos/DolCast";

export const RootDol: React.FC = () => <>
  <Composition id="DolCards" component={DolCards} width={720} height={1280} fps={30} durationInFrames={Math.max(1, N_CARDS)} />
  <Composition id="DolSheet" component={DolSheet} width={1800} height={1000} fps={30} durationInFrames={1} />
  <Composition id="Bill" component={Bill} width={2000} height={850} fps={30} durationInFrames={1} defaultProps={{ kind: "wrong" as const }} />
</>;
