// Opt-in "reel 3D" look v2: real 3D characters (shaded bodies, ink outline, white round heads, small faces), PBR world with soft shadows,
// textured grass/road, cottages, detailed tank, smoke, fake depth of field (blurred back layer). Default Stick3D style is untouched.
import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { Sequence, useCurrentFrame, Easing } from "remotion";
import { Cam, Key } from "./extra";
import { V3, clamp, lerp } from "./kit";

const INK = "#14110e";
const texCache: Record<string, THREE.CanvasTexture> = {};
export function tex(key: string, rep: [number, number], draw: (c: CanvasRenderingContext2D, W: number) => void, W = 512) {
  if (!texCache[key]) { const cv = document.createElement("canvas"); cv.width = cv.height = W; draw(cv.getContext("2d")!, W); const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; texCache[key] = t; }
  const t = texCache[key].clone(); t.repeat.set(rep[0], rep[1]); t.needsUpdate = true; return t;
}
let seed = 1; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const noise = (base: string, spots: string[], n: number, r: [number, number]) => (c: CanvasRenderingContext2D, W: number) => {
  seed = 7; c.fillStyle = base; c.fillRect(0, 0, W, W);
  for (let i = 0; i < n; i++) { c.fillStyle = spots[i % spots.length]; c.globalAlpha = 0.25 + rnd() * 0.5; c.beginPath(); c.ellipse(rnd() * W, rnd() * W, r[0] + rnd() * r[1], r[0] + rnd() * r[1] * 0.7, rnd() * 3, 0, 7); c.fill(); }
  c.globalAlpha = 1;
};
const fabric = (base: string) => (c: CanvasRenderingContext2D, W: number) => { noise(base, ["rgba(0,0,0,.35)", "rgba(255,255,255,.25)"], 900, [0.6, 1.5])(c, W); c.strokeStyle = "rgba(0,0,0,.08)"; for (let y = 0; y < W; y += 4) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); } };
const M = (color: string, o: { rough?: number; map?: THREE.Texture; metal?: number } = {}) => <meshStandardMaterial color={color} roughness={o.rough ?? 0.85} metalness={o.metal ?? 0} map={o.map} />;

/* ---------- character parts: mesh + inverted-hull ink outline ---------- */
type G = ["sphere", number] | ["cap", number, number] | ["cyl", number, number, number] | ["capsule", number, number] | ["box", number, number, number] | ["torus", number, number];
const geo = (g: G): THREE.BufferGeometry => {
  switch (g[0]) {
    case "sphere": return new THREE.SphereGeometry(g[1], 32, 24);
    case "cap": return new THREE.SphereGeometry(g[1], 32, 16, 0, Math.PI * 2, 0, g[2]);
    case "cyl": return new THREE.CylinderGeometry(g[1], g[2], g[3], 20);
    case "capsule": return new THREE.CapsuleGeometry(g[1], g[2], 8, 20);
    case "box": return new THREE.BoxGeometry(g[1], g[2], g[3]);
    case "torus": return new THREE.TorusGeometry(g[1], g[2], 12, 32);
  }
};
const Part: React.FC<{ g: G; p?: V3; r?: V3; s?: V3; mat: React.ReactNode; ink?: number }> = ({ g, p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1], mat, ink = 0.018 }) => {
  const gg = useMemo(() => geo(g), [JSON.stringify(g)]);
  const ig = useMemo(() => { const c = gg.clone(); c.computeVertexNormals(); const pos = c.attributes.position, nor = c.attributes.normal; for (let i = 0; i < pos.count; i++) pos.setXYZ(i, pos.getX(i) + nor.getX(i) * ink, pos.getY(i) + nor.getY(i) * ink, pos.getZ(i) + nor.getZ(i) * ink); return c; }, [gg, ink]);
  return <group position={p} rotation={r} scale={s}><mesh geometry={gg} castShadow receiveShadow>{mat}</mesh>{ink > 0 ? <mesh geometry={ig}><meshBasicMaterial color={INK} side={THREE.BackSide} /></mesh> : null}</group>;
};

export type Look3 = { coat: string; trim?: string; pants?: string; boots?: string; glove?: string; aviator?: string; scarf?: string; peak?: string; helmet?: string; belt?: string; flag?: boolean };
export type Mood3 = "smile" | "laugh" | "shock" | "calm" | "grit";
export type Pose3 = { mood?: Mood3; armL?: number; armR?: number /* radians out from the body: 0 down, ~2.6 up */; armFwdR?: number; hop?: number; lean?: number; yaw?: number; walk?: number; blink?: boolean; look?: number };

// face texture drawn on a sphere cap at the front of the head
const Face: React.FC<{ r: number; mood: Mood3; blink?: boolean; look?: number }> = ({ r, mood, blink, look = 0 }) => {
  const { cv, t } = useMemo(() => { const cv = document.createElement("canvas"); cv.width = cv.height = 256; const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return { cv, t }; }, []);
  const c = cv.getContext("2d")!; c.clearRect(0, 0, 256, 256); c.strokeStyle = INK; c.fillStyle = INK; c.lineCap = "round"; c.lineWidth = 9;
  const ey = 118, lx = 128 + look * 14;
  for (const s of [-1, 1]) { const ex = lx + s * 34;
    if (mood === "laugh") { c.beginPath(); c.arc(ex, ey + 8, 14, Math.PI * 1.15, Math.PI * 1.85); c.stroke(); }
    else if (blink) { c.beginPath(); c.moveTo(ex - 11, ey); c.lineTo(ex + 11, ey); c.stroke(); }
    else { const rr = mood === "shock" ? 13 : 9; c.beginPath(); c.ellipse(ex, ey, rr, rr * 1.25, 0, 0, 7); c.fill(); c.fillStyle = "#fff"; c.beginPath(); c.arc(ex - 3, ey - 5, 3.2, 0, 7); c.fill(); c.fillStyle = INK; }
    if (mood === "grit" || mood === "shock") { c.lineWidth = 7; c.beginPath(); c.moveTo(ex - 13, ey - (mood === "shock" ? 34 : 22) + (mood === "grit" ? -s * 6 : 0)); c.lineTo(ex + 13, ey - (mood === "shock" ? 34 : 22) + (mood === "grit" ? s * 6 : 0)); c.stroke(); c.lineWidth = 9; }
  }
  const my = 168; c.lineWidth = 7;
  if (mood === "smile" || mood === "laugh") { const w = mood === "laugh" ? 30 : 22, h = mood === "laugh" ? 34 : 22; c.beginPath(); c.moveTo(lx - w, my - 8); c.quadraticCurveTo(lx, my - 2, lx + w, my - 8); c.quadraticCurveTo(lx + w * 0.9, my - 8 + h, lx, my - 8 + h); c.quadraticCurveTo(lx - w * 0.9, my - 8 + h, lx - w, my - 8); c.closePath(); c.fillStyle = "#5a1622"; c.fill(); c.save(); c.clip(); c.fillStyle = "#ef6f78"; c.beginPath(); c.ellipse(lx, my - 8 + h, w * 0.6, h * 0.45, 0, 0, 7); c.fill(); c.restore(); c.stroke(); }
  else if (mood === "shock") { c.fillStyle = "#5a1622"; c.beginPath(); c.ellipse(lx, my, 12, 17, 0, 0, 7); c.fill(); c.stroke(); }
  else if (mood === "grit") { c.beginPath(); c.moveTo(lx - 18, my); c.lineTo(lx + 18, my - 3); c.stroke(); }
  else { c.beginPath(); c.arc(lx, my - 16, 18, 0.5, Math.PI - 0.5); c.stroke(); }
  t.needsUpdate = true;
  const g = useMemo(() => new THREE.SphereGeometry(r * 1.004, 24, 24, Math.PI / 2 - 0.85, 1.7, Math.PI / 2 - 0.85, 1.7), [r]);
  return <mesh geometry={g}><meshStandardMaterial map={t} transparent alphaTest={0.3} roughness={0.6} side={THREE.FrontSide} /></mesh>;
};

/* proportions per Arghya's reference: head ~1/3 of height, torso ~ head height, thin legs */
export const Person3: React.FC<{ p: V3; h?: number; look: Look3; pose: Pose3; t: number }> = ({ p, h = 2.4, look, pose, t }) => {
  const hr = h * 0.165, legL = h * 0.34, torsoH = h * 0.3, tw = h * 0.13;
  const hop = pose.hop ?? 0, walk = pose.walk;
  const breathe = Math.sin(t * 2.2) * 0.012;
  const hipY = legL, chestY = hipY + torsoH, headY = chestY + hr * 0.92;
  const sw = (ph: number) => walk === undefined ? 0 : Math.sin(walk + ph) * 0.5;
  const arm = (side: 1 | -1, ang: number, fwd = 0) => (
    <group position={[side * tw * 0.95, chestY - torsoH * 0.12, 0]} rotation={[-(fwd + sw(side > 0 ? 0 : Math.PI) * 0.6), 0, side * (0.12 + ang)]}>
      <Part g={["capsule", h * 0.028, h * 0.2]} p={[0, -h * 0.12, 0]} mat={M(look.coat, { map: tex("f" + look.coat, [1, 1], fabric(look.coat)) })} />
      <Part g={["sphere", h * 0.05]} p={[0, -h * 0.25, 0]} s={[1, 1.1, 0.9]} mat={M(look.glove ?? "#f4f4f2", { rough: 0.7 })} />
      {look.glove ? <Part g={["sphere", h * 0.022]} p={[side * h * 0.04, -h * 0.23, h * 0.01]} mat={M(look.glove, { rough: 0.7 })} /> : null}
    </group>);
  return (<group position={[p[0], p[1] + hop, p[2]]} rotation={[0, pose.yaw ?? 0, pose.lean ?? 0]}>
    {/* legs + boots */}
    {[-1, 1].map((s) => <group key={s} position={[s * tw * 0.45, hipY, 0]} rotation={[sw(s > 0 ? Math.PI : 0) * 0.8, 0, 0]}>
      <Part g={["cyl", h * 0.022, h * 0.022, legL]} p={[0, -legL / 2, 0]} mat={M(look.pants ?? INK)} />
      <Part g={["box", h * 0.07, h * 0.08, h * 0.11]} p={[0, -legL + h * 0.035, h * 0.02]} mat={M(look.boots ?? "#5a3a20", { rough: 0.5, map: tex("lea", [1, 1], noise("#9a8a7a", ["#6a5a4a", "#bbb"], 200, [2, 6])) })} />
    </group>)}
    {/* coat */}
    <Part g={["capsule", tw, torsoH * 0.55]} p={[0, hipY + torsoH * 0.48, 0]} s={[1, 1 + breathe, 0.72]} mat={M(look.coat, { map: tex("f" + look.coat, [2, 2], fabric(look.coat)) })} />
    {look.trim ? <Part g={["box", tw * 0.18, torsoH * 0.9, tw * 0.2]} p={[0, hipY + torsoH * 0.5, tw * 0.68]} mat={M(look.trim)} ink={0.01} /> : null}
    {look.belt ? <Part g={["cyl", tw * 1.02, tw * 1.02, h * 0.035]} p={[0, hipY + torsoH * 0.28, 0]} s={[1, 1, 0.74]} mat={M(look.belt, { rough: 0.45 })} ink={0.01} /> : null}
    {look.scarf ? <>
      <Part g={["torus", tw * 0.62, h * 0.04]} p={[0, chestY - h * 0.02, 0]} r={[Math.PI / 2, 0, 0]} s={[1, 0.8, 1]} mat={M(look.scarf, { map: tex("k" + look.scarf, [3, 1], fabric(look.scarf)) })} />
      <Part g={["box", h * 0.075, torsoH * 0.75, h * 0.03]} p={[tw * 0.3 + Math.sin(t * 2) * 0.01, chestY - torsoH * 0.4, tw * 0.74]} r={[0.08, 0, 0.06]} mat={M(look.scarf, { map: tex("k" + look.scarf, [1, 3], fabric(look.scarf)) })} ink={0.012} />
    </> : null}
    {arm(1, pose.armR ?? 0, pose.armFwdR ?? 0)}{arm(-1, pose.armL ?? 0)}
    {/* head */}
    <group position={[0, headY, 0]} rotation={[0, (pose.look ?? 0) * 0.3, 0]}>
      <Part g={["sphere", hr]} mat={M("#f7f6f2", { rough: 0.55 })} ink={0.022} />
      <Face r={hr} mood={pose.mood ?? "smile"} blink={pose.blink ?? (t % 3.1) > 3.0} />
      {look.aviator ? <>
        <Part g={["cap", hr * 1.06, 1.25]} r={[-0.18, 0, 0]} mat={M(look.aviator, { rough: 0.55, map: tex("lea", [2, 2], noise("#9a8a7a", ["#6a5a4a", "#bbb"], 200, [2, 6])) })} />
        {[-1, 1].map((s) => <Part key={s} g={["box", hr * 0.18, hr * 0.7, hr * 0.42]} p={[s * hr * 0.98, -hr * 0.05, -hr * 0.05]} r={[0, 0, s * 0.12]} mat={M(look.aviator!, { rough: 0.55 })} />)}
        <Part g={["cyl", hr * 1.07, hr * 1.07, hr * 0.14]} p={[0, hr * 0.45, 0]} r={[-0.18, 0, 0]} mat={M("#3a2a1a", { rough: 0.6 })} ink={0} />
        {[-1, 1].map((s) => <group key={s} position={[s * hr * 0.33, hr * 0.62, hr * 0.85]} rotation={[-0.55, s * 0.25, 0]}>
          <Part g={["torus", hr * 0.2, hr * 0.06]} mat={M("#c8913a", { rough: 0.3, metal: 0.8 })} ink={0.01} />
          <mesh><circleGeometry args={[hr * 0.19, 24]} /><meshStandardMaterial color="#7fc8b8" roughness={0.05} metalness={0.3} /></mesh>
        </group>)}
      </> : null}
      {look.peak ? <>
        <Part g={["cyl", hr * 1.05, hr * 0.9, hr * 0.5]} p={[0, hr * 0.85, 0]} mat={M(look.peak, { map: tex("f" + look.peak, [2, 1], fabric(look.peak)) })} />
        <Part g={["cyl", hr * 0.75, hr * 0.75, hr * 0.06]} p={[0, hr * 0.6, hr * 0.42]} s={[1, 1, 0.6]} r={[0.25, 0, 0]} mat={M("#20160e", { rough: 0.3 })} />
        <Part g={["sphere", hr * 0.1]} p={[0, hr * 0.85, hr * 0.98]} mat={M("#d8b048", { rough: 0.3, metal: 0.8 })} ink={0} />
      </> : null}
      {look.helmet ? <Part g={["cap", hr * 1.12, 1.35]} p={[0, hr * 0.05, 0]} mat={M(look.helmet, { rough: 0.7 })} /> : null}
    </group>
  </group>);
};

/* ---------- world ---------- */
export const Lights3: React.FC<{ shadows?: boolean }> = ({ shadows = true }) => (<>
  <hemisphereLight args={["#cfe6ff", "#6a8a40", 1.1]} />
  <directionalLight position={[-8, 12, 9]} intensity={2.6} color="#fff1d6" castShadow={shadows} shadow-mapSize={[1024, 1024]} shadow-bias={-0.0004} shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-12} shadow-radius={4} />
</>);
const SkyDome: React.FC = () => { const t = useMemo(() => tex("sky", [1, 1], (c, W) => { const g = c.createLinearGradient(0, 0, 0, W); g.addColorStop(0, "#1d63c8"); g.addColorStop(0.55, "#5aa0e8"); g.addColorStop(1, "#cfe6fa"); c.fillStyle = g; c.fillRect(0, 0, W, W); }), []);
  return <mesh scale={[1, 1, 1]}><sphereGeometry args={[150, 32, 16]} /><meshBasicMaterial map={t} side={THREE.BackSide} fog={false} /></mesh>; };
export const Cloud3: React.FC<{ p: V3; s?: number; t: number }> = ({ p, s = 1, t }) => (<group position={[p[0] + t * 0.12, p[1], p[2]]} scale={s}>
  {[[-1.8, 0, 0, 1.1], [-0.7, 0.6, 0.2, 1.4], [0.6, 0.8, 0, 1.5], [1.8, 0.2, 0.1, 1.1], [0, -0.1, 0.5, 1.2], [-1, -0.2, 0.6, 0.9]].map(([x, y, z, r], i) =>
    <mesh key={i} position={[x, y, z]}><sphereGeometry args={[r, 20, 14]} /><meshStandardMaterial color="#ffffff" roughness={1} emissive="#9ab4d4" emissiveIntensity={0.35} /></mesh>)}
</group>);
const grassTex = () => tex("grass", [14, 14], noise("#5f9e38", ["#4a8a2a", "#79b848", "#3f7a24", "#8cc65a"], 2400, [2, 7]));
const roadTex = () => tex("road", [1.5, 10], (c, W) => { noise("#a68c6a", ["#8a7254", "#c2a987", "#7a6448"], 1500, [3, 9])(c, W); seed = 3; for (let i = 0; i < 260; i++) { c.fillStyle = ["#9a9088", "#b8aea2", "#7e756c"][i % 3]; c.beginPath(); c.ellipse(rnd() * W, rnd() * W, 4 + rnd() * 8, 3 + rnd() * 5, rnd() * 3, 0, 7); c.fill(); } });
// ground split by depth: near part in the sharp layer, far part in the blurred layer
export const Ground: React.FC<{ z0: number; z1: number }> = ({ z0, z1 }) => { const d = z0 - z1, c = (z0 + z1) / 2;
  return (<>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, c]} receiveShadow><planeGeometry args={[90, d]} /><meshStandardMaterial map={useMemo(() => { const t = grassTex(); t.repeat.set(30, d / 3); return t; }, [d])} roughness={1} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, c]} receiveShadow><planeGeometry args={[3.6, d]} /><meshStandardMaterial map={useMemo(() => { const t = roadTex(); t.repeat.set(1, d / 4); return t; }, [d])} roughness={1} /></mesh>
  </>); };
export const Tufts: React.FC<{ n: number; z0: number; z1: number; s?: number }> = ({ n, z0, z1, s = 1 }) => {
  const mesh = useMemo(() => { seed = 11 + n; const g = new THREE.ConeGeometry(0.05 * s, 0.32 * s, 4); g.translate(0, 0.16 * s, 0); const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ roughness: 1 }), n); const o = new THREE.Object3D(), col = new THREE.Color();
    for (let i = 0; i < n; i++) { let x = (rnd() - 0.5) * 24; if (Math.abs(x) < 1.9) x += Math.sign(x || 1) * 2; o.position.set(x + (rnd() - 0.5) * 0.2, 0, z1 + rnd() * (z0 - z1)); o.rotation.set((rnd() - 0.5) * 0.5, rnd() * 3, (rnd() - 0.5) * 0.5); o.scale.setScalar(0.6 + rnd() * 0.9); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, col.set(["#4f9a2e", "#6cb43e", "#3e8226", "#86c450"][i % 4])); }
    m.castShadow = true; return m; }, [n, z0, z1, s]);
  return <primitive object={mesh} />;
};
export const Fence: React.FC<{ x: number; z0: number; z1: number }> = ({ x, z0, z1 }) => { const posts = Math.round((z0 - z1) / 1.4);
  return (<group>{Array.from({ length: posts + 1 }, (_, i) => <mesh key={i} position={[x, 0.45, z0 - i * 1.4]} castShadow><boxGeometry args={[0.1, 0.9, 0.1]} />{M("#7a5634", { map: tex("wood", [1, 1], noise("#8a6440", ["#6a4626", "#a07850"], 300, [1, 8])) })}</mesh>)}
    {[0.35, 0.7].map((y) => <mesh key={y} position={[x, y, (z0 + z1) / 2]} castShadow><boxGeometry args={[0.05, 0.07, z0 - z1]} />{M("#8a6440")}</mesh>)}</group>); };
export const Cottage: React.FC<{ p: V3; w?: number; rotY?: number; wall?: string; roof?: string }> = ({ p, w = 4, rotY = 0, wall = "#efe4cc", roof = "#9a4a2e" }) => {
  const roofG = useMemo(() => { const s = new THREE.Shape([new THREE.Vector2(-w / 2 - 0.3, 0), new THREE.Vector2(0, 1.8), new THREE.Vector2(w / 2 + 0.3, 0)]); const g = new THREE.ExtrudeGeometry(s, { depth: 3.4, bevelEnabled: false }); g.translate(0, 0, -1.7); return g; }, [w]);
  return (<group position={p} rotation={[0, rotY, 0]}>
    <mesh position={[0, 1.4, 0]} castShadow receiveShadow><boxGeometry args={[w, 2.8, 3]} />{M(wall, { map: tex("plaster" + wall, [2, 2], noise(wall, ["#d8ccb0", "#fff8e8", "#c8bca0"], 700, [3, 12])) })}</mesh>
    <mesh geometry={roofG} position={[0, 2.8, 0]} castShadow>{M(roof, { map: tex("tile" + roof, [3, 3], (c, W) => { c.fillStyle = roof; c.fillRect(0, 0, W, W); c.strokeStyle = "rgba(0,0,0,.35)"; c.lineWidth = 4; for (let y = 0; y < W; y += 32) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); for (let x = (y / 32) % 2 ? 16 : 0; x < W; x += 32) { c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + 32); c.stroke(); } } }) })}</mesh>
    {[-1, 1].map((s) => <mesh key={s} position={[s * w * 0.28, 1.6, 1.52]}><boxGeometry args={[0.8, 0.9, 0.06]} />{M("#2c3a4a", { rough: 0.15, metal: 0.4 })}</mesh>)}
    {[-1, 1].map((s) => [[0, 0.5], [0, -0.5], [0.45, 0], [-0.45, 0]].map(([dx, dy], i) => <mesh key={s + "" + i} position={[s * w * 0.28 + dx, 1.6 + dy * 0.92, 1.54]}><boxGeometry args={[dx ? 0.08 : 0.98, dy ? 0.08 : 1.0, 0.06]} />{M("#f4f0e6")}</mesh>))}
    <mesh position={[0, 0.85, 1.52]}><boxGeometry args={[0.9, 1.7, 0.06]} />{M("#5a3a22", { map: tex("wood", [1, 1], noise("#8a6440", ["#6a4626", "#a07850"], 300, [1, 8])) })}</mesh>
    {[-w / 2 + 0.1, w / 2 - 0.1].map((x) => <mesh key={x} position={[x, 1.4, 1.52]}><boxGeometry args={[0.18, 2.8, 0.06]} />{M("#5a3a22")}</mesh>)}
  </group>); };
export const Tree3: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (<group position={p} scale={s}>
  <mesh position={[0, 1, 0]} castShadow><cylinderGeometry args={[0.12, 0.2, 2, 10]} />{M("#6a4a2e", { map: tex("bark", [1, 2], noise("#6a4a2e", ["#4a3420", "#8a6a4a"], 400, [1, 6])) })}</mesh>
  {[[0, 2.4, 0, 1], [0.6, 2.0, 0.3, 0.7], [-0.6, 2.1, 0.2, 0.75], [0.1, 2.9, -0.1, 0.7]].map(([x, y, z, r], i) => <mesh key={i} position={[x, y, z]} castShadow><icosahedronGeometry args={[r, 2]} />{M(["#3f8a2e", "#4e9e38", "#36782a", "#58a840"][i], { map: tex("leaf", [2, 2], noise("#5a9e3a", ["#2f6a20", "#7cc050"], 900, [2, 6])) })}</mesh>)}
</group>);
// smoke + fire burst behind the scene
export const Smoke: React.FC<{ p: V3; t: number; fire?: boolean; s?: number }> = ({ p, t, fire, s = 1 }) => (<group position={p} scale={s}>
  {Array.from({ length: 9 }, (_, i) => { const u = (t * 0.25 + i / 9) % 1; return <mesh key={i} position={[Math.sin(i * 2.3) * 0.5 + u * 0.8, u * 4, Math.cos(i * 1.7) * 0.4]} scale={0.5 + u * 1.3}><icosahedronGeometry args={[0.7, 2]} />
    <meshStandardMaterial color={fire && u < 0.35 ? (i % 2 ? "#ffb02e" : "#ff7a1a") : u < 0.5 ? "#d9a050" : "#8a8070"} emissive={fire && u < 0.35 ? "#ff6a00" : "#000"} emissiveIntensity={fire ? 0.8 : 0} roughness={1} transparent opacity={1 - u * 0.8} /></mesh>; })}
</group>);
export const TANK3_HULL = 1.05;
export const Tank3: React.FC<{ p: V3; rotY?: number; yaw?: number; roll?: number; color?: string }> = ({ p, rotY = 0, yaw = 0, roll = 0, color = "#5c625e" }) => {
  const paint = { map: tex("paint" + color, [2, 1], noise(color, ["#4a504c", "#70766f", "#3e423f"], 800, [2, 10])), rough: 0.75, metal: 0.2 };
  const trackT = tex("track", [12, 1], (c, W) => { c.fillStyle = "#2a2a28"; c.fillRect(0, 0, W, W); c.fillStyle = "#454540"; for (let x = 0; x < W; x += 32) c.fillRect(x, 0, 20, W); });
  trackT.offset.x = -roll * 0.3;
  return (<group position={p} rotation={[0, rotY, 0]}>
    {[-1, 1].map((s) => <group key={s}>
      <mesh position={[0, 0.4, s * 1.0]} castShadow><boxGeometry args={[4.0, 0.75, 0.5]} /><meshStandardMaterial map={trackT} roughness={0.9} metalness={0.3} /></mesh>
      {[-1.5, -0.9, -0.3, 0.3, 0.9, 1.5].map((x) => <mesh key={x} position={[x, 0.38, s * 1.26]} rotation={[Math.PI / 2, roll, 0]}><cylinderGeometry args={[0.26, 0.26, 0.05, 16]} />{M("#4a4e4a", { rough: 0.6, metal: 0.5 })}</mesh>)}
      <mesh position={[0, 0.83, s * 1.0]} castShadow><boxGeometry args={[4.2, 0.08, 0.62]} />{M(color, paint)}</mesh>
    </group>)}
    <mesh position={[0, 0.85, 0]} castShadow receiveShadow><boxGeometry args={[3.8, 0.55, 1.6]} />{M(color, paint)}</mesh>
    <mesh position={[1.75, 0.72, 0]} rotation={[0, 0, 0.55]} castShadow><boxGeometry args={[0.6, 0.4, 1.6]} />{M(color, paint)}</mesh>
    <mesh position={[-1.2, 1.16, 0.55]}><boxGeometry args={[0.9, 0.08, 0.3]} />{M("#3a3a34")}</mesh>
    <group position={[-0.2, TANK3_HULL + 0.33, 0]} rotation={[0, yaw, 0]}>
      <mesh castShadow><boxGeometry args={[1.7, 0.62, 1.4]} />{M(color, paint)}</mesh>
      <mesh position={[0.9, 0, 0]} rotation={[0, 0, Math.PI / 2]} castShadow><cylinderGeometry args={[0.22, 0.26, 0.35, 16]} />{M(color, paint)}</mesh>
      <mesh position={[1.9, 0.02, 0]} rotation={[0, 0, Math.PI / 2]} castShadow><cylinderGeometry args={[0.08, 0.09, 2.0, 14]} />{M("#3e423f", { rough: 0.5, metal: 0.5 })}</mesh>
      <mesh position={[-0.3, 0.35, 0]}><cylinderGeometry args={[0.38, 0.4, 0.1, 20]} />{M("#3e423f")}</mesh>
      <mesh position={[-0.7, 0.05, 0.71]}><boxGeometry args={[0.05, 0.3, 0.02]} />{M("#e8e4da")}</mesh>
    </group>
  </group>); };
// hedgehog anti-tank obstacle
export const Hedgehog: React.FC<{ p: V3; rotY?: number }> = ({ p, rotY = 0 }) => (<group position={[p[0], p[1] + 0.45, p[2]]} rotation={[0, rotY, 0]}>
  {[[0.6, 0, 0.6], [-0.6, 0, 0.6], [0, Math.PI / 2, 0.6]].map(([a, b, c], i) => <mesh key={i} rotation={[a, b, c]} castShadow><boxGeometry args={[0.1, 1.4, 0.1]} />{M("#4a3e34", { rough: 0.6, metal: 0.5 })}</mesh>)}
</group>);

/* ---------- shot: blurred back layer + sharp front layer, shared camera; punch-in cut ---------- */
export const Shot: React.FC<{ start: number; end: number; keys: Key[]; impacts?: [number, number][]; back: (t: number) => React.ReactNode; front: (t: number) => React.ReactNode; blur?: number; punch?: boolean }> = ({ start, end, keys, impacts, back, front, blur = 3, punch = true }) => {
  const from = Math.round(start * 30), dur = Math.round(end * 30) - from;
  return <Sequence from={from} durationInFrames={dur} layout="none"><ShotInner from={from} keys={keys} impacts={impacts} back={back} front={front} blur={blur} punch={punch} /></Sequence>;
};
const ShotInner: React.FC<{ from: number; keys: Key[]; impacts?: [number, number][]; back: (t: number) => React.ReactNode; front: (t: number) => React.ReactNode; blur: number; punch: boolean }> = ({ from, keys, impacts, back, front, blur, punch }) => {
  const f = useCurrentFrame(), t = (f + from) / 30, k = punch ? Easing.out(Easing.cubic)(clamp(f / 7)) : 1;
  const st: React.CSSProperties = { position: "absolute", inset: 0, transform: `scale(${lerp(1.1, 1, k)})` };
  const cv = (layer: React.ReactNode, alpha: boolean, sh: boolean) => <ThreeCanvas width={720} height={1280} shadows={sh ? { type: THREE.PCFSoftShadowMap } : false} camera={{ fov: 50, position: [0, 2, 8], near: 0.1, far: 400 }} gl={{ antialias: true, alpha, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05 } as THREE.WebGLRendererParameters}>
    <Cam t={t} keys={keys} impacts={impacts} />{alpha ? null : <SkyDome />}<fog attach="fog" args={["#bcd8f0", 18, 70]} />{layer}</ThreeCanvas>;
  return (<div style={{ ...st, filter: "saturate(1.08) contrast(1.04)" }}>
    <div style={{ position: "absolute", inset: 0, filter: `blur(${blur}px)` }}>{cv(<><Lights3 shadows={false} />{back(t)}</>, false, false)}</div>
    <div style={{ position: "absolute", inset: 0 }}>{cv(<><Lights3 />{front(t)}</>, true, true)}</div>
    <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.28) 100%)" }} />
  </div>);
};
void useThree;
