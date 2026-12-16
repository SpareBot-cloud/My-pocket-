// Scotchgard props (first used in videos/Scotchgard.tsx): canvas tennis shoe, water bead, duck, lab sink (solid),
// glass shards + puddle, rubber ring, toy jet, fuel drum, spray can, store shelf (solid), fabric swatch with soak stain.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, solidBox, lerp } from "./kit";
import { Glow } from "./props";

const R = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const label = (c: CanvasRenderingContext2D, W: number, H: number, bg: string, fg: string, lines: string[], size: number) => {
  c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.textAlign = "center"; c.textBaseline = "middle";
  lines.forEach((l, i) => { let s = i === 0 ? size : size * 0.55; c.font = `900 ${s}px Inter, Arial`; while (s > 12 && c.measureText(l).width > W - 16) { s -= 4; c.font = `900 ${s}px Inter, Arial`; } c.fillText(l, W / 2, H * (lines.length === 1 ? 0.5 : 0.36 + i * 0.36)); });
};

/* canvas tennis shoe, toe points +x, ~1.0 long at s=1; wet 0..1 shows the latex splash as a glossy sheen */
export const TennisShoe: React.FC<{ p: V3; rot?: V3; s?: number; canvas?: string; wet?: number }> = ({ p, rot, s = 1, canvas = "#f2efe4", wet = 0 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Box p={[0, 0.06, 0]} s={[1.0, 0.12, 0.4]} color="#ffffff" line={3} />
    <Box p={[0, 0.06, 0]} s={[1.01, 0.035, 0.41]} color="#c8202e" line={0} />
    <Ball p={[0.3, 0.16, 0]} r={0.2} s={[1.3, 0.62, 0.95]} color={canvas} ink={0.02} />
    <Ball p={[0.43, 0.13, 0]} r={0.12} s={[1.2, 0.7, 1.4]} color="#ffffff" ink={0.018} />
    <Box p={[-0.17, 0.25, 0]} s={[0.56, 0.26, 0.36]} color={canvas} line={3} />
    <Box p={[0.08, 0.27, 0]} s={[0.26, 0.14, 0.34]} rot={[0, 0, -0.45]} color={canvas} line={2} />
    <Box p={[-0.3, 0.385, 0]} s={[0.22, 0.03, 0.28]} color="#2a2a34" line={1} />
    {[0.0, 0.07, 0.14].map((x) => <Box key={x} p={[x - 0.02, 0.36 - x * 0.45, 0]} s={[0.03, 0.02, 0.36]} rot={[0, 0, -0.45]} color="#ffffff" line={1} />)}
    {wet > 0.01 ? [[0.1, 0.3], [0.25, 0.2], [-0.15, 0.33], [0.4, 0.22]].map(([x, y], i) => <Ball key={i} p={[x, y, 0.17]} r={0.09 * wet} s={[1.4, 0.8, 0.35]} color="#f4e8bc" ink={0.01} />) : null}
  </group>
);

/* liquid bead, sphere squashed on a surface */
export const Bead: React.FC<{ p: V3; r?: number; color?: string; flat?: number }> = ({ p, r = 0.05, color = "#8ccfff", flat = 0 }) => (
  <group position={p}><Ball p={[0, 0, 0]} r={r} s={[1 + flat * 0.5, 1 - flat * 0.4, 1 + flat * 0.5]} color={color} ink={r * 0.18} /><Ball p={[-r * 0.3, r * 0.35, r * 0.6]} r={r * 0.25} color="#ffffff" ink={0} /></group>
);
/* bead path: sits at a for 'hold' then rolls to edge b and falls to floorY */
export const beadPos = (t: number, t0: number, a: V3, b: V3, floorY: number): V3 | null => {
  if (t < t0) return null; const k = t - t0;
  if (k < 0.25) return [a[0], a[1] + (1 - k / 0.25) * 0.6, a[2]]; // falls in from above
  if (k < 0.8) return [lerp(a[0], b[0], (k - 0.25) / 0.55), lerp(a[1], b[1], (k - 0.25) / 0.55), lerp(a[2], b[2], (k - 0.25) / 0.55)];
  const q = k - 0.8, y = b[1] - 4.9 * q * q; return y < floorY ? null : [b[0] + q * 0.3 * Math.sign(b[0] - a[0] || 1), y, b[2]];
};

/* mallard duck, faces +x */
export const Duck: React.FC<{ p: V3; s?: number; rotY?: number; t?: number }> = ({ p, s = 1, rotY = 0, t = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]} scale={s}>
    <Ball p={[0, 0.28, 0]} r={0.32} s={[1.4, 0.8, 0.9]} color="#a8845a" />
    <Ball p={[-0.15, 0.4, 0]} r={0.2} s={[1.4, 0.5, 0.8]} color="#6a5a4a" />
    <Ball p={[-0.48, 0.38, 0]} r={0.1} s={[1.2, 0.6, 0.7]} color="#1a1a22" ink={0.02} />
    <Cyl p={[0.32, 0.5, 0]} rt={0.09} h={0.2} color="#ffffff" line={1} />
    <group position={[0.36, 0.72 + Math.sin(t * 3) * 0.02, 0]}>
      <Ball p={[0, 0, 0]} r={0.17} color="#1f7a3a" ink={0.025} />
      <Ball p={[0.18, -0.03, 0]} r={0.07} s={[1.8, 0.5, 1]} color="#f2a01a" ink={0.015} />
      <Ball p={[0.07, 0.05, 0.14]} r={0.035} color="#0b0d1a" ink={0.001} /><Ball p={[0.07, 0.05, -0.14]} r={0.035} color="#0b0d1a" ink={0.001} />
    </group>
    {[-0.08, 0.08].map((z) => <Box key={z} p={[0.05, 0.02, z]} s={[0.14, 0.04, 0.08]} color="#f2a01a" line={1} />)}
  </group>
);

/* lab sink island (solid): basin top at 0.95, faucet at -x end pointing +x; spout tip returned by SINK_SPOUT */
export const Sink: React.FC<{ p: V3; w?: number; d?: number; on?: number; t?: number }> = ({ p, w = 2.0, d = 0.9, on = 0, t = 0 }) => (
  <group position={p} name="sink" userData={solidBox(w, d, 0.95)}>
    <Box p={[0, 0.45, 0]} s={[w, 0.9, d]} color="#5a7a8a" line={3} />
    {[-w / 4, w / 4].map((x) => <Box key={x} p={[x, 0.5, d / 2 + 0.01]} s={[w / 2 - 0.12, 0.6, 0.02]} color="#6a8a9a" line={2} />)}
    <Box p={[0, 0.92, 0]} s={[w + 0.06, 0.06, d + 0.06]} color="#2a2e38" line={3} />
    <Box p={[0.1, 0.951, 0]} s={[w * 0.62, 0.01, d * 0.66]} color="#c8d4dc" line={2} />
    <Cyl p={[-w * 0.38, 1.25, -0.1]} rt={0.05} h={0.6} color="#c0c8d4" line={2} />
    <Box p={[-w * 0.38 + 0.18, 1.53, -0.1]} s={[0.4, 0.07, 0.07]} color="#c0c8d4" line={2} />
    {on > 0 ? <Cyl p={[-w * 0.38 + 0.36, 1.22, -0.1]} rt={0.025} h={0.6} color="#9ad8ff" line={0} /> : null}
    {on > 0 ? <Glow p={[-w * 0.38 + 0.36, 1.0, -0.05]} r={0.25 + 0.03 * Math.sin(t * 20)} color="rgba(170,225,255,1)" o={0.6} /> : null}
  </group>
);
export const SINK_SPOUT = (p: V3, w = 2.0): V3 => [p[0] - w * 0.38 + 0.36, p[1] + 1.5, p[2] - 0.1];

/* shattered glass + spreading latex puddle on the floor; k 0..1 */
export const Splash: React.FC<{ p: V3; k: number; s?: number }> = ({ p, k, s = 1 }) => k <= 0 ? null : (
  <group position={p} scale={s}>
    <Cyl p={[0, 0.006, 0]} rt={0.15 + 0.55 * k} h={0.012} color="#efe2b8" line={2} />
    {Array.from({ length: 9 }, (_, i) => { const a = R(i) * 6.28, r = (0.15 + R(i + 9) * 0.7) * Math.min(1, k * 2); return <Box key={i} p={[Math.cos(a) * r, 0.02, Math.sin(a) * r]} s={[0.07, 0.015, 0.04]} rot={[0, a, 0]} color="#dff2ff" line={1} />; })}
  </group>
);
/* flying latex drops for the splash burst; k 0..1 of the burst */
export const Burst: React.FC<{ p: V3; k: number; n?: number; color?: string; reach?: number }> = ({ p, k, n = 12, color = "#efe2b8", reach = 0.9 }) => k <= 0 || k >= 1 ? null : (<group position={p}>
  {Array.from({ length: n }, (_, i) => { const a = R(i + 3) * 6.28, v = 0.5 + R(i + 5) * 0.5, x = Math.cos(a) * v * reach * k, z = Math.sin(a) * v * reach * 0.5 * k, y = (1.6 * v * k - 1.9 * k * k) * reach; return y < -0.02 ? null : <Ball key={i} p={[x, y, z]} r={0.035 + R(i) * 0.03} color={color} ink={0.008} />; })}
</group>);

/* rubber o-ring lying flat */
export const RubberRing: React.FC<{ p: V3; r?: number; rot?: V3; color?: string }> = ({ p, r = 0.25, rot = [Math.PI / 2, 0, 0], color = "#1e1e26" }) => (
  <mesh position={p} rotation={rot}><torusGeometry args={[r, r * 0.28, 10, 28]} /><meshToonMaterial color={color} /></mesh>
);

/* toy-scale jet on a stand (solid stand), nose +x */
export const Jet: React.FC<{ p: V3; s?: number; color?: string }> = ({ p, s = 1, color = "#c8d0dc" }) => (
  <group position={p} scale={s}>
    <Cyl p={[0, 1.6, 0]} rt={0.32} rb={0.3} h={3.4} color={color} rot={[0, 0, Math.PI / 2]} />
    <Cyl p={[1.95, 1.6, 0]} rt={0.02} rb={0.32} h={0.6} color={color} rot={[0, 0, -Math.PI / 2]} />
    <Box p={[2.0, 1.72, 0]} s={[0.3, 0.14, 0.3]} color="#2a4a7a" line={2} />
    <Box p={[0.1, 1.55, 0]} s={[1.0, 0.08, 4.2]} color={color} line={3} />
    <Box p={[-1.5, 2.1, 0]} s={[0.6, 0.9, 0.08]} color="#c8202e" line={3} />
    <Box p={[-1.5, 1.62, 0]} s={[0.4, 0.06, 1.4]} color={color} line={2} />
    {[-1.1, 1.1].map((z) => <Cyl key={z} p={[0.2, 1.3, z]} rt={0.16} h={0.7} color="#5a6270" rot={[0, 0, Math.PI / 2]} />)}
    <Cyl p={[0, 0.6, 0]} rt={0.08} h={1.2} color="#3a3d4a" line={2} /><Cyl p={[0, 0.05, 0]} rt={0.5} h={0.1} color="#3a3d4a" line={2} />
  </group>
);
export const FuelDrum: React.FC<{ p: V3; text?: string; color?: string }> = ({ p, text = "JET FUEL", color = "#c8202e" }) => (
  <group position={p} name="drum" userData={solidBox(0.8, 0.8, 1.2)}>
    <Cyl p={[0, 0.6, 0]} rt={0.4} h={1.2} color={color} />
    {[0.3, 0.9].map((y) => <Cyl key={y} p={[0, y, 0]} rt={0.415} h={0.05} color="#7a1018" line={1} />)}
    <CanvasPlane p={[0, 0.62, 0.41]} s={[0.6, 0.3]} px={[300, 150]} draw={(c, W, H) => label(c, W, H, "#ffd23a", INK, [text], 64)} />
  </group>
);

/* aerosol can; label lines; spray 0..1 puffs a cone toward +x (local) */
export const SprayCan: React.FC<{ p: V3; rot?: V3; s?: number; spray?: number; t?: number }> = ({ p, rot, s = 1, spray = 0, t = 0 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Cyl p={[0, 0.3, 0]} rt={0.14} h={0.6} color="#d8202e" line={3} />
    <Cyl p={[0, 0.66, 0]} rt={0.06} rb={0.14} h={0.12} color="#c0c8d4" line={2} />
    <Box p={[0.02, 0.75, 0]} s={[0.08, 0.06, 0.06]} color="#ffffff" line={1} />
    <CanvasPlane p={[0, 0.32, 0.145]} s={[0.26, 0.4]} px={[200, 300]} draw={(c, W, H) => { c.fillStyle = "#d8202e"; c.fillRect(0, 0, W, H); c.fillStyle = "#ffffff"; c.fillRect(0, H * 0.28, W, H * 0.42); c.fillStyle = INK; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "900 27px Inter, Arial"; c.fillText("SCOTCHGARD", W / 2, H * 0.42); c.font = "800 16px Inter, Arial"; c.fillText("FABRIC PROTECTOR", W / 2, H * 0.58); }} />
    {spray > 0 ? Array.from({ length: 14 }, (_, i) => { const k = (t * 2.2 + i / 14) % 1; return <Ball key={i} p={[0.08 + k * 0.9, 0.75 + (R(i) - 0.5) * k * 0.4, (R(i + 4) - 0.5) * k * 0.4]} r={0.02 + k * 0.05} color="#e8f4ff" ink={0.002} />; }) : null}
  </group>
);

/* store shelving unit full of cans (solid); hero 0..1 glows the middle front can */
export const CanShelf: React.FC<{ p: V3; w?: number; rows?: number; hero?: number }> = ({ p, w = 3.2, rows = 4, hero = 0 }) => (
  <group position={p} name="store shelf" userData={solidBox(w, 0.7, rows * 0.7 + 0.2)}>
    <Box p={[0, rows * 0.35 + 0.1, -0.3]} s={[w, rows * 0.7 + 0.2, 0.1]} color="#e8e4da" line={2} />
    {Array.from({ length: rows + 1 }, (_, r) => <Box key={r} p={[0, 0.1 + r * 0.7, 0]} s={[w, 0.06, 0.7]} color="#c8c0b0" line={2} />)}
    {[-w / 2, w / 2].map((x) => <Box key={x} p={[x, rows * 0.35 + 0.1, 0]} s={[0.08, rows * 0.7 + 0.2, 0.7]} color="#8a8274" line={2} />)}
    {Array.from({ length: rows }, (_, r) => Array.from({ length: Math.floor(w / 0.36) }, (_, i) => <SprayCan key={r + "_" + i} p={[-w / 2 + 0.25 + i * 0.36, 0.13 + r * 0.7, 0.1]} s={0.8} />))}
    {hero > 0 ? <Glow p={[0, 0.13 + 0.7 + 0.3, 0.4]} r={0.6} color="rgba(255,230,150,1)" o={0.6 * hero} /> : null}
  </group>
);

/* square of fabric lying on a surface; soak 0..1 spreads a dark wet stain from (sx,sz) */
export const Swatch: React.FC<{ p: V3; s?: [number, number]; color?: string; soak?: number; at?: [number, number] }> = ({ p, s = [0.8, 0.8], color = "#e8dcc0", soak = 0, at = [0, 0] }) => (
  <group position={p}>
    <Box p={[0, 0.01, 0]} s={[s[0], 0.02, s[1]]} color={color} line={2} />
    {soak > 0 ? <Cyl p={[at[0], 0.022, at[1]]} rt={0.05 + 0.28 * soak} h={0.006} color="#a8946a" line={0} /> : null}
  </group>
);
