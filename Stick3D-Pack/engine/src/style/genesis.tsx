// Space-recovery props (first used in videos/Genesis.tsx): helicopter with hook, sample-return capsule, g-switch (open frame), mesa, sagebrush, ghost parafoil, dial.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, clamp } from "./kit";
import { Glow } from "./props";
import { Arrow3D } from "./extra";

const R = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// Helicopter facing +x. Cockpit floor at local [1.6, 0.2, 0.9] (put a Person there with shadow={false}); dash hides the legs.
export const Heli: React.FC<{ p: V3; t: number; rotY?: number; s?: number; hook?: number; color?: string; children?: React.ReactNode }> = ({ p, t, rotY = 0, s = 1, hook = 3, color = "#e0602a", children }) => (
  <group position={p} rotation={[0, rotY, 0]} scale={s}>
    <Ball p={[0, 1.4, 0]} r={1.5} s={[1.6, 1, 1]} color={color} />
    <Box p={[-3.2, 1.6, 0]} s={[4.2, 0.4, 0.4]} color={color} />
    <Box p={[-5.2, 2.3, 0]} s={[0.5, 1.4, 0.12]} color={color} rot={[0, 0, -0.3]} />
    <group position={[-5.2, 2.4, 0.18]} rotation={[0, 0, t * 9]}><Box p={[0, 0, 0]} s={[1.5, 0.1, 0.04]} color={INK} line={0} /></group>
    <Cyl p={[0, 2.7, 0]} rt={0.15} h={0.6} color="#3a3a42" />
    <group position={[0, 3.0, 0]} rotation={[0, t * 5.3, 0]}><Box p={[0, 0, 0]} s={[9, 0.07, 0.36]} color="#2a2a32" line={1} /><Box p={[0, 0, 0]} s={[0.36, 0.07, 9]} color="#2a2a32" line={1} /></group>
    {[-0.9, 0.9].map((z) => <group key={z}><Box p={[0, -0.25, z]} s={[3.6, 0.12, 0.12]} color="#2a2a32" /><Cyl p={[0.8, 0.1, z]} rt={0.05} h={0.6} color="#2a2a32" /><Cyl p={[-0.8, 0.1, z]} rt={0.05} h={0.6} color="#2a2a32" /></group>)}
    <Box p={[1.3, 0.9, 1.5]} s={[1.6, 0.5, 0.9]} color={color} />
    <Box p={[1.5, 1.35, 2.05]} s={[1.3, 0.7, 0.14]} color="#2a2f3a" />
    <Box p={[1.5, 1.65, 2.13]} s={[0.9, 0.18, 0.04]} color="#5aff7a" line={0} />
    <Cyl p={[0.75, 2.0, 1.6]} rt={0.05} h={1.6} color="#2a2f3a" line={1} /><Cyl p={[2.25, 2.0, 1.6]} rt={0.05} h={1.6} color="#2a2f3a" line={1} />
    <Box p={[1.5, 2.8, 1.6]} s={[1.6, 0.1, 0.9]} color={color} line={2} />
    {children}
    <Cyl p={[-0.4, -hook / 2, 0]} rt={0.025} h={hook} color={INK} line={0} />
    <group position={[-0.4, -hook, 0]}><Box p={[0, 0, 0]} s={[1.6, 0.08, 0.08]} color="#ffc23a" line={1} />{[-0.7, 0.7].map((x) => <Box key={x} p={[x, 0.2, 0]} s={[0.08, 0.4, 0.08]} color="#ffc23a" line={1} />)}</group>
  </group>
);

// Blunt-cone sample return capsule, heat shield down. heat 0..1 glows the shield.
export const Capsule: React.FC<{ p: V3; rot?: V3; s?: number; heat?: number; open?: number }> = ({ p, rot, s = 1, heat = 0, open = 0 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Ball p={[0, 0, 0]} r={1} s={[1, 0.32, 1]} color={heat > 0.3 ? "#ff8a3a" : "#5a3a2a"} />
    <Cyl p={[0, 0.42, 0]} rt={0.42} rb={1.0} h={0.75} color="#e8e4dc" />
    <Cyl p={[0, 0.06, 0]} rt={1.02} h={0.12} color="#c8a040" line={2} />
    <group position={[0, 0.8 + open * 1.2, 0]}><Cyl p={[0, 0.08, 0]} rt={0.38} h={0.18} color="#b8b0a0" /><Cyl p={[0, 0.2, 0]} rt={0.18} h={0.08} color="#d0242e" line={1} /></group>
    {heat > 0.01 ? <><Glow p={[0, -0.3, 0.3]} r={1.8 + heat} color="rgba(255,150,50,1)" o={0.8 * heat} /><Glow p={[0, -0.5, 0.3]} r={1.0} color="rgba(255,245,200,1)" o={0.7 * heat} /></> : null}
  </group>
);

// Open-frame g-switch, h ~ 3*s. Contact at top when flip=false (arrow points to it). w 0..1 = weight travel toward local bottom (deceleration pushes it down).
export const GSwitch: React.FC<{ p: V3; s?: number; w?: number; flip?: boolean; on?: number; rot?: V3; arrow?: string }> = ({ p, s = 1, w = 0, flip = false, on = 0, rot = [0, 0, 0], arrow = "#2fd46a" }) => {
  const wy = flip ? 2.2 - w * 1.5 : 0.7 + w * 1.5; // weight centre height in local units (unflipped frame)
  const contactY = flip ? 0.25 : 2.75;
  const springTop = flip ? 2.9 : wy - 0.35, springBot = flip ? wy + 0.35 : 0.1;
  const n = 7, sl = (springTop - springBot) / n;
  return (
    <group position={p} rotation={rot} scale={s}>
      <Box p={[0, 0, 0]} s={[1.6, 0.2, 1.6]} color="#2a2f3a" />
      <Box p={[0, 3.0, 0]} s={[1.6, 0.2, 1.6]} color="#2a2f3a" />
      {[[-0.7, -0.7], [0.7, -0.7], [-0.7, 0.7], [0.7, 0.7]].map(([x, z], i) => <Cyl key={i} p={[x, 1.5, z]} rt={0.05} h={3} color="#9aa4b8" line={1} />)}
      <Cyl p={[0, 1.5, 0]} rt={0.05} h={2.8} color="#c8ccd8" line={1} />
      {Array.from({ length: n }, (_, i) => <Box key={i} p={[0, springBot + sl * (i + 0.5), 0]} s={[0.6, 0.05, 0.05]} rot={[0, 0, i % 2 ? 0.35 : -0.35]} color="#d8b040" line={1} />)}
      <Box p={[0, wy, 0]} s={[0.8, 0.5, 0.8]} color="#3a4a6a" />
      <Box p={[0, contactY, 0]} s={[1.0, 0.12, 0.5]} color="#d07a3a" line={2} />
      <Ball p={[0, contactY + (flip ? -0.25 : 0.25), 0.55]} r={0.14} color={on > 0.5 ? "#5aff7a" : "#3a3f4a"} />
      {on > 0.01 ? <Glow p={[0, contactY, 0.7]} r={1.2} color="rgba(120,255,140,1)" o={on * 0.7} /> : null}
      <group position={[1.25, 1.5, 0]} rotation={[0, 0, flip ? Math.PI : 0]} scale={0.32}><Arrow3D p={[0, 0, 0]} L={6} color={arrow} depth={0.4} /></group>
    </group>
  );
};

export const Mesa: React.FC<{ p: V3; w: number; h: number; color?: string }> = ({ p, w, h, color = "#b8582e" }) => (
  <group position={p}><Cyl p={[0, h / 2, 0]} rt={w * 0.42} rb={w * 0.55} h={h} color={color} /><Cyl p={[0, h + 0.05, 0]} rt={w * 0.44} h={0.12} color="#d2784a" line={1} /><Cyl p={[0, h * 0.35, 0]} rt={w * 0.5} rb={w * 0.53} h={0.1} color="#8a3a1e" line={0} /></group>
);
export const Sage: React.FC<{ p: V3; s?: number; seed?: number }> = ({ p, s = 1, seed = 1 }) => (
  <group position={p} scale={s}>{[0, 1, 2].map((i) => <Ball key={i} p={[(R(seed * 3 + i) - 0.5) * 0.6, 0.22 + R(seed + i) * 0.1, (R(seed * 7 + i) - 0.5) * 0.4]} r={0.26 + R(seed + i * 5) * 0.1} color={i % 2 ? "#8a9a6a" : "#7a8a5a"} />)}</group>
);
export const Rock: React.FC<{ p: V3; s?: number; seed?: number }> = ({ p, s = 1, seed = 1 }) => <Ball p={p} r={0.35 * s} s={[1.3, 0.7 + R(seed) * 0.3, 1]} color={R(seed + 2) > 0.5 ? "#9a6a4a" : "#8a5a3e"} />;

// dashed outline of the expected parafoil + capsule; k fades it in, x 0..1 slashes it with a red X
export const GhostFoil: React.FC<{ p: V3; s?: number; k: number; x?: number }> = ({ p, s = 1, k, x = 0 }) => k <= 0.01 ? null : (
  <CanvasPlane p={p} s={[4 * s, 4 * s]} px={[400, 400]} draw={(c, W, H) => {
    c.clearRect(0, 0, W, H); c.globalAlpha = k; c.setLineDash([14, 10]); c.lineWidth = 7; c.strokeStyle = "#ffffff";
    c.beginPath(); c.ellipse(W / 2, H * 0.28, W * 0.4, H * 0.12, 0, Math.PI, 0); c.lineTo(W * 0.9, H * 0.3); c.quadraticCurveTo(W / 2, H * 0.22, W * 0.1, H * 0.3); c.closePath(); c.stroke();
    for (const sx of [0.12, 0.35, 0.65, 0.88]) { c.beginPath(); c.moveTo(W * sx, H * 0.3); c.lineTo(W / 2, H * 0.74); c.stroke(); }
    c.beginPath(); c.moveTo(W * 0.38, H * 0.82); c.lineTo(W * 0.62, H * 0.82); c.lineTo(W * 0.56, H * 0.74); c.lineTo(W * 0.44, H * 0.74); c.closePath(); c.stroke();
    c.setLineDash([]);
    if (x > 0) { c.lineWidth = 26; c.strokeStyle = "#e0182d"; c.lineCap = "round"; const a = clamp(x * 2), b = clamp(x * 2 - 1);
      c.beginPath(); c.moveTo(W * 0.15, H * 0.15); c.lineTo(W * (0.15 + 0.7 * a), H * (0.15 + 0.7 * a)); c.stroke();
      if (b > 0) { c.beginPath(); c.moveTo(W * 0.85, H * 0.15); c.lineTo(W * (0.85 - 0.7 * b), H * (0.15 + 0.7 * b)); c.stroke(); } }
  }} />
);

// speed dial on a post: v 0..1 needle sweep, label underneath
export const Dial: React.FC<{ p: V3; v: number; max: number; label: string; s?: number }> = ({ p, v, max, label, s = 1 }) => (
  <group position={p} scale={s}>
    <Cyl p={[0, 1.0, -0.05]} rt={0.07} h={2.0} color="#3a3a42" />
    <CanvasPlane p={[0, 2.6, 0]} s={[2.4, 2.0]} px={[480, 400]} frame={INK} draw={(c, W, H) => {
      c.fillStyle = "#14182a"; c.fillRect(0, 0, W, H); const cx = W / 2, cy = H * 0.62, r = W * 0.38;
      c.lineWidth = 22; c.strokeStyle = "#2a3048"; c.beginPath(); c.arc(cx, cy, r, Math.PI, 0); c.stroke();
      c.strokeStyle = v > 0.8 ? "#ff3a3a" : "#ffc23a"; c.beginPath(); c.arc(cx, cy, r, Math.PI, Math.PI + Math.PI * v); c.stroke();
      const a = Math.PI + Math.PI * v; c.lineWidth = 9; c.strokeStyle = "#fff"; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(a) * r * 0.9, cy + Math.sin(a) * r * 0.9); c.stroke();
      c.fillStyle = "#fff"; c.font = "900 64px Inter, Arial"; c.textAlign = "center"; c.fillText(String(Math.round(v * max)) + (v >= 1 ? "+" : ""), cx, H * 0.86);
      c.font = "900 34px Inter, Arial"; c.fillStyle = "#ffc23a"; c.fillText(label, cx, H * 0.97);
    }} />
  </group>
);
