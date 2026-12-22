// Backgrounds for the lacquer / nocebo Short (Japan, 1960s school experiment room). three.js + Poly Haven CC0 (fetch: python3 -I tools/polyhaven_fetch.py engine/public/ph).
// One still per shot:  npx remotion still LacquerBg public/lq/<shot>.png --props='{"shot":"<shot>"}' --scale=1.5 --gl=swangle
// In-world text (proofread): CHESTNUT, LACQUER (paper tags on the two leaf trays).
import React, { Suspense, useEffect, useState } from "react";
import { AbsoluteFill, delayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { b, V3, TBox, Box, Cyl, Model, Decal, Env, Spot, Lamp, Ready, useCanvasTex, rad } from "./TungstenPH";
import { SHOTS } from "./LacquerCams";
import { paintLeaf } from "./LacquerLeaves";

const Tag: React.FC<{ p: V3; text: string; rz?: number }> = ({ p, text, rz = 0 }) => {
  const tex = useCanvasTex(300, 110, (c) => { c.fillStyle = "#f3ecd6"; c.fillRect(0, 0, 300, 110); c.strokeStyle = "#7a5a2a"; c.lineWidth = 6; c.strokeRect(5, 5, 290, 100);
    c.fillStyle = "#2a1a0a"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "bold 46px Georgia"; c.fillText(text, 150, 58); });
  return <Decal p={p} w={0.16} h={0.06} tex={tex} rz={rz} />;
};
/** wooden tray holding leaves (decal canvas) */
const Tray: React.FC<{ p: V3; kind: "chestnut" | "lacquer"; tag: string; s?: number }> = ({ p, kind, tag, s = 1 }) => {
  const tex = useCanvasTex(512, 320, (c) => { c.clearRect(0, 0, 512, 320);
    [[0.35, 0.4, -0.5, 150], [0.55, 0.62, 0.25, 160], [0.3, 0.75, 0.9, 140], [0.62, 0.3, -1.0, 150]].forEach(([fx, fy, r, sz]) => paintLeaf(c, kind, 512 * (fx as number) - 60, 320 * (fy as number), r as number, sz as number)); });
  return <group>
    <TBox p={[p[0], p[1], p[2] + 0.015 * s]} s={[0.36 * s, 0.24 * s, 0.03 * s]} id="fine_grained_wood" tile={0.5} tint="#c8a074" />
    <Box p={[p[0], p[1], p[2] + 0.031 * s]} s={[0.33 * s, 0.21 * s, 0.004]} c="#6a4a2a" rough={0.8} />
    <Decal p={[p[0], p[1], p[2] + 0.035 * s]} w={0.32 * s} h={0.2 * s} tex={tex} transparent />
    <Tag p={[p[0], p[1] - 0.2 * s, p[2] + 0.002]} text={tag} />
  </group>;
};
const Window: React.FC<{ x: number }> = ({ x }) => (<>
  <Box p={[x, 3.52, 1.8]} s={[1.7, 0.08, 1.5]} c="#3a2a1a" rough={0.7} />
  <Box p={[x, 3.47, 1.8]} s={[1.5, 0.02, 1.3]} c="#e6f0ff" rough={0.1} emit="#cfe4ff" />
  <Box p={[x, 3.44, 1.8]} s={[0.05, 0.05, 1.3]} c="#3a2a1a" /><Box p={[x - 0.37, 3.44, 1.8]} s={[0.04, 0.05, 1.3]} c="#3a2a1a" /><Box p={[x + 0.37, 3.44, 1.8]} s={[0.04, 0.05, 1.3]} c="#3a2a1a" />
  <Box p={[x, 3.44, 1.8]} s={[1.5, 0.05, 0.05]} c="#3a2a1a" />
  <Box p={[x, 3.4, 1.1]} s={[1.8, 0.2, 0.05]} c="#4a3624" rough={0.6} />
  <pointLight position={b([x, 3.0, 1.8])} intensity={2.4} color="#dcecff" distance={7} decay={1.6} />
</>);
const Desk: React.FC<{ w: number; trays?: boolean }> = ({ w, trays }) => (<>
  <TBox p={[0, 1.2, 0.74]} s={[w, 0.85, 0.05]} id="fine_grained_wood" tile={0.8} tint="#f0d0a8" />
  <TBox p={[0, 0.8, 0.36]} s={[w - 0.04, 0.04, 0.7]} id="dark_wood" tile={0.8} tint="#9a7a58" />
  <TBox p={[-w / 2 + 0.03, 1.2, 0.36]} s={[0.04, 0.8, 0.7]} id="dark_wood" tile={0.8} tint="#9a7a58" />
  <TBox p={[w / 2 - 0.03, 1.2, 0.36]} s={[0.04, 0.8, 0.7]} id="dark_wood" tile={0.8} tint="#9a7a58" />
  <TBox p={[0, 1.58, 0.36]} s={[w - 0.04, 0.04, 0.7]} id="dark_wood" tile={0.8} tint="#9a7a58" />
  {trays ? <><Tray p={[-0.55, 1.45, 0.765]} kind="chestnut" tag="CHESTNUT" /><Tray p={[0.55, 1.45, 0.765]} kind="lacquer" tag="LACQUER" /></> : null}
</>);
const Room: React.FC<{ long?: boolean }> = ({ long }) => (<>
  <Env hdr="studio_kominka_02" i={0.5} />
  <TBox p={[0, 3, -0.05]} s={[16, 16, 0.1]} id="wood_floor_worn" tile={1.6} tint="#9a8c7a" shadow={false} />
  <TBox p={[0, 3.65, 1.6]} s={[14, 0.1, 3.2]} id="painted_plaster_wall" tile={1.5} tint="#b8c8ac" shadow={false} />
  <TBox p={[0, 3.58, 0.55]} s={[14, 0.04, 1.1]} id="dark_paneled_wood" tile={1.0} tint="#b89870" />
  <Box p={[0, 3.56, 1.12]} s={[14, 0.06, 0.05]} c="#4a3624" rough={0.6} />
  <TBox p={[0, 2, 3.25]} s={[14, 14, 0.1]} id="painted_plaster_wall" tile={1.5} tint="#ddd6c2" shadow={false} />
  <TBox p={[-3.4, 2, 1.6]} s={[0.1, 14, 3.2]} id="painted_plaster_wall" tile={1.5} tint="#aebba2" shadow={false} />
  <TBox p={[4.2, 2, 1.6]} s={[0.1, 14, 3.2]} id="painted_plaster_wall" tile={1.5} tint="#aebba2" shadow={false} />
  <Window x={-1.3} />
  {/* blackboard */}
  <Box p={[1.45, 3.52, 1.78]} s={[2.4, 0.04, 1.1]} c="#223a2e" rough={0.95} />
  <Box p={[1.45, 3.5, 2.35]} s={[2.5, 0.06, 0.06]} c="#5a4028" /><Box p={[1.45, 3.5, 1.21]} s={[2.5, 0.08, 0.06]} c="#5a4028" />
  <Box p={[0.2, 3.5, 1.78]} s={[0.06, 0.06, 1.18]} c="#5a4028" /><Box p={[2.7, 3.5, 1.78]} s={[0.06, 0.06, 1.18]} c="#5a4028" />
  <Model id="vintage_cabinet_01" p={[-2.7, 3.2, 0]} h={1.9} />
  <Model id="potted_plant_01" p={[3.3, 3.1, 0]} h={1.0} />
  {long ? <Desk w={3.6} /> : <><Desk w={1.7} trays /><Model id="SchoolChair_01" p={[0, 2.0, 0]} h={0.85} rz={180} /></>}
  <Lamp x={-0.4} y={1.6} ceil={3.2} /><Lamp x={1.4} y={1.6} ceil={3.2} />
  <Spot p={[0, -3, 3.0]} t={[0, 1.0, 1.0]} i={26} a={0.9} />
  <Spot p={[-3, 0, 2.6]} t={[0, 1.2, 1.0]} i={9} c="#ffd8b0" />
  <Spot p={[3, -1, 2.6]} t={[0.5, 1.2, 1.2]} i={6} c="#c8d8ff" />
</>);
const Macro: React.FC = () => (<>
  <Env hdr="studio_kominka_02" i={0.6} />
  <TBox p={[0, 0, -0.05]} s={[4, 4, 0.1]} id="fine_grained_wood" tile={0.8} tint="#f0d0a8" shadow={false} />
  <Tray p={[-0.28, -0.135, 0.0]} kind="chestnut" tag="CHESTNUT" s={1.05} /><Tray p={[0.28, -0.135, 0.0]} kind="lacquer" tag="LACQUER" s={1.05} />
  <Box p={[0.05, -0.88, 0.006]} s={[0.24, 0.32, 0.012]} c="#6a4a2a" rough={0.8} /><Box p={[0.05, -0.88, 0.014]} s={[0.21, 0.28, 0.004]} c="#f4efe0" rough={0.9} />
  <Cyl p={[0.28, -0.92, 0.012]} r={0.006} h={0.15} c="#2a2a2a" horiz />
  <Spot p={[0, -0.4, 2.2]} t={[0, 0, 0]} i={20} a={0.7} />
</>);

const CamRig: React.FC<{ shot: string }> = ({ shot }) => {
  const { camera, gl } = useThree(), s = SHOTS[shot];
  useEffect(() => {
    const c = camera as THREE.PerspectiveCamera, f = (s.lens / 36) * 720;
    c.fov = (2 * Math.atan(640 / f) * 180) / Math.PI; c.near = 0.02; c.far = 60; c.position.set(...b(s.loc)); c.up.set(0, 1, 0); c.lookAt(...b(s.tgt)); c.updateProjectionMatrix();
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0; gl.shadowMap.type = THREE.PCFSoftShadowMap; void rad;
  }, [camera, gl, s]);
  return null;
};
export const LacquerBg: React.FC<{ shot: string }> = ({ shot }) => {
  const [h] = useState(() => delayRender("polyhaven assets", { timeoutInMilliseconds: 120000 })), set = SHOTS[shot].set;
  return <AbsoluteFill style={{ background: "#000" }}>
    <ThreeCanvas width={720} height={1280} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 50 }}>
      <CamRig shot={shot} />
      <Suspense fallback={null}>{set === "macro" ? <Macro /> : <Room long={set === "class"} />}<Ready h={h} /></Suspense>
    </ThreeCanvas>
  </AbsoluteFill>;
};
