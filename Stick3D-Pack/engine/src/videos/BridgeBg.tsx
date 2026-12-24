// Backgrounds for the suspension-bridge cable Short. three.js + Poly Haven CC0 (fetch: python3 -I tools/polyhaven_fetch.py engine/public/ph).
// One still per shot/layer:  npx remotion still BridgeBg public/br/<name>.png --props='{"shot":"w2","tod":"day","layer":"all"}' --scale=1.5 --gl=swangle --image-format=png
// tod: day | gale | night | dawn.   layer: bg (strait without the near towers, default) | twH / twR (hero / rival near tower alone, alpha) | all | fg (tug roof slab+rail, alpha) | launch (launch boat alone, alpha)
import React, { Suspense, useEffect, useMemo, useState } from "react";
import { AbsoluteFill, delayRender, staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useLoader, useThree } from "@react-three/fiber";
import * as THREE from "three";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { b, V3, TBox, Box, Cyl, Model, PH, Ready, useCanvasTex, rad } from "./TungstenPH";
import { SHOTS, TODS, Tod, H1, H2, R1, R2, TOWER_H, TOWER_W, QUAY_Z, TUG_DECK, BARGE_DECK } from "./BridgeCams";

const seeded = (s: number) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
const sunVec = (v: V3, a: number): V3 => [v[0] * Math.cos(a) + v[2] * Math.sin(a), v[1], -v[0] * Math.sin(a) + v[2] * Math.cos(a)];

/* ---------- sky, sun, fog ---------- */
export const Light: React.FC<{ tod: Tod; bg?: boolean; shadow?: boolean; ext?: number; at?: V3 }> = ({ tod, bg = true, shadow = true, ext = 60, at = [0, 0, 10] }) => {
  const t = useLoader(RGBELoader, staticFile(`ph/hdr/${tod.hdr}.hdr`)), { scene } = useThree();
  useEffect(() => {
    t.mapping = THREE.EquirectangularReflectionMapping; scene.environment = t; scene.environmentIntensity = tod.i; scene.environmentRotation.set(0, tod.rot, 0);
    if (bg) { scene.background = t; scene.backgroundIntensity = tod.bgI; scene.backgroundRotation.set(0, tod.rot, 0); } else scene.background = null;
    scene.fog = tod.fogF > 0 ? new THREE.Fog(tod.fog, tod.fogN, tod.fogF) : null;
  }, [t, scene, tod, bg]);
  const d = sunVec(tod.sunV, tod.rot), c = b(at), tgt = useMemo(() => { const o = new THREE.Object3D(); o.position.set(...c); return o; }, [c[0], c[1], c[2]]); // eslint-disable-line
  return <>
    <hemisphereLight args={[tod.hemi[0], tod.hemi[1], tod.hemi[2]]} />
    <primitive object={tgt} />
    <directionalLight color={tod.sun} intensity={tod.sunI} position={[c[0] + d[0] * 300, c[1] + d[1] * 300, c[2] + d[2] * 300]} target={tgt} castShadow={shadow}
      shadow-mapSize={[4096, 4096]} shadow-camera-left={-ext} shadow-camera-right={ext} shadow-camera-top={ext} shadow-camera-bottom={-ext} shadow-camera-near={10} shadow-camera-far={900} shadow-bias={-0.0003} shadow-normalBias={0.05} />
  </>;
};

/* ---------- sea ---------- */
const useWaterNormal = (rough: number) => useMemo(() => {
  const N = 256, h = new Float32Array(N * N), W = [[3, 1, 1], [1, 4, 0.8], [5, 3, 0.5], [7, 2, 0.35], [2, 9, 0.3], [11, 6, 0.2], [9, 12, 0.14], [13, 5, 0.1]];
  const r = seeded(11), ph = W.map(() => r() * 6.28);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = 0; W.forEach(([fx, fy, a], i) => { v += a * Math.sin((2 * Math.PI * (fx * x + fy * y)) / N + ph[i]); }); h[y * N + x] = v; }
  const d = new Uint8Array(N * N * 4), k = 0.5 * rough;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const dx = (h[y * N + ((x + 1) % N)] - h[y * N + ((x + N - 1) % N)]) * k, dy = (h[((y + 1) % N) * N + x] - h[((y + N - 1) % N) * N + x]) * k, l = Math.hypot(dx, dy, 1), i = (y * N + x) * 4;
    d[i] = ((-dx / l) * 0.5 + 0.5) * 255; d[i + 1] = ((-dy / l) * 0.5 + 0.5) * 255; d[i + 2] = ((1 / l) * 0.5 + 0.5) * 255; d[i + 3] = 255;
  }
  const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(600, 600); t.anisotropy = 8; t.needsUpdate = true; return t;
}, [rough]);
export const Sea: React.FC<{ tod: Tod; rough?: number; foam?: boolean }> = ({ tod, rough = 1, foam }) => {
  const nm = useWaterNormal(rough);
  const fm = useCanvasTex(256, 256, (c) => { c.fillStyle = "#fff"; c.fillRect(0, 0, 256, 256); if (foam) { const r = seeded(5); for (let i = 0; i < 260; i++) { const x = r() * 256, y = r() * 256, l = 6 + r() * 22; c.fillStyle = `rgba(255,255,255,${0.5 + r() * 0.5})`; c.fillRect(x, y, l, 1 + r() * 2.2); } c.globalCompositeOperation = "multiply"; c.fillStyle = "#b8c4cc"; c.fillRect(0, 0, 256, 256); } });
  useMemo(() => { fm.wrapS = fm.wrapT = THREE.RepeatWrapping; fm.repeat.set(300, 300); }, [fm]);
  return <mesh position={b([0, 0, 0])} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[6000, 6000]} />
    <meshStandardMaterial color={tod.water} roughness={foam ? 0.3 : 0.16} metalness={0} normalMap={nm} normalScale={new THREE.Vector2(foam ? 1.1 : 0.45, foam ? 1.1 : 0.45)} map={fm} /></mesh>;
};
/** far shores: low dark hills on the horizon (fog turns them into soft blue-grey) */
export const Hills: React.FC<{ y?: number; col?: string }> = ({ y = 900, col = "#425447" }) => (<>
  {[[-700, 160, 70], [-380, 190, 95], [-60, 150, 60], [260, 220, 110], [640, 170, 80], [980, 210, 100]].map(([x, w, h], i) => <mesh key={i} position={b([x, y + (i % 2) * 90, 0])} scale={[w, h, 90]} castShadow={false}><sphereGeometry args={[1, 24, 12]} /><meshStandardMaterial color={col} roughness={1} /></mesh>)}</>);

/* ---------- stone gothic tower (extruded outline with two pointed arches) ---------- */
const towerGeo = (W: number, H: number, D: number) => {
  const s = new THREE.Shape(); s.moveTo(-W / 2, 0); s.lineTo(W / 2, 0); s.lineTo(W / 2, H - 6); s.lineTo(W / 2 - 2, H - 6); s.lineTo(W / 2 - 2, H); s.lineTo(-W / 2 + 2, H); s.lineTo(-W / 2 + 2, H - 6); s.lineTo(-W / 2, H - 6); s.closePath();
  const arch = (hw: number, z0: number, zs: number, zt: number) => { const p = new THREE.Path(); p.moveTo(-hw, z0); p.lineTo(-hw, zs); p.quadraticCurveTo(-hw, zs + (zt - zs) * 0.78, 0, zt); p.quadraticCurveTo(hw, zs + (zt - zs) * 0.78, hw, zs); p.lineTo(hw, z0); p.closePath(); return p; };
  s.holes.push(arch(7.2, 2, H * 0.42, H * 0.57), arch(5.0, H * 0.66, H * 0.8, H * 0.9));
  const g = new THREE.ExtrudeGeometry(s, { depth: D, bevelEnabled: false, steps: 1 }); g.translate(0, 0, -D / 2); return g;
};
export const TowerStone: React.FC<{ p: V3; tint?: string; W?: number; H?: number; D?: number }> = ({ p, tint = "#d8cdb8", W = TOWER_W, H = TOWER_H, D = 9 }) => {
  const g = useMemo(() => towerGeo(W, H, D), [W, H, D]);
  return <group position={b(p)}>
    <mesh geometry={g} castShadow receiveShadow><PH id="sandstone_blocks_05" rx={1 / 5} ry={1 / 5} tint={tint} /></mesh>
    <TBox p={[0, 0, 2]} s={[W + 5, D + 5, 10]} id="granite_wall" tile={4} tint={tint === "#d8cdb8" ? "#c9c2b4" : "#9a948a"} />
    {/* stone cornice + small spires */}
    <Box p={[0, 0, H + 0.5]} s={[W - 3, D + 1, 1]} c="#8b8579" rough={0.9} />
    {[-1, 1].map((s) => <mesh key={s} position={[s * (W / 2 - 3), H + 3.5, 0]} castShadow><coneGeometry args={[1.6, 5, 4]} /><meshStandardMaterial color="#6f6a60" roughness={0.9} /></mesh>)}
  </group>;
};
/* ---------- boats ---------- */
const hullGeo = (L: number, beam: number, deckZ: number, keel: number) => {
  const s = new THREE.Shape(); s.moveTo(-L / 2, deckZ); s.lineTo(-L / 2 + 0.3, keel + 0.6); s.quadraticCurveTo(-L / 2 + 1.2, keel, -L / 2 + 2.6, keel); s.lineTo(L / 2 - 3.4, keel); s.quadraticCurveTo(L / 2 - 0.5, keel + 0.3, L / 2 + 0.5, deckZ - 0.4); s.lineTo(L / 2 + 0.7, deckZ + 0.55); s.lineTo(L / 2 - 0.2, deckZ + 0.25); s.lineTo(-L / 2, deckZ + 0.25); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: beam, bevelEnabled: true, bevelSize: 0.25, bevelThickness: 0.25, bevelSegments: 3, steps: 1 }); g.translate(0, 0, -beam / 2); return g;
};
export const Hull: React.FC<{ p: V3; L: number; beam: number; deck?: number; keel?: number; c?: string; stripe?: string; rot?: number }> = ({ p, L, beam, deck = TUG_DECK, keel = -1, c = "#20262d", stripe = "#b3372c", rot = 0 }) => {
  const g = useMemo(() => hullGeo(L, beam, deck, keel), [L, beam, deck, keel]);
  return <group position={b(p)} rotation={[0, rad(rot), 0]}>
    <mesh geometry={g} castShadow receiveShadow><meshStandardMaterial color={c} roughness={0.55} metalness={0.35} /></mesh>
    <mesh position={[0, deck - 0.1, 0]}><boxGeometry args={[L - 0.4, 0.14, beam + 0.52]} /><meshStandardMaterial color={stripe} roughness={0.5} /></mesh>
    <mesh position={[0, deck + 0.03, 0]} receiveShadow><boxGeometry args={[L - 0.9, 0.1, beam - 0.4]} /><meshStandardMaterial color="#6b4c2c" roughness={0.9} /></mesh>
  </group>;
};
const Rail: React.FC<{ x0: number; x1: number; y: number; z: number; h?: number; c?: string; n?: number }> = ({ x0, x1, y, z, h = 1.0, c = "#d8d4c8", n = 7 }) => (<>
  <Box p={[(x0 + x1) / 2, y, z + h]} s={[x1 - x0, 0.07, 0.07]} c={c} rough={0.5} /><Box p={[(x0 + x1) / 2, y, z + h * 0.5]} s={[x1 - x0, 0.05, 0.05]} c={c} rough={0.5} />
  {Array.from({ length: n }, (_, i) => x0 + ((x1 - x0) * i) / (n - 1)).map((x) => <Box key={x} p={[x, y, z + h / 2]} s={[0.07, 0.07, h]} c={c} rough={0.5} />)}</>);
export const Tug: React.FC<{ p: V3; layer?: string }> = ({ p, layer = "all" }) => {
  const [x, y] = p, fg = layer === "fg", top = TUG_DECK + 2.4 + 0.15;
  const glass = <meshStandardMaterial color="#1c2a34" roughness={0.15} metalness={0.6} />;
  if (fg) return <><Box p={[x + 1.4, y, top - 0.08]} s={[4.7, 3.7, 0.16]} c="#2b3138" rough={0.6} /><Rail x0={x - 0.6} x1={x + 3.4} y={y - 1.75} z={top} h={1.0} n={5} /></>;
  return <>
    <Hull p={[x, y, 0]} L={15} beam={4.4} deck={TUG_DECK} />
    {[-6, -3, 0, 3, 6].map((fx) => <mesh key={fx} position={b([x + fx, y - 2.35, 1.0])} rotation={[0, 0, 0]} castShadow><torusGeometry args={[0.34, 0.14, 10, 20]} /><meshStandardMaterial color="#111" roughness={0.9} /></mesh>)}
    {/* wheelhouse */}
    <Box p={[x + 1.4, y, TUG_DECK + 1.2]} s={[4.2, 3.2, 2.4]} c="#ece6d6" rough={0.6} /><Box p={[x + 1.4, y, top - 0.08]} s={[4.7, 3.7, 0.16]} c="#2b3138" rough={0.6} />
    <mesh position={b([x + 1.4, y - 1.62, TUG_DECK + 1.45])}><boxGeometry args={[3.7, 0.06, 1.0]} />{glass}</mesh><mesh position={b([x + 3.52, y, TUG_DECK + 1.45])}><boxGeometry args={[0.06, 2.6, 1.0]} />{glass}</mesh>
    <mesh position={b([x - 0.2, y - 1.62, TUG_DECK + 0.9])}><boxGeometry args={[0.1, 0.1, 0.1]} />{glass}</mesh>
    <Box p={[x + 1.4, y - 1.64, TUG_DECK + 0.62]} s={[0.9, 0.05, 1.2]} c="#8a3a26" rough={0.7} />
    {/* funnel */}
    <Cyl p={[x - 2.1, y, TUG_DECK + 2.4]} r={0.62} r2={0.5} h={3.6} c="#b3372c" rough={0.5} /><Cyl p={[x - 2.1, y, TUG_DECK + 4.0]} r={0.52} h={0.6} c="#161616" rough={0.6} /><Cyl p={[x - 2.1, y, TUG_DECK + 3.3]} r={0.64} h={0.22} c="#ece6d6" rough={0.6} />
    {/* roof rail (back + sides here; the front one is the fg layer) + mast + lantern */}
    <Rail x0={x - 0.6} x1={x + 3.4} y={y + 1.75} z={top} n={5} /><Box p={[x - 0.6, y, top + 0.5]} s={[0.07, 3.5, 0.07]} c="#d8d4c8" /><Box p={[x + 3.4, y, top + 0.5]} s={[0.07, 3.5, 0.07]} c="#d8d4c8" />
    <Cyl p={[x + 2.2, y + 1.2, top + 1.3]} r={0.05} h={2.6} c="#d8d4c8" /><Model id="Lantern_01" p={[x + 2.2, y + 1.2, top + 2.5]} h={0.4} />
    <Model id="lifebuoy" p={[x + 1.4, y - 1.68, TUG_DECK + 1.95]} h={0.8} rz={0} />
    {/* bow + stern bollards, deck gear */}
    <Cyl p={[x + 5.6, y, TUG_DECK + 0.25]} r={0.2} r2={0.14} h={0.5} c="#181818" metal={0.6} /><Cyl p={[x - 5.4, y, TUG_DECK + 0.25]} r={0.2} r2={0.14} h={0.5} c="#181818" metal={0.6} />
    <Model id="wooden_barrels_01" p={[x + 5.2, y + 1.0, TUG_DECK]} h={0.9} rz={30} />
    <Rail x0={x - 7} x1={x - 3.2} y={y - 2.0} z={TUG_DECK} h={0.9} n={5} /><Rail x0={x + 4.3} x1={x + 6.6} y={y - 1.7} z={TUG_DECK} h={0.9} n={3} />
  </>;
};

/* ---------- dock (quay of weathered planks, piles, bollards, crates) ---------- */
export const Quay: React.FC<{ y0?: number; y1?: number; cx?: number }> = ({ y0 = -22, y1 = 2.2, cx = 0 }) => (<>
  <TBox p={[cx, (y0 + y1) / 2, QUAY_Z / 2]} s={[60, y1 - y0, QUAY_Z]} id="weathered_planks" tile={2.2} tint="#e0cfb2" />
  <Box p={[cx, y1 + 0.15, QUAY_Z + 0.08]} s={[60, 0.4, 0.28]} c="#3a2d22" rough={0.9} />
  {Array.from({ length: 11 }, (_, i) => cx - 15 + i * 3).map((x) => <Cyl key={x} p={[x, y1 + 0.55, QUAY_Z / 2 + 0.4]} r={0.24} h={QUAY_Z + 0.9} c="#2b2218" rough={0.95} />)}
</>);
export const Bollard: React.FC<{ x: number; y: number }> = ({ x, y }) => (<><Cyl p={[x, y, QUAY_Z + 0.32]} r={0.26} r2={0.2} h={0.64} c="#17181a" metal={0.7} rough={0.5} /><Cyl p={[x, y, QUAY_Z + 0.68]} r={0.34} r2={0.26} h={0.14} c="#17181a" metal={0.7} rough={0.5} /></>);
export const RopeCoil: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (<group position={b([x, y, QUAY_Z + 0.06])}>{[0, 1, 2].map((i) => <mesh key={i} position={[0, 0.05 + i * 0.1, 0]} rotation={[-Math.PI / 2, 0, i]} castShadow><torusGeometry args={[(0.42 - i * 0.03) * s, 0.06 * s, 8, 28]} /><meshStandardMaterial color="#b49662" roughness={0.95} /></mesh>)}</group>);
export const DockProps: React.FC<{ extra?: boolean }> = ({ extra = true }) => (<>
  <Quay />
  {[-9, -2.5, 6.5, 12].map((x) => <Bollard key={x} x={x} y={1.35} />)}
  <Model id="Barrel_01" p={[-11.5, -1.2, QUAY_Z]} h={1.0} rz={10} /><Model id="Barrel_01" p={[-10.6, -0.5, QUAY_Z]} h={1.0} rz={70} /><Model id="wooden_crate_02" p={[-12.8, -2.4, QUAY_Z]} h={0.9} rz={20} />
  <Model id="old_military_crate" p={[-10.2, -2.6, QUAY_Z]} h={0.8} rz={-10} /><Model id="wooden_crate_02" p={[-10.2, -2.6, QUAY_Z + 0.8]} h={0.7} rz={40} />
  {extra ? <><Model id="wooden_barrels_01" p={[10.5, -3.0, QUAY_Z]} h={1.1} rz={20} /><Model id="ocean_buoy" p={[13.5, -1.0, QUAY_Z]} h={1.4} rz={30} /><Model id="wooden_bucket_01" p={[-4.6, 0.4, QUAY_Z]} h={0.38} /><Model id="ladder_sectioned_01" p={[8.2, 1.9, QUAY_Z]} h={2.2} rz={90} /></> : null}
  <RopeCoil x={-6.5} y={0.5} /><RopeCoil x={9.4} y={-1.8} s={1.2} />
  {/* lamp post */}
  <Cyl p={[-7.8, 1.6, QUAY_Z + 1.4]} r={0.09} h={2.8} c="#1e1e20" metal={0.5} /><Model id="Lantern_01" p={[-7.8, 1.2, QUAY_Z + 2.6]} h={0.55} /><Box p={[-7.8, 1.4, QUAY_Z + 2.6]} s={[0.07, 0.5, 0.07]} c="#1e1e20" />
  {/* warehouse shed on the left */}
  <TBox p={[-20, -9, QUAY_Z + 3]} s={[8, 10, 6]} id="wood_planks_dirt" tile={1.6} tint="#9c8a74" /><TBox p={[-20, -9, QUAY_Z + 6.3]} s={[8.6, 10.6, 0.6]} id="corrugated_iron" tile={1.5} tint="#8a7a6c" />
</>);

/* ---------- the strait sets (decks + cables are drawn in 2D; 3D = sky, sea, hills, stone towers) ---------- */
const SetW: React.FC<{ tod: Tod; layer: string; todName: string }> = ({ tod, layer, todName }) => {
  const alpha = layer === "twH" || layer === "twR", foam = todName === "gale";
  return <>
    <Light tod={tod} bg={!alpha} shadow={todName !== "gale"} ext={150} at={[0, 60, 20]} />
    {!alpha ? <><Sea tod={tod} rough={foam ? 2.4 : 1} foam={foam} /><Hills col={todName === "night" ? "#0d1620" : "#425447"} /><TowerStone p={H2} tint="#cfc4b0" /><TowerStone p={R2} tint="#a99f92" /></> : null}
    {layer === "twH" || layer === "all" ? <TowerStone p={H1} /> : null}
    {layer === "twR" || layer === "all" ? <TowerStone p={R1} tint="#a99f92" /> : null}
  </>;
};
const SetK: React.FC<{ tod: Tod; todName: string; layer: string }> = ({ tod, todName, layer }) => {
  const foam = todName === "gale";
  if (layer === "fg") return <Tug p={[4, 5.4, 0]} layer="fg" />;
  return <>
    <Light tod={tod} shadow={todName !== "gale"} ext={30} at={[0, 0, 2]} />
    <Sea tod={tod} rough={foam ? 2.4 : 1} foam={foam} /><Hills col={todName === "night" ? "#0d1620" : "#425447"} />
    <DockProps /><Tug p={[4, 5.4, 0]} />
    <TowerStone p={H1} />
  </>;
};

const CamRig: React.FC<{ shot: string; tod: Tod }> = ({ shot, tod }) => {
  const { camera, gl } = useThree(), s = SHOTS[shot];
  useEffect(() => {
    const c = camera as THREE.PerspectiveCamera, f = (s.lens / 36) * 720;
    c.fov = (2 * Math.atan(640 / f) * 180) / Math.PI; c.near = 0.05; c.far = 5000; c.position.set(...b(s.loc)); c.up.set(0, 1, 0); if (Math.abs(s.loc[0] - s.tgt[0]) + Math.abs(s.loc[1] - s.tgt[1]) < 1e-3) c.up.set(0, 0, -1); c.lookAt(...b(s.tgt)); c.updateProjectionMatrix();
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = tod.exp; gl.shadowMap.type = THREE.PCFSoftShadowMap;
  }, [camera, gl, s, tod]);
  return null;
};
export const BridgeBg: React.FC<{ shot: string; tod?: string; layer?: string; rim?: boolean }> = ({ shot, tod = "day", layer = "all", rim }) => {
  const [h] = useState(() => delayRender("polyhaven assets", { timeoutInMilliseconds: 240000 })), set = SHOTS[shot].set, T = TODS[tod], alpha = ["twH", "twR", "fg", "launch", "link"].includes(layer);
  void BARGE_DECK; void Model;
  return <AbsoluteFill style={{ background: alpha ? "transparent" : "#000" }}>
    <ThreeCanvas width={720} height={1280} shadows gl={{ antialias: true, alpha: true, preserveDrawingBuffer: true }} camera={{ fov: 50 }}>
      <CamRig shot={shot} tod={T} />
      <Suspense fallback={null}>
        {set === "w" ? <SetW tod={T} layer={layer} todName={tod} /> : set === "k" ? <SetK tod={T} todName={tod} layer={layer} /> : set === "b" ? <SetB tod={T} todName={tod} layer={layer} shot={shot} rim={rim} /> : set === "m" ? <SetM tod={T} /> : set === "cb" ? <SetCB tod={T} /> : <SetL tod={T} layer={layer} todName={tod} />}
        <Ready h={h} />
      </Suspense>
    </ThreeCanvas>
  </AbsoluteFill>;
};

/* ================= barge, workshop, chalkboard, launch ================= */
export const Link: React.FC<{ p: V3; s?: number; ry?: number; vert?: boolean; c?: string; glow?: boolean; rot?: number }> = ({ p, s = 1, ry = 0, vert, c = "#34363a", glow, rot = 0 }) => (
  <mesh position={b(p)} rotation={[0, rad(ry), rad(rot)]} scale={vert ? [s, 1.45 * s, s] : [1.45 * s, s, s]} castShadow receiveShadow><torusGeometry args={[0.8, 0.27, 14, 36]} />
    <meshStandardMaterial color={c} metalness={0.85} roughness={0.42} emissive={glow ? "#ff5a10" : "#000"} emissiveIntensity={glow ? 1.3 : 0} /></mesh>);
const Chain: React.FC<{ x: number; y: number; z0: number; n: number; s?: number }> = ({ x, y, z0, n, s = 0.42 }) => (<>{Array.from({ length: n }, (_, i) => <Link key={i} p={[x, y, z0 - i * 1.1 * s * 1.45 * 0.62]} s={s} vert ry={i % 2 ? 90 : 0} />)}</>);
const Barge: React.FC<{ p: V3; night?: boolean; links?: boolean }> = ({ p, night, links = true }) => {
  const [x, y] = p;
  return <>
    <TBox p={[x, y, 0]} s={[18, 9, 3]} id="rusty_metal_04" tile={2.5} tint="#6a5c52" />
    <Box p={[x, y, BARGE_DECK - 0.02]} s={[17.6, 8.6, 0.08]} c="#5a4a3a" rough={0.95} />
    <TBox p={[x, y, BARGE_DECK + 0.03]} s={[17.2, 8.2, 0.06]} id="old_planks_02" tile={2} tint="#b59c80" shadow={false} />
    {[[-1, 0], [1, 0]].map(([sx]) => <Box key={sx} p={[x + sx * 8.8, y, BARGE_DECK + 0.3]} s={[0.4, 9, 0.6]} c="#4a3f38" rough={0.8} />)}
    <Box p={[x, y - 4.3, BARGE_DECK + 0.3]} s={[18, 0.4, 0.6]} c="#4a3f38" rough={0.8} /><Box p={[x, y + 4.3, BARGE_DECK + 0.3]} s={[18, 0.4, 0.6]} c="#4a3f38" rough={0.8} />
    {/* gantry crane: two posts + cross beam, hook chain with the big finished link */}
    {[-3.2, 3.2].map((sx) => <Box key={sx} p={[x + sx - 1.2, y + 1.2, BARGE_DECK + 4.2]} s={[0.35, 0.35, 8.4]} c="#7a2e22" metal={0.5} rough={0.5} />)}
    <Box p={[x - 1.2, y + 1.2, BARGE_DECK + 8.5]} s={[7.0, 0.4, 0.4]} c="#7a2e22" metal={0.5} rough={0.5} />
    {links ? <>
      <Chain x={x - 1.2} y={y + 1.0} z0={BARGE_DECK + 8.2} n={3} s={0.4} />
      <Link p={[x - 1.2, y + 1.0, BARGE_DECK + 5.3]} s={0.9} vert ry={90} /><Link p={[x - 1.2, y + 1.0, BARGE_DECK + 3.2]} s={0.9} vert />
    </> : null}
    {/* crucible + mold (molten iron glow) */}
    <Cyl p={[x + 4.6, y - 1.2, BARGE_DECK + 0.5]} r={0.7} h={1.0} c="#3a2a20" rough={0.9} />
    <mesh position={b([x + 4.6, y - 1.2, BARGE_DECK + 1.25])} castShadow><cylinderGeometry args={[0.85, 0.65, 0.9, 24]} /><meshStandardMaterial color="#2a2b2e" metalness={0.8} roughness={0.55} /></mesh>
    <mesh position={b([x + 4.6, y - 1.2, BARGE_DECK + 1.68])} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.8, 28]} /><meshStandardMaterial color="#ff8a2a" emissive="#ff5a10" emissiveIntensity={2.4} /></mesh>
    <pointLight position={b([x + 4.6, y - 1.6, BARGE_DECK + 2.2])} intensity={night ? 22 : 9} distance={9} decay={1.6} color="#ff8a3a" />
    <Box p={[x + 2.4, y - 2.2, BARGE_DECK + 0.2]} s={[3.4, 1.8, 0.4]} c="#6a4a2a" rough={1} /><Box p={[x + 2.4, y - 2.2, BARGE_DECK + 0.45]} s={[2.6, 0.9, 0.12]} c="#ff7a22" emit="#ff6a18" />
    <Model id="Barrel_01" p={[x + 7.2, y + 2.4, BARGE_DECK]} h={1.0} rz={10} /><Model id="Barrel_01" p={[x + 6.4, y + 3.1, BARGE_DECK]} h={1.0} rz={60} /><Model id="old_military_crate" p={[x + 7.0, y - 2.8, BARGE_DECK]} h={0.8} />
    <Model id="wooden_crate_02" p={[x - 7.0, y - 2.6, BARGE_DECK]} h={0.9} rz={25} /><Model id="metal_toolbox" p={[x - 6.2, y - 1.4, BARGE_DECK]} h={0.4} rz={80} />
    {[-7.6, -1.8, 2.2, 7.6].map((sx) => <Cyl key={sx} p={[x + sx, y - 3.6, BARGE_DECK + 0.45]} r={0.22} r2={0.16} h={0.9} c="#17181a" metal={0.6} />)}
    <Model id="Lantern_01" p={[x - 7.4, y + 3.4, BARGE_DECK + 0.02]} h={0.5} />
    {night ? <pointLight position={b([x - 7.4, y + 3.4, BARGE_DECK + 0.8])} intensity={16} distance={14} decay={1.6} color="#ffc27a" /> : null}
  </>;
};
const BigLinks: React.FC<{ x: number; y: number }> = ({ x, y }) => (<><Chain x={x - 1.2} y={y + 1.0} z0={BARGE_DECK + 8.2} n={3} s={0.4} /><Link p={[x - 1.2, y + 1.0, BARGE_DECK + 5.3]} s={0.9} vert ry={90} /><Link p={[x - 1.2, y + 1.0, BARGE_DECK + 3.2]} s={0.9} vert /></>);
/** back light from behind the subject (film-effects version): a bright edge around it */
const Rim: React.FC<{ shot: string }> = ({ shot }) => { const { loc, tgt } = SHOTS[shot]; return <directionalLight color="#bcd6ff" intensity={4} position={b([(tgt[0] - loc[0]) * 3 - 6, (tgt[1] - loc[1]) * 3, 9])} />; };
const SetB: React.FC<{ tod: Tod; todName: string; layer: string; shot: string; rim?: boolean }> = ({ tod, todName, layer, shot, rim }) => {
  const foam = todName === "gale";
  if (layer === "link") return <><Light tod={tod} bg={false} shadow={false} ext={30} at={[-30, 0, 2]} />{rim ? <Rim shot={shot} /> : null}<BigLinks x={-30} y={-2} /></>;
  return <>
    <Light tod={tod} shadow={todName !== "gale"} ext={30} at={[-30, 0, 2]} />
    <Sea tod={tod} rough={foam ? 2.4 : 1} foam={foam} /><Hills col={todName === "night" ? "#0d1620" : "#425447"} />
    <Quay y0={-30} y1={-9.5} cx={-30} />{[-42, -35, -27, -21].map((x) => <Bollard key={x} x={x} y={-9.9} />)}
    <Barge p={[-30, -2, 0]} night={todName === "night"} links={layer !== "nolink"} />
    <TowerStone p={R1} tint="#a99f92" /><TowerStone p={H1} />
  </>;
};
/** top-down workshop bench (hands/props are drawn in 2D over it) */
const SetM: React.FC<{ tod: Tod }> = ({ tod }) => (<>
  <Light tod={{ ...tod, hdr: "studio_kominka_02", i: 0.9, rot: 0, fogF: 0 }} bg={false} shadow ext={1} at={[0, 0, 0]} />
  <TBox p={[0, 0, -0.05]} s={[1.6, 2.2, 0.1]} id="wood_table_worn" tile={0.7} tint="#e6cfae" shadow={false} />
  <Box p={[-0.42, 0.55, 0.004]} s={[0.05, 0.6, 0.008]} c="#c8ccd0" metal={0.8} rough={0.3} /><Cyl p={[0.40, -0.52, 0.01]} r={0.0045} h={0.17} c="#e8b020" horiz />
  <Cyl p={[0.45, 0.62, 0.03]} r={0.07} h={0.07} c="#6a4a2a" rough={0.8} /><Cyl p={[0.45, 0.62, 0.075]} r={0.052} h={0.03} c="#c9ccd2" metal={0.9} rough={0.3} />
  <directionalLight position={[0.3, 1.2, 0.4]} intensity={2.6} color="#fff1da" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-0.8} shadow-camera-right={0.8} shadow-camera-top={0.8} shadow-camera-bottom={-0.8} shadow-camera-near={0.1} shadow-camera-far={4} />
</>);
const chalkTex = (c: CanvasRenderingContext2D, w: number, h: number) => {
  const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#27362f"); g.addColorStop(1, "#1d2a25"); c.fillStyle = g; c.fillRect(0, 0, w, h);
  const r = seeded(9); for (let i = 0; i < 90; i++) { const x = r() * w, y = r() * h, rr = 40 + r() * 120, gg = c.createRadialGradient(x, y, 0, x, y, rr); gg.addColorStop(0, "rgba(220,230,225,.07)"); gg.addColorStop(1, "rgba(220,230,225,0)"); c.fillStyle = gg; c.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
};
const SetCB: React.FC<{ tod: Tod }> = ({ tod }) => {
  const bt = useCanvasTex(1024, 1344, (c) => chalkTex(c, 1024, 1344));
  return <>
    <Light tod={{ ...tod, hdr: "studio_kominka_02", i: 0.8, rot: 1.0, fogF: 0 }} bg={false} shadow={false} />
    <pointLight position={b([-1.0, -2.2, 3.4])} intensity={30} distance={14} decay={1.5} color="#ffe2b8" />
    <TBox p={[0, 1.2, 2.0]} s={[9, 0.3, 5.2]} id="brick_wall_001" tile={1.6} tint="#b08c74" />
    <TBox p={[0, -1.5, -0.05]} s={[9, 6, 0.1]} id="old_wooden_floor_01" tile={1.2} tint="#b89b78" shadow={false} />
    {/* easel board: frame, chalk surface, tray, legs */}
    <Box p={[0, 0.4, 1.9]} s={[2.28, 0.1, 2.88]} c="#5a3a20" rough={0.7} /><mesh position={b([0, 0.34, 1.9])}><planeGeometry args={[2.1, 2.7]} /><meshStandardMaterial map={bt} roughness={0.9} /></mesh>
    <Box p={[0, 0.2, 0.46]} s={[2.28, 0.22, 0.07]} c="#5a3a20" rough={0.7} /><Box p={[-0.8, 0.17, 0.52]} s={[0.12, 0.014, 0.014]} c="#f2f2ec" /><Box p={[-0.6, 0.17, 0.52]} s={[0.08, 0.014, 0.014]} c="#f4d86a" />
    <Box p={[-1.0, 0.45, 0.5]} s={[0.1, 0.1, 1.0]} c="#4a3018" rough={0.8} /><Box p={[1.0, 0.45, 0.5]} s={[0.1, 0.1, 1.0]} c="#4a3018" rough={0.8} />
    <Model id="spinning_wheel_01" p={[-2.6, 0.2, 0]} h={1.3} rz={40} /><Model id="wooden_barrels_01" p={[2.7, 0.0, 0]} h={1.0} /><Model id="metal_tool_chest" p={[2.6, -0.8, 0]} h={0.8} rz={-30} /><Model id="wooden_bookshelf_worn" p={[-3.4, 0.9, 0]} h={2.4} rz={90} />
  </>;
};
export const Launch: React.FC<{ p: V3 }> = ({ p }) => {
  const [x, y] = p;
  return <>
    <Hull p={[x, y, 0]} L={9} beam={2.6} deck={1.1} keel={-0.7} c="#1d4a52" stripe="#d8c9a0" />
    <Box p={[x - 0.4, y, 1.1 + 0.8]} s={[2.6, 2.0, 1.6]} c="#e8e0cc" rough={0.6} /><Box p={[x - 0.4, y, 1.1 + 1.65]} s={[3.0, 2.4, 0.12]} c="#d8c9a0" rough={0.7} />
    {[-1.3, 1.3].map((sx) => <Box key={sx} p={[x - 0.4 + sx, y - 1.06, 1.1 + 0.95]} s={[0.9, 0.04, 0.7]} c="#1c2a34" metal={0.6} rough={0.2} />)}
    <Rail x0={x + 1.4} x1={x + 4.0} y={y - 1.0} z={1.1} h={0.95} n={4} c="#b98a3a" /><Rail x0={x - 4.0} x1={x - 1.8} y={y - 1.0} z={1.1} h={0.95} n={3} c="#b98a3a" /><Rail x0={x + 1.4} x1={x + 4.0} y={y + 1.0} z={1.1} h={0.95} n={4} c="#b98a3a" />
    <Cyl p={[x - 1.7, y + 0.3, 1.1 + 2.3]} r={0.22} h={1.4} c="#b98a3a" metal={0.7} rough={0.35} />
  </>;
};
const SetL: React.FC<{ tod: Tod; layer: string; todName: string }> = ({ tod, layer, todName }) => {
  if (layer === "launch") return <><Light tod={tod} bg={false} shadow ext={20} at={[0, 0, 2]} /><Launch p={[2.6, -1.7, 0]} /></>;
  return <>
    <Light tod={tod} shadow ext={30} at={[0, 0, 2]} />
    <Sea tod={tod} rough={1} /><Hills col={todName === "night" ? "#0d1620" : "#425447"} />
    <Tug p={[0, 3.2, 0]} /><TowerStone p={H1} />
  </>;
};
