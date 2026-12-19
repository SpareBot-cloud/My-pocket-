// Roman props (Didius Julianus, 193 AD). Logged in rules/ACTION-LIBRARY.md.
import React from "react";
import { Box, Cyl, Ball, BrickWall, CanvasPlane, INK } from "./toon";
import { V3, solidBox, solidRound } from "./kit";
import { Flame } from "./alkemade";

export const STONE = "#d8c8a4", PURPLE = "#6a2a8a", GILT = "#e8b838";

// fluted marble column (solid)
export const Column: React.FC<{ p: V3; h?: number; r?: number; color?: string }> = ({ p, h = 5, r = 0.32, color = "#f1ebde" }) => (
  <group position={p} name="column" userData={solidRound(r + 0.1, h)}>
    <Box p={[0, 0.12, 0]} s={[r * 2.8, 0.24, r * 2.8]} color={color} line={2} /><Cyl p={[0, h / 2, 0]} rt={r * 0.9} rb={r} h={h - 0.5} color={color} line={2} />
    <Box p={[0, h - 0.13, 0]} s={[r * 3, 0.26, r * 3]} color={color} line={2} />
  </group>
);

// raised step platform (solid; stand or sit on top at y = h)
export const Dais: React.FC<{ p: V3; w: number; d: number; h?: number; color?: string }> = ({ p, w, d, h = 0.4, color = "#c8b8a0" }) => (
  <group position={p} name="dais" userData={solidBox(w, d, h)}><Box p={[0, h / 2, 0]} s={[w, h, d]} color={color} line={3} /><Box p={[0, h + 0.01, 0]} s={[w * 0.6, 0.02, d * 0.6]} color="#9a1c2a" line={0} /></group>
);

// gilded Roman throne; seat top at y = 0.37 (puppet sit height for h~2.4); NOT solid (people sit on it)
export const RTHRONE_SEAT = 0.37;
export const RomanThrone: React.FC<{ p: V3; rot?: V3 }> = ({ p, rot }) => (
  <group position={p} rotation={rot}>
    <Box p={[0, 0.17, 0.05]} s={[1.2, 0.34, 0.9]} color={GILT} line={3} /><Box p={[0, 0.355, 0.05]} s={[1.1, 0.03, 0.85]} color="#9a1c2a" line={2} />
    <Box p={[0, 1.25, -0.4]} s={[1.2, 1.9, 0.16]} color={GILT} line={3} /><Box p={[0, 1.2, -0.31]} s={[0.9, 1.5, 0.03]} color="#9a1c2a" line={1} />
    {[-0.62, 0.62].map((x) => <Box key={x} p={[x, 0.7, 0.05]} s={[0.14, 0.18, 0.9]} color={GILT} line={2} />)}
    {[-0.62, 0.62].map((x) => <Ball key={x} p={[x, 0.82, 0.48]} r={0.1} color={GILT} ink={0.03} />)}
    <Ball p={[0, 2.25, -0.4]} r={0.16} color="#fff0a0" ink={0.03} />
  </group>
);

// king's crown (gold band, tall pointed spikes with ball tips, jewels, purple velvet inside); lies flat when rot = 0. Name kept from the first draft.
export const Laurel: React.FC<{ p: V3; s?: number; rot?: V3 }> = ({ p, s = 1, rot }) => (
  <group position={p} rotation={rot} scale={s * 0.55}>
    <Cyl p={[0, 0.2, 0]} rt={0.4} rb={0.4} h={0.4} color={GILT} line={3} />
    <Cyl p={[0, 0.32, 0]} rt={0.33} rb={0.33} h={0.3} color={PURPLE} line={0} />
    <Cyl p={[0, 0.02, 0]} rt={0.43} rb={0.43} h={0.07} color="#ffe27a" line={2} />
    {Array.from({ length: 6 }, (_, i) => { const a = (i / 6) * Math.PI * 2, x = Math.sin(a) * 0.36, z = Math.cos(a) * 0.36; return (<React.Fragment key={i}>
      <Cyl p={[x, 0.65, z]} rt={0} rb={0.15} h={0.5} color={GILT} line={3} /><Ball p={[x, 0.93, z]} r={0.07} color="#fff3a0" ink={0.03} />
      <Ball p={[Math.sin(a) * 0.41, 0.22, Math.cos(a) * 0.41]} r={0.065} color={["#e5233a", "#2f8cff", "#2fd46a"][i % 3]} ink={0.02} /></React.Fragment>); })}
  </group>
);

// camp wall: stone block wall with crenellations (solid; walk on top at y = h)
export const CampWall: React.FC<{ p: V3; w: number; h?: number; d?: number }> = ({ p, w, h = 2.6, d = 1.4 }) => (
  <group position={p} name="camp wall" userData={solidBox(w, d, h)}>
    <Box p={[0, h / 2, 0]} s={[w, h, d]} color={STONE} line={3} />
    <BrickWall p={[0, h / 2, d / 2 + 0.01]} s={[w, h]} a="#d8c8a4" b="#c4b28c" repeat={[w / 1.6, h / 0.8]} />
    {Array.from({ length: Math.floor(w / 1.2) }, (_, i) => <Box key={i} p={[-w / 2 + 0.4 + i * 1.2, h + 0.25, d / 2 - 0.15]} s={[0.6, 0.5, 0.3]} color={STONE} line={2} />)}
  </group>
);

// wooden ladder leaning on a wall (rungs every 0.4)
export const Ladder: React.FC<{ p: V3; h: number; lean?: number }> = ({ p, h, lean = 0.12 }) => (
  <group position={p} rotation={[-lean, 0, 0]}>
    {[-0.3, 0.3].map((x) => <Box key={x} p={[x, h / 2, 0]} s={[0.08, h, 0.08]} color="#8a5a2a" line={2} />)}
    {Array.from({ length: Math.floor(h / 0.4) }, (_, i) => <Box key={i} p={[0, 0.3 + i * 0.4, 0]} s={[0.6, 0.06, 0.06]} color="#7a4a22" line={1} />)}
  </group>
);

// tied leather coin bag
export const CoinBag: React.FC<{ p: V3; s?: number; rot?: V3 }> = ({ p, s = 1, rot }) => (
  <group position={p} rotation={rot} scale={s}><Ball p={[0, 0, 0]} r={0.2} color="#9a6a3a" ink={0.05} /><Cyl p={[0, 0.2, 0]} rt={0.05} rb={0.09} h={0.12} color="#8a5a2a" line={1} /><Ball p={[0, 0.06, 0.19]} r={0.05} color={GILT} ink={0.02} /></group>
);

// treasure chest full of gold (solid)
export const Chest: React.FC<{ p: V3; rot?: V3 }> = ({ p, rot }) => (
  <group position={p} rotation={rot} name="chest" userData={solidBox(1.0, 0.6, 0.6)}>
    <Box p={[0, 0.27, 0]} s={[1.0, 0.54, 0.6]} color="#7a4a22" line={3} /><Box p={[0, 0.56, 0]} s={[0.92, 0.06, 0.52]} color={GILT} line={1} />
    {[[-0.25, 0.62, 0.05], [0.1, 0.65, -0.1], [0.3, 0.61, 0.12], [-0.05, 0.66, 0.15]].map((q, i) => <Cyl key={i} p={q as V3} rt={0.08} h={0.03} color="#ffd23a" line={1} rot={[0.4, 0, i]} />)}
    <Box p={[0, 0.75, -0.32]} s={[1.0, 0.5, 0.06]} rot={[-0.5, 0, 0]} color="#6a3a1a" line={2} />
  </group>
);

// curved senate bench (solid)
export const Bench: React.FC<{ p: V3; w: number; rot?: V3 }> = ({ p, w, rot }) => (
  <group position={p} rotation={rot} name="bench" userData={solidBox(w, 0.5, 0.5)}><Box p={[0, 0.25, 0]} s={[w, 0.5, 0.5]} color="#e6dccb" line={2} /></group>
);

// bronze brazier with toon fire (solid)
export const Brazier: React.FC<{ p: V3; t: number; seed?: number }> = ({ p, t, seed = 0 }) => (
  <group position={p} name="brazier" userData={solidRound(0.35, 1.2)}>
    <Cyl p={[0, 0.55, 0]} rt={0.06} rb={0.2} h={1.1} color="#8a6a30" line={2} /><Cyl p={[0, 1.15, 0]} rt={0.38} rb={0.22} h={0.22} color="#b08a3a" line={2} />
    <Flame p={[0, 1.24, 0]} t={t} k={1} s={0.55} seed={seed} />
  </group>
);

// cloth banner on a wall with gold text
export const Drape: React.FC<{ p: V3; s?: [number, number]; text?: string; color?: string }> = ({ p, s = [1.2, 2.6], text, color = "#9a1c2a" }) => (
  <CanvasPlane p={p} s={s} px={[240, 520]} draw={(c, W, H) => { c.fillStyle = color; c.beginPath(); c.moveTo(0, 0); c.lineTo(W, 0); c.lineTo(W, H); c.lineTo(W / 2, H * 0.88); c.lineTo(0, H); c.fill();
    c.strokeStyle = GILT; c.lineWidth = 10; c.stroke(); c.strokeStyle = INK; c.lineWidth = 4; c.strokeRect(2, 2, W - 4, 3);
    if (text) { c.fillStyle = GILT; c.font = "900 66px Georgia, serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(text, W / 2, H * 0.3); }
    c.beginPath(); c.arc(W / 2, H * 0.58, 40, 0, 7); c.fillStyle = GILT; c.fill(); }} />
);
