// The "17 effects" page applied to every shot (the in-camera ones live in Blender and tools/still_fx.py):
// soft shadows and rim light on the characters, drifting motes, sun flare streak, warm/cool grade and vignette.
import React from "react";
import { AbsoluteFill, random } from "remotion";

export type Look = { sun?: [number, number]; streak?: number; night?: boolean; motes?: number };

/** laid over a finished shot, under the captions */
export const FilmLook: React.FC<Look & { t: number }> = ({ t, sun, streak = 0.6, night, motes = 34 }) => <>
  <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0, mixBlendMode: "screen" }}>
    {sun && streak > 0 ? <g opacity={streak}>
      <defs><radialGradient id="flS"><stop offset="0" stopColor="#fff4d8" stopOpacity={0.85} /><stop offset="1" stopColor="#ffb860" stopOpacity={0} /></radialGradient></defs>
      <circle cx={sun[0]} cy={sun[1]} r={130} fill="url(#flS)" />
      {[[0.45, 16, "#8fb4ff"], [0.85, 46, "#ffcf8a"], [1.3, 24, "#9ff0c8"], [1.75, 70, "#8fb4ff"]].map(([k, r, c]) =>
        <circle key={k as number} cx={sun[0] + (360 - sun[0]) * (k as number)} cy={sun[1] + (640 - sun[1]) * (k as number)} r={r as number} fill={c as string} opacity={0.1} />)}
    </g> : null}
    {Array.from({ length: motes }, (_, i) => {
      const r = (k: number) => random(`mote${i}-${k}`), big = i % 9 === 0;
      const x = (r(1) * 780 + t * (8 + r(3) * 18)) % 780 - 30, y = (r(2) * 1320 - t * (5 + r(4) * 10) + 3960) % 1320 - 20;
      return <circle key={i} cx={x + Math.sin(t * (0.7 + r(5)) + i) * 10} cy={y} r={big ? 4 + r(6) * 5 : 0.8 + r(6) * 1.6} fill={night ? "#bcd4ff" : "#f2f6ff" /* drifting snow */}
        opacity={(big ? 0.17 : 0.6) * (0.6 + 0.4 * Math.sin(t * 2.2 + i * 1.7))} />;
    })}
  </svg>
  <AbsoluteFill style={{ mixBlendMode: "soft-light", opacity: 0.36, background: night
    ? "linear-gradient(160deg, #6f8fd0 0%, #808080 50%, #20305a 100%)"
    : "linear-gradient(160deg, #ffb066 0%, #808080 48%, #3c5aa0 100%)" }} />
  <AbsoluteFill style={{ background: "radial-gradient(ellipse 78% 68% at 50% 46%, rgba(0,0,0,0) 66%, rgba(6,8,22,.45) 100%)" }} />
</>;
