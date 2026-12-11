// Zeigarnik effect kit (Berlin café 1927 + Bluma Zeigarnik's lab). Solid props carry solidRound/solidBox tags (tools/solid_check.sh).
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, clamp, lerp, solidBox, solidRound } from "./kit";
import { Glow } from "./props";

export const MARBLE = "#efe9df", BRASS = "#c9a24a", DARKWOOD = "#5a3420", BURG = "#8a1f2a";
// seat height for a seated Person (pose.sit = 1): hip = 0.154 * h
export const seatY = (h: number) => h * 0.154;

// round marble café table, brass pedestal; top height 0.72
export const CafeTable: React.FC<{ p: V3; r?: number; cloth?: boolean }> = ({ p, r = 0.6, cloth }) => (
  <group position={p} name="cafe table" userData={solidRound(r, 0.74)}>
    <Cyl p={[0, 0.7, 0]} rt={r} h={0.06} color={cloth ? "#f6f2ea" : MARBLE} line={3} />
    <Cyl p={[0, 0.36, 0]} rt={0.05} h={0.66} color={BRASS} line={2} />
    <Cyl p={[0, 0.03, 0]} rt={0.3} rb={0.34} h={0.06} color={BRASS} line={2} />
  </group>
);
// bentwood chair facing +z (rotY to turn); seat at sy
export const CafeChair: React.FC<{ p: V3; rotY?: number; sy?: number }> = ({ p, rotY = 0, sy = 0.34 }) => (
  <group position={p} rotation={[0, rotY, 0]} name="chair" userData={solidBox(0.46, 0.06, sy + 0.9, 0, -0.22)}>
    <Cyl p={[0, sy, 0]} rt={0.27} h={0.05} color={DARKWOOD} line={2} />
    {[[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]].map(([x, z], i) => <Box key={i} p={[x, sy / 2, z]} s={[0.04, sy, 0.04]} color={DARKWOOD} line={1} />)}
    <Box p={[-0.2, sy + 0.42, -0.22]} s={[0.04, 0.84, 0.04]} color={DARKWOOD} line={1} /><Box p={[0.2, sy + 0.42, -0.22]} s={[0.04, 0.84, 0.04]} color={DARKWOOD} line={1} />
    <Cyl p={[0, sy + 0.82, -0.22]} rt={0.22} h={0.04} rot={[Math.PI / 2, 0, 0]} color={DARKWOOD} line={2} />
  </group>
);
// plate (flat dish) with a dab of food; food colour or none
export const Plate: React.FC<{ p: V3; food?: string; s?: number; rot?: V3 }> = ({ p, food, s = 1, rot }) => (
  <group position={p} scale={s} rotation={rot}>
    <Cyl p={[0, 0.02, 0]} rt={0.22} rb={0.16} h={0.04} color="#fbfbf6" line={2} />
    {food ? <Ball p={[0, 0.07, 0]} r={0.11} s={[1.2, 0.5, 1]} color={food} ink={0.03} /> : null}
  </group>
);
export const Cup: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s}><Cyl p={[0, 0.015, 0]} rt={0.14} h={0.03} color="#fbfbf6" line={2} /><Cyl p={[0, 0.1, 0]} rt={0.08} rb={0.06} h={0.14} color="#fbfbf6" line={2} /><Cyl p={[0, 0.165, 0]} rt={0.065} h={0.01} color="#5a3214" line={0} /></group>
);
// counter / bar along x, front at +z; top 1.05
export const Counter: React.FC<{ p: V3; w?: number; d?: number }> = ({ p, w = 5, d = 0.9 }) => (
  <group position={p} name="counter" userData={solidBox(w, d, 1.06)}>
    <Box p={[0, 0.5, 0]} s={[w, 1.0, d]} color={DARKWOOD} line={3} />
    {Array.from({ length: Math.floor(w / 0.8) }, (_, i) => <Box key={i} p={[-w / 2 + 0.4 + i * 0.8, 0.5, d / 2 + 0.01]} s={[0.6, 0.7, 0.02]} color="#6e4228" line={2} />)}
    <Box p={[0, 1.03, 0]} s={[w + 0.1, 0.06, d + 0.1]} color={MARBLE} line={3} />
  </group>
);
// brass espresso machine (sits on a counter)
export const CoffeeMachine: React.FC<{ p: V3; t: number }> = ({ p, t }) => (
  <group position={p}><Cyl p={[0, 0.45, 0]} rt={0.3} h={0.9} color={BRASS} line={3} /><Ball p={[0, 0.98, 0]} r={0.3} s={[1, 0.6, 1]} color={BRASS} /><Ball p={[0, 1.2, 0]} r={0.08} color={INK} />
    {[0, 1, 2].map((i) => { const u = (t * 0.6 + i / 3) % 1; return <Ball key={i} p={[0.05 + u * 0.1, 1.3 + u * 0.8, 0]} r={0.08 + u * 0.12} color="#ffffff" ink={0} />; })}
  </group>
);
// thought bubble on a face-camera plane; draw(c, W, H) paints the inside (clip to ellipse); pop 0..1 bursts it
export const Bubble: React.FC<{ p: V3; s?: number; o?: number; pop?: number; draw?: (c: CanvasRenderingContext2D, W: number, H: number) => void }> = ({ p, s = 1, o = 1, pop = 0, draw }) => o <= 0 || pop >= 1 ? null : (
  <CanvasPlane p={p} s={[2.0 * s, 1.7 * s]} px={[340, 290]} face draw={(c, W, H) => {
    c.clearRect(0, 0, W, H); c.globalAlpha = o * (1 - pop); const k = 1 + pop * 0.25;
    c.save(); c.translate(W / 2, H * 0.42); c.scale(k, k); c.translate(-W / 2, -H * 0.42);
    c.fillStyle = "#ffffff"; c.strokeStyle = INK; c.lineWidth = 7;
    c.beginPath(); c.ellipse(W / 2, H * 0.42, W * 0.45, H * 0.36, 0, 0, 7); c.fill(); c.stroke();
    [[0.24, 0.86, 16], [0.15, 0.96, 9]].forEach(([x, y, r]) => { c.beginPath(); c.arc(W * x, H * y, r, 0, 7); c.fill(); c.stroke(); });
    c.save(); c.beginPath(); c.ellipse(W / 2, H * 0.42, W * 0.43, H * 0.34, 0, 0, 7); c.clip(); if (draw) draw(c, W, H); c.restore();
    c.restore(); c.globalAlpha = 1;
  }} />
);
// 2D dish icon for bubbles
export const dishIcon = (c: CanvasRenderingContext2D, x: number, y: number, r: number, food: string, a = 1) => {
  if (a <= 0) return; c.save(); c.globalAlpha *= a; c.strokeStyle = INK; c.lineWidth = 5;
  c.fillStyle = "#fbfbf6"; c.beginPath(); c.ellipse(x, y, r, r * 0.45, 0, 0, 7); c.fill(); c.stroke();
  c.fillStyle = food; c.beginPath(); c.ellipse(x, y - r * 0.12, r * 0.5, r * 0.3, 0, 0, 7); c.fill(); c.stroke(); c.restore();
};
// toy block tower task: n blocks placed of total; next block (n) can glow red (nag 0..1)
export const BLOCKC = ["#e0482a", "#2f7fd8", "#f2c02a", "#3aa85a", "#a04ad0", "#ff8a2a"];
export const Blocks: React.FC<{ p: V3; n: number; total?: number; nag?: number; t?: number; s?: number }> = ({ p, n, total = 5, nag = 0, t = 0, s = 1 }) => (
  <group position={p} scale={s}>
    {Array.from({ length: total }, (_, i) => i < n ? <Box key={i} p={[(i % 2 ? 0.03 : -0.03), 0.09 + i * 0.18, 0]} s={[0.3, 0.18, 0.3]} color={BLOCKC[i % 6]} line={2} /> : null)}
    {nag > 0 && n < total ? <><Box p={[0, 0.09 + n * 0.18, 0]} s={[0.3, 0.18, 0.3]} color="#ff3a3a" line={1} />
      <Glow p={[0, 0.09 + n * 0.18, 0.05]} r={0.35 + 0.15 * Math.sin(t * 9)} color="rgba(255,60,60,1)" o={nag * (0.55 + 0.3 * Math.sin(t * 9))} /></> : null}
  </group>
);
// bead string task: k 0..1 beads threaded
export const Beads: React.FC<{ p: V3; k: number }> = ({ p, k }) => (
  <group position={p}><Box p={[0, 0.01, 0]} s={[0.9, 0.01, 0.02]} color={INK} line={0} />
    {Array.from({ length: 7 }, (_, i) => i < Math.round(k * 7) ? <Ball key={i} p={[-0.36 + i * 0.12, 0.05, 0]} r={0.055} color={BLOCKC[i % 6]} /> : <Ball key={i} p={[-0.3 + (i * 0.37) % 0.6, 0.04, 0.22 + (i % 2) * 0.08]} r={0.05} color={BLOCKC[i % 6]} />)}
  </group>
);
// paper with a drawing that draws on with k (house sketch)
export const Sketch: React.FC<{ p: V3; k: number }> = ({ p, k }) => (
  <CanvasPlane p={p} s={[0.6, 0.45]} rot={[-Math.PI / 2, 0, 0]} px={[160, 120]} draw={(c, W, H) => {
    c.fillStyle = "#fbf8ef"; c.fillRect(0, 0, W, H); c.strokeStyle = "#2a3a8a"; c.lineWidth = 5; c.lineCap = "round";
    const pts: [number, number][] = [[40, 100], [40, 55], [80, 25], [120, 55], [120, 100], [40, 100]]; const n = (pts.length - 1) * clamp(k);
    c.beginPath(); c.moveTo(...pts[0]); for (let i = 1; i <= Math.floor(n); i++) c.lineTo(...pts[i]);
    const j = Math.floor(n); if (j < pts.length - 1) { const f = n - j; c.lineTo(lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f)); } c.stroke();
  }} />
);
// lab desk (solid), top 0.74, person sits behind (−z) facing camera
export const LabDesk: React.FC<{ p: V3; w?: number; d?: number; color?: string }> = ({ p, w = 1.6, d = 0.9, color = "#8a5a36" }) => (
  <group position={p} name="lab desk" userData={solidBox(w, d, 0.76)}>
    <Box p={[0, 0.72, 0]} s={[w, 0.08, d]} color={color} line={3} />
    <Box p={[0, 0.38, d / 2 - 0.04]} s={[w - 0.08, 0.6, 0.05]} color="#6e4228" line={2} />
    {[-1, 1].map((sx) => <Box key={sx} p={[sx * (w / 2 - 0.05), 0.36, 0]} s={[0.08, 0.72, d - 0.05]} color="#6e4228" line={2} />)}
  </group>
);
// hand bell (held) and hourglass
export const HandBell: React.FC<{ p: V3; ring?: number }> = ({ p, ring = 0 }) => (
  <group position={p} rotation={[0, 0, Math.sin(ring * 40) * 0.3 * (ring > 0 && ring < 1 ? 1 : 0)]}><Cyl p={[0, -0.12, 0]} rt={0.05} rb={0.14} h={0.18} color={BRASS} line={2} /><Cyl p={[0, 0.03, 0]} rt={0.025} h={0.14} color={DARKWOOD} line={1} /></group>
);
export const Hourglass: React.FC<{ p: V3; k: number }> = ({ p, k }) => (
  <group position={p}><Box p={[0, 0.02, 0]} s={[0.24, 0.04, 0.24]} color={DARKWOOD} line={2} /><Box p={[0, 0.46, 0]} s={[0.24, 0.04, 0.24]} color={DARKWOOD} line={2} />
    <Cyl p={[0, 0.34, 0]} rt={0.09} rb={0.02} h={0.2} color="#dff2ff" line={2} /><Cyl p={[0, 0.14, 0]} rt={0.02} rb={0.09} h={0.2} color="#dff2ff" line={2} />
    {k < 1 ? <Cyl p={[0, 0.3 - k * 0.04, 0]} rt={0.07 * (1 - k)} rb={0.015} h={0.12 * (1 - k)} color="#e8c070" line={0} /> : null}
    <Cyl p={[0, 0.06 + k * 0.04, 0]} rt={0.02 + k * 0.05} rb={0.08} h={0.04 + k * 0.08} color="#e8c070" line={0} />
  </group>
);
// clipboard (held flat-ish)
export const Clipboard: React.FC<{ p: V3; rot?: V3 }> = ({ p, rot }) => (
  <group position={p} rotation={rot}><Box p={[0, 0, 0]} s={[0.36, 0.48, 0.03]} color="#a87a4a" line={2} /><Box p={[0, -0.02, 0.02]} s={[0.3, 0.38, 0.01]} color="#fbf8ef" line={1} /><Box p={[0, 0.22, 0.03]} s={[0.14, 0.06, 0.03]} color="#9aa0aa" line={1} /></group>
);
// chalk bar chart on a board: a = interrupted bar 0..1, b = finished bar 0..1, x2 shows "2x"
export const ChalkChart: React.FC<{ p: V3; s: [number, number]; a: number; b: number; x2: number; rot?: V3 }> = ({ p, s, a, b, x2, rot }) => (
  <CanvasPlane p={p} s={s} rot={rot} px={[Math.round(s[0] * 130), Math.round(s[1] * 130)]} frame="#6a3a1e" draw={(c, W, H) => {
    c.fillStyle = "#20382c"; c.fillRect(0, 0, W, H); c.fillStyle = "rgba(255,255,255,.05)"; for (let i = 0; i < 30; i++) c.fillRect((i * 97) % W, (i * 53) % H, 40, 3);
    c.strokeStyle = "#f4f0e0"; c.lineWidth = 5; c.lineCap = "round"; const base = H * 0.78, bw = W * 0.24;
    c.beginPath(); c.moveTo(W * 0.1, H * 0.12); c.lineTo(W * 0.1, base); c.lineTo(W * 0.92, base); c.stroke();
    const bar = (x: number, k: number, col: string, full: number) => { const h = (base - H * 0.18) * full * clamp(k); c.fillStyle = col; c.fillRect(x, base - h, bw, h); c.strokeRect(x, base - h, bw, h); };
    bar(W * 0.2, a, "#ff6a5a", 1); bar(W * 0.58, b, "#8ad4ff", 0.5);
    // icons under the bars: half tower (interrupted) and full tower (finished)
    const tower = (x: number, n: number, tot: number) => { for (let i = 0; i < tot; i++) { c.globalAlpha = i < n ? 1 : 0.35; c.setLineDash(i < n ? [] : [6, 5]); c.strokeStyle = "#f4f0e0"; c.strokeRect(x - 14, base + H * 0.17 - (i + 1) * 15, 28, 15); } c.globalAlpha = 1; c.setLineDash([]); };
    tower(W * 0.2 + bw / 2, 2, 5); tower(W * 0.58 + bw / 2, 5, 5);
    if (x2 > 0) { c.globalAlpha = clamp(x2); c.fillStyle = "#ffe14a"; c.font = `900 ${Math.round(H * 0.13)}px Inter, Arial`; c.textAlign = "center"; c.fillText("2x", W * 0.2 + bw / 2, H * 0.14); c.globalAlpha = 1; }
  }} />
);
// glazed street door leaf hinged at its left edge; open 0..1 swings it toward +z (into the café)
export const DoorLeaf: React.FC<{ p: V3; w?: number; h?: number; open: number }> = ({ p, w = 1.3, h = 2.9, open }) => (
  <group position={p} rotation={[0, -open * 1.6, 0]}>
    <Box p={[w / 2, h / 2, 0]} s={[w, h, 0.08]} color={BURG} line={3} />
    <Box p={[w / 2, h * 0.62, 0.05]} s={[w * 0.7, h * 0.5, 0.02]} color="#bfe4ff" line={2} />
    <Ball p={[w - 0.14, h * 0.45, 0.08]} r={0.06} color={BRASS} />
  </group>
);
// wall clock that can spin forward fast ("minutes later")
export const WallClock: React.FC<{ p: V3; r?: number; m: number }> = ({ p, r = 0.5, m }) => (
  <group position={p}><Cyl p={[0, 0, 0]} rt={r} h={0.08} rot={[Math.PI / 2, 0, 0]} color="#fbf6e8" line={4} />
    {Array.from({ length: 12 }, (_, i) => <Box key={i} p={[Math.sin(i * Math.PI / 6) * r * 0.8, Math.cos(i * Math.PI / 6) * r * 0.8, 0.05]} s={[0.04, 0.04, 0.01]} color={INK} line={0} />)}
    <group position={[0, 0, 0.06]} rotation={[0, 0, -m * Math.PI * 2 / 60]}><Box p={[0, r * 0.35, 0]} s={[0.035, r * 0.7, 0.01]} color={INK} line={0} /></group>
    <group position={[0, 0, 0.07]} rotation={[0, 0, -(m / 60) * Math.PI * 2 / 12 - 1.0]}><Box p={[0, r * 0.22, 0]} s={[0.05, r * 0.45, 0.01]} color={INK} line={0} /></group>
  </group>
);
// pfennig coin
export const Coin: React.FC<{ p: V3; r?: number }> = ({ p, r = 0.07 }) => <Cyl p={p} rt={r} h={0.02} color="#d9b04a" line={1} />;
