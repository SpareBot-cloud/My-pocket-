// Props for "Sarajevo 1914": open-top touring car (solid hood + boot, open cabin for seated riders), bomb, smoke puff,
// route map board, deli shopfront, pistol, plumed hat, memo envelope, quay railing.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, solidBox, Sign } from "./kit";
import { Glow } from "./props";

/* Open car, front = local +x, right side = +z. Rider seats (local): driver [0.45,0.42,0.42], front-left [0.45,0.42,-0.42], back [-0.95,0.42,±0.42]. */
export const carPt = (p: V3, yaw: number, l: V3): V3 => [p[0] + Math.cos(yaw) * l[0] + Math.sin(yaw) * l[2], p[1] + l[1], p[2] - Math.sin(yaw) * l[0] + Math.cos(yaw) * l[2]];
export const SEAT = { drv: [0.45, 0.42, 0.42] as V3, gov: [0.45, 0.42, -0.42] as V3, back: [-0.95, 0.42, 0.42] as V3, back2: [-0.95, 0.42, -0.42] as V3 };
export const OpenCar: React.FC<{ p: V3; yaw?: number; color?: string; spin?: number; flags?: boolean }> = ({ p, yaw = 0, color = "#1f3a2a", spin = 0, flags = true }) => (
  <group position={p} rotation={[0, yaw, 0]} name="car">
    <Box p={[0, 0.72, 0]} s={[4.4, 0.62, 1.8]} color={color} />
    <Box p={[0, 1.04, 0.9]} s={[2.6, 0.05, 0.04]} color="#c8a040" line={1} /><Box p={[0, 1.04, -0.9]} s={[2.6, 0.05, 0.04]} color="#c8a040" line={1} />
    <group name="car hood" userData={solidBox(1.5, 1.8, 1.35, 1.55, 0)}>
      <Box p={[1.55, 1.12, 0]} s={[1.4, 0.36, 1.4]} color={color} /><Box p={[2.3, 1.05, 0]} s={[0.12, 0.72, 1.3]} color="#d8dce8" line={3} />
      {[-0.45, 0.45].map((z) => <Ball key={z} p={[2.42, 1.15, z]} r={0.14} color="#fff6c0" ink={0.03} />)}
    </group>
    <Box p={[0.95, 1.5, 0]} s={[0.05, 0.55, 1.6]} color="#bfe4ff" line={2} />
    <Box p={[0.05, 1.22, 0]} s={[0.14, 0.62, 1.66]} color="#5a2a1a" line={2} /><Box p={[-1.45, 1.25, 0]} s={[0.14, 0.7, 1.66]} color="#5a2a1a" line={2} />
    <Box p={[0.35, 1.05, -0.55]} s={[0.06, 0.3, 0.06]} color="#2b3350" line={1} /><Cyl p={[0.35, 1.22, -0.3]} rt={0.2} h={0.04} color="#2b3350" line={2} rot={[0, 0, Math.PI / 2.4]} />
    <group name="car boot" userData={solidBox(0.75, 1.8, 1.45, -1.95, 0)}>
      <Box p={[-1.95, 1.02, 0]} s={[0.7, 0.4, 1.76]} color={color} /><Box p={[-1.85, 1.38, 0]} s={[0.55, 0.32, 1.86]} color="#1a1a22" line={3} />
    </group>
    {[-1.45, 1.45].map((x) => [-0.95, 0.95].map((z) => <group key={x + "," + z} position={[x, 0.45, z]} rotation={[0, 0, -spin]}><Cyl p={[0, 0, 0]} rt={0.45} h={0.22} color="#1b1b2a" rot={[Math.PI / 2, 0, 0]} /><Box p={[0, 0, z > 0 ? 0.12 : -0.12]} s={[0.62, 0.08, 0.02]} color="#d8dce8" line={1} /><Box p={[0, 0, z > 0 ? 0.12 : -0.12]} s={[0.08, 0.62, 0.02]} color="#d8dce8" line={1} /></group>))}
    {[-0.95, 0.95].map((z) => <Box key={z} p={[1.45, 0.88, z]} s={[1.1, 0.08, 0.34]} color={color} line={2} />)}
    {[-1.0, 1.0].map((z) => <Box key={z} p={[0, 0.42, z]} s={[2.0, 0.06, 0.28]} color="#2b2b33" line={2} />)}
    {flags ? [-0.6, 0.6].map((z) => <group key={z}><Cyl p={[2.1, 1.55, z]} rt={0.02} h={0.6} color="#d8dce8" line={1} /><Box p={[1.95, 1.75, z]} s={[0.3, 0.1, 0.02]} color="#111" line={1} /><Box p={[1.95, 1.65, z]} s={[0.3, 0.1, 0.02]} color="#ffd23a" line={1} /></group>) : null}
  </group>
);

export const Bomb: React.FC<{ p: V3; spin?: number }> = ({ p, spin = 0 }) => (
  <group position={p} rotation={[spin, spin * 0.6, 0]}><Ball p={[0, 0, 0]} r={0.16} color="#2b2b33" ink={0.03} /><Cyl p={[0, 0.17, 0]} rt={0.05} h={0.08} color="#8a8a9a" line={1} /><Ball p={[0, 0.26, 0]} r={0.04} color="#ffb020" ink={0} /></group>
);
/* explosion with no harm shown: flash + rising smoke balls, k = 0..1 */
export const Puff: React.FC<{ p: V3; k: number }> = ({ p, k }) => k <= 0 || k >= 1 ? null : (<group position={p}>
  <Glow p={[0, 0.6, 0]} r={3.2 * (1 - k * 0.6)} color="rgba(255,170,60,1)" o={0.9 * (1 - k) ** 2} />
  {Array.from({ length: 7 }, (_, i) => { const a = i * 0.9, r = 0.35 + k * 1.1, s = (0.35 + (i % 3) * 0.12) * Math.sin(Math.min(1, k * 1.4) * Math.PI) + 0.05; return <Ball key={i} p={[Math.cos(a) * r, 0.4 + k * 1.6 + (i % 2) * 0.4, Math.sin(a) * r * 0.6]} r={s} color={k < 0.18 ? "#ffb040" : i % 2 ? "#7a7a86" : "#9a9aa4"} ink={0.03} />; })}
</group>);

/* top-down map of the quay: river, Latin Bridge corner, route arrow; k = how far the arrow is drawn; plan 0 = old route (turn), 1 = new (straight to hospital) */
export const RouteMap: React.FC<{ p: V3; s: [number, number]; k: number; plan: number; cross?: number }> = ({ p, s, k, plan, cross = 0 }) => (
  <CanvasPlane p={p} s={s} px={[520, Math.round(520 * s[1] / s[0])]} frame="#5a3418" draw={(c, W, H) => {
    c.fillStyle = "#f4e6c4"; c.fillRect(0, 0, W, H);
    c.fillStyle = "#6aa8e0"; c.fillRect(0, H * 0.72, W, H * 0.1); c.fillStyle = "#1b4f8a"; c.font = "800 26px Inter, Arial"; c.textAlign = "left"; c.fillText("RIVER", 14, H * 0.795);
    c.fillStyle = "#c8b490"; c.fillRect(0, H * 0.6, W, H * 0.1); c.fillRect(W * 0.55, 0, W * 0.09, H * 0.6);
    c.fillStyle = "#e0182d"; c.fillRect(W * 0.86, H * 0.55, 54, 54); c.fillStyle = "#fff"; c.fillRect(W * 0.86 + 21, H * 0.55 + 8, 12, 38); c.fillRect(W * 0.86 + 8, H * 0.55 + 21, 38, 12);
    c.fillStyle = "#1a1a22"; c.font = "900 24px Inter, Arial"; c.textAlign = "center"; c.fillText("HOSPITAL", W * 0.86 + 27, H * 0.55 - 10);
    const L = (pts: [number, number][], kk: number, col: string) => { c.strokeStyle = col; c.lineWidth = 14; c.lineCap = "round"; c.beginPath(); let tot = 0; const seg: number[] = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); tot += d; }
      let left = tot * kk; c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length && left > 0; i++) { const u = Math.min(1, left / seg[i - 1]); c.lineTo(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u); left -= seg[i - 1]; } c.stroke(); };
    const y = H * 0.65, oldR: [number, number][] = [[20, y], [W * 0.595, y], [W * 0.595, H * 0.12]], newR: [number, number][] = [[20, y], [W * 0.84, y]];
    if (plan < 1) L(oldR, k, "#2f6bff"); else { L(oldR, 1, "rgba(47,107,255,.35)"); L(newR, k, "#2fd46a"); }
    if (cross > 0) { c.strokeStyle = "#e0182d"; c.lineWidth = 16; const cx = W * 0.595, cy = H * 0.32, r = 50 * cross; c.beginPath(); c.moveTo(cx - r, cy - r); c.lineTo(cx + r, cy + r); c.moveTo(cx + r, cy - r); c.lineTo(cx - r, cy + r); c.stroke(); }
  }} />
);

/* Schiller's deli shopfront (solid wall), awning, window with sausages, door */
export const Deli: React.FC<{ p: V3; w?: number }> = ({ p, w = 5 }) => (
  <group position={p} name="deli" userData={solidBox(w, 0.6, 4.5)}>
    <Box p={[0, 2.6, 0]} s={[w, 5.2, 0.6]} color="#d8b890" />
    <Box p={[-0.9, 1.6, 0.31]} s={[2.0, 1.5, 0.04]} color="#9fd4ff" line={3} />
    {[-1.5, -1.1, -0.7, -0.3].map((x, i) => <Cyl key={x} p={[x, 1.85 - (i % 2) * 0.1, 0.36]} rt={0.07} h={0.6} color="#a0402a" line={2} />)}
    <Box p={[-0.9, 1.0, 0.4]} s={[2.0, 0.08, 0.25]} color="#7a4a2a" line={2} /><Ball p={[-1.3, 1.12, 0.42]} r={0.12} color="#ffd24a" ink={0.02} /><Ball p={[-0.6, 1.12, 0.42]} r={0.12} color="#ffd24a" ink={0.02} />
    <Box p={[1.3, 1.15, 0.31]} s={[1.0, 2.3, 0.05]} color="#5a3418" line={3} /><Ball p={[0.95, 1.15, 0.36]} r={0.06} color="#ffd24a" ink={0.02} />
    {Array.from({ length: 8 }, (_, i) => <Box key={i} p={[-w / 2 + w / 16 + i * w / 8, 2.75, 0.62]} s={[w / 8, 0.12, 0.7]} rot={[0.35, 0, 0]} color={i % 2 ? "#f4f2ec" : "#c8202e"} line={2} />)}
    <Sign p={[0, 3.55, 0.33]} s={[2.4, 0.55]} text="DELI" bg="#1a3a2a" fg="#ffd24a" size={84} frame="#c8a040" />
    {[[-1.6, 4.4], [0, 4.4], [1.6, 4.4]].map(([x, yy]) => <Box key={x} p={[x, yy, 0.31]} s={[0.8, 0.9, 0.04]} color="#3a4a6a" line={3} />)}
  </group>
);

export const Pistol: React.FC<{ p: V3 }> = ({ p }) => (<group position={p}><Box p={[0.12, 0.02, 0]} s={[0.28, 0.09, 0.06]} color="#1a1a22" line={1} /><Box p={[0, -0.08, 0]} s={[0.08, 0.16, 0.06]} color="#3a2416" line={1} /></group>);

/* the archduke's plumed helmet (green feathers) */
export const PlumeHat: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s}><Cyl p={[0, 0.12, 0]} rt={0.22} rb={0.26} h={0.24} color="#3a4a6a" line={2} /><Cyl p={[0, 0.01, 0]} rt={0.32} h={0.03} color="#1a1a22" line={2} />
    {Array.from({ length: 6 }, (_, i) => <Ball key={i} p={[Math.cos(i) * 0.09, 0.32 + (i % 3) * 0.05, Math.sin(i) * 0.09]} r={0.11} s={[1, 1.5, 1]} color={i % 2 ? "#2fa84a" : "#1f8a3a"} ink={0.02} />)}</group>
);

export const Memo: React.FC<{ p: V3; rot?: V3; s?: number; text?: string }> = ({ p, rot = [0, 0, 0], s = 1, text = "MEMO" }) => (
  <group position={p} rotation={rot} scale={s}><Box p={[0, 0, 0]} s={[0.9, 0.6, 0.03]} color="#f4efe0" line={2} />
    <CanvasPlane p={[0, 0, 0.02]} s={[0.86, 0.56]} px={[260, 170]} draw={(c, W, H) => { c.fillStyle = "#f4efe0"; c.fillRect(0, 0, W, H); c.strokeStyle = "#8a6a4a"; c.lineWidth = 5; c.beginPath(); c.moveTo(0, 0); c.lineTo(W / 2, H * 0.55); c.lineTo(W, 0); c.stroke(); c.fillStyle = "#c8202e"; c.beginPath(); c.arc(W / 2, H * 0.55, 18, 0, 7); c.fill(); c.fillStyle = "#1a1a22"; c.font = "900 40px Inter, Arial"; c.textAlign = "center"; c.fillText(text, W / 2, H * 0.92); }} /></group>
);

export const Railing: React.FC<{ z: number; x0?: number; x1?: number }> = ({ z, x0 = -14, x1 = 14 }) => (<group>
  <Box p={[(x0 + x1) / 2, 1.0, z]} s={[x1 - x0, 0.1, 0.1]} color="#2b3350" line={2} />
  {Array.from({ length: Math.round((x1 - x0) / 1.2) + 1 }, (_, i) => <Box key={i} p={[x0 + i * 1.2, 0.5, z]} s={[0.08, 1.0, 0.08]} color="#2b3350" line={1} />)}
</group>);
export const Water: React.FC<{ z: number; t: number; d?: number }> = ({ z, t, d = 8 }) => (<group>
  <Box p={[0, -0.6, z - d / 2]} s={[40, 0.1, d]} color="#3a7ab8" line={0} />
  {Array.from({ length: 10 }, (_, i) => <Box key={i} p={[-12 + ((i * 3.1 + t * 0.6) % 24), -0.54, z - 1 - (i % 4) * 1.6]} s={[1.2, 0.02, 0.08]} color="#9fd4ff" line={0} />)}
</group>);
export { INK };
