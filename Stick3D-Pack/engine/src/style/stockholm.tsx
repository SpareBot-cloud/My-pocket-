// Bank-siege props (first used in videos/Stockholm.tsx): round vault door, deposit-box wall, desk phone + receiver, held rifle (non-graphic),
// ceiling drill with sparks, tear-gas cloud, Swedish flag, heart, cork case board with red strings, witness stand.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, clamp, lerp, solidBox } from "./kit";
import { Glow } from "./props";
import { Extrude } from "./extra";

const R = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// Round vault door in a wall plane facing +z; hinge on the left edge, open 0..1 swings it toward +z (away from a viewer inside? use rotY sign)
export const VaultDoor: React.FC<{ p: V3; r?: number; open?: number; t?: number }> = ({ p, r = 1.8, open = 0, t = 0 }) => (
  <group position={p}>
    <Cyl p={[0, 0, -0.1]} rt={r + 0.35} h={0.3} color="#5a5e6a" rot={[Math.PI / 2, 0, 0]} />
    <Cyl p={[0, 0, 0.02]} rt={r + 0.02} h={0.06} color="#141820" line={0} rot={[Math.PI / 2, 0, 0]} />
    <group position={[-r, 0, 0.2]} rotation={[0, -open * 1.7, 0]}>
      <group position={[r, 0, 0]}>
        <Cyl p={[0, 0, 0]} rt={r} h={0.45} color="#a8acb8" rot={[Math.PI / 2, 0, 0]} />
        <Cyl p={[0, 0, 0.24]} rt={r * 0.78} h={0.06} color="#c8ccd6" line={2} rot={[Math.PI / 2, 0, 0]} />
        <group position={[0, 0, 0.36]} rotation={[0, 0, t]}>{[0, 1, 2].map((i) => <Box key={i} p={[0, 0, 0]} s={[r * 1.1, 0.1, 0.08]} rot={[0, 0, (i * Math.PI) / 3]} color="#e0b040" />)}<Cyl p={[0, 0, 0]} rt={0.18} h={0.14} color="#e0b040" rot={[Math.PI / 2, 0, 0]} /></group>
        {Array.from({ length: 8 }, (_, i) => <Ball key={i} p={[Math.cos(i * 0.785) * r * 0.9, Math.sin(i * 0.785) * r * 0.9, 0.24]} r={0.07} color="#6a6e7a" ink={0} />)}
      </group>
      <Box p={[0, 0.6, 0]} s={[0.25, 0.4, 0.5]} color="#6a6e7a" /><Box p={[0, -0.6, 0]} s={[0.25, 0.4, 0.5]} color="#6a6e7a" />
    </group>
  </group>
);

// grid of brass-handled deposit boxes on a wall facing +z
export const DepositWall: React.FC<{ p: V3; cols?: number; rows?: number; cell?: number }> = ({ p, cols = 8, rows = 5, cell = 0.7 }) => (
  <group position={p}>
    <Box p={[0, (rows * cell) / 2, -0.1]} s={[cols * cell + 0.2, rows * cell + 0.2, 0.2]} color="#6a6e7a" />
    {Array.from({ length: cols * rows }, (_, i) => { const x = (i % cols - (cols - 1) / 2) * cell, y = (Math.floor(i / cols) + 0.5) * cell; return <group key={i}><Box p={[x, y, 0.02]} s={[cell * 0.92, cell * 0.88, 0.06]} color={R(i) > 0.85 ? "#b8bcc8" : "#9aa0ae"} line={1} /><Ball p={[x, y, 0.07]} r={0.05} color="#e0b040" ink={0} /></group>; })}
  </group>
);

// desk phone; receiver drawn here only while on the cradle (lift < 0.5); when lifted, draw <Receiver/> glued to a hand
export const Receiver: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}><Box p={[0, 0, 0]} s={[0.12, 0.62, 0.12]} color="#c8202e" /><Ball p={[0, 0.32, 0.04]} r={0.11} color="#c8202e" /><Ball p={[0, -0.32, 0.04]} r={0.11} color="#c8202e" /></group>
);
export const Phone: React.FC<{ p: V3; lifted?: boolean; rotY?: number }> = ({ p, lifted, rotY = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Box p={[0, 0.12, 0]} s={[0.7, 0.24, 0.5]} color="#c8202e" /><Cyl p={[0, 0.25, 0.12]} rt={0.16} h={0.03} color="#f4efe6" line={1} rot={[0.4, 0, 0]} />
    {lifted ? null : <Receiver p={[0, 0.34, -0.08]} rot={[0, 0, Math.PI / 2]} />}
  </group>
);

// long gun held across the body (grey, stylised, never pointed at camera). Put inside FaceGroup at a hand position.
export const Rifle: React.FC<{ p: V3; ang?: number; s?: number }> = ({ p, ang = 0.25, s = 1 }) => (
  <group position={p} rotation={[0, 0, ang]} scale={s}>
    <Box p={[0.35, 0, 0]} s={[1.3, 0.1, 0.08]} color="#3a3e48" /><Box p={[-0.38, -0.08, 0]} s={[0.42, 0.22, 0.09]} color="#6a4a2e" /><Box p={[0.1, -0.16, 0]} s={[0.1, 0.24, 0.08]} color="#3a3e48" />
  </group>
);

// handheld drill pointing down (bit along -y); on = spinning + sparks
export const Drill: React.FC<{ p: V3; t: number; on?: number; s?: number }> = ({ p, t, on = 0, s = 1 }) => (
  <group position={p} scale={s}>
    <Box p={[0, 0.45, 0]} s={[0.36, 0.7, 0.36]} color="#f0b020" /><Box p={[0.3, 0.6, 0]} s={[0.4, 0.18, 0.2]} color="#2a2a2a" />
    <group rotation={[0, t * 40 * on, 0]}><Cyl p={[0, -0.15, 0]} rt={0.05} rb={0.02} h={0.6} color="#c8ccd6" line={1} /><Box p={[0, -0.15, 0]} s={[0.14, 0.5, 0.02]} color="#9aa0ae" line={0} /></group>
    {on > 0.2 ? Array.from({ length: 10 }, (_, i) => { const k = (t * 3 + R(i)) % 1, a = R(i + 9) * 6.28; return <Ball key={i} p={[Math.cos(a) * k * 0.9, -0.45 + k * 0.5 - k * k * 1.2, Math.sin(a) * k * 0.9]} r={0.035} color="#ffd24a" ink={0} />; }) : null}
    {on > 0.2 ? <Glow p={[0, -0.45, 0.1]} r={0.5} color="rgba(255,200,80,1)" o={0.5 * on} /> : null}
  </group>
);

// tear gas: soft pale-green puffs that grow from `p` and drift toward `to` over k 0..1 (non-toxic-looking cartoon cloud)
export const GasCloud: React.FC<{ p: V3; to: V3; k: number; t: number; n?: number; spread?: number }> = ({ p, to, k, t, n = 22, spread = 3 }) => k <= 0 ? null : (<>
  {Array.from({ length: n }, (_, i) => { const kk = clamp(k * 1.4 - (i / n) * 0.4), a = R(i) * 6.28; if (kk <= 0) return null;
    return <Ball key={i} p={[lerp(p[0], to[0], kk) + Math.cos(a + t * 0.4) * spread * kk * R(i + 3), lerp(p[1], to[1], kk) + Math.sin(t * 0.9 + i) * 0.15, lerp(p[2], to[2], kk) + Math.sin(a) * spread * 0.4 * kk]} r={0.35 + kk * (0.6 + R(i + 5) * 0.6)} color={i % 3 ? "#d8e6c8" : "#c4d6b0"} ink={0} />; })}
</>);

export const SwedenFlag: React.FC<{ p: V3; s?: number; t?: number; rot?: V3 }> = ({ p, s = 1, t = 0, rot }) => (
  <group position={p} rotation={rot}>
    <Cyl p={[-0.95 * s, -0.6 * s, 0]} rt={0.04 * s} h={2.6 * s} color="#e0c080" />
    <CanvasPlane p={[0, 0.3 * s, 0]} s={[1.8 * s, 1.1 * s]} px={[320, 200]} frame={INK} draw={(c, W, H) => {
      c.fillStyle = "#1b5fae"; c.fillRect(0, 0, W, H); c.fillStyle = "#ffcd00"; c.fillRect(W * 0.31, 0, W * 0.13, H); c.fillRect(0, H * 0.4, W, H * 0.2);
      c.fillStyle = `rgba(255,255,255,${0.08 + 0.06 * Math.sin(t * 3)})`; c.fillRect(W * 0.6, 0, W * 0.15, H);
    }} />
  </group>
);

const HEART: [number, number][] = Array.from({ length: 28 }, (_, i) => { const a = (i / 28) * Math.PI * 2; return [0.5 * Math.pow(Math.sin(a), 3), 0.4 * Math.cos(a) - 0.16 * Math.cos(2 * a) - 0.06 * Math.cos(3 * a) - 0.02 * Math.cos(4 * a)]; });
export const Heart: React.FC<{ p: V3; s?: number; color?: string; rot?: V3 }> = ({ p, s = 1, color = "#ff3a5a", rot }) => <Extrude pts={HEART} depth={0.18} color={color} p={p} s={s} rot={rot} line={3} />;

// cork case board facing +z with photo cards; strings 0..1 draws the red strings between them
export const CaseBoard: React.FC<{ p: V3; strings?: number; labels?: string[] }> = ({ p, strings = 0, labels = ["VAULT", "6 DAYS", "HOSTAGES", "CAPTORS", "PHONE CALL"] }) => {
  const pins: [number, number][] = [[-1.4, 0.7], [0.2, 0.9], [1.5, 0.5], [-0.8, -0.6], [0.9, -0.7]];
  return (<group position={p}>
    <Box p={[0, 0, -0.06]} s={[4.2, 2.8, 0.1]} color="#6a4a2e" />
    <CanvasPlane p={[0, 0, 0.01]} s={[4.0, 2.6]} px={[640, 416]} draw={(c, W, H) => {
      c.fillStyle = "#c8945a"; c.fillRect(0, 0, W, H); for (let i = 0; i < 300; i++) { c.fillStyle = `rgba(90,50,20,${0.15 + R(i) * 0.2})`; c.fillRect(R(i) * W, R(i + 7) * H, 3, 3); }
      c.strokeStyle = "#d0101e"; c.lineWidth = 5; const n = Math.floor(strings * 6);
      const px = pins.map(([x, y]) => [(x / 4 + 0.5) * W, (0.5 - y / 2.6) * H]); const order = [0, 1, 2, 4, 3, 0, 2];
      c.beginPath(); for (let i = 0; i <= n && i < order.length; i++) { const q = px[order[i]]; i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); } c.stroke();
    }} />
    {pins.map(([x, y], i) => <group key={i}><CanvasPlane p={[x, y, 0.04]} s={[0.95, 0.7]} rot={[0, 0, (R(i) - 0.5) * 0.2]} px={[190, 140]} frame="#ffffff" draw={(c, W, H) => { c.fillStyle = "#f4efe6"; c.fillRect(0, 0, W, H); c.fillStyle = "#2a2a3a"; c.beginPath(); c.arc(W / 2, H * 0.36, 26, 0, 7); c.fill(); c.fillRect(W / 2 - 28, H * 0.52, 56, 30); c.font = "900 24px Inter, Arial"; c.textAlign = "center"; c.fillText(labels[i] ?? "", W / 2, H * 0.9); }} /><Ball p={[x, y + 0.3, 0.1]} r={0.06} color="#d0101e" ink={0} /></group>)}
  </group>);
};

// wooden witness stand / dock (front panel faces +z), top at y = h
export const Stand: React.FC<{ p: V3; w?: number; h?: number; color?: string; label?: string }> = ({ p, w = 2, h = 1.3, color = "#7a4a26", label }) => (
  <group position={p} name="stand" userData={solidBox(w, 0.35, h)}>
    <Box p={[0, h / 2, 0]} s={[w, h, 0.12]} color={color} /><Box p={[0, h + 0.04, 0.05]} s={[w + 0.15, 0.1, 0.32]} color="#5a3418" />
    {[-1, 1].map((sd) => <Box key={sd} p={[sd * w / 2, h / 2, -0.45]} s={[0.12, h, 0.9]} color={color} />)}
    <Box p={[0, h * 0.5, 0.08]} s={[w * 0.8, h * 0.55, 0.04]} color="#8a5a32" line={1} />
    {label ? <CanvasPlane p={[0, h * 0.5, 0.12]} s={[w * 0.7, 0.3]} px={[300, 44]} draw={(c, W, H) => { c.fillStyle = "#e0b040"; c.font = "900 34px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(label, W / 2, H / 2); }} /> : null}
  </group>
);
