// Tungsten gold bars, Poly Haven + three.js edition (Arghya 2026-12-21: "redo the gold bar video with Poly Haven models, in three.js").
// Backgrounds are three.js scenes built from free CC0 Poly Haven models/textures/HDRIs (fetch: python3 -I tools/polyhaven_fetch.py engine/public/ph).
// Same layout + cameras as blender-bg/tungsten.py, so the 2D stickmen, projections and solid-front clips in Tungsten.tsx line up unchanged.
// Render one still per shot:  npx remotion still TungstenPHBg public/tgph/<shot>.png --props='{"shot":"<shot>"}' --scale=1.5 --gl=swangle
import React, { Suspense, useEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useLoader, useThree } from "@react-three/fiber";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";

export type V3 = [number, number, number];
/** Blender (Z-up, camera looks +Y) -> three (Y-up) */
export const b = (p: V3): V3 => [p[0], p[2], -p[1]];
export const sz = (s: V3): V3 => [s[0], s[2], s[1]];
export const rad = (d: number) => (d * Math.PI) / 180;

/* ---------- Poly Haven textures ---------- */
const useTex = (id: string, rx: number, ry: number) => {
  const [d, n, r] = useLoader(THREE.TextureLoader, ["Diffuse", "nor_gl", "Rough"].map((k) => staticFile(`ph/tex/${id}/${k}.jpg`)));
  return useMemo(() => {
    const c = [d, n, r].map((t) => { const x = t.clone(); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.repeat.set(rx, ry); x.anisotropy = 8; x.needsUpdate = true; return x; });
    c[0].colorSpace = THREE.SRGBColorSpace; return c;
  }, [d, n, r, rx, ry]);
};
export const PH: React.FC<{ id: string; rx?: number; ry?: number; tint?: string; ns?: number }> = ({ id, rx = 1, ry = 1, tint = "#ffffff", ns = 1 }) => {
  const [m, n, r] = useTex(id, rx, ry);
  return <meshStandardMaterial map={m} normalMap={n} roughnessMap={r} color={tint} normalScale={new THREE.Vector2(ns, ns)} />;
};
/** textured box, Blender coords: centre + size; repeat = metres per tile */
export const TBox: React.FC<{ p: V3; s: V3; id: string; tile?: number; tint?: string; rot?: V3; shadow?: boolean }> = ({ p, s, id, tile = 1, tint, rot = [0, 0, 0], shadow = true }) => {
  const w = s[0], h = Math.max(s[1], s[2]);
  return <mesh position={b(p)} rotation={[rot[0], rot[2], -rot[1]]} castShadow={shadow} receiveShadow><boxGeometry args={sz(s)} /><PH id={id} rx={w / tile} ry={h / tile} tint={tint} /></mesh>;
};
export const Box: React.FC<{ p: V3; s: V3; c: string; rough?: number; metal?: number; rot?: V3; emit?: string }> = ({ p, s, c, rough = 0.6, metal = 0, rot = [0, 0, 0], emit }) => (
  <mesh position={b(p)} rotation={[rot[0], rot[2], -rot[1]]} castShadow receiveShadow><boxGeometry args={sz(s)} />
    <meshStandardMaterial color={c} roughness={rough} metalness={metal} emissive={emit ?? "#000"} emissiveIntensity={emit ? 2.5 : 0} /></mesh>);
export const Cyl: React.FC<{ p: V3; r: number; h: number; c: string; r2?: number; rough?: number; metal?: number; horiz?: boolean }> = ({ p, r, h, c, r2, rough = 0.4, metal = 0, horiz }) => (
  <mesh position={b(p)} rotation={horiz ? [0, 0, Math.PI / 2] : [0, 0, 0]} castShadow receiveShadow><cylinderGeometry args={[r2 ?? r, r, h, 32]} /><meshStandardMaterial color={c} roughness={rough} metalness={metal} /></mesh>);

/* ---------- Poly Haven models ---------- */
/** gltf model; p = Blender point where its bottom-centre sits; h = optional height to scale to; rz = turn (deg) around vertical */
export const Model: React.FC<{ id: string; p: V3; h?: number; rz?: number; top?: boolean }> = ({ id, p, h, rz = 0, top }) => {
  const g = useLoader(GLTFLoader, staticFile(`ph/mod/${id}/${id}.gltf`));
  const obj = useMemo(() => {
    const o = skClone(g.scene); o.updateMatrixWorld(true); o.traverse((m) => { if ((m as THREE.Mesh).isMesh) { m.castShadow = true; m.receiveShadow = true; } });
    const bb = new THREE.Box3().setFromObject(o), size = bb.getSize(new THREE.Vector3()), s = h ? h / size.y : 1;
    const wrap = new THREE.Group(); o.scale.setScalar(s); o.position.set(-(bb.min.x + size.x / 2) * s, top ? -bb.max.y * s : -bb.min.y * s, -(bb.min.z + size.z / 2) * s); wrap.add(o); return wrap;
  }, [g, h, top]);
  return <primitive object={obj} position={b(p)} rotation={[0, rad(rz), 0]} />;
};

/* ---------- text painted on canvas (in-world only; proofread) ---------- */
export const useCanvasTex = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void) => useMemo(() => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h; draw(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
  // eslint-disable-next-line react-hooks/exhaustive-deps
}, [w, h]);
/** flat decal lying on a surface (up = +Z) or standing on a wall (facing -Y) */
export const Decal: React.FC<{ p: V3; w: number; h: number; tex: THREE.Texture; wall?: boolean; rz?: number /* radians */; tilt?: number; rough?: number; metal?: number; transparent?: boolean }> = ({ p, w, h, tex, wall, rz = 0, tilt = 0, rough = 0.8, metal = 0, transparent }) => (
  <group position={b(p)} rotation={[0, rz, 0]}><mesh rotation={wall ? [rad(tilt), 0, 0] : [-Math.PI / 2, 0, 0]} receiveShadow>
    <planeGeometry args={[w, h]} /><meshStandardMaterial map={tex} roughness={rough} metalness={metal} transparent={transparent} /></mesh></group>);

const GOLD = new THREE.MeshPhysicalMaterial({ color: "#f2c25a", metalness: 1, roughness: 0.2, clearcoat: 0.3 });
const GRAY = new THREE.MeshStandardMaterial({ color: "#8c8f94", metalness: 1, roughness: 0.32 });
const BRASS = new THREE.MeshStandardMaterial({ color: "#c09440", metalness: 1, roughness: 0.3 });
const frustumGeo = (() => {
  const L = 0.16, W = 0.075, H = 0.028, k = 0.82, l = L / 2, w = W / 2, l2 = l * k, w2 = w * k;
  // three coords: x, y up, z = -blenderY
  const v = [[-l, 0, w], [l, 0, w], [l, 0, -w], [-l, 0, -w], [-l2, H, w2], [l2, H, w2], [l2, H, -w2], [-l2, H, -w2]];
  const f = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]];
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(f.flat().flatMap((i) => v[i]), 3)); g.computeVertexNormals(); return g;
})();
const GoldBar: React.FC<{ x: number; y: number; z: number; sn: string; rz?: number }> = ({ x, y, z, sn, rz = 0 }) => {
  const tex = useCanvasTex(256, 128, (c) => {
    c.clearRect(0, 0, 256, 128); c.fillStyle = "rgba(120,80,20,.85)"; c.textAlign = "center"; c.textBaseline = "middle";
    c.font = "bold 26px Georgia"; c.fillText("FINE GOLD", 128, 24); c.font = "bold 24px Georgia"; c.fillText("999.9", 128, 54);
    c.font = "bold 20px Georgia"; c.fillText("10 OZ", 128, 80); c.font = "16px Courier New"; c.fillText("SN " + sn, 128, 106);
  });
  return <group position={b([x, y, z])} rotation={[0, rad(rz), 0]}>
    <mesh geometry={frustumGeo} material={GOLD} castShadow receiveShadow />
    <mesh position={[0, 0.0285, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.13, 0.061]} /><meshStandardMaterial map={tex} transparent metalness={0.8} roughness={0.35} /></mesh>
  </group>;
};

/* ---------- sets (same layout as blender-bg/tungsten.py) ---------- */
export const Env: React.FC<{ hdr: string; i: number }> = ({ hdr, i }) => {
  const t = useLoader(RGBELoader, staticFile(`ph/hdr/${hdr}.hdr`)), { scene } = useThree();
  useEffect(() => { t.mapping = THREE.EquirectangularReflectionMapping; scene.environment = t; scene.environmentIntensity = i; }, [t, scene, i]);
  return null;
};
export const Spot: React.FC<{ p: V3; t: V3; i: number; c?: string; a?: number }> = ({ p, t, i, c = "#ffe2c0", a = 0.7 }) => {
  const tgt = useMemo(() => { const o = new THREE.Object3D(); o.position.set(...b(t)); return o; }, [t]);
  return <><primitive object={tgt} /><spotLight position={b(p)} target={tgt} intensity={i} color={c} angle={a} penumbra={0.8} decay={1.4} castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-radius={6} /></>;
};
export const Lamp: React.FC<{ x: number; y: number; ceil: number }> = ({ x, y, ceil }) => (<>
  <Model id="hanging_industrial_lamp" p={[x, y, ceil]} h={1.0} top />
  <pointLight position={b([x, y, ceil - 1.05])} intensity={1.4} color="#ffc98a" distance={6} decay={1.6} />
</>);

const Counter: React.FC = () => (<>
  <TBox p={[0, 0.6, 0.5]} s={[3.0, 0.7, 1.0]} id="dark_wood" tile={0.8} tint="#c89a78" />
  <TBox p={[0, 0.58, 1.02]} s={[3.06, 0.78, 0.04]} id="marble_01" tile={0.9} tint="#5a5450" />
  {[0, 1, 2, 3, 4].map((k) => <mesh key={k} material={BRASS} position={b([-1.2 + k * 0.6, 0.245, 0.5])}><boxGeometry args={[0.04, 0.85, 0.01]} /></mesh>)}
</>);
const Certificate: React.FC<{ x: number; y: number; z: number; rz: number }> = ({ x, y, z, rz }) => {
  const tex = useCanvasTex(420, 580, (c) => {
    c.fillStyle = "#f2ecdc"; c.fillRect(0, 0, 420, 580); c.strokeStyle = "#8a6a2a"; c.lineWidth = 8; c.strokeRect(14, 14, 392, 552);
    c.fillStyle = "#2a2a3a"; c.textAlign = "center"; c.font = "bold 40px Georgia"; c.fillText("CERTIFICATE", 210, 92); c.font = "bold 30px Georgia"; c.fillText("OF ASSAY", 210, 136);
    c.fillStyle = "#4a4a5a"; for (let k = 0; k < 6; k++) c.fillRect(70, 190 + k * 44, 280, 7);
    c.fillStyle = "#a81c1c"; c.beginPath(); c.arc(300, 480, 46, 0, 7); c.fill();
  });
  return <Decal p={[x, y, z + 0.002]} w={0.21} h={0.29} tex={tex} rz={rz} />;
};
const Scale: React.FC<{ x: number; y: number; z: number }> = ({ x, y, z }) => (<>
  <Box p={[x, y, z + 0.02]} s={[0.24, 0.24, 0.04]} c="#d8d8d8" rough={0.35} metal={0.5} />
  <Box p={[x, y, z + 0.045]} s={[0.2, 0.2, 0.008]} c="#c8ccd0" rough={0.15} metal={1} />
  <Box p={[x, y - 0.155, z + 0.035]} s={[0.2, 0.07, 0.07]} c="#2a2a2e" rough={0.5} rot={[rad(-25), 0, 0]} />
  <Box p={[x, y - 0.17, z + 0.045]} s={[0.15, 0.002, 0.03]} c="#1c2a1c" rough={0.2} rot={[rad(-25), 0, 0]} />
</>);
const Sign: React.FC = () => {
  const tex = useCanvasTex(700, 450, (c) => {
    c.fillStyle = "#2a1a0a"; c.fillRect(0, 0, 700, 450); c.strokeStyle = "#c8962e"; c.lineWidth = 14; c.strokeRect(20, 20, 660, 410);
    c.fillStyle = "#f0c050"; c.textAlign = "center"; c.font = "bold 92px Georgia"; c.fillText("GOLD & COIN", 350, 210); c.font = "bold 62px Georgia"; c.fillText("EST. 1978", 350, 330);
  });
  return <Decal p={[1.3, 1.9, 2.3]} w={1.4} h={0.9} tex={tex} wall rough={0.4} metal={0.3} />;
};

const SetShop: React.FC = () => (<>
  <Env hdr="decor_shop" i={0.35} />
  <TBox p={[0, 0, -0.05]} s={[16, 16, 0.1]} id="wood_floor_worn" tile={1.6} tint="#8a6a58" shadow={false} />
  <TBox p={[0, 2.0, 1.7]} s={[8, 0.1, 3.4]} id="painted_plaster_wall" tile={1.5} tint="#b89878" shadow={false} />
  <TBox p={[0, 1.94, 0.5]} s={[8, 0.04, 1.0]} id="dark_wood" tile={0.8} tint="#a07858" />
  <TBox p={[0, 0.5, 3.45]} s={[8, 4, 0.1]} id="painted_plaster_wall" tile={1.5} tint="#6a5040" shadow={false} />
  {/* back display shelves with gold bars */}
  {[1.3, 1.75, 2.2].map((zz) => <group key={zz}>
    <TBox p={[-1.0, 1.8, zz]} s={[1.8, 0.35, 0.04]} id="fine_grained_wood" tile={0.6} tint="#e0b090" />
    {[0, 1, 2, 3, 4, 5].map((k) => <GoldBar key={k} x={-1.7 + k * 0.28} y={1.82} z={zz + 0.02} sn={String(100200 + k)} />)}
  </group>)}
  <Sign />
  <Model id="vintage_grandfather_clock_01" p={[-2.45, 1.75, 0]} h={2.25} />
  <Model id="wall_clock" p={[0.15, 1.93, 2.45]} h={0.34} />
  <Model id="potted_plant_02" p={[-2.6, 1.0, 0]} h={0.9} />
  {/* safe */}
  <TBox p={[2.4, 1.5, 1.25]} s={[0.6, 1.0, 2.5]} id="rusty_metal_02" tile={0.8} tint="#4a5258" />
  <Cyl p={[2.09, 1.5, 1.3]} r={0.12} h={0.04} c="#c8c8c8" rough={0.2} metal={1} horiz />
  <Counter />
  {[0, 1, 2].map((k) => [0, 1, 2].slice(0, 3 - k).map((j) => <GoldBar key={`${k}${j}`} x={-0.75 + j * 0.17 + k * 0.085} y={0.55} z={1.04 + k * 0.028} sn={String(482931 + k * 3 + j)} />))}
  <Certificate x={-0.15} y={0.5} z={1.04} rz={0.15} />
  <Scale x={0.55} y={0.62} z={1.04} /><GoldBar x={0.55} y={0.62} z={1.09} sn="482931" />
  <Model id="CashRegister_01" p={[1.15, 0.72, 1.04]} h={0.36} rz={0} />
  <Lamp x={-0.6} y={0.6} ceil={3.4} /><Lamp x={0.9} y={0.6} ceil={3.4} />
  <Spot p={[0, -3, 3.2]} t={[0, 0.8, 1.0]} i={28} a={0.8} />
  <Spot p={[-3, 0, 2.6]} t={[0, 1.0, 1.0]} i={10} c="#ffd0a0" />
  <Spot p={[2.5, -1, 2.6]} t={[0, 1.0, 1.2]} i={6} c="#c8d8ff" />
</>);

const SetBench: React.FC<{ balance?: boolean }> = ({ balance }) => (<>
  <Env hdr="decor_shop" i={0.5} />
  <TBox p={[0, 0, -0.05]} s={[16, 16, 0.1]} id="concrete_floor" tile={2} tint="#9a948c" shadow={false} />
  <TBox p={[0, 2.2, 1.6]} s={[8, 0.1, 3.2]} id="brick_wall_001" tile={1.2} tint="#c09080" shadow={false} />
  <Box p={[0, 1, 3.3]} s={[8, 3, 0.1]} c="#2a2622" rough={0.9} />
  <Model id="steel_frame_shelves_01" p={[-1.9, 1.85, 0]} h={1.9} />
  {/* drill press removed: its gltf pivot sits far from the mesh */}
  <Model id="metal_tool_chest" p={[1.65, 1.9, 0]} h={0.5} />
  {/* workbench (same footprint as the Blender one; its front edge is the solid clip in Tungsten.tsx) */}
  <TBox p={[0, 0.6, 0.92]} s={[2.6, 0.9, 0.06]} id="fine_grained_wood" tile={0.7} tint="#f0c8a0" />
  {[-1.2, 1.2].map((sx) => [0.25, 0.95].map((sy) => <TBox key={`${sx}${sy}`} p={[sx, sy, 0.45]} s={[0.08, 0.08, 0.9]} id="dark_wood" tile={0.5} />))}
  <TBox p={[0, 0.6, 0.25]} s={[2.4, 0.8, 0.03]} id="fine_grained_wood" tile={0.7} tint="#9a7050" />
  <Model id="bench_vice_01" p={[-0.98, 0.62, 0.95]} h={0.17} rz={0} />
  <Model id="desk_lamp_arm_01" p={[-0.6, 0.95, 0.95]} h={0.5} rz={20} />
  <Box p={[0.1, 0.55, 0.955]} s={[0.85, 0.42, 0.004]} c="#1c3a2a" rough={0.95} />
  {Array.from({ length: 8 }, (_, i) => <GoldBar key={i} x={-0.17 + (i % 4) * 0.18} y={0.45 + Math.floor(i / 4) * 0.17} z={0.957} sn={String(482931 + i)} />)}
  {balance ? <Balance /> : null}
  <Lamp x={0.1} y={0.5} ceil={3.25} />
  <Spot p={[0, -2.5, 2.6]} t={[0, 0.6, 0.9]} i={75} />
  <Spot p={[2.5, 0, 2]} t={[0, 0.6, 1]} i={6} c="#b8c8ff" />
</>);
const Balance: React.FC = () => {
  const x = 1.0, y = 0.45, z = 0.95;
  const card = (a: string, d: string) => useCanvasTex(320, 160, (c) => { c.fillStyle = "#f4efe2"; c.fillRect(0, 0, 320, 160); c.fillStyle = "#2a2a3a"; c.textAlign = "center"; c.font = "bold 46px Arial"; c.fillText(a, 160, 66); c.font = "32px Arial"; c.fillText(d, 160, 122); });
  const tg = card("GOLD", "19.32 g/cm3"), tt = card("TUNGSTEN", "19.25 g/cm3");
  return <>
    <TBox p={[x, y, z + 0.02]} s={[0.36, 0.14, 0.04]} id="dark_wood" tile={0.3} />
    <mesh material={BRASS} position={b([x, y, z + 0.2])}><cylinderGeometry args={[0.012, 0.012, 0.36, 24]} /></mesh>
    <mesh material={BRASS} position={b([x, y, z + 0.38])}><boxGeometry args={[0.5, 0.02, 0.02]} /></mesh>
    {[-1, 1].map((s) => <group key={s}>
      <mesh material={BRASS} position={b([x + s * 0.24, y, z + 0.3])}><cylinderGeometry args={[0.003, 0.003, 0.16, 8]} /></mesh>
      <mesh material={BRASS} position={b([x + s * 0.24, y, z + 0.215])} castShadow><cylinderGeometry args={[0.08, 0.08, 0.01, 40]} /></mesh>
      <mesh material={s < 0 ? GOLD : GRAY} position={b([x + s * 0.24, y, z + 0.245])} castShadow><boxGeometry args={[0.05, 0.05, 0.05]} /></mesh>
    </group>)}
    <Decal p={[x - 0.24, y - 0.14, z + 0.04]} w={0.16} h={0.08} tex={tg} wall tilt={-15} />
    <Decal p={[x + 0.24, y - 0.14, z + 0.04]} w={0.16} h={0.08} tex={tt} wall tilt={-15} />
  </>;
};

const Window: React.FC<{ y: number; glow?: boolean }> = ({ y, glow }) => (<>
  <Box p={[-2.04, y, 2.6]} s={[0.04, 1.0, 1.4]} c="#2a1a12" rough={0.6} />
  <Box p={[-2.02, y, 2.6]} s={[0.02, 0.9, 1.3]} c={glow ? "#ffb060" : "#10141c"} rough={0.1} metal={glow ? 0 : 0.6} emit={glow ? "#ffa050" : undefined} />
  {glow ? <pointLight position={b([-1.7, y, 2.6])} intensity={1.6} color="#ffa050" distance={4} /> : null}
</>);
const SetAlley: React.FC = () => (<>
  <Env hdr="cobblestone_street_night" i={0.5} />
  <TBox p={[0, 4, -0.05]} s={[6, 20, 0.1]} id="cobblestone_floor_01" tile={1.2} tint="#7a7e88" shadow={false} />
  <TBox p={[-2.2, 4, 3]} s={[0.3, 14, 6]} id="brick_wall_001" tile={1.2} tint="#8a6a60" />
  <TBox p={[2.2, 4, 3]} s={[0.3, 14, 6]} id="brick_wall_001" tile={1.2} tint="#8a6a60" />
  <TBox p={[0, 11, 3]} s={[4.4, 0.3, 6]} id="brick_wall_001" tile={1.2} tint="#6a5048" />
  <Window y={2} /><Window y={5} glow /><Window y={8} />
  <Model id="street_lamp_01" p={[-1.75, 6, 0]} h={3.9} rz={90} />
  <pointLight position={b([-1.4, 6, 3.6])} intensity={9} color="#ffb060" distance={9} decay={1.3} castShadow shadow-mapSize={[1024, 1024]} />
  <Model id="metal_trash_can" p={[1.6, 2.5, 0]} h={0.95} />
  <Model id="trashbag" p={[1.75, 3.3, 0]} h={0.5} />
  <Model id="wooden_crate_01" p={[1.7, 4.4, 0]} h={0.4} rz={80} />
  <Model id="cardboard_box_01" p={[1.75, 4.5, 0.4]} h={0.45} rz={10} />
  <Model id="exterior_aircon_unit" p={[1.85, 6.5, 2.4]} h={0.8} rz={-90} />
  <Spot p={[0, 9, 4]} t={[0, 2, 0]} i={10} c="#6688ff" a={0.9} />
  <Spot p={[0, -2, 4]} t={[0, 3, 0.5]} i={5} c="#8090ff" a={0.9} />
</>);

/* ---------- cameras (identical to blender-bg/tungsten.py SHOTS) ---------- */
const SHOTS: Record<string, { set: "shop" | "bench" | "balance" | "alley"; loc: V3; tgt: V3; lens: number }> = {
  shop: { set: "shop", loc: [0.0, -3.0, 1.45], tgt: [0.0, 1.0, 1.35], lens: 42 },
  counter: { set: "shop", loc: [-0.3, -0.5, 1.5], tgt: [-0.35, 0.55, 1.1], lens: 36 },
  scale: { set: "shop", loc: [0.55, -0.05, 1.3], tgt: [0.55, 0.5, 1.09], lens: 40 },
  bench: { set: "bench", loc: [0.0, -2.6, 1.45], tgt: [0.0, 0.8, 1.3], lens: 40 },
  bars: { set: "bench", loc: [0.1, -0.12, 1.4], tgt: [0.1, 0.53, 0.96], lens: 38 },
  balance: { set: "balance", loc: [1.0, -0.5, 1.27], tgt: [1.0, 0.45, 1.12], lens: 40 },
  alley: { set: "alley", loc: [0.0, -1.0, 1.5], tgt: [0.0, 4.0, 1.5], lens: 34 },
};
const CamRig: React.FC<{ shot: string }> = ({ shot }) => {
  const { camera, gl } = useThree(), s = SHOTS[shot];
  useEffect(() => {
    const c = camera as THREE.PerspectiveCamera, f = (s.lens / 36) * 720; // Blender sensor fit HORIZONTAL, 36 mm
    c.fov = (2 * Math.atan(640 / f) * 180) / Math.PI; c.near = 0.02; c.far = 60; c.position.set(...b(s.loc)); c.up.set(0, 1, 0); c.lookAt(...b(s.tgt)); c.updateProjectionMatrix();
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0; gl.shadowMap.type = THREE.PCFSoftShadowMap;
  }, [camera, gl, s]);
  return null;
};
export const Ready: React.FC<{ h: number }> = ({ h }) => { useEffect(() => { const id = setTimeout(() => continueRender(h), 400); return () => clearTimeout(id); }, [h]); return null; };

export const TungstenPHBg: React.FC<{ shot: string }> = ({ shot }) => {
  const [h] = useState(() => delayRender("polyhaven assets", { timeoutInMilliseconds: 120000 })), set = SHOTS[shot].set;
  return <AbsoluteFill style={{ background: "#000" }}>
    <ThreeCanvas width={720} height={1280} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 50 }}>
      <CamRig shot={shot} />
      <Suspense fallback={null}>
        {set === "shop" ? <SetShop /> : set === "alley" ? <SetAlley /> : <SetBench balance={set === "balance"} />}
        <Ready h={h} />
      </Suspense>
    </ThreeCanvas>
  </AbsoluteFill>;
};
