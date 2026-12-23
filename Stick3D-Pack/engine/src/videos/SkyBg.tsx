// Backgrounds for the "skyscraper with a hole" Short. three.js + Poly Haven CC0 (fetch: python3 -I tools/polyhaven_fetch.py engine/public/ph).
// One still per shot/layer:  npx remotion still SkyBg public/sk/<name>.png --props='{"shot":"w1","layer":"noR"}' --scale=1.5 --gl=swangle --image-format=png
// layer: "all" (default) | "noR" (no rival tower) | "R" (rival tower only, alpha) | "panel" (cut-out glass panel, alpha) | "fg" / "bg" (terrace shot) | "in" / "out" (office)
import React, { Suspense, useEffect, useMemo, useState } from "react";
import { AbsoluteFill, delayRender, staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useLoader, useThree } from "@react-three/fiber";
import * as THREE from "three";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { b, V3, TBox, Box, Cyl, Model, Decal, Ready, useCanvasTex, rad } from "./TungstenPH";
import { SHOTS, R_TOP, B_DECK, B_OPEN, B_TOP } from "./SkyCams";

/* ---------- curtain-wall facade texture (3.25 x 3.75 m cells, 4 x 4 tile) ---------- */
export const CW = 3.25, CH = 3.75, TILE_W = CW * 4, TILE_H = CH * 4;
const seeded = (s: number) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
const makeFacade = (seed: number, glass: V3, lit: number) => {
  const cv = document.createElement("canvas"); cv.width = 512; cv.height = 512; const c = cv.getContext("2d")!;
  const r = seeded(seed), n = 4, cw = 128, ch = 128, gh = ch * 0.76;
  c.fillStyle = "#222c36"; c.fillRect(0, 0, 512, 512);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = i * cw, y = j * ch, k = 0.88 + r() * 0.24, g = c.createLinearGradient(x, y, x, y + gh);
    const col = (m: number) => `rgb(${Math.min(255, glass[0] * k * m) | 0},${Math.min(255, glass[1] * k * m) | 0},${Math.min(255, glass[2] * k * m) | 0})`;
    g.addColorStop(0, col(1.2)); g.addColorStop(1, col(0.8)); c.fillStyle = g; c.fillRect(x + 2, y + 2, cw - 4, gh - 2);
    if (r() < lit) { c.fillStyle = "rgba(255,232,176,.17)"; c.fillRect(x + 2, y + 2, cw - 4, gh - 2); }
    c.fillStyle = "rgba(255,255,255,.08)"; c.fillRect(x + 2, y + 2, cw - 4, 7);
  }
  c.strokeStyle = "#dfe6eb"; c.lineWidth = 3.5;
  for (let i = 0; i <= n; i++) { c.beginPath(); c.moveTo(i * cw, 0); c.lineTo(i * cw, 512); c.stroke(); }
  for (let j = 0; j < n; j++) { const y = j * ch; c.beginPath(); c.moveTo(0, y); c.lineTo(512, y); c.stroke(); c.beginPath(); c.moveTo(0, y + gh); c.lineTo(512, y + gh); c.stroke(); }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const useFacadeTex = (seed: number, glass: V3, lit = 0.12) => useMemo(() => makeFacade(seed, glass, lit), [seed, glass, lit]);
const PHm: React.FC<{ id: string; w: number; h: number; tile?: number; tint?: string; attach: string }> = ({ id, w, h, tile = 3, tint = "#ffffff", attach }) => {
  const d = useLoader(THREE.TextureLoader, staticFile(`ph/tex/${id}/Diffuse.jpg`));
  const m = useMemo(() => { const t = d.clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(w / tile, h / tile); t.anisotropy = 8; t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; }, [d, w, h, tile]);
  return <meshStandardMaterial attach={attach} map={m} color={tint} roughness={0.85} />;
};
/** facade box (Blender centre p, size s). sides = curtain wall, top/bottom = Poly Haven concrete. */
export const FBox: React.FC<{ p: V3; s: V3; fac: THREE.Texture; top?: string; bottom?: string; topTint?: string; metal?: number }> = ({ p, s, fac, top = "concrete_slab_wall", bottom = "concrete_slab_wall", topTint = "#e4e4e0", metal = 0.5 }) => {
  const tx = useMemo(() => { const t = fac.clone(); t.repeat.set(s[1] / TILE_W, s[2] / TILE_H); t.needsUpdate = true; return t; }, [fac, s]);
  const tz = useMemo(() => { const t = fac.clone(); t.repeat.set(s[0] / TILE_W, s[2] / TILE_H); t.needsUpdate = true; return t; }, [fac, s]);
  return <mesh position={b(p)} castShadow receiveShadow><boxGeometry args={[s[0], s[2], s[1]]} />
    <meshStandardMaterial attach="material-0" map={tx} metalness={metal} roughness={0.22} /><meshStandardMaterial attach="material-1" map={tx} metalness={metal} roughness={0.22} />
    <PHm id={top} w={s[0]} h={s[1]} tint={topTint} attach="material-2" /><PHm id={bottom} w={s[0]} h={s[1]} tint="#a8a8a4" attach="material-3" />
    <meshStandardMaterial attach="material-4" map={tz} metalness={metal} roughness={0.22} /><meshStandardMaterial attach="material-5" map={tz} metalness={metal} roughness={0.22} /></mesh>;
};
/** concrete box: Poly Haven diffuse map only (the normal map made grazing faces go dark), metres per tile */
const Conc: React.FC<{ p: V3; s: V3; tint?: string; id?: string }> = ({ p, s, tint = "#ffffff", id = "concrete_slab_wall" }) => {
  const d = useLoader(THREE.TextureLoader, staticFile(`ph/tex/${id}/Diffuse.jpg`));
  const m = useMemo(() => { const t = d.clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(Math.max(s[0], s[1]) / 4, Math.max(s[2], Math.min(s[0], s[1])) / 4); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; return t; }, [d, s]);
  return <mesh position={b(p)} castShadow receiveShadow><boxGeometry args={[s[0], s[2], s[1]]} /><meshStandardMaterial map={m} color={tint} roughness={0.85} /></mesh>;
};

/* ---------- sky, sun, city ---------- */
const SUN3: V3 = [0.591, 0.683, 0.43]; // three coords of the sun in kloofendal_43d_clear_puresky
const sunDir = (a: number): V3 => [SUN3[0] * Math.cos(a) + SUN3[2] * Math.sin(a), SUN3[1], -SUN3[0] * Math.sin(a) + SUN3[2] * Math.cos(a)];
export const SkyEnv: React.FC<{ hdr?: string; i?: number; bg?: boolean; rot?: number; bgI?: number; fog?: string; fogN?: number; fogF?: number }> = ({ hdr = "kloofendal_43d_clear_puresky", i = 1, bg = true, rot = 0, bgI = 1, fog = "#c9d7e6", fogN = 260, fogF = 2600 }) => {
  const t = useLoader(RGBELoader, staticFile(`ph/hdr/${hdr}.hdr`)), { scene } = useThree();
  useEffect(() => {
    t.mapping = THREE.EquirectangularReflectionMapping; scene.environment = t; scene.environmentIntensity = i; scene.environmentRotation.set(0, rot, 0);
    if (bg) { scene.background = t; scene.backgroundIntensity = bgI; scene.backgroundRotation.set(0, rot, 0); } else scene.background = null;
    scene.fog = fogF > 0 ? new THREE.Fog(fog, fogN, fogF) : null;
  }, [t, scene, i, bg, rot, bgI, fog, fogN, fogF]);
  return null;
};
export const Sun: React.FC<{ c: V3; rot?: number; i?: number; ext?: number; col?: string }> = ({ c, rot = 0, i = 3.2, ext = 70, col = "#fff1da" }) => {
  const d = sunDir(rot), tgt = useMemo(() => { const o = new THREE.Object3D(); o.position.set(...b(c)); return o; }, [c]);
  return <><primitive object={tgt} /><directionalLight color={col} intensity={i} position={[b(c)[0] + d[0] * 300, b(c)[1] + d[1] * 300, b(c)[2] + d[2] * 300]} target={tgt} castShadow={true}
    shadow-mapSize={[4096, 4096]} shadow-camera-left={-ext} shadow-camera-right={ext} shadow-camera-top={ext} shadow-camera-bottom={-ext} shadow-camera-near={10} shadow-camera-far={800} shadow-bias={-0.0003} shadow-normalBias={0.05} /></>;
};
/** distant city blocks (kept out of the street canyon so the two towers stay readable) */
export const City: React.FC<{ keepClear?: boolean; seed?: number; maxH?: number }> = ({ keepClear = true, seed = 7, maxH = 112 }) => {
  const fac = [useFacadeTex(11, [120, 150, 175]), useFacadeTex(12, [150, 160, 170], 0.05), useFacadeTex(13, [110, 135, 150], 0.15), useFacadeTex(14, [175, 178, 172], 0.04)];
  const list = useMemo(() => {
    const r = seeded(seed), out: { p: V3; s: V3; f: number }[] = [];
    for (let k = 0; k < 520; k++) {
      const w = 14 + r() * 30, d = 14 + r() * 30, h = 22 + Math.pow(r(), 1.6) * (maxH - 22), x = -900 + r() * 1300, y = -520 + r() * 1500;
      if (keepClear && Math.abs(y) < 62 && x > -60) continue;                 // street canyon east of the towers
      if (Math.abs(x) < 70 && Math.abs(y) < 62) continue;                      // the towers themselves
      if (Math.abs(y) < 62 && x > -60) continue;
      out.push({ p: [x, y, h / 2], s: [w, d, h], f: Math.floor(r() * 4) });
    }
    return out;
  }, [seed, maxH, keepClear]);
  return <>{list.map((q, i) => <FBox key={i} p={q.p} s={q.s} fac={fac[q.f]} topTint="#9a9a96" metal={0.3} />)}
    <mesh position={b([0, 0, -0.2])} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[6000, 6000]} /><meshStandardMaterial color="#6f7a86" roughness={0.95} /></mesh></>;
};

/* ---------- the two towers ---------- */
const Cell = { w: CW, h: CH };
void Cell;
const ROOF_P = 1.1;
const Parapet: React.FC<{ cx: number; cy: number; z: number; w: number; d: number; skip?: string }> = ({ cx, cy, z, w, d, skip = "" }) => (<>
  {!skip.includes("n") ? <Conc p={[cx, cy + d / 2 - 0.15, z + ROOF_P / 2]} s={[w, 0.3, ROOF_P]} tint="#f2f0ea" id="concrete_slab_wall" /> : null}
  {!skip.includes("s") ? <Conc p={[cx, cy - d / 2 + 0.15, z + ROOF_P / 2]} s={[w, 0.3, ROOF_P]} tint="#f2f0ea" id="concrete_slab_wall" /> : null}
  {!skip.includes("e") ? <Conc p={[cx + w / 2 - 0.15, cy, z + ROOF_P / 2]} s={[0.3, d, ROOF_P]} tint="#f2f0ea" id="concrete_slab_wall" /> : null}
  {!skip.includes("w") ? <Conc p={[cx - w / 2 + 0.15, cy, z + ROOF_P / 2]} s={[0.3, d, ROOF_P]} tint="#f2f0ea" id="concrete_slab_wall" /> : null}</>);
export const TowerR: React.FC<{ fac: THREE.Texture }> = ({ fac }) => (<>
  <FBox p={[0, -24, R_TOP / 2]} s={[26, 26, R_TOP]} fac={fac} top="concrete_slab_wall" topTint="#d8d6d0" />
  <Parapet cx={0} cy={-24} z={R_TOP} w={26} d={26} />
  <RoofTerrace />
</>);
/** rival's rooftop terrace: deck, planters, umbrella, bulkhead, AC units, mast */
export const RoofTerrace: React.FC<{ cafe?: boolean }> = ({ cafe = true }) => (<>
  <TBox p={[0, -24, R_TOP + 0.03]} s={[24.6, 24.6, 0.06]} id="laminate_floor_02" tile={1.8} tint="#e6d6bc" shadow={false} />
  <Conc p={[0, -33, R_TOP + 1.7]} s={[9, 5, 3.4]} tint="#bdb9b0" />
  <Model id="exterior_aircon_unit" p={[9.5, -34.5, R_TOP]} h={1.3} /><Model id="exterior_aircon_unit" p={[7.4, -34.5, R_TOP]} h={1.3} />
  <Cyl p={[-10, -34.5, R_TOP + 5]} r={0.07} h={10} c="#9aa0a6" metal={0.8} />
  {[-11.5, -8, -4.5, -1, 2.5, 6, 9.5].map((x) => <group key={x}><Model id="planter_box_01" p={[x, -11.9, R_TOP]} h={0.65} /><Model id="potted_plant_01" p={[x, -11.9, R_TOP + 0.6]} h={1.15} /></group>)}
  {cafe ? <>
    <Model id="round_wooden_table_01" p={[-4.0, -14.8, R_TOP]} h={0.75} />
    <Cyl p={[-4.0, -14.8, R_TOP + 1.2]} r={0.03} h={2.4} c="#6a5a4a" /><mesh position={b([-4.0, -14.8, R_TOP + 2.45])} castShadow><coneGeometry args={[1.6, 0.5, 24]} /><meshStandardMaterial color="#e8dcc0" roughness={0.9} /></mesh>
    <Model id="outdoor_table_chair_set_01" p={[-12.0, -13.6, R_TOP]} h={0.95} rz={160} />
  </> : null}
</>);
const MAST = (z: number) => <Cyl p={[0, 24, z + 6]} r={0.18} h={12} c="#c8ccd0" metal={0.9} rough={0.3} />;
export const TowerB: React.FC<{ fac: THREE.Texture }> = ({ fac }) => (<>
  <FBox p={[0, 24, B_DECK / 2]} s={[26, 26, B_DECK]} fac={fac} top="concrete_slab_wall" topTint="#b9bbc0" />
  {([-10, 10] as number[]).flatMap((x) => ([14, 34] as number[]).map((y) => <Conc key={`${x}${y}`} p={[x, y, B_DECK + B_OPEN / 2]} s={[6, 6, B_OPEN]} />))}
  <FBox p={[0, 24, B_DECK + B_OPEN + (B_TOP - B_DECK - B_OPEN) / 2]} s={[26, 26, B_TOP - B_DECK - B_OPEN]} fac={fac} top="concrete_slab_wall" topTint="#d8d6d0" />
  <Parapet cx={0} cy={24} z={B_TOP} w={26} d={26} />{MAST(B_TOP)}
</>);

/* ---------- decks for the builder (set d) ---------- */
const DeckProps: React.FC = () => (<>
  <Model id="metal_office_desk" p={[4.6, 21, B_DECK]} h={0.78} rz={-90} />
  <Model id="flood_lights" p={[-8.4, 14, B_DECK]} h={1.7} rz={20} />
  <Model id="wooden_crate_01" p={[-3.6, 25, B_DECK]} h={0.55} rz={15} /><Model id="cardboard_box_01" p={[-2.9, 25.6, B_DECK]} h={0.5} rz={-10} />
  <Model id="metal_tool_chest" p={[5.0, 25, B_DECK]} h={0.9} rz={-90} />
  <Model id="potted_plant_01" p={[-6.2, 13.2, B_DECK]} h={1.4} />
  {/* safety rail along the opening */}
  {[-6.4, -3.2, 0, 3.2, 6.4].map((x) => <Cyl key={x} p={[x, 12.0, B_DECK + 0.55]} r={0.035} h={1.1} c="#bfc4c8" metal={0.85} rough={0.3} />)}
  <Cyl p={[0, 12.0, B_DECK + 1.1]} r={0.04} h={13} c="#bfc4c8" metal={0.85} rough={0.3} horiz /><Cyl p={[0, 12.0, B_DECK + 0.6]} r={0.03} h={13} c="#bfc4c8" metal={0.85} rough={0.3} horiz />
</>);

/* ---------- sets ---------- */
const SetW: React.FC<{ layer: string; shot: string }> = ({ layer, shot }) => {
  const R = useFacadeTex(21, [96, 134, 160], 0.1), B = useFacadeTex(22, [86, 124, 152], 0.1);
  const alphaOnly = layer === "R" || layer === "panel", c: V3 = shot === "w3" ? [0, -24, 130] : [0, 20, 130];
  return <>
    <SkyEnv bg={!alphaOnly} i={1.0} />
    <Sun c={c} ext={shot === "w1" ? 95 : 60} />
    {!alphaOnly ? <City /> : null}
    {layer !== "R" && layer !== "panel" && shot !== "w3" ? <TowerB fac={B} /> : null}
    {layer !== "noR" && layer !== "panel" ? <TowerR fac={R} /> : null}
    {layer === "panel" ? <FBox p={[13.2, 24, B_DECK + B_OPEN / 2]} s={[0.5, 14, B_OPEN]} fac={B} metal={0.5} /> : null}
  </>;
};
const SetT: React.FC<{ layer: string }> = ({ layer }) => {
  const B = useFacadeTex(22, [86, 124, 152], 0.1), R = useFacadeTex(21, [96, 134, 160], 0.1);
  const fg = layer === "fg";
  return <>
    <SkyEnv bg={!fg} i={1.0} />
    <Sun c={[0, 0, 150]} ext={90} />
    {!fg ? <><City /><TowerB fac={B} /></> : <TowerR fac={R} />}
  </>;
};
const SetD: React.FC = () => {
  const R = useFacadeTex(21, [96, 134, 160], 0.1), B = useFacadeTex(22, [86, 124, 152], 0.1);
  return <>
    <SkyEnv i={1.7} rot={1.85} /><hemisphereLight args={["#ffffff", "#c9b8a2", 0.55]} />
    <Sun c={[0, 24, 141]} rot={1.85} ext={26} i={3.0} />
    <City /><TowerB fac={B} /><TowerR fac={R} /><DeckProps />
  </>;
};


/* ---------- office on R's top floor (z0 = 146.25): "in" = room with open windows (alpha), "out" = the world seen through them ---------- */
const OZ = 146.25, OC = OZ + 3.5;
const Office: React.FC = () => {
  const exit = useCanvasTex(256, 96, (c) => { c.fillStyle = "#0e5a2a"; c.fillRect(0, 0, 256, 96); c.fillStyle = "#eafbe8"; c.font = "bold 66px Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("EXIT", 128, 50); });
  const bays = [-13, -7.8, -2.6, 2.6, 8.4];
  return <>
    <hemisphereLight args={["#fffaf2", "#c8b8a0", 2.3]} />
    {[[2, -20], [8, -20], [2, -15], [8, -15]].map(([x, y]) => <pointLight key={`${x}${y}`} position={b([x, y, OC - 0.5])} intensity={14} distance={18} decay={1.6} color="#fff0d8" />)}
    <TBox p={[0, -24, OZ - 0.05]} s={[26, 26, 0.1]} id="laminate_floor_02" tile={2.4} tint="#e2d4bc" shadow={false} />
    <Box p={[0, -24, OC + 0.05]} s={[26, 26, 0.1]} c="#efede6" rough={0.9} />
    {[-6, 0, 6, 12].flatMap((x) => [-21, -16].map((y) => <Box key={`${x}${y}`} p={[x, y, OC - 0.02]} s={[2.4, 1.2, 0.04]} c="#ffffff" emit="#fff6e0" />))}
    {/* north wall = window wall (openings, no glass) with a solid stair-core segment at the east end */}
    <Box p={[0, -11, OZ + 0.45]} s={[26, 0.4, 0.9]} c="#d8d4c8" rough={0.9} /><Box p={[0, -11, OC - 0.25]} s={[26, 0.4, 0.5]} c="#d8d4c8" rough={0.9} />
    {bays.map((x) => <Box key={x} p={[x, -11, OZ + 1.75]} s={[0.3, 0.45, 2.6]} c="#c9ced2" rough={0.35} metal={0.6} />)}
    <TBox p={[10.9, -11, OZ + 1.75]} s={[4.6, 0.4, 3.5]} id="painted_plaster_wall" tile={2} tint="#e8e4d8" shadow={false} />
    <Box p={[10.9, -11.22, OZ + 1.05]} s={[1.5, 0.08, 2.1]} c="#34503f" rough={0.6} /><Box p={[10.9, -11.27, OZ + 1.05]} s={[1.3, 0.04, 1.9]} c="#3f5e49" rough={0.5} />
    <Box p={[10.9, -11.27, OZ + 2.38]} s={[1.0, 0.04, 0.36]} c="#0e5a2a" emit="#1fa050" /><Decal p={[10.9, -11.3, OZ + 2.38]} w={0.92} h={0.32} tex={exit} wall />
    {/* desks along the windows + plants */}
    {[-6, -1.2, 3.6].map((x) => <group key={x}><Model id="metal_office_desk" p={[x, -12.6, OZ]} h={0.75} rz={180} /><Box p={[x, -12.4, OZ + 1.0]} s={[0.55, 0.04, 0.34]} c="#16181c" metal={0.3} rough={0.3} /><Cyl p={[x, -12.4, OZ + 0.85]} r={0.03} h={0.2} c="#222" /></group>)}
    <Model id="potted_plant_01" p={[7.2, -12.2, OZ]} h={1.5} />
    {/* water cooler stand (jug is drawn in 2D so it can slosh) */}
    <Box p={[5.4, -13.6, OZ + 0.5]} s={[0.42, 0.42, 1.0]} c="#f0f0ec" rough={0.5} /><Box p={[5.4, -13.82, OZ + 0.95]} s={[0.32, 0.02, 0.12]} c="#6aa8e0" />
    <Model id="wooden_crate_01" p={[-6, -17.5, OZ]} h={0.5} /><Model id="cardboard_box_01" p={[-5.3, -18.1, OZ]} h={0.45} />
    <Box p={[0, -37, OZ + 1.75]} s={[26, 0.3, 3.5]} c="#e4e0d4" rough={0.9} /><Box p={[13, -24, OZ + 1.75]} s={[0.3, 26, 3.5]} c="#e4e0d4" rough={0.9} /><Box p={[-13, -24, OZ + 1.75]} s={[0.3, 26, 3.5]} c="#e4e0d4" rough={0.9} />
  </>;
};
const SetO: React.FC<{ layer: string }> = ({ layer }) => {
  const B = useFacadeTex(22, [86, 124, 152], 0.1), inn = layer === "in";
  return inn ? <Office /> : <><SkyEnv bg i={1.0} /><Sun c={[0, 0, 148]} ext={90} /><City /><TowerB fac={B} /></>;
};
const TeaSet: React.FC = () => {
  const prof = useMemo(() => [[0, 0.0], [0.07, 0.0], [0.085, 0.006], [0.088, 0.012], [0.07, 0.014], [0.03, 0.016], [0.0, 0.016]].map(([x, y]) => new THREE.Vector2(x, y)), []);
  const cup = useMemo(() => [[0.0, 0.0], [0.03, 0.0], [0.042, 0.012], [0.05, 0.035], [0.056, 0.066], [0.0545, 0.066], [0.048, 0.036], [0.04, 0.016], [0.0, 0.012]].map(([x, y]) => new THREE.Vector2(x, y)), []);
  const tea = useCanvasTex(256, 256, (c) => { const g = c.createRadialGradient(110, 100, 10, 128, 128, 128); g.addColorStop(0, "#c88a3c"); g.addColorStop(0.6, "#9a5a22"); g.addColorStop(1, "#5a2e10"); c.fillStyle = g; c.fillRect(0, 0, 256, 256); });
  return <>
    <SkyEnv hdr="studio_kominka_02" bg={false} i={0.9} fogF={0} />
    <TBox p={[0, 0, -0.05]} s={[1.2, 1.4, 0.1]} id="wood_table_001" tile={0.45} tint="#f0d4b0" shadow={false} />
    <mesh position={b([0, 0, 0.006])} castShadow receiveShadow><latheGeometry args={[prof, 48]} /><meshPhysicalMaterial color="#f6f3ec" roughness={0.18} clearcoat={0.6} side={THREE.DoubleSide} /></mesh>
    <mesh position={b([0, 0, 0.022])} castShadow receiveShadow><latheGeometry args={[cup, 48]} /><meshPhysicalMaterial color="#f6f3ec" roughness={0.18} clearcoat={0.6} side={THREE.DoubleSide} /></mesh>
    <mesh position={b([0, 0, 0.0795])} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.0505, 64]} /><meshBasicMaterial map={tea} /></mesh>
    <mesh position={b([0.062, 0, 0.062])} rotation={[0, 0, 0]} castShadow><torusGeometry args={[0.02, 0.0065, 12, 28]} /><meshPhysicalMaterial color="#f6f3ec" roughness={0.18} clearcoat={0.6} /></mesh>
    <Spot3 />
  </>;
};
const Spot3: React.FC = () => <><directionalLight position={[0.2, 1.2, 0.5]} intensity={2.6} color="#fff1da" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-0.3} shadow-camera-right={0.3} shadow-camera-top={0.3} shadow-camera-bottom={-0.3} shadow-camera-near={0.1} shadow-camera-far={3} /></>;
const BpSet: React.FC = () => {
  const paper = useCanvasTex(512, 512, (c) => { const g = c.createLinearGradient(0, 0, 512, 512); g.addColorStop(0, "#1f4f8c"); g.addColorStop(1, "#173f74"); c.fillStyle = g; c.fillRect(0, 0, 512, 512); for (let i = 0; i < 1800; i++) { c.fillStyle = `rgba(255,255,255,${Math.random() * 0.03})`; c.fillRect(Math.random() * 512, Math.random() * 512, 2, 2); } });
  return <>
    <SkyEnv hdr="studio_kominka_02" bg={false} i={0.9} fogF={0} />
    <TBox p={[0, 0, -0.05]} s={[1.6, 2.2, 0.1]} id="wood_table_001" tile={0.7} tint="#e8cba6" shadow={false} />
    <mesh position={b([0, 0, 0.003])} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[0.6, 1.0]} /><meshStandardMaterial map={paper} roughness={0.85} /></mesh>
    <Cyl p={[0.27, -0.46, 0.008]} r={0.0045} h={0.17} c="#e8b020" horiz /><Box p={[-0.36, 0.1, 0.006]} s={[0.04, 0.9, 0.006]} c="#c8ccd0" metal={0.8} rough={0.3} />
    <Spot3 />
  </>;
};

const CamRig: React.FC<{ shot: string }> = ({ shot }) => {
  const { camera, gl } = useThree(), s = SHOTS[shot];
  useEffect(() => {
    const c = camera as THREE.PerspectiveCamera, f = (s.lens / 36) * 720;
    c.fov = (2 * Math.atan(640 / f) * 180) / Math.PI; c.near = 0.05; c.far = 4000; c.position.set(...b(s.loc)); c.up.set(0, 1, 0); if (Math.abs(s.loc[0] - s.tgt[0]) + Math.abs(s.loc[1] - s.tgt[1]) < 1e-3) c.up.set(0, 0, -1); c.lookAt(...b(s.tgt)); c.updateProjectionMatrix();
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0; gl.shadowMap.type = THREE.PCFSoftShadowMap; void rad; void Box; void Decal; void useCanvasTex;
  }, [camera, gl, s]);
  return null;
};
export const SkyBg: React.FC<{ shot: string; layer?: string }> = ({ shot, layer = "all" }) => {
  const [h] = useState(() => delayRender("polyhaven assets", { timeoutInMilliseconds: 180000 })), set = SHOTS[shot].set, alpha = ["R", "panel", "fg", "in"].includes(layer);
  return <AbsoluteFill style={{ background: alpha ? "transparent" : "#000" }}>
    <ThreeCanvas width={720} height={1280} shadows gl={{ antialias: true, alpha: true, preserveDrawingBuffer: true }} camera={{ fov: 50 }}>
      <CamRig shot={shot} />
      <Suspense fallback={null}>
        {set === "w" ? <SetW layer={layer} shot={shot} /> : set === "t" ? <SetT layer={layer} /> : set === "d" ? <SetD /> : set === "o" ? <SetO layer={layer} /> : set === "m" ? <TeaSet /> : <BpSet />}
        <Ready h={h} />
      </Suspense>
    </ThreeCanvas>
  </AbsoluteFill>;
};
