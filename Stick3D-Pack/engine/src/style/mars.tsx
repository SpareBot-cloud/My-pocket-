// Face on Mars kit (Viking 1976 / Mars Global Surveyor 1998 / pareidolia). First used in videos/FaceOnMars.tsx.
import React, { useMemo } from "react";
import * as THREE from "three";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, clamp, lerp, solidBox, solidRound } from "./kit";
import { Glow } from "./props";

const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/* Mars planet: canvas texture with dusty bands, dark maria, craters; `face` paints a tiny face-mesa dot near Cydonia */
export const MarsGlobe: React.FC<{ p: V3; r: number; rotY?: number; tilt?: number }> = ({ p, r, rotY = 0, tilt = 0.2 }) => {
  const tex = useMemo(() => {
    const c = document.createElement("canvas"); c.width = 1024; c.height = 512; const g = c.getContext("2d")!;
    const grd = g.createLinearGradient(0, 0, 0, 512); grd.addColorStop(0, "#e9a070"); grd.addColorStop(0.5, "#d0643a"); grd.addColorStop(1, "#e08a58"); g.fillStyle = grd; g.fillRect(0, 0, 1024, 512);
    for (let i = 0; i < 14; i++) { g.fillStyle = `rgba(110,40,20,${0.25 + rnd(i) * 0.25})`; g.beginPath(); g.ellipse(rnd(i + 1) * 1024, 140 + rnd(i + 2) * 240, 60 + rnd(i + 3) * 120, 20 + rnd(i + 4) * 40, rnd(i) * 3, 0, 7); g.fill(); }
    for (let i = 0; i < 70; i++) { const x = rnd(i + 50) * 1024, y = rnd(i + 90) * 512, rr = 4 + rnd(i + 7) * 16; g.strokeStyle = "rgba(90,30,15,.55)"; g.lineWidth = 3; g.beginPath(); g.arc(x, y, rr, 0, 7); g.stroke(); g.fillStyle = "rgba(255,200,160,.25)"; g.beginPath(); g.arc(x - rr * 0.25, y - rr * 0.25, rr * 0.6, 0, 7); g.fill(); }
    g.fillStyle = "#fbeee6"; g.fillRect(0, 0, 1024, 22); g.fillRect(0, 494, 1024, 18);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
  }, []);
  return (<group position={p} rotation={[tilt * 0.3, 0, tilt]}>
    <mesh rotation={[0, rotY, 0]}><sphereGeometry args={[r, 64, 40]} /><meshToonMaterial map={tex} /></mesh>
    <mesh><sphereGeometry args={[r * 1.015 + 0.06, 48, 32]} /><meshBasicMaterial color={INK} side={THREE.BackSide} /></mesh>
    <mesh><sphereGeometry args={[r * 1.06, 48, 32]} /><meshBasicMaterial color="#ffb080" transparent opacity={0.12} side={THREE.BackSide} depthWrite={false} /></mesh>
  </group>);
};

/* red desert floor with craters and rocks (outdoor: one flat box, no tile grid) */
export const MarsGround: React.FC<{ seed?: number; n?: number; spread?: number; color?: string }> = ({ seed = 1, n = 18, spread = 40, color = "#c8643a" }) => (<>
  <Box p={[0, -0.05, -40]} s={[400, 0.1, 300]} color={color} line={0} />
  {Array.from({ length: 9 }, (_, i) => { const x = (rnd(seed + i) - 0.5) * spread * 1.6, z = -6 - rnd(seed + i + 30) * spread, r = 0.8 + rnd(seed + i + 9) * 2.2; return <group key={"c" + i}><Cyl p={[x, 0.02, z]} rt={r + 0.35} h={0.06} color="#d8805a" line={0} /><Cyl p={[x, 0.04, z]} rt={r} h={0.06} color="#9a4020" line={0} /></group>; })}
  {Array.from({ length: n }, (_, i) => { const x = (rnd(seed + i + 60) - 0.5) * spread, z = -2 - rnd(seed + i + 80) * spread * 0.8, s = 0.25 + rnd(seed + i + 3) * 0.6; return <Ball key={"r" + i} p={[x, s * 0.25, z]} r={s} s={[1.4, 0.6, 1]} color={rnd(i) > 0.5 ? "#8a3a1e" : "#a8482a"} />; })}
</>);

/* The Cydonia mesa. shadow 0..1 = the 1976 low-sun shadows that make eyes/nose/mouth; ridges 0..1 = 1998 sharp worn rock detail.
   Long axis is z (head at -z). Solid-tagged so nobody walks through it. */
export const FaceMesa: React.FC<{ p: V3; s?: number; shadow: number; ridges: number; glowEyes?: number; glowNose?: number; glowMouth?: number }> = ({ p, s = 1, shadow, ridges, glowEyes = 0, glowNose = 0, glowMouth = 0 }) => {
  const top = 1.6;
  const dark = (k: number) => `rgba(40,12,6,${clamp(k) * 0.92})`;
  return (<group position={p} scale={s} name="mesa" userData={solidRound(4.2, top + 0.4)}>
    <Cyl p={[0, top / 2, 0]} rt={3.6} rb={4.6} h={top} color="#b8582e" line={3} />
    <Cyl p={[0, top + 0.04, 0]} rt={3.62} h={0.08} color="#cf6a3a" line={2} />
    {/* worn lumps that exist in both years; ridges sharpen them in 1998 */}
    {Array.from({ length: 11 }, (_, i) => { const a = i * 0.57, rr = 1.2 + rnd(i + 4) * 2.0; return <Ball key={i} p={[Math.cos(a) * rr, top + 0.1 + rnd(i) * 0.15, Math.sin(a) * rr * 1.1]} r={0.32 + rnd(i + 2) * 0.32} s={[1.3, 0.3 + ridges * 0.5, 1]} color={ridges > 0.5 ? "#a04a26" : "#c0603a"} ink={0.03} />; })}
    {ridges > 0 ? Array.from({ length: 7 }, (_, i) => <Box key={"g" + i} p={[-2.6 + i * 0.85, top + 0.12, (rnd(i + 20) - 0.5) * 3]} s={[0.55, 0.1 * ridges, 1.2 + rnd(i) * 1.2]} rot={[0, rnd(i + 3) - 0.5, 0]} color="#9a4422" line={1} />) : null}
    {/* 1976 shadows: flat decals lying on the top */}
    {shadow > 0.01 ? <CanvasPlane p={[0, top + 0.47, 0]} rot={[-Math.PI / 2, 0, 0]} s={[6.6, 7.6]} px={[330, 380]} draw={(c, W, H) => {
      c.clearRect(0, 0, W, H); c.fillStyle = dark(shadow);
      c.beginPath(); c.ellipse(W * 0.32, H * 0.34, W * 0.12, H * 0.07, 0.15, 0, 7); c.fill(); c.beginPath(); c.ellipse(W * 0.68, H * 0.34, W * 0.12, H * 0.07, -0.15, 0, 7); c.fill();
      c.beginPath(); c.moveTo(W * 0.5, H * 0.42); c.lineTo(W * 0.43, H * 0.6); c.lineTo(W * 0.56, H * 0.6); c.closePath(); c.fill();
      c.beginPath(); c.ellipse(W * 0.5, H * 0.74, W * 0.2, H * 0.045, 0, 0, 7); c.fill();
      c.fillStyle = `rgba(40,12,6,${shadow * 0.45})`; c.fillRect(0, 0, W * 0.07, H); }} /> : null}
    {glowEyes > 0 ? [-1, 1].map((x) => <Ring key={x} p={[x * 1.2, top + 0.55, -1.2]} r={0.95} k={glowEyes} />) : null}
    {glowNose > 0 ? <Ring p={[0, top + 0.55, 0.2]} r={0.75} k={glowNose} /> : null}
    {glowMouth > 0 ? <Ring p={[0, top + 0.55, 1.8]} r={1.4} k={glowMouth} sy={0.45} /> : null}
  </group>);
};
/* glowing highlight ring lying flat (draws on with k) */
export const Ring: React.FC<{ p: V3; r: number; k: number; sy?: number; color?: string }> = ({ p, r, k, sy = 1, color = "#ffe14a" }) => k <= 0 ? null : (
  <CanvasPlane p={p} rot={[-Math.PI / 2, 0, 0]} s={[r * 2.4, r * 2.4 * sy]} px={[240, Math.round(240 * sy)]} additive draw={(c, W, H) => {
    c.clearRect(0, 0, W, H); c.strokeStyle = color; c.lineWidth = 14; c.lineCap = "round"; c.beginPath(); c.ellipse(W / 2, H / 2, W * 0.4, H * 0.4, -Math.PI / 2, 0, Math.PI * 2 * clamp(k)); c.stroke(); }} />
);

/* the two photos (drawn, not real images). k1976 grain; 1998 sharp worn mesa */
export const drawPhoto1976 = (c: CanvasRenderingContext2D, W: number, H: number, reveal = 1) => {
  c.fillStyle = "#5a5a5a"; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 900; i++) { const v = 60 + rnd(i) * 90; c.fillStyle = `rgb(${v},${v},${v})`; c.fillRect(rnd(i + 3) * W, rnd(i + 7) * H, 3, 3); }
  for (let i = 0; i < 6; i++) { c.fillStyle = "rgba(160,160,160,.5)"; c.beginPath(); c.ellipse(rnd(i + 40) * W, rnd(i + 41) * H, 18 + rnd(i) * 30, 12 + rnd(i + 1) * 20, 0, 0, 7); c.fill(); }
  const cx = W * 0.5, cy = H * 0.5, R = Math.min(W, H) * 0.3;
  c.fillStyle = "#b8b8b8"; c.beginPath(); c.ellipse(cx, cy, R * 0.8, R, 0, 0, 7); c.fill();
  c.fillStyle = "#2a2a2a"; c.beginPath(); c.ellipse(cx - R * 0.82, cy, R * 0.22, R * 0.95, 0, 0, 7); c.fill(); // shadow side
  c.fillStyle = "#1c1c1c";
  c.beginPath(); c.ellipse(cx - R * 0.32, cy - R * 0.3, R * 0.18, R * 0.1, 0.1, 0, 7); c.fill(); c.beginPath(); c.ellipse(cx + R * 0.32, cy - R * 0.3, R * 0.18, R * 0.1, -0.1, 0, 7); c.fill();
  c.beginPath(); c.moveTo(cx, cy - R * 0.15); c.lineTo(cx - R * 0.1, cy + R * 0.2); c.lineTo(cx + R * 0.1, cy + R * 0.2); c.fill();
  c.beginPath(); c.ellipse(cx, cy + R * 0.5, R * 0.32, R * 0.07, 0, 0, 7); c.fill();
  // transmission line dropouts (black dots typical of Viking frames)
  c.fillStyle = "#000"; for (let i = 0; i < 9; i++) c.fillRect(rnd(i + 70) * W, rnd(i + 71) * H, 6, 6);
  if (reveal < 1) { c.fillStyle = "#101418"; c.fillRect(0, H * reveal, W, H * (1 - reveal)); c.fillStyle = "#ffffff"; c.fillRect(0, H * reveal - 3, W, 3); }
};
export const drawPhoto1998 = (c: CanvasRenderingContext2D, W: number, H: number, reveal = 1) => {
  c.fillStyle = "#8a8070"; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 400; i++) { const v = 110 + rnd(i) * 50; c.fillStyle = `rgba(${v},${v - 6},${v - 16},.6)`; c.fillRect(rnd(i + 5) * W, rnd(i + 9) * H, 2, 2); }
  const cx = W * 0.5, cy = H * 0.5, R = Math.min(W, H) * 0.3;
  c.fillStyle = "#a89a84"; c.beginPath(); c.ellipse(cx, cy, R * 0.85, R, 0, 0, 7); c.fill();
  c.strokeStyle = "#5a5040"; c.lineWidth = 3; for (let i = 0; i < 14; i++) { c.beginPath(); const x = cx - R * 0.7 + rnd(i) * R * 1.4, y = cy - R * 0.8 + rnd(i + 2) * R * 1.6; c.moveTo(x, y); c.lineTo(x + (rnd(i + 4) - 0.5) * R * 0.6, y + rnd(i + 6) * R * 0.4); c.stroke(); }
  for (let i = 0; i < 10; i++) { c.fillStyle = "rgba(70,60,48,.5)"; c.beginPath(); c.ellipse(cx + (rnd(i + 30) - 0.5) * R * 1.3, cy + (rnd(i + 31) - 0.5) * R * 1.6, 6 + rnd(i) * 14, 4 + rnd(i) * 8, rnd(i) * 3, 0, 7); c.fill(); }
  c.fillStyle = "rgba(60,50,40,.35)"; c.beginPath(); c.ellipse(cx + R * 0.7, cy + R * 0.1, R * 0.2, R * 0.9, 0, 0, 7); c.fill();
  if (reveal < 1) { c.fillStyle = "#101418"; c.fillRect(0, H * reveal, W, H * (1 - reveal)); c.fillStyle = "#7ad8ff"; c.fillRect(0, H * reveal - 3, W, 3); }
};

/* Viking orbiter (1976): octagonal bus, 4 solar paddles in a cross, dish, camera platform */
export const Viking: React.FC<{ p: V3; rot?: V3; s?: number; t?: number; cam?: number }> = ({ p, rot, s = 1, t = 0, cam = 0 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Cyl p={[0, 0, 0]} rt={0.9} h={0.7} color="#d8d0b8" />
    <Cyl p={[0, 0.38, 0]} rt={0.92} h={0.06} color="#c8a040" line={2} />
    {[0, 1, 2, 3].map((i) => <group key={i} rotation={[0, i * Math.PI / 2 + 0.785, 0]}><Box p={[0, 0, 2.0]} s={[0.9, 0.06, 2.4]} color="#1d3a8a" /><Box p={[0, 0.05, 2.0]} s={[0.04, 0.04, 2.4]} color="#c8ccd8" line={0} /></group>)}
    <group position={[0, 0.9, 0]} rotation={[0.3, 0, 0]}><Cyl p={[0, 0.3, 0]} rt={0.7} rb={0.12} h={0.3} color="#f4f0e6" /><Cyl p={[0, -0.1, 0]} rt={0.04} h={0.5} color="#9aa0b8" line={1} /></group>
    <group position={[0, -0.6, 0.3]}><Box p={[0, 0, 0]} s={[0.5, 0.4, 0.5]} color="#2b3350" line={2} /><Cyl p={[0, -0.25, 0]} rt={0.14} h={0.2} color="#111" line={1} />
      {cam > 0 ? <Glow p={[0, -0.4, 0]} r={0.6} color="rgba(255,255,255,1)" o={cam} /> : null}</group>
    <Cyl p={[0, -0.5, -0.4]} rt={0.25} rb={0.35} h={0.4} color="#9a9a9a" line={2} />
  </group>
);
/* Mars Global Surveyor (1998): gold-foil box, two solar wings with flaps, dish on a boom */
export const Surveyor: React.FC<{ p: V3; rot?: V3; s?: number; cam?: number }> = ({ p, rot, s = 1, cam = 0 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Box p={[0, 0, 0]} s={[1.0, 1.4, 1.0]} color="#e0b040" />
    {[0, 1, 2].map((i) => <Box key={i} p={[0, -0.5 + i * 0.5, 0.51]} s={[1.0, 0.02, 0.02]} color="#a07820" line={0} />)}
    {[-1, 1].map((sd) => <group key={sd}><Box p={[sd * 0.9, 0.2, 0]} s={[0.8, 0.06, 0.06]} color="#9aa0b8" line={1} /><Box p={[sd * 2.3, 0.2, 0]} s={[2.0, 0.06, 1.3]} color="#2a4ab8" /><Box p={[sd * 2.3, 0.26, 0]} s={[2.0, 0.02, 0.04]} color="#c8ccd8" line={0} /><Box p={[sd * 3.5, 0.2, 0]} s={[0.4, 0.05, 1.3]} color="#c8ccd8" line={2} /></group>)}
    <Cyl p={[0, 1.4, -0.3]} rt={0.04} h={1.4} color="#9aa0b8" line={1} rot={[0.5, 0, 0]} />
    <group position={[0, 2.0, -0.7]} rotation={[-0.6, 0, 0]}><Cyl p={[0, 0, 0]} rt={0.75} rb={0.1} h={0.25} color="#f4f0e6" /></group>
    <group position={[0, -0.85, 0.2]}><Cyl p={[0, 0, 0]} rt={0.22} h={0.5} color="#2b3350" line={2} /><Cyl p={[0, -0.28, 0]} rt={0.16} h={0.06} color="#7ad8ff" line={1} />
      {cam > 0 ? <Glow p={[0, -0.4, 0]} r={0.7} color="rgba(200,240,255,1)" o={cam} /> : null}</group>
  </group>
);
/* scanning camera beam (cone of light down to the ground) */
export const ScanBeam: React.FC<{ p: V3; h: number; r: number; o: number; color?: string }> = ({ p, h, r, o, color = "#9ae8ff" }) => o <= 0 ? null : (
  <mesh position={[p[0], p[1] - h / 2, p[2]]}><coneGeometry args={[r, h, 24, 1, true]} /><meshBasicMaterial color={color} transparent opacity={o * 0.22} side={THREE.DoubleSide} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
);

/* light table (solid): glowing top with a photo drawn on it */
export const LightTable: React.FC<{ p: V3; w?: number; d?: number; draw?: (c: CanvasRenderingContext2D, W: number, H: number) => void; glow?: number }> = ({ p, w = 2.8, d = 1.6, draw, glow = 1 }) => (
  <group position={p} name="light table" userData={solidBox(w, d, 1.12)}>
    <Box p={[0, 0.98, 0]} s={[w, 0.16, d]} color="#3a3a46" />
    <Box p={[0, 0.5, 0]} s={[w - 0.3, 0.9, d - 0.3]} color="#5a6070" line={2} />
    <CanvasPlane p={[0, 1.075, 0]} rot={[-Math.PI / 2, 0, 0]} s={[w - 0.2, d - 0.2]} px={[Math.round((w - 0.2) * 160), Math.round((d - 0.2) * 160)]} draw={(c, W, H) => { c.fillStyle = `rgb(${lerp(80, 250, glow)},${lerp(80, 252, glow)},${lerp(90, 240, glow)})`; c.fillRect(0, 0, W, H); if (draw) { c.save(); c.translate(W * 0.2, H * 0.12); draw(c, W * 0.6, H * 0.76); c.restore(); } }} />
    <Glow p={[0, 1.4, 0]} r={1.6} color="rgba(255,255,230,1)" o={0.35 * glow} />
  </group>
);
/* 1970s strip printer: photo paper slides out of the slot (k 0..1) */
export const StripPrinter: React.FC<{ p: V3; k: number; draw: (c: CanvasRenderingContext2D, W: number, H: number) => void }> = ({ p, k, draw }) => (
  <group position={p} name="printer" userData={solidBox(1.6, 1.0, 1.4)}>
    <Box p={[0, 0.7, 0]} s={[1.6, 1.4, 1.0]} color="#d8d0b8" />
    <Box p={[0, 1.2, 0.51]} s={[1.2, 0.06, 0.04]} color={INK} line={0} />
    {[-0.5, -0.3, -0.1].map((x, i) => <Ball key={i} p={[x, 0.9, 0.52]} r={0.05} color={i === 0 ? "#2fd46a" : "#ffb02a"} ink={0.01} />)}
    <Box p={[0.45, 0.85, 0.51]} s={[0.4, 0.2, 0.04]} color="#2b3350" line={2} />
    {k > 0 ? <CanvasPlane p={[0, 1.2 + 0.55 * k, 0.53]} s={[1.1, 1.1 * k + 0.01]} px={[220, Math.max(2, Math.round(220 * k))]} draw={(c, W, H) => { c.save(); c.translate(0, H - 220); draw(c, W, 220); c.restore(); }} frame="#f4f0e6" /> : null}
  </group>
);
/* big wall monitor / projector screen */
export const WallScreen: React.FC<{ p: V3; s: [number, number]; draw: (c: CanvasRenderingContext2D, W: number, H: number) => void; frame?: string; rot?: V3 }> = ({ p, s, draw, frame = "#1b1f33", rot }) => (
  <CanvasPlane p={p} s={s} rot={rot} px={[Math.round(s[0] * 120), Math.round(s[1] * 120)]} frame={frame} draw={draw} />
);
/* newspaper: flying sheet with headline (one-sided, faces +z) */
export const Paper: React.FC<{ p: V3; rot?: V3; s?: number; head: string; sub?: string }> = ({ p, rot, s = 1, head, sub }) => (
  <CanvasPlane p={p} rot={rot} s={[1.3 * s, 1.7 * s]} px={[260, 340]} frame={INK} draw={(c, W, H) => {
    c.fillStyle = "#f4efe0"; c.fillRect(0, 0, W, H); c.fillStyle = "#111"; c.font = "900 26px Georgia, serif"; c.textAlign = "center"; c.fillText("THE DAILY STAR", W / 2, 32); c.fillRect(14, 42, W - 28, 3);
    c.font = "900 46px Inter, Arial"; head.split("\n").forEach((l, i) => c.fillText(l, W / 2, 96 + i * 48));
    c.save(); c.translate(40, 170); drawPhoto1976(c, W - 80, 110); c.restore();
    c.fillStyle = "#555"; for (let i = 0; i < 4; i++) c.fillRect(20, 296 + i * 10, W - 40, 4);
    if (sub) { c.font = "700 18px Inter, Arial"; c.fillStyle = "#111"; c.fillText(sub, W / 2, 292); } }} />
);
export const PaperStack: React.FC<{ p: V3; n?: number }> = ({ p, n = 8 }) => (
  <group position={p} name="paper stack" userData={solidBox(1.4, 1.0, n * 0.08 + 0.1)}>{Array.from({ length: n }, (_, i) => <Box key={i} p={[Math.sin(i) * 0.04, 0.04 + i * 0.08, Math.cos(i * 2) * 0.04]} s={[1.3, 0.07, 0.95]} color={i % 2 ? "#f4efe0" : "#e8e2d0"} line={1} />)}<Box p={[0, n * 0.04, 0]} s={[0.06, n * 0.08 + 0.02, 1.0]} color="#c84a2a" line={0} /></group>
);
/* 1970s TV on legs (solid) with a canvas screen */
export const TV: React.FC<{ p: V3; rotY?: number; draw: (c: CanvasRenderingContext2D, W: number, H: number) => void }> = ({ p, rotY = 0, draw }) => (
  <group position={p} rotation={[0, rotY, 0]} name="tv" userData={solidBox(1.9, 1.1, 2.0)}>
    {[-0.7, 0.7].map((x) => [-0.35, 0.35].map((z) => <Box key={x + "" + z} p={[x, 0.3, z]} s={[0.08, 0.6, 0.08]} color="#4a2a14" line={1} />))}
    <Box p={[0, 1.25, 0]} s={[1.9, 1.3, 1.1]} color="#7a4a24" />
    <CanvasPlane p={[-0.2, 1.27, 0.56]} s={[1.2, 0.95]} px={[300, 238]} frame="#2a1a0e" draw={draw} />
    <Box p={[0.72, 1.4, 0.56]} s={[0.3, 0.8, 0.02]} color="#b89a6a" line={1} />
    {[1.55, 1.25].map((y) => <Cyl key={y} p={[0.72, y, 0.58]} rt={0.07} h={0.06} rot={[Math.PI / 2, 0, 0]} color="#2a1a0e" line={1} />)}
    <Cyl p={[-0.3, 2.05, 0]} rt={0.02} h={0.9} rot={[0, 0, 0.5]} color="#9aa0b8" line={1} /><Cyl p={[0.3, 2.05, 0]} rt={0.02} h={0.9} rot={[0, 0, -0.5]} color="#9aa0b8" line={1} />
  </group>
);
/* armchair (solid on its back + arms only; the sitter overlaps the seat by design, like CafeChair) */
export const Armchair: React.FC<{ p: V3; sy?: number; color?: string }> = ({ p, sy = 0.36, color = "#c0503a" }) => (
  <group position={p} name="armchair" userData={solidBox(1.3, 0.14, sy + 1.0, 0, -0.42)}>
    <Box p={[0, sy / 2, 0]} s={[1.3, sy, 1.0]} color={color} />
    <Box p={[0, sy + 0.5, -0.42]} s={[1.3, 1.0, 0.2]} color={color} />
    {[-0.58, 0.58].map((x) => <Box key={x} p={[x, sy + 0.18, 0]} s={[0.16, 0.36, 1.0]} color={color} line={3} />)}
  </group>
);
/* book standing on a table, cover faces +z */
export const Book: React.FC<{ p: V3; title: string; color?: string; rot?: V3; s?: number }> = ({ p, title, color = "#2a3a8a", rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}><Box p={[0, 0, 0]} s={[0.7, 0.95, 0.14]} color={color} line={2} />
    <CanvasPlane p={[0, 0, 0.075]} s={[0.62, 0.86]} px={[124, 172]} draw={(c, W, H) => { c.fillStyle = color; c.fillRect(0, 0, W, H); c.fillStyle = "#ffd24a"; c.textAlign = "center"; const ls = title.split("\n"); let fs = 22; c.font = `900 ${fs}px Inter, Arial`; while (fs > 9 && Math.max(...ls.map((l) => c.measureText(l).width)) > W - 14) { fs--; c.font = `900 ${fs}px Inter, Arial`; } ls.forEach((l, i) => c.fillText(l, W / 2, 34 + i * (fs + 4))); c.save(); c.translate(22, 92); drawPhoto1976(c, W - 44, 64); c.restore(); }} />
  </group>
);
/* wall power outlet that reads as a shocked face (two slots + round ground hole), faces +z */
export const Outlet: React.FC<{ p: V3; s?: number; eyes?: number }> = ({ p, s = 1, eyes = 0 }) => (
  <group position={p} scale={s}>
    <Box p={[0, 0, 0]} s={[0.7, 1.1, 0.06]} color="#f4f0e6" line={3} />
    {[0.22, -0.22].map((y) => <group key={y}><Box p={[0, y, 0.035]} s={[0.5, 0.4, 0.02]} color="#ece6d6" line={2} />
      <Box p={[-0.1, y + 0.06, 0.05]} s={[0.04, 0.12, 0.01]} color={INK} line={0} /><Box p={[0.1, y + 0.06, 0.05]} s={[0.04, 0.12, 0.01]} color={INK} line={0} />
      <Cyl p={[0, y - 0.09, 0.05]} rt={0.05} h={0.01} rot={[Math.PI / 2, 0, 0]} color={INK} line={0} /></group>)}
    {eyes > 0 ? <Glow p={[0, 0.22, 0.1]} r={0.45} color="rgba(255,225,74,1)" o={eyes * 0.6} /> : null}
  </group>
);
/* puffy cloud of balls; face 0..1 drifts the puffs into a face (two eye gaps, nose bump, smile) */
export const Cloud: React.FC<{ p: V3; s?: number; face: number; t: number }> = ({ p, s = 1, face, t }) => {
  const puffs: [number, number, number][] = [];
  for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; puffs.push([Math.cos(a) * 1.9, Math.sin(a) * 1.4, 0.75]); }
  const feat: [number, number, number, number, number][] = [[-0.7, 0.5, 0.32, -1.6, 0.2], [0.7, 0.5, 0.32, 1.8, -0.3], [0, -0.05, 0.36, 0.4, 1.6], [-0.6, -0.75, 0.3, -2.2, -1], [0, -0.92, 0.32, 0, -1.9], [0.6, -0.75, 0.3, 2.2, -1.2]];
  return (<group position={p} scale={s}>
    {puffs.map(([x, y, r], i) => <Ball key={i} p={[x + Math.sin(t * 0.4 + i) * 0.05, y, (i % 3) * 0.1]} r={r} color="#ffffff" ink={0} />)}
    <Ball p={[0, 0, -0.3]} r={1.75} s={[1.15, 0.85, 0.5]} color="#f2f6ff" ink={0} />
    {feat.map(([x, y, r, x0, y0], i) => <Ball key={"f" + i} p={[lerp(x0, x, face), lerp(y0, y, face), 0.6]} r={r} color={i < 2 ? "#b8c8e8" : "#dde6f8"} ink={0} />)}
  </group>);
};
/* telescope on a tripod (solid footprint) aimed by `aim` (radians up) */
export const Telescope: React.FC<{ p: V3; aim?: number; yaw?: number }> = ({ p, aim = 0.7, yaw = 0 }) => (
  <group position={p} rotation={[0, yaw, 0]} name="telescope" userData={solidRound(0.45, 1.5)}>
    {[0, 2.1, 4.2].map((a) => <Cyl key={a} p={[Math.sin(a) * 0.3, 0.7, Math.cos(a) * 0.3]} rt={0.03} h={1.45} rot={[Math.cos(a) * 0.25, 0, -Math.sin(a) * 0.25]} color="#2b3350" line={1} />)}
    <group position={[0, 1.45, 0]} rotation={[0, 0, aim]}><Cyl p={[0, 0.2, 0]} rt={0.16} rb={0.12} h={1.6} rot={[0, 0, 0]} color="#e8e4dc" /><Cyl p={[0, 1.02, 0]} rt={0.19} h={0.12} color="#2b3350" line={2} /><Cyl p={[0, -0.62, 0]} rt={0.05} h={0.12} color="#2b3350" line={1} /></group>
  </group>
);
/* hand-held protest placard (draw with FaceGroup + hand()) */
export const Placard: React.FC<{ p: V3; text: string; s?: number; rot?: V3 }> = ({ p, text, s = 1, rot }) => (
  <group position={p} scale={s} rotation={rot}><Box p={[0, -0.7, -0.02]} s={[0.06, 1.4, 0.04]} color="#8a5a2a" line={1} />
    <CanvasPlane p={[0, 0.25, 0]} s={[1.6, 0.9]} px={[320, 180]} frame={INK} draw={(c, W, H) => { c.fillStyle = "#fbf6e8"; c.fillRect(0, 0, W, H); c.fillStyle = "#d0202a"; c.font = "900 44px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; const ls = text.split("\n"); ls.forEach((l, i) => c.fillText(l, W / 2, H / 2 + (i - (ls.length - 1) / 2) * 48)); }} />
  </group>
);
/* chain-link gate section (solid) */
export const Fence: React.FC<{ p: V3; w: number; h?: number }> = ({ p, w, h = 2.6 }) => (
  <group position={p} name="fence" userData={solidBox(w, 0.2, h)}>
    {Array.from({ length: Math.round(w / 1.5) + 1 }, (_, i) => <Cyl key={i} p={[-w / 2 + i * 1.5, h / 2, 0]} rt={0.05} h={h} color="#9aa0b8" line={1} />)}
    <Box p={[0, h - 0.05, 0]} s={[w, 0.06, 0.06]} color="#9aa0b8" line={1} />
    <CanvasPlane p={[0, h / 2, 0]} s={[w, h - 0.1]} px={[Math.round(w * 60), Math.round(h * 60)]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.strokeStyle = "rgba(200,206,220,.75)"; c.lineWidth = 2; for (let x = -H; x < W + H; x += 14) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x + H, H); c.stroke(); c.beginPath(); c.moveTo(x + H, 0); c.lineTo(x, H); c.stroke(); } }} />
  </group>
);
