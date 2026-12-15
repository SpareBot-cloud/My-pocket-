// Props for the Stratton upside-down goggles video (1890s study).
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, lerp, clamp, solidBox } from "./kit";
import { Glow } from "./props";

export const WOOD = "#5a3420", BRASS = "#c9a24a", GREEN = "#2f5a3e";
// door leaf hinged at p (its left edge), opens AWAY from the camera (into the hall, -z); brass knob on the room side
export const StudyDoor: React.FC<{ p: V3; w?: number; h?: number; open: number }> = ({ p, w = 1.2, h = 2.8, open }) => (
  <group position={p} rotation={[0, open * 1.6, 0]}>
    <Box p={[w / 2, h / 2, 0]} s={[w, h, 0.08]} color="#7a3e22" line={3} />
    {[0.3, 0.72].map((y) => <Box key={y} p={[w / 2, h * y, 0.05]} s={[w * 0.7, h * 0.32, 0.02]} color="#8e4a2a" line={2} />)}
    <Ball p={[w - 0.16, h * 0.45, 0.11]} r={0.075} color={BRASS} /><Cyl p={[w - 0.16, h * 0.45, 0.06]} rt={0.03} h={0.1} rot={[Math.PI / 2, 0, 0]} color={BRASS} line={1} />
  </group>
);
// window with a sky that follows the time of day (d: 0 night .. 1 noon) and a sun/moon
export const SkyWindow: React.FC<{ p: V3; s: [number, number]; d: number; sun?: number }> = ({ p, s, d, sun = 0.5 }) => (
  <group position={p}>
    <CanvasPlane p={[0, 0, 0]} s={s} px={[240, 300]} frame={WOOD} draw={(c, W, H) => {
      const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, `rgb(${lerp(14, 110, d)},${lerp(18, 180, d)},${lerp(60, 245, d)})`); g.addColorStop(1, `rgb(${lerp(40, 255, d)},${lerp(40, 214, d)},${lerp(90, 160, d)})`);
      c.fillStyle = g; c.fillRect(0, 0, W, H);
      const x = W * sun, y = H * (0.75 - Math.sin(Math.PI * sun) * 0.5);
      c.fillStyle = d > 0.4 ? "#fff2a0" : "#eef0ff"; c.beginPath(); c.arc(x, y, 26, 0, 7); c.fill();
      if (d < 0.4) { c.fillStyle = "#fff"; for (let i = 0; i < 18; i++) c.fillRect((i * 67) % W, (i * 41) % (H * 0.6), 3, 3); }
      c.fillStyle = `rgb(${lerp(20, 70, d)},${lerp(26, 90, d)},${lerp(40, 70, d)})`; c.beginPath(); c.moveTo(0, H); for (let i = 0; i <= 8; i++) c.lineTo(i * W / 8, H * 0.82 - ((i * 37) % 5) * 9); c.lineTo(W, H); c.fill();
    }} />
    <Box p={[0, 0, 0.03]} s={[0.07, s[1], 0.04]} color={WOOD} line={1} /><Box p={[0, 0, 0.03]} s={[s[0], 0.07, 0.04]} color={WOOD} line={1} />
    <Box p={[0, -s[1] / 2 - 0.08, 0.1]} s={[s[0] + 0.3, 0.1, 0.28]} color={WOOD} line={2} />
  </group>
);
// writing desk (solid) with green leather top
export const WritingDesk: React.FC<{ p: V3; w?: number; d?: number }> = ({ p, w = 2.0, d = 1.0 }) => (
  <group position={p} name="writing desk" userData={solidBox(w, d, 0.8)}>
    <Box p={[0, 0.76, 0]} s={[w, 0.08, d]} color={WOOD} line={3} /><Box p={[0, 0.805, 0]} s={[w - 0.2, 0.01, d - 0.2]} color={GREEN} line={0} />
    {[-1, 1].map((sx) => <Box key={sx} p={[sx * (w / 2 - 0.3), 0.38, 0]} s={[0.55, 0.72, d - 0.06]} color="#6a3e24" line={2} />)}
    {[-1, 1].map((sx) => [0.2, 0.5].map((y) => <Box key={sx + "" + y} p={[sx * (w / 2 - 0.3), y, d / 2 - 0.01]} s={[0.4, 0.18, 0.02]} color="#7a4a2a" line={1} />))}
  </group>
);
export const OilLamp: React.FC<{ p: V3; on?: number }> = ({ p, on = 1 }) => (
  <group position={p}><Cyl p={[0, 0.06, 0]} rt={0.1} rb={0.13} h={0.12} color={BRASS} line={2} /><Ball p={[0, 0.2, 0]} r={0.1} color="#c8e0b0" />
    <Cyl p={[0, 0.38, 0]} rt={0.05} rb={0.08} h={0.26} color="rgba(255,250,220,1)" line={1} />{on > 0 ? <Glow p={[0, 0.36, 0.05]} r={1.4} color="rgba(255,200,110,1)" o={0.45 * on} /> : null}</group>
);
export const Inkwell: React.FC<{ p: V3 }> = ({ p }) => (<group position={p}><Box p={[0, 0.05, 0]} s={[0.12, 0.1, 0.12]} color="#1a1a2a" line={1} /><Box p={[0.04, 0.16, 0]} s={[0.015, 0.22, 0.015]} color="#f4f0e0" line={0} rot={[0, 0, 0.35]} /></group>);
export const Paper: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (<group position={p} rotation={rot} scale={s}><Box p={[0, 0, 0]} s={[0.3, 0.006, 0.4]} color="#fbf6e6" line={1} />{[-0.1, -0.03, 0.04, 0.11].map((z) => <Box key={z} p={[0, 0.005, z]} s={[0.22, 0.002, 0.012]} color="#5a5a6a" line={0} />)}</group>);
export const Teacup: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s}><Cyl p={[0, 0.005, 0]} rt={0.11} h={0.01} color="#ffffff" line={1} /><Cyl p={[0, 0.06, 0]} rt={0.07} rb={0.05} h={0.1} color="#f4f8ff" line={2} /><Cyl p={[0, 0.105, 0]} rt={0.062} h={0.01} color="#8a5a2a" line={0} /><Box p={[0.08, 0.06, 0]} s={[0.03, 0.05, 0.015]} color="#f4f8ff" line={1} /></group>
);
// the lens tube device lying on a surface or held (3D prop)
export const Goggle: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Cyl p={[0.08, 0, 0]} rt={0.07} h={0.2} rot={[Math.PI / 2, 0, 0]} color={BRASS} line={2} /><Cyl p={[0.08, 0, 0.105]} rt={0.05} h={0.01} rot={[Math.PI / 2, 0, 0]} color="#9fd8f0" line={1} />
    <Cyl p={[-0.1, 0, -0.04]} rt={0.06} h={0.08} rot={[Math.PI / 2, 0, 0]} color="#1a1a22" line={2} /><Box p={[0, 0, -0.06]} s={[0.36, 0.05, 0.02]} color="#4a2c16" line={1} />
  </group>
);
export const Bookcase: React.FC<{ p: V3; w?: number; h?: number }> = ({ p, w = 2.0, h = 3.2 }) => (
  <group position={p} name="bookcase" userData={solidBox(w, 0.5, h)}>
    <Box p={[0, h / 2, 0]} s={[w, h, 0.5]} color="#4a2a18" line={3} />
    {[0, 1, 2, 3].map((r) => { const y = 0.35 + r * (h - 0.4) / 4; return <group key={r}><Box p={[0, y - 0.05, 0.05]} s={[w - 0.12, 0.05, 0.42]} color="#3a2010" line={1} />
      {Array.from({ length: 9 }, (_, i) => { const bh = 0.42 + ((i * 7 + r * 3) % 5) * 0.05; return <Box key={i} p={[-w / 2 + 0.2 + i * (w - 0.35) / 9, y + bh / 2, 0.1]} s={[0.16, bh, 0.3]} color={["#8a1f2a", "#2a4a6a", "#c9a24a", "#3a5a3a", "#6a3a6a"][(i + r) % 5]} line={1} />; })}</group>; })}
  </group>
);
// thought-bubble drawings (2D canvas): hands that hang from the top; two hands with a touch glow; a little house that rotates
export const drawHands = (c: CanvasRenderingContext2D, W: number, H: number, k: number, topSide: boolean) => {
  c.lineCap = "round"; c.strokeStyle = INK;
  for (const s of [-1, 1]) { const x = W / 2 + s * 70, y0 = topSide ? H * 0.05 : H * 0.85, y1 = topSide ? H * 0.38 + Math.sin(k * 6 + s) * 8 : H * 0.5;
    c.lineWidth = 16; c.beginPath(); c.moveTo(x, y0); c.lineTo(x, y1); c.stroke(); c.fillStyle = "#f6dcc4"; c.lineWidth = 6; c.beginPath(); c.arc(x, y1 + (topSide ? 18 : -18), 26, 0, 7); c.fill(); c.stroke(); }
};
export const drawTouch = (c: CanvasRenderingContext2D, W: number, H: number, which: number, q: number) => {
  c.strokeStyle = INK; c.lineWidth = 6;
  [-1, 1].forEach((s, i) => { const x = W / 2 + s * 75, y = H * 0.45;
    if (i === which) { c.fillStyle = "rgba(255,210,60,.85)"; c.beginPath(); c.arc(x, y, 50, 0, 7); c.fill(); }
    c.fillStyle = "#f6dcc4"; c.beginPath(); c.arc(x, y, 30, 0, 7); c.fill(); c.stroke(); });
  if (q > 0) { c.globalAlpha = q; c.fillStyle = "#e0182d"; c.font = "900 90px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("?", W / 2, H * 0.43); c.globalAlpha = 1; }
};
export const drawHouse = (c: CanvasRenderingContext2D, W: number, H: number, ang: number, ok: number) => {
  c.save(); c.translate(W / 2, H * 0.44); c.rotate(ang); c.strokeStyle = INK; c.lineWidth = 6;
  c.fillStyle = "#7ac0ff"; c.fillRect(-80, -70, 160, 140); c.fillStyle = "#3aa85a"; c.fillRect(-80, 30, 160, 40);
  c.fillStyle = "#f2c02a"; c.fillRect(-35, -10, 70, 45); c.strokeRect(-35, -10, 70, 45); c.fillStyle = "#c0402a"; c.beginPath(); c.moveTo(-45, -10); c.lineTo(0, -45); c.lineTo(45, -10); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = "#fff2a0"; c.beginPath(); c.arc(50, -48, 12, 0, 7); c.fill(); c.strokeRect(-80, -70, 160, 140); c.restore();
  if (ok > 0) { c.globalAlpha = clamp(ok); c.strokeStyle = "#2fbf5a"; c.lineWidth = 12; c.beginPath(); c.moveTo(W / 2 + 70, H * 0.66); c.lineTo(W / 2 + 90, H * 0.74); c.lineTo(W / 2 + 125, H * 0.58); c.stroke(); c.globalAlpha = 1; }
};
