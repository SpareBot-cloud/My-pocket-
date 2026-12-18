// Nick Alkemade (1944) props: Lancaster bomber with glass rear turret, toon flames/smoke, burning chute pack, harness, snowy pines with bending boughs, night sky.
import React from "react";
import * as THREE from "three";
import { Box, Cyl, Ball, INK } from "./toon";
import { V3, solidBox, solidRound, clamp } from "./kit";
import { Glow } from "./props";

const R = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const OLIVE = "#3c4a2c", DARK = "#16181e";

/* stylised toon flame (no realism, no gore): stacked flickering teardrops + glow. lean>0 bends the tip toward -x (airflow) */
export const Flame: React.FC<{ p: V3; t: number; k?: number; s?: number; seed?: number; lean?: number; glow?: number }> = ({ p, t, k = 1, s = 1, seed = 0, lean = 0, glow = 0.4 }) => k <= 0.02 ? null : (
  <group position={p} rotation={[0, 0, lean]} scale={s * k}>
    <Ball p={[0, 0.35, 0]} r={0.26} s={[1, 1.7 + 0.25 * Math.sin(t * 17 + seed), 1]} color="#ff4a1a" ink={0.04} />
    <Ball p={[0.03, 0.4, 0.08]} r={0.17} s={[1, 1.8 + 0.3 * Math.sin(t * 23 + seed * 2), 1]} color="#ffa02a" ink={0} />
    <Ball p={[0.02, 0.36, 0.16]} r={0.09} s={[1, 1.9, 1]} color="#fff07a" ink={0} />
    <Ball p={[-0.1 + 0.06 * Math.sin(t * 11 + seed), 0.9 + 0.12 * Math.sin(t * 9 + seed), 0]} r={0.08} s={[1, 1.5, 1]} color="#ff7a22" ink={0.02} />
    {glow > 0 ? <Glow p={[0, 0.45, 0.2]} r={1.3} color="rgba(255,120,40,1)" o={glow} /> : null}
  </group>
);
/* rising smoke puffs (dir = travel per cycle) */
export const Smoke: React.FC<{ p: V3; t: number; n?: number; dir?: V3; s?: number; color?: string; rate?: number }> = ({ p, t, n = 6, dir = [0, 2, 0], s = 1, color = "#3a3a44", rate = 0.6 }) => (<group position={p}>
  {Array.from({ length: n }, (_, i) => { const u = (t * rate + i / n) % 1; return <Ball key={i} p={[dir[0] * u + (R(i) - 0.5) * 0.3 * s, dir[1] * u, dir[2] * u + (R(i + 9) - 0.5) * 0.3 * s]} r={(0.12 + 0.4 * u) * s * (1 - u * u * 0.5)} color={color} ink={0.03} />; })}
</group>);
/* see-through glass dome with an ink frame ring */
export const Glass: React.FC<{ p: V3; r: number; tint?: string; ring?: boolean }> = ({ p, r, tint = "#bfe4ff", ring = true }) => (<group position={p}>
  <mesh><sphereGeometry args={[r, 28, 20]} /><meshBasicMaterial color={tint} transparent opacity={0.2} depthWrite={false} /></mesh>
  <mesh rotation={[0, 0, 0]}><torusGeometry args={[r, r * 0.035, 8, 40]} /><meshBasicMaterial color={INK} /></mesh>
  {ring ? <mesh rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[r, r * 0.03, 8, 40]} /><meshBasicMaterial color="#2a2e36" /></mesh> : null}
</group>);
/* Avro Lancaster (simplified, generic): nose +x, length ~7.6 at s=1. turretYaw swings the rear turret; fire 0..1 lights engine + fuselage */
export const Lancaster: React.FC<{ p: V3; t: number; rot?: V3; s?: number; fire?: number; turretYaw?: number; children?: React.ReactNode }> = ({ p, t, rot, s = 1, fire = 0, turretYaw = 0, children }) => (
  <group position={p} rotation={rot} scale={s}>
    <Cyl p={[0, 0, 0]} rt={0.42} h={7.0} rot={[0, 0, Math.PI / 2]} color={OLIVE} line={3} />
    <Box p={[0, -0.24, 0]} s={[6.8, 0.36, 0.72]} color={DARK} line={2} />
    <Ball p={[3.5, 0, 0]} r={0.42} s={[1.3, 1, 1]} color={OLIVE} ink={0.03} />
    <Ball p={[4.0, -0.05, 0]} r={0.24} s={[1.2, 1, 1]} color="#9ec4e0" ink={0.03} />
    <Ball p={[2.7, 0.42, 0]} r={0.26} s={[1.7, 0.8, 0.9]} color="#9ec4e0" ink={0.03} />
    <Ball p={[-1.1, 0.46, 0]} r={0.2} color="#9ec4e0" ink={0.03} />
    <Box p={[0.8, 0.05, 0]} s={[1.5, 0.1, 11]} color={OLIVE} line={3} />
    {[-3.3, -1.6, 1.6, 3.3].map((z) => <group key={z}>
      <Cyl p={[1.3, 0, z]} rt={0.2} rb={0.16} h={1.4} rot={[0, 0, Math.PI / 2]} color="#2e3622" line={2} />
      <Box p={[2.04, 0, z]} s={[0.04, 1.1, 0.1]} rot={[t * 37 + z, 0, 0]} color={INK} line={0} />
    </group>)}
    <Box p={[-3.2, 0.15, 0]} s={[0.8, 0.08, 3.2]} color={OLIVE} line={3} />
    {[-1.6, 1.6].map((z) => <Box key={z} p={[-3.35, 0.6, z]} s={[0.8, 1.25, 0.07]} color={OLIVE} line={3} />)}
    <group position={[-3.7, 0.02, 0]} rotation={[0, turretYaw, 0]}>
      <Glass p={[-0.12, 0, 0]} r={0.34} />
      {[-0.07, 0.07].map((z) => <Cyl key={z} p={[-0.6, 0.0, z]} rt={0.02} h={0.7} rot={[0, 0, Math.PI / 2]} color={INK} line={0} />)}
    </group>
    {fire > 0 ? <>
      <Flame p={[1.0, 0.12, 1.6]} t={t} k={fire} s={0.9} lean={1.2} seed={1} />
      <Flame p={[-0.6, 0.35, 0]} t={t} k={clamp(fire * 1.4 - 0.3)} s={0.8} lean={1.25} seed={3} />
      <Flame p={[-1.9, 0.3, 0.1]} t={t} k={clamp(fire * 1.8 - 0.7)} s={0.7} lean={1.3} seed={5} />
      <Smoke p={[0.3, 0.3, 1.6]} t={t} dir={[-6, 0.8, 0]} s={0.45 * fire} n={8} rate={1.4} color="#4a4a58" />
    </> : null}
    {children}
  </group>
);
/* parachute pack (clip-on chest pack): canvas body, straps, D-ring. burnt 0..1 chars it */
export const ChutePack: React.FC<{ p: V3; s?: number; rot?: V3; burnt?: number }> = ({ p, s = 1, rot, burnt = 0 }) => {
  const c = new THREE.Color("#c9b487").lerp(new THREE.Color("#2a2420"), burnt).getStyle();
  return (<group position={p} rotation={rot} scale={s}>
    <Box p={[0, 0, 0]} s={[0.62, 0.44, 0.24]} color={c} line={3} />
    <Box p={[0, 0, 0.125]} s={[0.66, 0.06, 0.02]} color="#5a4a30" line={1} /><Box p={[0, 0, 0.125]} s={[0.06, 0.48, 0.02]} color="#5a4a30" line={1} />
    <mesh position={[0.22, 0.12, 0.14]}><torusGeometry args={[0.07, 0.015, 6, 16]} /><meshBasicMaterial color="#c8ccd4" /></mesh>
  </group>);
};
/* harness: two shoulder straps, a belt and a quick-release buckle; burnt edges */
export const Harness: React.FC<{ p: V3; s?: number; rot?: V3 }> = ({ p, s = 1, rot }) => (<group position={p} rotation={rot} scale={s}>
  <Box p={[-0.14, 0, 0]} s={[0.07, 0.9, 0.02]} rot={[0, 0, 0.18]} color="#6a5a3a" line={2} />
  <Box p={[0.14, 0, 0]} s={[0.07, 0.9, 0.02]} rot={[0, 0, -0.18]} color="#6a5a3a" line={2} />
  <Box p={[0, -0.18, 0]} s={[0.62, 0.07, 0.02]} color="#6a5a3a" line={2} />
  <Cyl p={[0, -0.1, 0.02]} rt={0.09} h={0.03} rot={[Math.PI / 2, 0, 0]} color="#c8ccd4" line={2} />
  {[[-0.22, 0.42], [0.25, 0.4], [0.3, -0.2]].map(([x, y], i) => <Ball key={i} p={[x, y, 0.01]} r={0.04} color="#1a1612" ink={0} />)}
</group>);
/* night sky backdrop (gradient + stars) on a big plane, with moon */
export const NightSky: React.FC<{ p: V3; s: [number, number]; t: number; top?: string; bottom?: string }> = ({ p, s, t, top = "#060a1e", bottom = "#24365e" }) => (
  <mesh position={p}><planeGeometry args={s} /><meshBasicMaterial map={React.useMemo(() => {
    const cv = document.createElement("canvas"); cv.width = 512; cv.height = 512; const c = cv.getContext("2d")!; const g = c.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, top); g.addColorStop(1, bottom); c.fillStyle = g; c.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 220; i++) { c.fillStyle = `rgba(255,255,240,${0.3 + R(i) * 0.7})`; c.beginPath(); c.arc(R(i + 1) * 512, R(i + 2) * 430, 0.6 + R(i + 3) * 1.6, 0, 7); c.fill(); }
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; return tx; }, [top, bottom])} /></mesh>
);
export const Moon: React.FC<{ p: V3; r?: number }> = ({ p, r = 1.2 }) => (<group position={p}><Ball p={[0, 0, 0]} r={r} color="#fff6d8" ink={0} /><Ball p={[r * 0.3, r * 0.2, r * 0.6]} r={r * 0.2} color="#e8dcb8" ink={0} /><Glow p={[0, 0, -0.1]} r={r * 3.4} color="rgba(220,230,255,1)" o={0.35} /></group>);
/* puffy cloud cluster */
export const Puff: React.FC<{ p: V3; s?: number; color?: string; seed?: number }> = ({ p, s = 1, color = "#d6deef", seed = 0 }) => (<group position={p} scale={s}>
  {[0, 1, 2, 3, 4].map((i) => <Ball key={i} p={[(i - 2) * 0.55 + (R(seed + i) - 0.5) * 0.3, (R(seed + i + 7) - 0.3) * 0.35 - Math.abs(i - 2) * 0.12, (R(seed + i + 3) - 0.5) * 0.4]} r={0.45 + R(seed + i + 5) * 0.25 - Math.abs(i - 2) * 0.06} color={color} ink={0.04} />)}
</group>);
/* snowy pine: trunk is solid; tiers are soft boughs that dip by bend[i] (radians) when something crashes through */
export const SnowPine: React.FC<{ p: V3; s?: number; bend?: number[]; side?: number }> = ({ p, s = 1, bend = [], side = 1 }) => (
  <group position={p} scale={s} name="pine" userData={solidRound(0.22, 6)}>
    <Cyl p={[0, 0.7, 0]} rt={0.13} rb={0.2} h={1.4} color="#4a3020" line={2} />
    {[0, 1, 2, 3].map((i) => { const y = 1.4 + i * 0.95, b = bend[i] ?? 0; return (<group key={i} position={[0, y, 0]} rotation={[0, 0, -side * b]}>
      <Cyl p={[0, 0.7, 0]} rt={0.02} rb={1.35 - i * 0.28} h={1.5} color={i % 2 ? "#1f5a3a" : "#1a5034"} line={3} />
      <Cyl p={[0, 0.52, 0]} rt={0.02} rb={(1.35 - i * 0.28) * 0.72} h={0.95} color="#eef4ff" line={2} />
    </group>); })}
  </group>
);
/* snow field (top at y=0) with a soft mound ring around a landing hole */
export const SnowField: React.FC<{ w?: number; d?: number; color?: string }> = ({ w = 60, d = 60, color = "#e6eefc" }) => <Box p={[0, -0.6, -d / 2 + 8]} s={[w, 1.2, d]} color={color} line={0} />;
export const SnowRim: React.FC<{ p: V3; r?: number; k?: number }> = ({ p, r = 0.9, k = 1 }) => k <= 0 ? null : (<group position={p} scale={[1, k, 1]}>
  {Array.from({ length: 9 }, (_, i) => { const a = (i / 9) * Math.PI * 2; return <Ball key={i} p={[Math.cos(a) * r, 0.02, Math.sin(a) * r * 0.6]} r={0.28 + R(i) * 0.12} s={[1.3, 0.6, 1]} color="#f4f8ff" ink={0.03} />; })}
</group>);
/* interrogation desk: solid */
export const IronDesk: React.FC<{ p: V3; w?: number; d?: number }> = ({ p, w = 2.4, d = 1.1 }) => (
  <group position={p} name="desk" userData={solidBox(w, d, 1.0)}>
    <Box p={[0, 0.96, 0]} s={[w, 0.08, d]} color="#5a4a3a" line={3} />
    {[-1, 1].map((sx) => <Box key={sx} p={[sx * (w / 2 - 0.25), 0.46, 0]} s={[0.45, 0.92, d - 0.06]} color="#4a3c30" line={2} />)}
  </group>
);
