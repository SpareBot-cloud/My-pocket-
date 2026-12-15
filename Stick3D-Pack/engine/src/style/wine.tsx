// Props for the Rudy Kurniawan fake-wine video (auction room, home lab, courtroom).
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, clamp, solidBox, solidRound } from "./kit";
import { Glow } from "./props";

export const GOLD = "#d4a83a", DRAPE = "#7a1424", GLASSG = "#1f3a22";
// wine label: name (small) + big year; mark = red circle around the year (0..1); cross = red X (0..1); blank = no print yet
export const drawLabel = (c: CanvasRenderingContext2D, W: number, H: number, name: string, year: string, mark = 0, cross = 0, blank = false) => {
  c.fillStyle = "#f4ead0"; c.fillRect(0, 0, W, H); c.strokeStyle = "#8a6a2a"; c.lineWidth = W * 0.03; c.strokeRect(W * 0.04, H * 0.04, W * 0.92, H * 0.92);
  if (blank) return;
  c.fillStyle = "#3a1a10"; c.textAlign = "center"; c.textBaseline = "middle";
  let fs = H * 0.16; c.font = `700 ${fs}px Georgia, serif`; while (c.measureText(name).width > W * 0.84) { fs -= 1; c.font = `700 ${fs}px Georgia, serif`; }
  c.fillText(name, W / 2, H * 0.28); c.fillStyle = DRAPE; c.font = `900 ${H * 0.36}px Georgia, serif`; c.fillText(year, W / 2, H * 0.64);
  if (mark > 0) { c.strokeStyle = "#e0182d"; c.lineWidth = W * 0.035; c.beginPath(); c.ellipse(W / 2, H * 0.64, W * 0.36 * mark, H * 0.24 * mark, -0.05, 0, Math.PI * 2 * mark); c.stroke(); }
  if (cross > 0) { c.strokeStyle = "#e0182d"; c.lineWidth = W * 0.06; c.lineCap = "round"; const k1 = clamp(cross * 2), k2 = clamp(cross * 2 - 1);
    c.beginPath(); c.moveTo(W * 0.1, H * 0.12); c.lineTo(W * (0.1 + 0.8 * k1), H * (0.12 + 0.76 * k1)); c.stroke();
    if (k2 > 0) { c.beginPath(); c.moveTo(W * 0.9, H * 0.12); c.lineTo(W * (0.9 - 0.8 * k2), H * (0.12 + 0.76 * k2)); c.stroke(); } }
};
// wine bottle standing on y=p[1] (height ~0.62*s); label faces +z
export const Bottle: React.FC<{ p: V3; s?: number; name?: string; year?: string; mark?: number; cross?: number; blank?: boolean; noLabel?: boolean; cork?: boolean; glass?: string; rot?: V3 }> = ({ p, s = 1, name = "CLOS SAINT-DENIS", year = "1945", mark = 0, cross = 0, blank, noLabel, cork = true, glass = GLASSG, rot }) => (
  <group position={p} scale={s} rotation={rot}>
    <Cyl p={[0, 0.2, 0]} rt={0.085} h={0.4} color={glass} line={2} /><Cyl p={[0, 0.45, 0]} rt={0.032} rb={0.085} h={0.1} color={glass} line={2} /><Cyl p={[0, 0.55, 0]} rt={0.03} h={0.1} color={glass} line={2} />
    {cork ? <Cyl p={[0, 0.6, 0]} rt={0.034} h={0.06} color="#7a1424" line={1} /> : null}
    <Box p={[-0.04, 0.26, 0.075]} s={[0.02, 0.22, 0.01]} color="#5a8a5a" line={0} />
    {noLabel ? null : <CanvasPlane p={[0, 0.2, 0.088]} s={[0.15, 0.13]} px={[180, 156]} draw={(c, W, H) => drawLabel(c, W, H, name, year, mark, cross, blank)} />}
  </group>
);
export const WineGlass: React.FC<{ p: V3; fill?: number; s?: number }> = ({ p, fill = 0.5, s = 1 }) => (
  <group position={p} scale={s}><Cyl p={[0, 0.005, 0]} rt={0.06} h={0.01} color="#e8f4ff" line={1} /><Cyl p={[0, 0.07, 0]} rt={0.008} h={0.13} color="#e8f4ff" line={1} />
    <Cyl p={[0, 0.19, 0]} rt={0.07} rb={0.04} h={0.12} color="#e8f4ff" line={2} />{fill > 0 ? <Cyl p={[0, 0.14 + fill * 0.03, 0]} rt={0.05 + fill * 0.012} rb={0.042} h={0.02 + fill * 0.06} color="#8a1020" line={0} /> : null}</group>
);
export const Gavel: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}><Cyl p={[0, 0, 0]} rt={0.02} h={0.32} color="#6a3a1a" line={1} /><Cyl p={[0, 0.17, 0]} rt={0.06} h={0.2} rot={[0, 0, Math.PI / 2]} color="#5a2a10" line={2} /></group>
);
export const Paddle: React.FC<{ p: V3; n: string; rot?: V3 }> = ({ p, n, rot }) => (
  <group position={p} rotation={rot}><Cyl p={[0, -0.14, 0]} rt={0.015} h={0.28} color="#6a3a1a" line={1} />
    <CanvasPlane p={[0, 0.08, 0.01]} s={[0.28, 0.22]} px={[112, 88]} draw={(c, W, H) => { c.fillStyle = "#fff"; c.fillRect(0, 0, W, H); c.strokeStyle = INK; c.lineWidth = 8; c.strokeRect(4, 4, W - 8, H - 8); c.fillStyle = INK; c.font = "900 54px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(n, W / 2, H / 2 + 3); }} /></group>
);
// draped display table (solid)
export const DisplayTable: React.FC<{ p: V3; w?: number; d?: number; drape?: string }> = ({ p, w = 2.4, d = 0.9, drape = DRAPE }) => (
  <group position={p} name="display table" userData={solidBox(w, d, 0.9)}>
    <Box p={[0, 0.45, 0]} s={[w, 0.9, d]} color={drape} line={3} /><Box p={[0, 0.9, 0]} s={[w + 0.04, 0.03, d + 0.04]} color={GOLD} line={1} />
    {Array.from({ length: Math.round(w / 0.4) }, (_, i) => <Box key={i} p={[-w / 2 + 0.2 + i * 0.4, 0.45, d / 2 + 0.01]} s={[0.02, 0.85, 0.01]} color="#5a0c18" line={0} />)}
  </group>
);
// auctioneer's rostrum (solid) with a LOT number card
export const Rostrum: React.FC<{ p: V3; lot?: string }> = ({ p, lot = "LOT 12" }) => (
  <group position={p} name="rostrum" userData={solidBox(1.3, 0.8, 1.3)}>
    <Box p={[0, 0.65, 0]} s={[1.3, 1.3, 0.8]} color="#4a2414" line={3} /><Box p={[0, 1.33, 0.05]} s={[1.45, 0.08, 0.95]} color={GOLD} line={2} rot={[0.15, 0, 0]} />
    <CanvasPlane p={[0, 0.8, 0.41]} s={[0.9, 0.4]} px={[270, 120]} draw={(c, W, H) => { c.fillStyle = "#f4ead0"; c.fillRect(0, 0, W, H); c.strokeStyle = GOLD; c.lineWidth = 8; c.strokeRect(4, 4, W - 8, H - 8); c.fillStyle = "#3a1a10"; c.font = "900 64px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(lot, W / 2, H / 2 + 3); }} />
  </group>
);
export const Barrel: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s} name="barrel" userData={solidRound(0.55, 1.2)}>
    <Cyl p={[0, 0.6, 0]} rt={0.48} rb={0.48} h={1.2} color="#8a5a30" line={3} /><Cyl p={[0, 0.6, 0]} rt={0.53} h={0.5} color="#9a6a3a" line={2} />
    {[0.12, 1.08].map((y) => <Cyl key={y} p={[0, y, 0]} rt={0.5} h={0.06} color="#3a3a44" line={1} />)}
  </group>
);
// cheap jug of wine (held or on a table)
export const Jug: React.FC<{ p: V3; rot?: V3; s?: number; tilt?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}><Cyl p={[0, 0.16, 0]} rt={0.1} rb={0.14} h={0.32} color="#5a1420" line={2} /><Cyl p={[0, 0.36, 0]} rt={0.035} rb={0.07} h={0.08} color="#5a1420" line={2} />
    <Box p={[0, 0.14, 0.13]} s={[0.14, 0.1, 0.01]} color="#ffd23a" line={1} /><Box p={[0.12, 0.26, 0]} s={[0.04, 0.12, 0.03]} color="#5a1420" line={1} /></group>
);
export const Funnel: React.FC<{ p: V3 }> = ({ p }) => (<group position={p}><Cyl p={[0, 0.08, 0]} rt={0.1} rb={0.015} h={0.12} color="#c0c8d4" line={2} /><Cyl p={[0, -0.01, 0]} rt={0.012} h={0.08} color="#c0c8d4" line={1} /></group>);
// work table (solid)
export const WorkTable: React.FC<{ p: V3; w?: number; d?: number }> = ({ p, w = 2.6, d = 1.0 }) => (
  <group position={p} name="work table" userData={solidBox(w, d, 0.9)}>
    <Box p={[0, 0.87, 0]} s={[w, 0.06, d]} color="#d8d0c0" line={3} />
    {[-1, 1].map((sx) => [-1, 1].map((sz) => <Box key={sx + "" + sz} p={[sx * (w / 2 - 0.06), 0.42, sz * (d / 2 - 0.06)]} s={[0.07, 0.84, 0.07]} color="#6a6a74" line={2} />))}
    <Box p={[0, 0.25, 0]} s={[w - 0.1, 0.04, d - 0.1]} color="#8a8a94" line={1} />
  </group>
);
// label printer on a table; out = 0..1 how far the printed label has come out
export const Printer: React.FC<{ p: V3; out?: number }> = ({ p, out = 0 }) => (
  <group position={p}><Box p={[0, 0.12, 0]} s={[0.5, 0.24, 0.38]} color="#e8e8ee" line={2} /><Box p={[0, 0.25, -0.05]} s={[0.4, 0.04, 0.2]} color="#3a3a44" line={1} />
    {out > 0 ? <CanvasPlane p={[0, 0.2, 0.19 + out * 0.07]} rot={[-1.2, 0, 0]} s={[0.15, 0.13 * out]} px={[180, Math.max(8, Math.round(156 * out))]} draw={(c, W, H) => { const tmp = document.createElement("canvas"); tmp.width = 180; tmp.height = 156; drawLabel(tmp.getContext("2d")!, 180, 156, "CLOS SAINT-DENIS", "1945"); c.drawImage(tmp, 0, 0, 180, 156 * out, 0, 0, W, H); }} /> : null}
    <Glow p={[0.18, 0.2, 0.2]} r={0.12} color="rgba(80,255,120,1)" o={0.8} /></group>
);
// judge's bench (solid)
export const JudgeBench: React.FC<{ p: V3; w?: number }> = ({ p, w = 3.0 }) => (
  <group position={p} name="judge bench" userData={solidBox(w, 1.0, 1.6)}>
    <Box p={[0, 0.8, 0]} s={[w, 1.6, 1.0]} color="#5a2e18" line={3} /><Box p={[0, 1.62, 0.05]} s={[w + 0.1, 0.06, 1.1]} color="#3a1a0c" line={2} />
    {[-1, 0, 1].map((i) => <Box key={i} p={[i * w / 3, 0.8, 0.51]} s={[w / 3 - 0.2, 1.2, 0.02]} color="#6a3a20" line={1} />)}
    <Ball p={[0, 1.15, 0.53]} r={0.28} s={[1, 1, 0.2]} color={GOLD} />
  </group>
);
// prison bars dropping down (k 0..1) in a frame at p, width w
export const Bars: React.FC<{ p: V3; w?: number; h?: number; k: number }> = ({ p, w = 2.4, h = 3.2, k }) => k <= 0 ? null : (
  <group position={[p[0], p[1] + (1 - k) * h * 1.1, p[2]]}>
    {Array.from({ length: 8 }, (_, i) => <Cyl key={i} p={[-w / 2 + (i + 0.5) * w / 8, h / 2, 0]} rt={0.035} h={h} color="#5a5e6e" line={2} />)}
    {[0.25, 0.75].map((y) => <Box key={y} p={[0, h * y, 0]} s={[w, 0.08, 0.08]} color="#4a4e5e" line={2} />)}
  </group>
);
export const Palm: React.FC<{ p: V3; h?: number }> = ({ p, h = 4.5 }) => (
  <group position={p}><Cyl p={[0, h / 2, 0]} rt={0.12} rb={0.2} h={h} color="#8a6a40" line={2} />
    {Array.from({ length: 7 }, (_, i) => { const a = i * Math.PI * 2 / 7; return <Ball key={i} p={[Math.cos(a) * 0.7, h - 0.1, Math.sin(a) * 0.7]} r={0.6} s={[1.4, 0.25, 0.5]} color="#3a9a4a" />; })}</group>
);
// suburban house facade (solid) with a door and windows
export const House: React.FC<{ p: V3; w?: number; color?: string; lit?: number }> = ({ p, w = 7, color = "#f2e2c4", lit = 0 }) => (
  <group position={p} name="house" userData={solidBox(w, 4, 3.4)}>
    <Box p={[0, 1.7, 0]} s={[w, 3.4, 4]} color={color} line={3} /><Box p={[0, 3.6, 0]} s={[w + 0.6, 0.5, 4.6]} color="#b8563a" line={3} /><Box p={[0, 4.1, 0]} s={[w * 0.7, 0.6, 3.2]} color="#a84a30" line={3} />
    <Box p={[0, 1.1, 2.02]} s={[1.0, 2.2, 0.05]} color="#6a3a22" line={2} /><Ball p={[0.35, 1.1, 2.07]} r={0.05} color={GOLD} />
    {[-2.2, 2.2].map((x) => <group key={x}><Box p={[x, 2.0, 2.02]} s={[1.4, 1.1, 0.04]} color={lit ? "#ffd770" : "#9ad0f0"} line={2} /><Box p={[x, 2.0, 2.05]} s={[0.05, 1.1, 0.02]} color="#fff" line={0} /></group>)}
  </group>
);
