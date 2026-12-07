// Metal-lab props (first used in videos/StainlessSteel.tsx): steel bar (rusty / bright), knife, rain, scrap heap, beaker, grinding wheel, sparkle.
import React from "react";
import { Box, Cyl, Ball } from "./toon";
import { V3 } from "./kit";
import { Glow } from "./props";

const R = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// 4-point star glint; k 0..1
export const Sparkle: React.FC<{ p: V3; k: number; s?: number; t?: number }> = ({ p, k, s = 1, t = 0 }) => k <= 0.01 ? null : (
  <group position={p} scale={s * k}>
    <group rotation={[0, 0, t * 2]}><Box p={[0, 0, 0]} s={[1.1, 0.06, 0.02]} color="#ffffff" line={0} /><Box p={[0, 0, 0]} s={[0.06, 1.1, 0.02]} color="#ffffff" line={0} /></group>
    <Glow p={[0, 0, 0.02]} r={0.7} color="rgba(220,240,255,1)" o={0.9} />
  </group>
);

// steel bar, long axis = x. rust 0..1 blends bright -> rusted.
export const SteelBar: React.FC<{ p: V3; rot?: V3; s?: number; rust?: number; shine?: number }> = ({ p, rot, s = 1, rust = 0, shine = 0 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Box p={[0, 0, 0]} s={[1.6, 0.2, 0.2]} color={rust > 0.5 ? "#9a441a" : "#dfe6f0"} line={2} />
    {rust > 0.5 ? [-0.55, -0.1, 0.4].map((x, i) => <Box key={x} p={[x, 0.105, 0]} s={[0.26 + i * 0.05, 0.02, 0.17]} color="#e0782e" line={0} />)
      : <><Box p={[0, 0.105, 0.03]} s={[1.45, 0.012, 0.05]} color="#ffffff" line={0} /><Box p={[0, 0.03, 0.105]} s={[1.45, 0.04, 0.012]} color="#aab4c4" line={0} /></>}
    {shine > 0.01 ? <Glow p={[0.2, 0.12, 0.2]} r={0.5 + 0.6 * shine} color="rgba(220,240,255,1)" o={0.7 * shine} /> : null}
  </group>
);

export const Knife: React.FC<{ p: V3; rot?: V3; s?: number; rust?: number }> = ({ p, rot, s = 1, rust = 0 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Box p={[0.45, 0, 0]} s={[0.9, 0.16, 0.03]} color={rust > 0.5 ? "#a2501e" : "#e6ecf4"} line={2} />
    <Box p={[0.45, 0.05, 0.02]} s={[0.8, 0.025, 0.01]} color={rust > 0.5 ? "#e0782e" : "#ffffff"} line={0} />
    <Box p={[-0.2, -0.01, 0]} s={[0.42, 0.17, 0.09]} color="#5a2e18" line={2} />
  </group>
);

// falling rain streaks in a box centred at c
export const Rain: React.FC<{ t: number; c: V3; area: V3; n?: number; color?: string }> = ({ t, c, area, n = 70, color = "#a9cdf5" }) => (<>
  {Array.from({ length: n }, (_, i) => {
    const y = area[1] - ((t * 13 + R(i) * area[1]) % area[1]);
    return <Box key={i} p={[c[0] + (R(i + 50) - 0.5) * area[0], c[1] + y, c[2] + (R(i + 90) - 0.5) * area[2]]} s={[0.018, 0.45, 0.018]} rot={[0, 0, 0.12]} color={color} line={0} />;
  })}
</>);

// scrap heap of rusty bars around p (radius ~2); leaves a slot for the bright one
export const ScrapHeap: React.FC<{ p: V3; n?: number; s?: number }> = ({ p, n = 30, s = 1 }) => (
  <group position={p} scale={s}>
    <Ball p={[0, 0.05, 0]} r={2.1} s={[1, 0.32, 0.7]} color="#5a3a24" ink={0.03} />
    {Array.from({ length: n }, (_, i) => {
      const a = R(i) * Math.PI * 2, r = Math.sqrt(R(i + 7)) * 1.8, y = 0.25 + (1 - r / 1.8) * 0.55 + R(i + 3) * 0.15;
      return <SteelBar key={i} p={[Math.cos(a) * r, y, Math.sin(a) * r * 0.65]} rot={[R(i + 11) * 0.5, a + R(i + 5), (R(i + 13) - 0.5) * 0.6]} s={0.8 + R(i + 17) * 0.4} rust={1} />;
    })}
  </group>
);

// glass beaker with liquid, bubbles when boil>0
export const Beaker: React.FC<{ p: V3; liquid: string; t: number; boil?: number; label?: string; h?: number }> = ({ p, liquid, t, boil = 0, h = 0.9 }) => (
  <group position={p}>
    <Cyl p={[0, h * 0.35, 0]} rt={0.36} h={h * 0.7} color={liquid} line={2} />
    <Cyl p={[0, h * 0.85, 0]} rt={0.38} h={h * 0.3} color="#d8f2ff" line={2} />
    {boil > 0 ? Array.from({ length: 6 }, (_, i) => { const k = ((t * 1.6 + i / 6) % 1); return <Ball key={i} p={[Math.sin(i * 2.1) * 0.2, h * 0.7 + k * 0.9 * boil, Math.cos(i * 2.1) * 0.1 + 0.1]} r={0.05 + k * 0.08} color={liquid} />; }) : null}
  </group>
);

// grinding wheel on a stand, spinning; sparks when on
export const Grinder: React.FC<{ p: V3; t: number; on?: number }> = ({ p, t, on = 0 }) => (
  <group position={p}>
    <Box p={[0, 0.5, 0]} s={[0.8, 1.0, 0.6]} color="#3a3d4a" />
    <group position={[0, 1.55, 0]} rotation={[0, 0, t * 14 * on]}>
      <Cyl p={[0, 0, 0]} rt={0.6} h={0.22} color="#8f8a80" rot={[Math.PI / 2, 0, 0]} />
      <Box p={[0, 0, 0.12]} s={[1.0, 0.08, 0.02]} color="#5a564e" line={0} />
    </group>
    <Box p={[0, 1.05, 0]} s={[0.2, 0.3, 0.2]} color="#2a2d38" />
    {on > 0.5 ? Array.from({ length: 10 }, (_, i) => { const k = ((t * 3 + i / 10) % 1); return <Ball key={i} p={[0.55 + k * 1.3, 1.45 - k * 0.5 + Math.sin(i) * 0.15 - k * k * 0.6, 0.15]} r={0.035} color={i % 2 ? "#ffd23a" : "#ff8a2a"} ink={0} />; }) : null}
  </group>
);
