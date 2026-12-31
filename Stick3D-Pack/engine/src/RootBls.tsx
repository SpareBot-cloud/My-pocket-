import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { BlsCards, CARDS } from "./videos/BlsCast";
import { Blastpipe, BlsThumb, BLS_FRAMES } from "./videos/Blastpipe";
/** scene pictures: frame i shows items[i] = { at: voice time, pic: public/blsfx/<pic>.jpg or nothing for the rendered sequence } */
const Pick: React.FC<{ items: { at: number; pic?: string }[]; noCaps?: boolean }> = ({ items, noCaps }) => { const q = items[Math.min(useCurrentFrame(), items.length - 1)]; return <Blastpipe at={q.at} pic={q.pic} noCaps={noCaps} />; };
export const RootBls: React.FC = () => <>
  <Composition id="Blastpipe" component={Blastpipe} width={720} height={1280} fps={30} durationInFrames={BLS_FRAMES} />
  <Composition id="BlsPick" component={Pick} width={720} height={1280} fps={30} durationInFrames={60} defaultProps={{ items: [{ at: 0 }] }} />
  <Composition id="BlsThumb" component={BlsThumb} width={720} height={1280} fps={30} durationInFrames={1} />
  <Composition id="BlsCards" component={BlsCards} width={1080} height={1280} fps={30} durationInFrames={(CARDS.length + 2) * 12} />
</>;
