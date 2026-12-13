// Props for "The eagle killer" (Aetokthonos hydrillicola, Arkansas 1990s): cartoon bald eagle + coot sprites (yaw-only
// billboards, side view, flap/fold/legs/talons/mood), dead-tree perch snag (solid), rock cliff wall (solid), pine,
// lake water with hydrilla mats, fluorescence microscope, Erlenmeyer flask with glow, dropper bottle, spray boat, feather.
import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, solidBox, solidRound, lerp } from "./kit";
import { Glow } from "./props";

const R = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/* yaw-only sprite (canvas W x H px, world height h); p is the canvas point (ox, oy) in px */
export const Sprite: React.FC<{ p: V3; h: number; W?: number; H?: number; ox?: number; oy?: number; draw: (c: CanvasRenderingContext2D, W: number, H: number) => void }> = ({ p, h, W = 768, H = 512, ox, oy, draw }) => {
  const { camera } = useThree();
  const { cv, tex } = useMemo(() => { const cv = document.createElement("canvas"); cv.width = W; cv.height = H; const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; return { cv, tex }; }, []);
  const c = cv.getContext("2d")!; c.clearRect(0, 0, W, H); draw(c, W, H); tex.needsUpdate = true;
  const ref = React.useRef<THREE.Group>(null);
  React.useLayoutEffect(() => { if (ref.current) ref.current.rotation.y = Math.atan2(camera.position.x - p[0], camera.position.z - p[2]); });
  const u = h / H, dx = ((ox ?? W / 2) - W / 2) * u, dy = ((oy ?? H / 2) - H / 2) * u;
  return <group ref={ref} position={p}><mesh position={[-dx, dy, 0]}><planeGeometry args={[W * u, h]} /><meshBasicMaterial map={tex} transparent alphaTest={0.02} side={THREE.DoubleSide} /></mesh></group>;
};

const stroke = (c: CanvasRenderingContext2D, fill: string, lw = 7) => { c.fillStyle = fill; c.fill(); c.lineWidth = lw; c.strokeStyle = INK; c.lineJoin = "round"; c.stroke(); };
const starBurst = (c: CanvasRenderingContext2D, x: number, y: number, k: number, t: number) => {
  for (let i = 0; i < 3; i++) { const a = t * 0.18 + i * 2.1, sx = x + Math.cos(a) * 70, sy = y + Math.sin(a) * 22; c.save(); c.translate(sx, sy); c.scale(k, k); c.beginPath();
    for (let j = 0; j < 10; j++) { const r = j % 2 ? 7 : 17, b = j / 10 * Math.PI * 2 - Math.PI / 2; c.lineTo(Math.cos(b) * r, Math.sin(b) * r); } c.closePath(); stroke(c, "#ffd23a", 4); c.restore(); }
};

export type EagleO = { flap?: number /* -1 down .. 1 up */; fold?: number /* 1 = wings folded on back */; tilt?: number; legs?: number; talon?: number /* 1 open */; mood?: "calm" | "fierce" | "dazed" | "sleep" | "shock" | "weak"; flip?: boolean; stars?: number; t?: number; glow?: number; carry?: boolean };
/* bald eagle, side view facing +x on canvas (flip faces left). canvas 768x512, body centre at (384, 290) */
export const drawEagle = (c: CanvasRenderingContext2D, W: number, H: number, o: EagleO) => {
  const { flap = 0, fold = 0, tilt = 0, legs = 0.3, talon = 0, mood = "calm", flip, stars = 0, t = 0, glow = 0, carry } = o;
  c.save(); c.translate(W / 2, 290); if (flip) c.scale(-1, 1); c.rotate(tilt);
  if (glow > 0) { const g = c.createRadialGradient(80, -60, 10, 80, -60, 150); g.addColorStop(0, `rgba(190,90,255,${0.7 * glow})`); g.addColorStop(1, "rgba(190,90,255,0)"); c.fillStyle = g; c.fillRect(-100, -240, 360, 360); }
  const th = lerp(lerp(4.3, 2.0, (1 - flap) / 2), 3.32, fold), Lw = lerp(235, 150, fold), Ww = lerp(78, 52, fold);
  const wing = (dth: number, col: string, a: number) => { if (a <= 0.01) return; c.save(); c.globalAlpha = a; c.translate(-14, -28); c.rotate(th + dth);
    c.beginPath(); c.moveTo(0, 22); c.quadraticCurveTo(Lw * 0.5, Ww * 0.75, Lw, 6);
    for (let i = 0; i < 5; i++) { c.lineTo(Lw * (0.93 - i * 0.075), -10 - i * 7); c.lineTo(Lw * (0.9 - i * 0.075), -2 - i * 7); }
    c.lineTo(Lw * 0.45, -Ww * 0.55); c.quadraticCurveTo(Lw * 0.18, -Ww * 0.55, 0, -24); c.closePath(); stroke(c, col, 7);
    c.beginPath(); c.moveTo(6, 14); c.quadraticCurveTo(Lw * 0.4, Ww * 0.5, Lw * 0.62, 6); c.lineWidth = 4; c.strokeStyle = "rgba(255,255,255,.18)"; c.stroke(); c.restore(); };
  wing(fold > 0.5 ? 0.05 : -0.28, "#33200f", 1 - fold);
  // legs + talons
  if (legs > 0.02) { const L = 30 + legs * 62;
    for (const lx of [8, 34]) { c.beginPath(); c.moveTo(lx, 30); c.lineTo(lx + 6, 30 + L); c.lineWidth = 15; c.strokeStyle = INK; c.lineCap = "round"; c.stroke(); c.lineWidth = 9; c.strokeStyle = "#f2b81e"; c.stroke();
      const fx = lx + 6, fy = 30 + L; for (const a of [-0.9 - talon * 0.6, 0.1, 0.9 + talon * 0.6]) { c.beginPath(); c.moveTo(fx, fy); const ex = fx + Math.sin(a) * 26, ey = fy + Math.cos(a) * 18 * (1 - talon * 0.4); c.lineTo(ex, ey);
        c.lineWidth = 11; c.strokeStyle = INK; c.stroke(); c.lineWidth = 6; c.strokeStyle = "#f2b81e"; c.stroke(); c.beginPath(); c.arc(ex, ey + 3, 5, 0, 7); c.fillStyle = INK; c.fill(); } }
    c.beginPath(); c.ellipse(22, 34, 32, 26, 0, 0, 7); stroke(c, "#4a2e18", 6); }
  // tail (white fan)
  c.beginPath(); c.moveTo(-70, -10); c.lineTo(-168, -22); c.lineTo(-176, 2); c.lineTo(-168, 26); c.lineTo(-70, 22); c.closePath(); stroke(c, "#f6f4ee", 7);
  c.beginPath(); for (const y of [-6, 4, 14]) { c.moveTo(-150, y); c.lineTo(-100, y * 0.6); } c.lineWidth = 3; c.strokeStyle = "#c8c4ba"; c.stroke();
  // body
  c.beginPath(); c.ellipse(-4, 0, 100, 50, -0.12, 0, 7); stroke(c, "#4a2e18", 8);
  c.beginPath(); c.ellipse(20, 14, 60, 26, -0.1, 0, 7); c.fillStyle = "rgba(255,255,255,.08)"; c.fill();
  // near wing
  wing(0, "#5a3a1e", 1);
  // neck + head
  c.beginPath(); c.moveTo(50, -40); c.quadraticCurveTo(70, -88, 98, -92); c.lineTo(112, -40); c.quadraticCurveTo(90, -14, 60, -10); c.closePath(); stroke(c, "#f6f4ee", 7);
  c.beginPath(); c.arc(104, -92, 44, 0, 7); stroke(c, "#f6f4ee", 7);
  // beak (hooked)
  c.beginPath(); c.moveTo(132, -112); c.quadraticCurveTo(176, -112, 186, -84); c.quadraticCurveTo(188, -66, 176, -68); c.quadraticCurveTo(170, -84, 156, -78); c.lineTo(136, -74); c.closePath(); stroke(c, "#f6c21e", 6);
  // eye
  const ex = 118, ey = -100;
  if (mood === "sleep") { c.beginPath(); c.arc(ex, ey, 11, 0.1, Math.PI - 0.1); c.lineWidth = 5; c.strokeStyle = INK; c.stroke(); }
  else if (mood === "dazed") { c.beginPath(); for (let a = 0; a < 12; a += 0.4) c.lineTo(ex + Math.cos(a + t * 0.3) * a * 1.1, ey + Math.sin(a + t * 0.3) * a * 1.1); c.lineWidth = 4; c.strokeStyle = INK; c.stroke(); }
  else { const r = mood === "shock" ? 15 : 12; c.beginPath(); c.arc(ex, ey, r, 0, 7); stroke(c, "#fff8d8", 4); c.beginPath(); c.arc(ex + 3, ey + (mood === "weak" ? 3 : 0), mood === "shock" ? 4 : 6.5, 0, 7); c.fillStyle = INK; c.fill();
    if (mood === "weak") { c.beginPath(); c.moveTo(ex - 15, ey - 4); c.lineTo(ex + 15, ey - 6); c.lineWidth = 6; c.strokeStyle = INK; c.stroke(); } }
  if (mood === "fierce" || mood === "calm") { c.beginPath(); c.moveTo(ex - 18, ey - 18); c.lineTo(ex + 18, ey - (mood === "fierce" ? 8 : 14)); c.lineWidth = 7; c.strokeStyle = INK; c.lineCap = "round"; c.stroke(); }
  if (stars > 0) starBurst(c, 100, -160, stars, t);
  c.restore(); void carry;
};
export const Eagle: React.FC<{ p: V3; h?: number; o: EagleO }> = ({ p, h = 2.6, o }) => <Sprite p={p} h={h} oy={290} draw={(c, W, H) => drawEagle(c, W, H, o)} />;

export type CootO = { peck?: number; tilt?: number; dizzy?: number; flip?: boolean; full?: boolean; t?: number; glow?: number };
/* American coot: black, white beak + shield, red eye. Floats (only the part above the waterline) unless full. canvas 512x512, waterline at y=320 */
export const drawCoot = (c: CanvasRenderingContext2D, W: number, H: number, o: CootO) => {
  const { peck = 0, tilt = 0, dizzy = 0, flip, full, t = 0, glow = 0 } = o;
  c.save(); c.translate(W / 2, 320); if (flip) c.scale(-1, 1); c.rotate(tilt);
  if (!full) { c.beginPath(); c.rect(-260, -320, 520, 326); c.clip(); }
  if (glow > 0) { const g = c.createRadialGradient(0, -40, 10, 0, -40, 150); g.addColorStop(0, `rgba(190,90,255,${0.6 * glow})`); g.addColorStop(1, "rgba(190,90,255,0)"); c.fillStyle = g; c.fillRect(-200, -200, 400, 300); }
  if (full) for (const lx of [-10, 20]) { c.beginPath(); c.moveTo(lx, 30); c.lineTo(lx + 4, 100); c.lineWidth = 12; c.strokeStyle = INK; c.stroke(); c.lineWidth = 6; c.strokeStyle = "#9ab84a"; c.stroke(); }
  c.beginPath(); c.ellipse(0, -10, 96, 58, 0, 0, 7); stroke(c, "#23232a", 8);
  c.beginPath(); c.ellipse(-20, -30, 60, 26, -0.1, 0, 7); c.fillStyle = "#33333c"; c.fill();
  c.beginPath(); c.moveTo(-90, -20); c.lineTo(-118, -36); c.lineTo(-96, -2); c.closePath(); stroke(c, "#f4f4f0", 5);
  const hx = lerp(62, 104, peck), hy = lerp(-92, -14, peck);
  c.beginPath(); c.moveTo(40, -50); c.quadraticCurveTo(hx - 10, hy + 10, hx, hy + 20); c.lineWidth = 46; c.strokeStyle = INK; c.lineCap = "round"; c.stroke(); c.lineWidth = 32; c.strokeStyle = "#23232a"; c.stroke();
  c.beginPath(); c.arc(hx, hy, 32, 0, 7); stroke(c, "#23232a", 7);
  c.save(); c.translate(hx, hy); c.rotate(peck * 0.9);
  c.beginPath(); c.moveTo(22, -16); c.lineTo(62, 2); c.lineTo(24, 12); c.closePath(); stroke(c, "#f6f4ee", 5);
  c.beginPath(); c.ellipse(18, -22, 9, 13, 0.2, 0, 7); stroke(c, "#f6f4ee", 4);
  if (dizzy > 0.3) { c.beginPath(); for (let a = 0; a < 10; a += 0.4) c.lineTo(6 + Math.cos(a + t * 0.35) * a * 0.9, -6 + Math.sin(a + t * 0.35) * a * 0.9); c.lineWidth = 3.5; c.strokeStyle = "#ff4a3a"; c.stroke(); }
  else { c.beginPath(); c.arc(6, -6, 8, 0, 7); stroke(c, "#e0282a", 3); c.beginPath(); c.arc(8, -6, 3.5, 0, 7); c.fillStyle = INK; c.fill(); }
  c.restore();
  if (dizzy > 0) starBurst(c, hx, hy - 60, dizzy * 0.8, t);
  c.restore();
};
export const Coot: React.FC<{ p: V3; h?: number; o: CootO }> = ({ p, h = 1.2, o }) => <Sprite p={p} h={h} W={512} H={512} oy={320} draw={(c, W, H) => drawCoot(c, W, H, o)} />;

/* dead tree (snag) with a perch branch reaching to +x at height ph; solid trunk */
export const Snag: React.FC<{ p: V3; h?: number; ph?: number; reach?: number; flip?: boolean }> = ({ p, h = 5, ph = 3.4, reach = 1.4, flip }) => (
  <group position={p} scale={[flip ? -1 : 1, 1, 1]} name="snag" userData={solidRound(0.3, h)}>
    <Cyl p={[0, h / 2, 0]} rt={0.12} rb={0.3} h={h} color="#8a7a6a" line={3} />
    <Cyl p={[reach / 2, ph, 0]} rt={0.05} rb={0.09} h={reach * 1.05} rot={[0, 0, -Math.PI / 2 + 0.12]} color="#8a7a6a" line={3} />
    <Cyl p={[-0.5, h * 0.78, 0]} rt={0.04} rb={0.08} h={1.3} rot={[0, 0, 0.8]} color="#7a6a5a" line={2} />
    <Cyl p={[0.35, h * 0.9, 0.1]} rt={0.03} rb={0.06} h={0.9} rot={[0.2, 0, -0.6]} color="#7a6a5a" line={2} />
    <Cyl p={[-0.4, ph - 0.9, 0.05]} rt={0.03} rb={0.06} h={0.8} rot={[0, 0, 0.9]} color="#7a6a5a" line={2} />
  </group>
);
export const SNAG_PERCH = (p: V3, ph = 3.4, reach = 1.4, flip = false): V3 => [p[0] + (flip ? -1 : 1) * reach * 0.82, p[1] + ph + 0.08, p[2]];

/* rock cliff wall; its face is the plane x = p[0] - d/2 (faces -x), spans z */
export const Cliff: React.FC<{ p: V3; d?: number; w?: number; h?: number; seed?: number }> = ({ p, d = 2, w = 10, h = 7, seed = 3 }) => (
  <group position={p} name="rock cliff" userData={solidBox(d, w, h)}>
    <Box p={[0, h / 2, 0]} s={[d, h, w]} color="#7a6e64" line={4} />
    {Array.from({ length: 14 }, (_, i) => { const y = 0.4 + R(seed + i) * (h - 0.8), z = (R(seed * 3 + i) - 0.5) * (w - 1); return <Box key={i} p={[-d / 2 - 0.05, y, z]} s={[0.25, 0.5 + R(i + 9) * 1.2, 0.8 + R(i + 4) * 1.6]} rot={[R(i) * 0.4, 0, 0]} color={i % 3 ? "#8a7e72" : "#6a5e54"} line={2} />; })}
    {Array.from({ length: 5 }, (_, i) => <Box key={"s" + i} p={[-d / 2 - 0.02, 0.8 + i * 1.3, 0]} s={[0.06, 0.08, w * 0.9]} color="#5a5048" line={0} />)}
    <Box p={[0, h + 0.15, 0]} s={[d + 0.2, 0.3, w]} color="#4a7a3a" line={2} />
  </group>
);
export const Pine: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s} name="pine" userData={solidRound(0.25, 6)}>
    <Cyl p={[0, 0.6, 0]} rt={0.15} rb={0.2} h={1.2} color="#5a3a22" line={2} />
    {[0, 1, 2].map((i) => <Cyl key={i} p={[0, 1.6 + i * 1.1, 0]} rt={0.02} rb={1.3 - i * 0.32} h={1.8} color={i % 2 ? "#2a6a3a" : "#24603a"} line={3} />)}
  </group>
);
/* lake: flat water box with moving ripple strokes. surface at y */
export const Lake: React.FC<{ t: number; y?: number; w?: number; d?: number; z?: number; color?: string; dusk?: boolean }> = ({ t, y = 0.02, w = 80, d = 40, z = -22, color = "#2f78a8", dusk }) => (<group>
  <Box p={[0, y - 0.3, z]} s={[w, 0.6, d]} color={color} line={0} />
  {Array.from({ length: 34 }, (_, i) => { const zz = z + d / 2 - ((i * 3.7) % d), xx = -w / 2 + ((i * 13.3 + t * (0.5 + (i % 3) * 0.2)) % w); return <Box key={i} p={[xx, y + 0.01, zz]} s={[1.4 + (i % 4) * 0.6, 0.02, 0.09]} color={dusk ? "#f4b880" : "#a8dcff"} line={0} />; })}
</group>);
/* hydrilla mat floating at the surface: clumps of whorled stems + leaf blobs. bac = bacteria glow on it */
export const Hydrilla: React.FC<{ p: V3; s?: number; t: number; seed?: number; bac?: number; dead?: number }> = ({ p, s = 1, t, seed = 1, bac = 0, dead = 0 }) => {
  const col = (i: number) => (dead > 0 ? lerpHex(i % 2 ? "#3aa858" : "#2f8a4a", "#8a7a3a", dead) : i % 2 ? "#3aa858" : "#2f8a4a");
  return (<group position={p} scale={s}>
    {Array.from({ length: 9 }, (_, i) => { const x = (R(seed + i) - 0.5) * 2.4, z = (R(seed * 5 + i) - 0.5) * 1.2; return (<group key={i}>
      <Ball p={[x, 0.04, z]} r={0.32 + R(i + seed) * 0.2} s={[1.4, 0.18, 1]} color={col(i)} ink={0.03} />
      {i % 2 ? <Cyl p={[x + Math.sin(t * 1.2 + i) * 0.03, 0.18, z]} rt={0.025} rb={0.04} h={0.36} rot={[0, 0, Math.sin(t + i) * 0.2]} color={col(i + 1)} line={1} /> : null}</group>); })}
    {bac > 0 ? <Glow p={[0, 0.15, 0]} r={1.6} color="rgba(120,255,160,1)" o={0.35 * bac} /> : null}
  </group>);
};
const lerpHex = (a: string, b: string, k: number) => { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16); const ch = (s: number) => Math.round(lerp((pa >> s) & 255, (pb >> s) & 255, k)); return `rgb(${ch(16)},${ch(8)},${ch(0)})`; };

/* fluorescence microscope on a bench (stands on a surface at p). glow lights the stage blue */
export const Microscope: React.FC<{ p: V3; s?: number; glow?: number; slide?: number; rotY?: number }> = ({ p, s = 1, glow = 0, slide = 1, rotY = 0 }) => (
  <group position={p} scale={s} rotation={[0, rotY, 0]}>
    <Box p={[0, 0.06, 0]} s={[0.7, 0.12, 0.6]} color="#e8eef4" line={3} />
    <Box p={[-0.22, 0.55, 0]} s={[0.16, 0.9, 0.22]} color="#e8eef4" line={3} />
    <Box p={[0.05, 0.48, 0]} s={[0.5, 0.06, 0.45]} color="#2a2a34" line={2} />
    <Cyl p={[0.05, 0.75, 0]} rt={0.07} rb={0.05} h={0.3} color="#2a2a34" line={2} />
    <Box p={[-0.06, 1.0, 0]} s={[0.4, 0.2, 0.22]} color="#e8eef4" line={3} />
    <Cyl p={[-0.18, 1.2, 0]} rt={0.05} h={0.28} rot={[0, 0, 0.5]} color="#2a2a34" line={2} />
    <Box p={[0.05 + (1 - slide) * 0.5, 0.52, 0]} s={[0.36, 0.015, 0.14]} color="#cfefff" line={1} />
    <Ball p={[0.05 + (1 - slide) * 0.5, 0.535, 0]} r={0.05} s={[1.4, 0.2, 1]} color="#3aa858" ink={0.02} />
    {glow > 0 ? <><Glow p={[0.05, 0.42, 0.05]} r={0.5} color="rgba(90,200,255,1)" o={glow * 0.7} /><Cyl p={[0.05, 0.3, 0]} rt={0.06} h={0.2} color="#7ad8ff" line={1} /></> : null}
  </group>
);
/* Erlenmeyer flask standing at p: liquid colour, toxin glow (purple) */
export const Flask: React.FC<{ p: V3; s?: number; liquid?: string; fill?: number; glow?: number; t?: number }> = ({ p, s = 1, liquid = "#3aa858", fill = 0.6, glow = 0, t = 0 }) => (
  <group position={p} scale={s}>
    <Cyl p={[0, 0.25 * fill, 0]} rt={lerp(0.34, 0.14, fill)} rb={0.34} h={0.5 * fill} color={glow > 0.5 ? "#a04ae0" : liquid} line={0} />
    <Cyl p={[0, 0.25, 0]} rt={0.1} rb={0.36} h={0.5} color="#d8f2ff" line={3} />
    <Cyl p={[0, 0.62, 0]} rt={0.1} h={0.25} color="#d8f2ff" line={3} />
    {glow > 0 ? <><Glow p={[0, 0.35, 0.1]} r={0.6 + glow * 0.5} color="rgba(190,90,255,1)" o={glow * 0.8} />
      {Array.from({ length: 5 }, (_, i) => { const k = (t * 0.9 + i / 5) % 1; return <Ball key={i} p={[Math.sin(i * 2.3) * 0.12, 0.75 + k * 0.8 * glow, Math.cos(i * 2.3) * 0.06]} r={0.04 + k * 0.05} color="#c88aff" ink={0.02} />; })}</> : null}
  </group>
);
/* small amber dropper bottle with label; tip at local [0, 0.62, 0] */
export const Dropper: React.FC<{ p: V3; rot?: V3; s?: number; label?: string }> = ({ p, rot, s = 1, label = "BROMIDE" }) => (
  <group position={p} rotation={rot} scale={s}>
    <Cyl p={[0, 0.2, 0]} rt={0.16} h={0.4} color="#a85a1e" line={3} />
    <Cyl p={[0, 0.45, 0]} rt={0.06} rb={0.1} h={0.1} color="#2a2a34" line={2} />
    <Cyl p={[0, 0.56, 0]} rt={0.015} rb={0.04} h={0.14} color="#e8eef4" line={1} />
    <CanvasPlane p={[0, 0.2, 0.165]} s={[0.3, 0.16]} px={[240, 128]} draw={(c, W, H) => { c.fillStyle = "#f4ecd8"; c.fillRect(0, 0, W, H); c.fillStyle = INK; c.font = "900 44px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(label, W / 2, H / 2 + 2); }} />
  </group>
);
/* flat boat with herbicide tank and boom; spray 0..1 */
export const SprayBoat: React.FC<{ p: V3; yaw?: number; t: number; spray?: number; label?: string }> = ({ p, yaw = 0, t, spray = 0, label = "WEED KILLER" }) => (
  <group position={p} rotation={[0, yaw, 0]}>
    <Box p={[0, 0.12, 0]} s={[3.0, 0.4, 1.3]} color="#d8dce4" line={3} />
    <Box p={[0, 0.34, 0]} s={[3.1, 0.06, 1.4]} color="#3a6ab8" line={2} />
    <Cyl p={[0.4, 0.75, 0]} rt={0.36} h={0.75} color="#f2f0e8" line={3} />
    <CanvasPlane p={[0.4, 0.75, 0.37]} s={[0.74, 0.3]} px={[300, 120]} draw={(c, W, H) => { c.fillStyle = "#e0482a"; c.fillRect(0, 0, W, H); c.fillStyle = "#fff"; c.font = "900 40px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(label, W / 2, H / 2 + 2); }} />
    <Box p={[-1.0, 0.6, 0]} s={[0.4, 0.4, 0.5]} color="#2a2a34" line={2} />
    <Cyl p={[1.6, 0.5, 0]} rt={0.03} h={2.4} rot={[Math.PI / 2, 0, 0]} color="#5a5a66" line={1} />
    {spray > 0 ? Array.from({ length: 16 }, (_, i) => { const k = (t * 1.4 + i / 16) % 1, z = ((i % 8) / 7 - 0.5) * 2.2; return <Ball key={i} p={[1.6 + k * 0.6, 0.45 - k * 0.4, z]} r={0.08 + k * 0.14} color="#e8f4ff" ink={0.0} />; }) : null}
  </group>
);
/* a single drifting feather (flat) */
export const Feather: React.FC<{ p: V3; rot?: number; s?: number }> = ({ p, rot = 0, s = 1 }) => (
  <CanvasPlane p={p} s={[0.5 * s, 0.18 * s]} rot={[0, 0, rot]} face px={[200, 72]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.beginPath(); c.ellipse(W / 2, H / 2, W / 2 - 6, H / 2 - 8, 0, 0, 7); c.fillStyle = "#5a3a1e"; c.fill(); c.lineWidth = 4; c.strokeStyle = INK; c.stroke(); c.beginPath(); c.moveTo(4, H / 2); c.lineTo(W - 8, H / 2); c.strokeStyle = "#e8dcc8"; c.lineWidth = 3; c.stroke(); }} />
);
export { R as rnd };
