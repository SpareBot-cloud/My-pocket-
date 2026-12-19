// Transparent text-only overlay (3D-look title + two-tone caption) for the Blender reel demo. Composite over the Blender frames with ffmpeg.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Title3D, ReelCaption } from "../style/reel";

export const RT_FRAMES = 300;
export const ReelText: React.FC = () => {
  const t = useCurrentFrame() / 30;
  return (<AbsoluteFill>
    {t < 3.3 ? <Title3D text="193 AD" t={t} t0={0.15} /> : t < 6.4 ? <Title3D text="25,000" t={t} t0={3.4} size={150} top={105} /> : null}
    {t < 3.3 ? <ReelCaption words="ROME FOR SALE" t={t} t0={1.3} top={900} /> : t < 6.4 ? <ReelCaption words="PER SOLDIER" t={t} t0={4.4} top={900} /> : <ReelCaption words="LASTED 66 DAYS" t={t} t0={7.0} top={900} />}
  </AbsoluteFill>);
};
