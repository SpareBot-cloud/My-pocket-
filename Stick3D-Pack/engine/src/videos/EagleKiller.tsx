// "The eagle killer" (Aetokthonos hydrillicola; Arkansas bald eagle deaths, Susan Wilde) — 9:16 720x1280 30fps, 16 scenes, timed on Arghya's voiceover.
// In-world text only: calendar JAN 1995, tally board EAGLES 29, lake sign DEGRAY LAKE / ARKANSAS, vet board BULLETS / DISEASE,
// lab screen TOXIN 0 -> TOXIN !, bottle BROMIDE, chalkboard "Aetokthonos hydrillicola" = EAGLE KILLER, tank WEED KILLER.
// No gore: the impact is a squash + stars, sick eagles slump, death is an empty perch.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, CanvasPlane, Shadow, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Sign, Calendar, Clock, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, Glow, Plant, Shelf, Lamp, Cabinet, Dust, Frame, Shaft } from "../style/props";
import { Cam, Key, FaceGroup, hand, Arrow3D, Stars } from "../style/extra";
import { Eagle, EagleO, Coot, Snag, SNAG_PERCH, Cliff, Pine, Lake, Hydrilla, Microscope, Flask, Dropper, SprayBoat, Feather } from "../style/eagle";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const pop = Easing.out(Easing.back(2.2));
const wilde: Look = { skin: "#f3ddc6", body: "#f4f4f0", outfit: "blazer", shirt: "#4a7ac8", hair: "bob", hairColor: "#b8864a", glasses: true, hat: "#2a8a6a", shoe: INK };
const bio: Look = { skin: "#e8c4a0", body: "#5a6a3a", outfit: "shirt", shirt: "#c8b888", hair: "short", hairColor: "#3a2a1a", hat: "#5a6a3a", shoe: "#3a2a1a" };
const vet: Look = { skin: "#d8a880", body: "#2a9a90", outfit: "shirt", shirt: "#2a9a90", hair: "short", hairColor: "#1a1008", glasses: true, hat: "#2a9a90", shoe: INK };
const tech: Look = { skin: "#e8c4a0", body: "#f4f4f0", outfit: "blazer", shirt: "#c84a6a", hair: "swept", hairColor: "#2a1a10", hat: "#c84a6a", shoe: INK };
const EH = 2.6; // eagle sprite height
const sky = (t: number, top = "#5a9ad8", bottom = "#f4d8b0") => <Stars p={[0, 8, -45]} s={[120, 60]} t={t} top={top} bottom={bottom} n={0} />;
const Shore: React.FC<{ t: number; dusk?: boolean }> = ({ t, dusk }) => (<>
  <Floor kind="carpet" a="#6a7a3a" b="#607034" />
  <Lake t={t} z={-26} d={40} dusk={dusk} color={dusk ? "#3a5a8a" : "#2f78a8"} />
  {[[-7, -9], [-4.6, -10.5], [6.5, -9.5], [9, -11], [-10, -12], [3.2, -13]].map(([x, z], i) => <Pine key={i} p={[x, 0, z - 6]} s={1.3 + (i % 3) * 0.3} />)}
  <Box p={[0, 0.6, -40]} s={[120, 3, 4]} color={dusk ? "#2a3a4a" : "#3a6a4a"} line={0} />
</>);

/* S1 0 – 5.17  the eagle dives for its perch, misses completely and slams into a wall of rock */
const SNP: V3 = [-1.4, 0, -1.6], PERCH = SNAG_PERCH(SNP), FACE_X = 3.2, EZ = -0.8;
const K1: Key[] = [{ t: 0, pos: [-3.0, 2.2, 9.5], look: [-3.4, 6.0, -1], fov: 58 }, { t: 1.8, pos: [-0.8, 3.4, 8.0], look: [0.2, 3.6, -1], fov: 54 }, { t: 3.3, pos: [0.4, 3.0, 7.2], look: [1.4, 2.8, -1], fov: 52 }, { t: 5.3, pos: [1.2, 1.4, 4.6], look: [1.6, 0.5, -1], fov: 46 }];
const eagleS1 = (t: number): { p: V3; o: EagleO } => {
  if (t < 1.9) { const k = seg(t, 0, 1.9, Easing.in(Easing.quad)), fl = seg(t, 1.45, 1.9, io);
    return { p: [lerp(-5.2, PERCH[0] + 0.1, k), lerp(7.6, PERCH[1] + 0.7, Easing.out(Easing.quad)(k)), EZ], o: { fold: lerp(0.55, 0, fl), flap: lerp(0.6, 1, fl), tilt: lerp(0.55, -0.35, fl), legs: lerp(0.1, 1, fl), talon: fl, mood: "fierce" } }; }
  if (t < 2.7) { const k = seg(t, 1.9, 2.7, Easing.linear), grab = seg(t, 2.1, 2.3);
    return { p: [lerp(PERCH[0] + 0.1, 1.2, k), PERCH[1] + 0.7 - k * 0.5, EZ], o: { flap: Math.sin(t * 22), tilt: -0.2, legs: 1, talon: 1 - grab, mood: t > 2.3 ? "shock" : "fierce" } }; }
  if (t < 3.45) { const k = seg(t, 2.7, 3.45, Easing.in(Easing.quad));
    return { p: [lerp(1.2, FACE_X - 0.95, k), PERCH[1] + 0.2 - k * 0.5, EZ], o: { flap: Math.sin(t * 30), tilt: 0.05, legs: 0.6, mood: "shock" } }; }
  const k = seg(t, 3.45, 4.35, Easing.in(Easing.quad)), sq = 1 - seg(t, 3.45, 3.7);
  if (t < 4.35) return { p: [lerp(FACE_X - 0.95 - 0.08 * sq, 1.5, k), lerp(PERCH[1] - 0.3, 0.27, k), EZ], o: { fold: 0.2, flap: -0.6, tilt: lerp(0.4, 1.9, k) + sq * 0.1, legs: 0.2, mood: "dazed", stars: seg(t, 3.5, 3.8), t: t * 30 } };
  const b = seg(t, 4.35, 4.6, pop);
  return { p: [1.5, 0.27, EZ], o: { fold: 0.1, flap: -0.85, tilt: lerp(1.0, 0.18, b), legs: 0, mood: "dazed", stars: 1, t: t * 30 } };
};
const S1 = ({ t }: Ctx) => {
  const e = eagleS1(t);
  return (<>
    <Cam t={t} keys={K1} impacts={[[3.45, 0.35]]} fovKick={[3.45]} />
    <Lights warm="#fff0d8" />
    {sky(t)}
    <Shore t={t} />
    <Snag p={SNP} />
    <Cliff p={[FACE_X + 1, 0, -1.6]} d={2} w={9} h={6.5} />
    <Pine p={[-5.2, 0, -3.2]} s={1.2} /><Pine p={[-7.6, 0, -2.0]} s={1.0} />
    {[[-3.2, 0.2], [2.4, 0.6], [0.2, 1.4]].map(([x, z], i) => <Ball key={i} p={[x, 0.15, z]} r={0.35} s={[1.4, 0.6, 1]} color="#8a7e72" />)}
    <Shadow p={[e.p[0], 0, EZ]} r={lerp(0.9, 0.3, clamp(e.p[1] / 8))} o={0.35} />
    <Eagle p={e.p} h={EH} o={e.o} />
    {t > 3.45 && t < 4.4 ? <Dust t={t} n={10} area={[1.2, 1.2, 0.6]} color="rgba(220,210,190,.9)" /> : null}
    {t > 3.5 ? [0, 1, 2].map((i) => { const k = seg(t, 3.5 + i * 0.1, 5.2); return <Feather key={i} p={[FACE_X - 1.0 - i * 0.3 - k * 0.4, lerp(PERCH[1], 0.1, k) + Math.sin(t * 4 + i) * 0.1, EZ + 0.2]} s={0.9} />; }) : null}
  </>);
};

/* S2 5.17 – 7.17  something has filled its brain with holes */
const K2: Key[] = [{ t: 5.0, pos: [1.0, 1.0, 3.6], look: [1.4, 0.8, -0.8], fov: 48 }, { t: 7.3, pos: [1.6, 1.4, 2.4], look: [1.6, 1.2, -0.8], fov: 44 }];
const HOLES = [[0.42, 0.42], [0.55, 0.36], [0.48, 0.55], [0.63, 0.5], [0.36, 0.52], [0.58, 0.62], [0.45, 0.3], [0.7, 0.4], [0.52, 0.47]];
const S2 = ({ t }: Ctx) => {
  const scan = seg(t, 5.3, 5.6, pop), holes = seg(t, 5.67, 6.55, Easing.linear) * HOLES.length;
  return (<>
    <Cam t={t} keys={K2} />
    <Lights warm="#d8e4ff" />
    {sky(t, "#4a7ab8", "#c8d8e8")}
    <Shore t={t} />
    <Cliff p={[FACE_X + 1, 0, -1.6]} d={2} w={9} h={6.5} />
    <Eagle p={[1.5, 0.27, EZ]} h={EH} o={{ fold: 0.1, flap: -0.85, tilt: 0.18, legs: 0, mood: "dazed", stars: 0.6, t: t * 30 }} />
    {scan > 0 ? <group position={[1.75, 1.45, -0.4]} scale={[scan, scan, 1]}><CanvasPlane p={[0, 0, 0]} s={[1.5, 1.5]} face px={[420, 420]} draw={(c, W, H) => {
      c.clearRect(0, 0, W, H); c.fillStyle = "rgba(6,20,40,.88)"; c.beginPath(); c.arc(W / 2, H / 2, W / 2 - 8, 0, 7); c.fill(); c.lineWidth = 10; c.strokeStyle = "#6ad8ff"; c.stroke();
      c.strokeStyle = "#9ae8ff"; c.lineWidth = 6; c.beginPath(); c.arc(W * 0.48, H * 0.5, W * 0.3, 0.2, Math.PI * 2 - 0.5); c.stroke(); // skull outline
      c.beginPath(); c.moveTo(W * 0.74, H * 0.42); c.quadraticCurveTo(W * 0.92, H * 0.44, W * 0.9, H * 0.6); c.lineTo(W * 0.74, H * 0.56); c.stroke(); // beak
      c.fillStyle = "#f08ab0"; c.beginPath(); c.ellipse(W * 0.5, H * 0.46, W * 0.22, H * 0.17, -0.1, 0, 7); c.fill(); c.strokeStyle = "#ffd0e0"; c.lineWidth = 4; c.stroke();
      c.strokeStyle = "rgba(160,40,90,.6)"; c.lineWidth = 3; for (let i = 0; i < 5; i++) { c.beginPath(); c.arc(W * 0.5, H * 0.46, 20 + i * 14, 3.6 + i * 0.2, 4.6 + i * 0.3); c.stroke(); }
      HOLES.forEach(([x, y], i) => { const k = clamp(holes - i); if (k <= 0) return; c.fillStyle = "#08182e"; c.beginPath(); c.arc(W * x, H * y, (8 + (i % 3) * 4) * Easing.out(Easing.back(2))(k), 0, 7); c.fill(); });
    }} /></group> : null}
    {scan > 0 ? <Glow p={[1.75, 1.45, -0.5]} r={1.0} color="rgba(100,210,255,1)" o={0.3 * scan} /> : null}
  </>);
};

/* S3 7.17 – 12.84  by early 1995, twenty-nine eagles dead or dying around one Arkansas lake */
const K3: Key[] = [{ t: 7.0, pos: [-2.6, 2.4, 5.4], look: [-2.6, 2.2, -1.5], fov: 50 }, { t: 9.9, pos: [-1.6, 2.6, 6.0], look: [-1.4, 2.2, -1.5], fov: 52 }, { t: 11.0, pos: [1.6, 3.0, 6.4], look: [2.6, 2.6, -4.5], fov: 54 }, { t: 13.0, pos: [3.6, 2.4, 4.4], look: [5.0, 1.8, -2.0], fov: 50 }];
const S3 = ({ t, f }: Ctx) => {
  const cal = seg(t, 7.5, 7.8, pop), n = Math.round(seg(t, 8.9, 9.9, Easing.linear) * 29), sg = seg(t, 11.5, 11.8, pop);
  return (<>
    <Cam t={t} keys={K3} />
    <Lights warm="#ffc890" />
    {sky(t, "#3a4a8a", "#f4a070")}
    <Shore t={t} dusk />
    <Glow p={[0, 4, -38]} r={6} color="rgba(255,170,90,1)" o={0.5} />
    <Cyl p={[-3.0, 1.2, -1.6]} rt={0.08} h={2.4} color="#6a4a2a" line={2} /><Cyl p={[-1.4, 1.2, -1.6]} rt={0.08} h={2.4} color="#6a4a2a" line={2} />
    <CanvasPlane p={[-2.2, 2.3, -1.52]} s={[1.9, 1.3]} px={[380, 260]} frame="#5a3a1e" draw={(c, W, H) => {
      c.fillStyle = "#f4ecd8"; c.fillRect(0, 0, W, H); c.fillStyle = INK; c.font = "900 46px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("EAGLES", W / 2, 38);
      c.strokeStyle = INK; c.lineWidth = 6; c.lineCap = "round"; for (let i = 0; i < n; i++) { const g = Math.floor(i / 5), j = i % 5, gx = 24 + (g % 3) * 82, gy = 86 + Math.floor(g / 3) * 74; c.beginPath();
        if (j < 4) { c.moveTo(gx + j * 14, gy); c.lineTo(gx + j * 14, gy + 52); } else { c.moveTo(gx - 6, gy + 44); c.lineTo(gx + 50, gy + 8); } c.stroke(); }
      c.fillStyle = "#c8202a"; c.font = "900 96px Inter, Arial"; c.fillText(String(n), W - 64, 170);
    }} />
    {cal > 0 ? <group position={[-2.2, 3.5, -1.45]} scale={cal}><Calendar p={[0, 0, 0]} month="JAN" day="1995" s={0.75} /></group> : null}
    <Person p={[-0.6, 0, -0.6]} h={2.45} look={bio} f={f} pose={{ mood: n > 20 ? "worry" : "deadpan", lookX: -0.7, flip: true, arms: "hold", armK: 0.7, sweat: n > 25 ? 0.4 : 0 }} />
    <Box p={[-0.9, 1.25, -0.5]} s={[0.4, 0.5, 0.05]} color="#c8a060" line={2} />
    <Snag p={[2.2, 0, -4.2]} h={4.6} ph={3.0} reach={1.2} /><Snag p={[5.6, 0, -3.4]} h={5.2} ph={3.6} reach={1.3} flip /><Snag p={[8.2, 0, -5.0]} h={4.8} ph={3.2} reach={1.2} />
    <Eagle p={[SNAG_PERCH([5.6, 0, -3.4], 3.6, 1.3, true)[0], 3.6 + 0.08 + 0.48, -3.3]} h={EH * 0.9} o={{ fold: 1, legs: 0.3, tilt: 0.25, mood: "weak", flip: true }} />
    {[0, 1].map((i) => { const k = ((t - 9.6 + i * 1.3) / 2.6) % 1; if (t < 9.6) return null; return <Feather key={i} p={[2.8 + i * 5.4 + Math.sin(t * 2 + i) * 0.3, lerp(3.2, 0.2, k), -4.0]} s={0.9} />; })}
    <Cyl p={[4.0, 0.9, -1.4]} rt={0.07} h={1.8} color="#6a4a2a" line={2} />
    {sg > 0 ? <group position={[4.0, 1.9, -1.35]} scale={[sg, sg, 1]}><Sign p={[0, 0, 0]} s={[1.9, 0.8]} text={"DEGRAY LAKE\nARKANSAS"} bg="#3a5a2a" fg="#f4ecd8" size={50} frame="#5a3a1e" /></group> : null}
  </>);
};

/* S4 12.84 – 15.04  no bullets. no known disease. */
const K4: Key[] = [{ t: 12.6, pos: [-1.8, 2.8, 5.2], look: [0, 1.6, -1.5], fov: 52 }, { t: 15.2, pos: [0.6, 2.9, 4.4], look: [0.6, 2.3, -2.5], fov: 48 }];
const S4 = ({ t, f }: Ctx) => {
  const x1 = seg(t, 13.1, 13.35), x2 = seg(t, 14.3, 14.55), sh = seg(t, 14.55, 14.85, pop);
  return (<>
    <Cam t={t} keys={K4} />
    <Lights warm="#e8f4ff" />
    <Floor kind="tile" a="#dfe8ee" b="#cfd8e0" />
    <WallDoor z={-4} W={22} kind="plain" a="#a8d0d8" b="#9cc4cc" base="#4a6a7a" />
    <CanvasPlane p={[-2.3, 2.8, -3.9]} s={[1.8, 1.4]} px={[360, 280]} frame="#2a2a34" draw={(c, W, H) => {
      c.fillStyle = "#0a1a2a"; c.fillRect(0, 0, W, H); c.strokeStyle = "#cfefff"; c.lineWidth = 5; c.lineCap = "round";
      c.beginPath(); c.ellipse(W * 0.48, H * 0.55, 90, 40, -0.1, 0, 7); c.stroke(); c.beginPath(); c.arc(W * 0.72, H * 0.36, 26, 0, 7); c.stroke();
      c.beginPath(); for (let i = 0; i < 6; i++) { c.moveTo(W * 0.32 + i * 20, H * 0.48); c.lineTo(W * 0.3 + i * 20, H * 0.62); } c.moveTo(W * 0.42, H * 0.66); c.lineTo(W * 0.4, H * 0.85); c.moveTo(W * 0.52, H * 0.66); c.lineTo(W * 0.52, H * 0.85); c.stroke();
    }} />
    <CanvasPlane p={[1.4, 2.8, -3.9]} s={[2.6, 1.5]} px={[520, 300]} frame="#5a3a1e" draw={(c, W, H) => {
      c.fillStyle = "#fbf6ea"; c.fillRect(0, 0, W, H); c.fillStyle = INK; c.font = "900 64px Inter, Arial"; c.textAlign = "left"; c.textBaseline = "middle"; c.fillText("BULLETS", 40, 90); c.fillText("DISEASE", 40, 210);
      c.strokeStyle = "#e0182d"; c.lineWidth = 14; c.lineCap = "round"; const X = (cx: number, cy: number, k: number) => { if (k <= 0) return; c.beginPath(); c.moveTo(cx - 34, cy - 34); c.lineTo(cx - 34 + 68 * Math.min(1, k * 2), cy - 34 + 68 * Math.min(1, k * 2)); if (k > 0.5) { c.moveTo(cx + 34, cy - 34); c.lineTo(cx + 34 - 68 * (k - 0.5) * 2, cy - 34 + 68 * (k - 0.5) * 2); } c.stroke(); };
      X(430, 90, x1); X(430, 210, x2);
    }} />
    <Desk p={[0, 0, -1.2]} w={2.6} d={1.2} top="#e8eef4" leg="#8a9aa8" />
    <Eagle p={[0, 1.1 + 0.28, -1.2]} h={EH * 0.85} o={{ fold: 1, legs: 0, mood: "weak", tilt: 0.12 }} />
    <Person p={[1.1, 0, -2.4]} h={2.5} look={vet} f={f} pose={{ mood: sh > 0.2 ? "deadpan" : "worry", lookX: -0.4, arms: sh > 0.05 ? "shrug" : "chest", armK: sh > 0.05 ? sh : 0.5 }} />
    <Cabinet p={[-4.4, 0, -3.3]} color="#c8d0d8" /><Shelf p={[4.2, 0, -3.4]} w={1.8} rows={4} seed={9} wood="#8a9aa8" /><Lamp p={[-1.9, 0, -2.6]} /><Plant p={[3.0, 0, -3.2]} />
    <Shaft p={[0, 3.5, -1.2]} s={[2.8, 5]} color="220,240,255" o={0.16} />
  </>);
};

/* S5 15.04 – 17.07  then other lakes started losing them too */
const DOTS: [number, number, number][] = [[0.34, 0.42, 0], [0.52, 0.58, 15.4], [0.66, 0.36, 15.67], [0.22, 0.66, 16.02], [0.78, 0.6, 16.36], [0.46, 0.24, 16.5]];
const K5: Key[] = [{ t: 14.8, pos: [-1.6, 2.6, 5.6], look: [0.2, 2.6, -2.5], fov: 54 }, { t: 17.3, pos: [0.4, 2.9, 4.0], look: [0.6, 2.8, -2.8], fov: 50 }];
const S5 = ({ t, f }: Ctx) => {
  const pt = seg(t, 15.2, 15.5, io);
  return (<>
    <Cam t={t} keys={K5} />
    <Lights warm="#ffe0b8" />
    <Floor kind="plank" a="#8a5a32" b="#7e522e" />
    <WallDoor z={-3} W={22} kind="wood" a="#6a4a32" b="#62442e" base="#3a2414" />
    <CanvasPlane p={[0.6, 2.9, -2.92]} s={[3.6, 2.6]} px={[540, 390]} frame="#3a2414" draw={(c, W, H) => {
      c.fillStyle = "#e8dcb0"; c.fillRect(0, 0, W, H); c.strokeStyle = "rgba(90,70,40,.25)"; c.lineWidth = 2; for (let i = 1; i < 6; i++) { c.beginPath(); c.moveTo(i * W / 6, 0); c.lineTo(i * W / 6, H); c.moveTo(0, i * H / 6); c.lineTo(W, i * H / 6); c.stroke(); }
      c.strokeStyle = "#5a8ac8"; c.lineWidth = 5; c.beginPath(); c.moveTo(W * 0.1, H * 0.1); c.bezierCurveTo(W * 0.3, H * 0.4, W * 0.2, H * 0.7, W * 0.42, H * 0.95); c.moveTo(W * 0.6, 0); c.bezierCurveTo(W * 0.55, H * 0.4, W * 0.75, H * 0.7, W * 0.7, H); c.stroke();
      DOTS.forEach(([x, y, at]) => { c.fillStyle = "#5aa8e8"; c.strokeStyle = "#2a5a8a"; c.lineWidth = 3; c.beginPath(); c.ellipse(W * x, H * y, 34, 20, 0.3, 0, 7); c.fill(); c.stroke();
        const k = at === 0 ? 1 : Easing.out(Easing.back(2.5))(clamp((t - at) / 0.25)); if (k <= 0) return; c.fillStyle = "#e0182d"; c.strokeStyle = INK; c.beginPath(); c.arc(W * x, H * y - 4, 16 * k, 0, 7); c.fill(); c.stroke(); });
    }} />
    <Person p={[-1.9, 0, -1.6]} h={2.45} look={bio} f={f} pose={{ mood: t > 16.0 ? "shock" : "worry", lookX: 0.8, armR: [0.36, 0.72], armRK: pt, nerv: t > 16.3 ? 0.55 : 0 }} />
    <Shelf p={[-4.6, 0, -2.5]} w={1.8} rows={4} seed={4} wood="#4a2a14" /><Plant p={[3.6, 0, -2.2]} /><Lamp p={[4.6, 0, -2.4]} />
    <Desk p={[2.6, 0, -0.4]} w={1.6} d={0.9} top="#6a3a1e" leg="#4a2a14" />
    <Dust t={t} area={[8, 4, 3]} color="rgba(255,220,170,.7)" />
  </>);
};

/* S6 17.07 – 21.54  years later, scientist Susan Wilde washed the water weeds and found nothing */
const K6: Key[] = [{ t: 16.9, pos: [-2.6, 3.4, 4.2], look: [-2.6, 3.5, -3], fov: 48 }, { t: 18.3, pos: [-0.4, 2.8, 5.4], look: [0, 1.8, -1.6], fov: 52 }, { t: 21.7, pos: [0.4, 2.6, 4.4], look: [0.4, 1.9, -1.6], fov: 48 }];
const S6 = ({ t, f }: Ctx) => {
  const scrub = seg(t, 19.1, 19.3) * (1 - seg(t, 20.4, 20.6)), sw = Math.sin(t * 12) * 0.04 * scrub, sh = seg(t, 20.8, 21.1, pop);
  return (<>
    <Cam t={t} keys={K6} />
    <Lights warm="#e8f4ff" />
    <Floor kind="tile" a="#e8eef2" b="#d8e0e6" />
    <WallDoor z={-4} W={22} kind="plain" a="#cfe4e8" b="#c2d8de" base="#4a6a7a" />
    <Clock p={[-2.6, 3.5, -3.9]} r={0.6} t={t} speed={t < 18.0 ? 60 : 1} />
    <CanvasPlane p={[1.6, 2.9, -3.9]} s={[1.8, 1.3]} px={[360, 260]} frame="#2a2a34" draw={(c, W, H) => {
      c.fillStyle = "#0a1220"; c.fillRect(0, 0, W, H); c.fillStyle = "#cfe8c8"; c.beginPath(); c.arc(W / 2, H / 2, 100, 0, 7); c.fill();
      c.strokeStyle = "rgba(60,140,70,.5)"; c.lineWidth = 3; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(W / 2 - 90, H / 2 - 50 + i * 20); c.lineTo(W / 2 + 90, H / 2 - 50 + i * 20); c.stroke(); }
    }} />
    <Desk p={[0, 0, -1.3]} w={2.8} d={1.1} top="#e8eef4" leg="#8a9aa8" />
    <Cyl p={[-0.5, 1.22, -1.3]} rt={0.45} rb={0.38} h={0.24} color="#bfe4f4" line={3} />
    <Hydrilla p={[-0.5 + sw, 1.3, -1.3]} s={0.3} t={t} seed={3} />
    <Microscope p={[0.85, 1.1, -1.3]} s={1.1} />
    <Person p={[-0.4, 0, -2.4]} h={2.5} look={wilde} f={f} pose={{ mood: sh > 0.2 ? "deadpan" : "smile", lookX: -0.2, arms: sh > 0.05 ? "shrug" : undefined, armK: sh, armR: sh > 0.05 ? undefined : [0.02 + sw, 0.5], armRK: sh > 0.05 ? 0 : 0.3 + scrub * 0.7, armL: sh > 0.05 ? undefined : [-0.16 - sw, 0.5], armLK: sh > 0.05 ? 0 : 0.3 + scrub * 0.7 }} />
    <Shelf p={[-4.4, 0, -3.4]} w={1.8} rows={4} seed={5} wood="#8a9aa8" /><Cabinet p={[4.4, 0, -3.3]} color="#c8d0d8" /><Plant p={[3.0, 0, -3.3]} />
    <Shaft p={[0, 3.5, -1.3]} s={[3, 5]} color="220,240,255" o={0.15} />
  </>);
};

/* S7 21.54 – 24.25  so she slid a leaf under a glowing microscope */
const K7: Key[] = [{ t: 21.3, pos: [1.6, 1.9, 1.6], look: [0.9, 1.6, -1.3], fov: 46 }, { t: 23.0, pos: [1.2, 1.8, 0.9], look: [0.9, 1.65, -1.3], fov: 40 }, { t: 24.4, pos: [1.0, 1.75, 0.5], look: [0.92, 1.68, -1.3], fov: 34 }];
const S7 = ({ t, f }: Ctx) => {
  const sl = seg(t, 21.9, 22.6, io), g = seg(t, 22.88, 23.2);
  return (<>
    <Cam t={t} keys={K7} fovKick={[22.9]} />
    <Lights warm="#d8e8ff" />
    <Floor kind="tile" a="#e8eef2" b="#d8e0e6" />
    <WallDoor z={-4} W={22} kind="plain" a="#3a4a6a" b="#34425e" base="#1a1a2a" />
    <Desk p={[0, 0, -1.3]} w={2.8} d={1.1} top="#e8eef4" leg="#8a9aa8" />
    <Microscope p={[0.85, 1.1, -1.3]} s={1.1} glow={g} slide={sl} />
    {g > 0 ? <Shaft p={[0.9, 1.6, -1.3]} s={[0.4, 1.2]} color="120,210,255" o={0.25 * g} /> : null}
    <Person p={[-0.2, 0, -2.4]} h={2.5} look={wilde} f={f} pose={{ mood: g > 0.5 ? "grin" : "smile", lookX: 0.8, armR: [0.4, 0.46], armRK: (1 - seg(t, 22.6, 22.9)) * seg(t, 21.6, 21.9) }} />
    <Flask p={[-0.6, 1.1, -1.4]} s={0.7} liquid="#bfe4f4" fill={0.4} /><Box p={[0.1, 1.18, -1.1]} s={[0.4, 0.06, 0.3]} color="#2a5a8a" line={2} />
  </>);
};

/* S8 24.25 – 28.19  clinging underneath was a bacterium, the exact same color as the leaf */
const S8 = ({ t }: Ctx) => {
  const pan = seg(t, 24.6, 25.3, io), ring = seg(t, 25.3, 25.9, Easing.linear), sw = seg(t, 26.6, 27.0, pop);
  return (<>
    <Cam t={t} keys={[{ t: 24.0, pos: [0, 0, 6], look: [0, 0, 0], fov: 50 }, { t: 28.4, pos: [0, 0, 5.2], look: [0, 0, 0], fov: 50 }]} />
    <ambientLight intensity={1.4} />
    <CanvasPlane p={[0, 0, 0]} s={[3.2, 5.7]} px={[540, 960]} draw={(c, W, H) => {
      c.fillStyle = "#020608"; c.fillRect(0, 0, W, H);
      c.save(); c.beginPath(); c.arc(W / 2, H * 0.44, W * 0.46, 0, 7); c.clip();
      c.fillStyle = "#0a2a24"; c.fillRect(0, 0, W, H);
      const oy = lerp(0, -170, pan), edge = H * 0.5 + oy, LEAF = "#3aa858";
      c.fillStyle = LEAF; c.fillRect(0, 0, W, edge); c.strokeStyle = "rgba(20,90,40,.7)"; c.lineWidth = 3;
      for (let y = edge - 50; y > -60; y -= 50) for (let x = ((y / 50) % 2) * 35 - 35; x < W; x += 70) { c.strokeRect(x, y, 70, 50); c.fillStyle = "rgba(120,230,140,.35)"; c.beginPath(); c.arc(x + 35, y + 25, 9, 0, 7); c.fill(); }
      c.strokeStyle = "#1e6a34"; c.lineWidth = 8; c.beginPath(); c.moveTo(0, edge); for (let x = 0; x <= W; x += 30) c.lineTo(x, edge + Math.sin(x * 0.08) * 5); c.stroke();
      for (let i = 0; i < 7; i++) { const x0 = 50 + i * 72; c.lineWidth = 3; for (let j = 0; j < 7; j++) { const x = x0 + Math.sin(j * 0.9 + i + t * 1.2) * 10, y = edge + 14 + j * 22; c.fillStyle = LEAF; c.strokeStyle = "#1e6a34"; c.beginPath(); c.ellipse(x, y, 11, 10, 0, 0, 7); c.fill(); c.stroke(); } }
      if (ring > 0) { c.strokeStyle = "#ffe14a"; c.lineWidth = 10; c.beginPath(); c.ellipse(W / 2, edge + 80, W * 0.44, 105, 0, 0, 7 * ring); c.stroke(); }
      c.restore();
      c.lineWidth = 14; c.strokeStyle = "#1a1a22"; c.beginPath(); c.arc(W / 2, H * 0.44, W * 0.46, 0, 7); c.stroke();
      if (sw > 0) { const y = H * 0.82; c.save(); c.translate(W / 2, y); c.scale(sw, sw);
        for (const [x, lab] of [[-110, 0], [110, 1]] as const) { c.fillStyle = LEAF; c.strokeStyle = "#fff"; c.lineWidth = 6; c.beginPath(); c.roundRect(x - 70, -55, 140, 110, 18); c.fill(); c.stroke();
          c.fillStyle = "#fff"; c.beginPath(); if (lab) { for (let j = 0; j < 3; j++) { c.moveTo(x - 30 + j * 30 + 11, 0); c.arc(x - 30 + j * 30, 0, 11, 0, 7); } } else { c.ellipse(x, 0, 42, 18, 0.5, 0, 7); } c.fill(); }
        c.fillStyle = "#fff"; c.fillRect(-18, -16, 36, 9); c.fillRect(-18, 7, 36, 9); c.restore(); }
    }} />
  </>);
};

/* S9 28.19 – 31.99  water birds called coots were eating those leaves and turning clumsy */
const K9: Key[] = [{ t: 28.0, pos: [-1.2, 1.1, 3.0], look: [0.2, 0.5, -2.3], fov: 50 }, { t: 30.6, pos: [-0.1, 0.9, 2.0], look: [0.3, 0.5, -2.0], fov: 46 }, { t: 32.2, pos: [0.4, 0.8, 1.0], look: [0.6, 0.5, -2.1], fov: 42 }];
const S9 = ({ t }: Ctx) => {
  const cl = seg(t, 31.1, 31.5), wob = cl * Math.sin(t * 9) * 0.45;
  return (<>
    <Cam t={t} keys={K9} />
    <Lights warm="#fff0d0" />
    {sky(t, "#6aa8e8", "#e8f0f4")}
    <Lake t={t} z={-14} d={40} />
    <Box p={[0, 0.6, -34]} s={[120, 3, 4]} color="#3a6a4a" line={0} />
    {[[-8, -24], [-4, -26], [5, -25], [9, -23]].map(([x, z], i) => <Pine key={i} p={[x, 0, z]} s={1.6} />)}
    <Hydrilla p={[0.4, 0.02, -2.3]} s={1.1} t={t} seed={2} /><Hydrilla p={[-2.8, 0.02, -3.6]} s={1.2} t={t} seed={6} /><Hydrilla p={[3.2, 0.02, -4.2]} s={1.2} t={t} seed={9} />
    <Coot h={1.6} p={[lerp(-1.1, -0.8, seg(t, 28.2, 31)), 0.06, -1.8]} o={{ peck: Math.max(0, Math.sin(t * 3.1)) ** 2, t: t * 30 }} />
    <Coot h={1.6} p={[1.7, 0.06, -2.6]} o={{ peck: Math.max(0, Math.sin(t * 2.7 + 1)) ** 2, flip: true, t: t * 30 }} />
    <Coot h={1.6} p={[0.6 + Math.sin(t * 1.3) * 0.15 * cl, 0.06, -1.45]} o={{ peck: cl > 0.5 ? 0.2 : Math.max(0, Math.sin(t * 3.6 + 2)) ** 2, tilt: wob, dizzy: cl, t: t * 30 }} />
  </>);
};

/* S10 31.99 – 33.68  eagles grabbed the easy meals */
const K10: Key[] = [{ t: 31.8, pos: [0.2, 1.4, 4.4], look: [0.4, 1.4, -2.0], fov: 58 }, { t: 32.8, pos: [0.6, 1.3, 4.2], look: [0.7, 1.1, -2.0], fov: 56 }, { t: 33.9, pos: [1.8, 2.2, 5.4], look: [2.6, 2.4, -2.0], fov: 56 }];
const S10 = ({ t }: Ctx) => {
  const dv = seg(t, 32.0, 32.8, Easing.in(Easing.quad)), up = seg(t, 32.8, 33.7, Easing.out(Easing.quad)), grab = t > 32.8;
  const ex = grab ? lerp(0.6, 3.6, up) : lerp(-4.5, 0.6, dv), ey = grab ? lerp(0.95, 3.2, up) : lerp(5.5, 0.95, Easing.out(Easing.quad)(dv));
  const fl = seg(t, 32.45, 32.8);
  return (<>
    <Cam t={t} keys={K10} impacts={[[32.8, 0.12]]} />
    <Lights warm="#fff0d0" />
    {sky(t, "#6aa8e8", "#e8f0f4")}
    <Lake t={t} z={-14} d={40} />
    <Box p={[0, 0.6, -34]} s={[120, 3, 4]} color="#3a6a4a" line={0} />
    {[[-8, -24], [-4, -26], [5, -25], [9, -23]].map(([x, z], i) => <Pine key={i} p={[x, 0, z]} s={1.6} />)}
    <Hydrilla p={[0.4, 0.02, -2.3]} s={1.1} t={t} seed={2} /><Hydrilla p={[-2.8, 0.02, -3.6]} s={1.2} t={t} seed={6} />
    <Coot h={1.6} p={[-1.0, 0.02, -2.6]} o={{ peck: t > 32.4 ? 0 : 0.3, t: t * 30 }} />
    {grab ? <Coot h={1.6} p={[ex + 0.14, ey - 0.85, -2.0]} o={{ full: true, dizzy: 1, tilt: 0.2, t: t * 30 }} /> : <Coot h={1.6} p={[0.75, 0.02, -2.0]} o={{ tilt: Math.sin(t * 9) * 0.4, dizzy: 1, t: t * 30 }} />}
    {t > 32.8 && t < 33.3 ? [0, 1, 2, 3].map((i) => { const k = seg(t, 32.8, 33.3); return <Ball key={i} p={[0.75 + (i - 1.5) * 0.3 * (1 + k), 0.1 + Math.sin(k * Math.PI) * 0.5, -2.0]} r={0.08} color="#cfe8ff" ink={0.02} />; }) : null}
    <Eagle p={[ex, ey, -2.0]} h={EH} o={grab ? { flap: Math.sin(t * 16), tilt: -0.25, legs: 1, talon: 0, mood: "fierce" } : { fold: lerp(0.5, 0, fl), flap: lerp(0.6, 1, fl), tilt: lerp(0.5, -0.3, fl), legs: lerp(0.2, 1, fl), talon: fl, mood: "fierce" }} />
  </>);
};

/* S11 33.68 – 35.65  ...and the poison climbed the food chain */
const TIERS: { x: number; top: number }[] = [{ x: -1.35, top: 0.6 }, { x: 0, top: 1.5 }, { x: 1.35, top: 2.5 }];
const S11 = ({ t }: Ctx) => {
  const a = seg(t, 33.86, 34.1), b = seg(t, 34.39, 34.75, io), c2 = seg(t, 34.79, 35.15, io);
  const ox = b < 1 ? lerp(TIERS[0].x, TIERS[1].x, b) : lerp(TIERS[1].x, TIERS[2].x, c2), oy = (b < 1 ? lerp(TIERS[0].top + 0.5, TIERS[1].top + 0.5, b) + Math.sin(b * Math.PI) * 0.6 : lerp(TIERS[1].top + 0.5, TIERS[2].top + 0.8, c2) + Math.sin(c2 * Math.PI) * 0.6);
  return (<>
    <Cam t={t} keys={[{ t: 33.5, pos: [-0.3, 1.9, 8.6], look: [-0.1, 1.8, 0], fov: 50 }, { t: 35.8, pos: [0.3, 2.3, 8.0], look: [0.1, 2.0, 0], fov: 50 }]} />
    <ambientLight intensity={1.3} /><directionalLight position={[3, 7, 5]} intensity={1.2} color="#e8d8ff" />
    <Stars p={[0, 4, -20]} s={[60, 40]} t={t} top="#1a0a3a" bottom="#4a2a6a" n={40} />
    <Floor kind="marble" a="#3a2a5a" b="#342452" />
    {TIERS.map((ti, i) => <Cyl key={i} p={[ti.x, ti.top / 2, 0]} rt={0.55} h={ti.top} color={["#2f8a4a", "#3a3a4a", "#6a4a2a"][i]} line={4} />)}
    <group position={[-0.68, 1.75, -0.6]} scale={0.32}><Arrow3D p={[0, 0, 0]} rot={[0, 0, -1.0]} L={3.0} color="#b45aff" depth={0.4} /></group><group position={[0.68, 2.75, -0.6]} scale={0.32}><Arrow3D p={[0, 0, 0]} rot={[0, 0, -1.0]} L={3.0} color="#b45aff" depth={0.4} /></group>
    <CanvasPlane p={[TIERS[0].x, TIERS[0].top + 0.5, 0]} s={[0.7, 1.0]} face px={[140, 200]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.fillStyle = "#3aa858"; c.strokeStyle = INK; c.lineWidth = 6; c.beginPath(); c.moveTo(W / 2, 8); for (let i = 0; i <= 8; i++) { const y = 8 + i * 22; c.lineTo(W / 2 + 46 * Math.sin(i / 8 * Math.PI) + (i % 2) * 6, y); } for (let i = 8; i >= 0; i--) { const y = 8 + i * 22; c.lineTo(W / 2 - 46 * Math.sin(i / 8 * Math.PI) - (i % 2) * 6, y); } c.closePath(); c.fill(); c.stroke(); c.beginPath(); c.moveTo(W / 2, 14); c.lineTo(W / 2, H - 14); c.strokeStyle = "#1e6a34"; c.stroke(); }} />
    <Coot p={[TIERS[1].x, TIERS[1].top + 0.24, 0]} o={{ full: true, glow: b, dizzy: b > 0.8 ? 1 : 0, t: t * 30 }} />
    <Eagle p={[TIERS[2].x, TIERS[2].top + 0.5, 0]} h={EH * 0.85} o={{ fold: 1, legs: 0.3, glow: c2, mood: c2 > 0.8 ? "weak" : "fierce", flip: true }} />
    {a > 0 ? <><Ball p={[ox, oy, 0.4]} r={0.14 * a} color="#c88aff" ink={0.02} /><Glow p={[ox, oy, 0.5]} r={0.7} color="rgba(190,90,255,1)" o={0.6 * a} /></> : null}
    {a > 0 && b === 0 ? <Glow p={[TIERS[0].x, TIERS[0].top + 0.5, 0.2]} r={0.8} color="rgba(190,90,255,1)" o={0.4 * a} /> : null}
  </>);
};

/* lab used by S12-S14 */
const LabRoom: React.FC<{ t: number; tox: number; spike: number }> = ({ t, tox, spike }) => (<>
  <Lights warm="#e8f0ff" />
  <Floor kind="tile" a="#e8eef2" b="#d8e0e6" />
  <WallDoor z={-4} W={22} kind="plain" a="#2a4a5a" b="#264452" base="#14242e" />
  <CanvasPlane p={[1.6, 3.0, -3.9]} s={[2.4, 1.6]} px={[480, 320]} frame="#1a1a22" draw={(c, W, H) => {
    c.fillStyle = "#081420"; c.fillRect(0, 0, W, H); c.fillStyle = "#9ae8ff"; c.font = "900 54px Inter, Arial"; c.textAlign = "left"; c.textBaseline = "middle"; c.fillText("TOXIN", 30, 52);
    c.strokeStyle = spike > 0 ? "#ff4ad0" : "#4aff7a"; c.lineWidth = 6; c.beginPath(); for (let x = 0; x <= W - 60; x += 8) { const k = x / (W - 60), y = H - 50 - (k > 0.6 ? spike * 170 * Easing.out(Easing.cubic)(clamp((k - 0.6) / 0.35)) : 0) + Math.sin(x * 0.3 + t * 6) * 3; if (x === 0) c.moveTo(30 + x, y); else c.lineTo(30 + x, y); } c.stroke();
    c.textAlign = "right"; c.font = "900 96px Inter, Arial"; c.fillStyle = spike > 0 ? "#ff4ad0" : "#4aff7a"; c.globalAlpha = Math.max(tox, spike); c.fillText(spike > 0 ? "!" : "0", W - 40, 60); c.globalAlpha = 1;
  }} />
  <Shelf p={[-4.4, 0, -3.4]} w={1.8} rows={4} seed={8} wood="#8a9aa8" /><Cabinet p={[4.6, 0, -3.3]} color="#c8d0d8" /><Lamp p={[-2.6, 0, -3.0]} />
  <Desk p={[0, 0, -1.3]} w={3.0} d={1.1} top="#e8eef4" leg="#8a9aa8" />
</>);
const FX = [-1.1, -0.4, 0.4, 1.1];
/* S12 35.65 – 38.94  but grown in a lab, the bacterium made no poison */
const S12 = ({ t, f }: Ctx) => {
  const gr = seg(t, 35.8, 36.9, io), z0 = seg(t, 37.95, 38.2, pop);
  return (<>
    <Cam t={t} keys={[{ t: 35.4, pos: [-1.8, 2.6, 4.6], look: [0, 1.4, -1.3], fov: 50 }, { t: 39.1, pos: [0.8, 2.8, 4.6], look: [1.0, 2.2, -2.2], fov: 50 }]} />
    <LabRoom t={t} tox={z0} spike={0} />
    {FX.map((x, i) => <Flask key={i} p={[x, 1.1, -1.25]} s={0.8} liquid="#3aa858" fill={0.2 + gr * 0.5} />)}
    <Glow p={[0, 1.5, -1.0]} r={1.5} color="rgba(120,255,160,1)" o={0.15 * gr} />
    <Person p={[0.6, 0, -2.4]} h={2.5} look={wilde} f={f} pose={{ mood: z0 > 0.3 ? "deadpan" : "smile", lookX: z0 > 0.3 ? 0.7 : -0.3, arms: z0 > 0.3 ? "chest" : "down", armK: z0 }} />
  </>);
};

/* S13 38.94 – 40.70  until someone added bromide */
const TH = 2.4, TP: V3 = [0.15, 0, -2.4], TGT: [number, number] = [0.1, 0.92];
const S13 = ({ t, f }: Ctx) => {
  const reach = seg(t, 39.0, 39.5, io), sq = seg(t, 39.6, 39.85), drop = seg(t, 39.85, 40.15, Easing.in(Easing.quad)), rip = seg(t, 40.15, 40.6);
  const hp = hand(TH, [TGT[0], lerp(0.62, TGT[1], reach)]), fx = TP[0] + TGT[0] * TH;
  return (<>
    <Cam t={t} keys={[{ t: 38.8, pos: [fx, 2.25, 3.9], look: [fx, 1.75, -1.6], fov: 42 }, { t: 40.9, pos: [fx, 2.2, 3.3], look: [fx, 1.7, -1.6], fov: 38 }]} fovKick={[40.1]} />
    <LabRoom t={t} tox={1} spike={0} />
    {FX.map((x, i) => <Flask key={i} p={[i === 2 ? fx : x + (i > 2 ? 0.25 : 0), 1.1, -1.25]} s={0.8} liquid="#3aa858" fill={0.7} />)}
    <Dropper p={[fx - 0.55, 1.1, -1.0]} s={0.9} />
    <Person p={TP} h={TH} look={tech} f={f} pose={{ mood: "deadpan", lookX: 0.2, armR: [TGT[0], lerp(0.62, TGT[1], reach)], armRK: 1 }} />
    <FaceGroup p={TP}><group position={[hp[0], hp[1], 0.08]}>
      <Ball p={[0, 0.02, 0]} r={0.07} s={[1, 1.3 - sq * 0.3, 1]} color="#e0482a" ink={0.02} /><Cyl p={[0, -0.3, 0]} rt={0.025} rb={0.012} h={0.55} color="#e8f6ff" line={1} /><Cyl p={[0, -0.32, 0]} rt={0.015} h={0.4} color="#ffb04a" line={0} />
    </group></FaceGroup>
    {drop > 0 && drop < 1 ? <Ball p={[fx, lerp(1.72, 1.42, drop), -1.25]} r={0.03} s={[1, 1.4, 1]} color="#ffb04a" ink={0.02} /> : null}
    {rip > 0 && rip < 1 ? <Cyl p={[fx, 1.42, -1.25]} rt={0.03 + rip * 0.08} h={0.01} color="#ffb04a" line={1} /> : null}
  </>);
};

/* S14 40.70 – 42.52  suddenly, the toxin appeared */
const S14 = ({ t, f }: Ctx) => {
  const g = seg(t, 40.75, 41.2), sp = seg(t, 41.41, 42.0), jb = seg(t, 40.75, 41.0, pop);
  return (<>
    <Cam t={t} keys={[{ t: 40.5, pos: [0.6, 2.8, 5.2], look: [0.6, 1.8, -1.3], fov: 50 }, { t: 42.7, pos: [1.4, 3.0, 4.4], look: [1.2, 2.4, -2.4], fov: 48 }]} fovKick={[40.75]} />
    <LabRoom t={t} tox={0} spike={sp} />
    {FX.map((x, i) => <Flask key={i} p={[x + (i === 2 ? 0.1 : i > 2 ? 0.25 : 0), 1.1, -1.25]} s={0.8} liquid="#3aa858" fill={0.7} glow={i === 2 ? g : 0} t={t} />)}
    <Glow p={[0.5, 2.0, -1.0]} r={2.4} color="rgba(190,90,255,1)" o={0.25 * g} />
    <Person p={[-0.9, 0, -2.4]} h={2.5} look={wilde} f={f} pose={{ mood: "shock", lookX: 0.6, arms: "head", armK: jb, squash: jb > 0 && jb < 0.6 ? 0.06 : 0, air: Math.sin(jb * Math.PI) * 0.2 }} />
    <Person p={[1.6, 0, -2.4]} h={2.4} look={tech} f={f + 4} pose={{ mood: "shock", lookX: -0.6, flip: true, arms: "up", armK: jb }} />
  </>);
};

/* S15 42.52 – 44.80  its scientific name means eagle killer */
const S15 = ({ t, f }: Ctx) => {
  const w1 = seg(t, 42.6, 43.5, Easing.linear), w2 = seg(t, 43.96, 44.4, pop);
  return (<>
    <Cam t={t} keys={[{ t: 42.3, pos: [-1.2, 2.8, 5.6], look: [0, 2.8, -2.5], fov: 52 }, { t: 45.0, pos: [0.2, 3.0, 4.6], look: [0.2, 3.0, -2.8], fov: 48 }]} fovKick={[44.0]} />
    <Lights warm="#ffe0b8" />
    <Floor kind="plank" a="#8a5a32" b="#7e522e" />
    <WallDoor z={-3} W={22} kind="wood" a="#7a5232" b="#704a2e" base="#3a2414" />
    <CanvasPlane p={[0.2, 3.0, -2.92]} s={[4.2, 2.6]} px={[630, 390]} frame="#6a4422" draw={(c, W, H) => {
      c.fillStyle = "#1e3a2e"; c.fillRect(0, 0, W, H); c.fillStyle = "rgba(255,255,255,.04)"; for (let i = 0; i < 30; i++) c.fillRect((i * 131) % W, (i * 67) % H, 60, 3);
      c.save(); c.beginPath(); c.rect(0, 0, 30 + w1 * (W - 30), H); c.clip(); c.fillStyle = "#f4f0e0"; c.font = "italic 800 56px Georgia, serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("Aetokthonos", W / 2, 95); c.fillText("hydrillicola", W / 2, 165); c.restore();
      if (w2 > 0) { c.save(); c.translate(W / 2, 295); c.scale(w2, w2); c.fillStyle = "#e0182d"; c.beginPath(); c.roundRect(-230, -50, 460, 100, 24); c.fill(); c.fillStyle = "#fff"; c.font = "900 66px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("EAGLE KILLER", 0, 4); c.restore(); }
    }} />
    <Person p={[-2.6, 0, -1.4]} h={2.5} look={wilde} f={f} pose={{ mood: w2 > 0.3 ? "worry" : "smile", lookX: 0.8, armR: [0.4, 0.74], armRK: w1 < 1 ? 1 : 0.6 }} />
    <Shelf p={[-5.0, 0, -2.5]} w={1.8} rows={4} seed={3} wood="#4a2a14" /><Plant p={[3.8, 0, -2.2]} /><Frame p={[3.6, 3.4, -2.9]} s={[1.0, 1.3]} art={2} />
  </>);
};

/* S16 44.80 – end  one suspect for that bromide: the weed killer sprayed to destroy the very plant it lives on. ends on an empty perch */
const S16 = ({ t, f }: Ctx) => {
  const spray = seg(t, 47.4, 47.6), bx = lerp(-3.6, 0.4, seg(t, 44.8, 48.6, Easing.linear)), lit = seg(t, 48.5, 49.0), dead = seg(t, 47.7, 48.7) * 0.6;
  return (<>
    <Cam t={t} keys={[{ t: 44.6, pos: [-2.4, 2.4, 6.4], look: [-1.0, 0.8, -2.0], fov: 52 }, { t: 47.4, pos: [-0.4, 2.4, 5.8], look: [0.0, 0.8, -2.0], fov: 50 }, { t: 48.6, pos: [0.9, 2.2, 5.0], look: [1.1, 0.5, -2.0], fov: 48 }, { t: 50.3, pos: [3.4, 3.0, 5.4], look: [4.6, 3.4, -4.2], fov: 50 }]} fovKick={[47.44]} />
    <Lights warm="#ffc890" />
    {sky(t, "#4a5aa8", "#f4a870")}
    <Lake t={t} z={-14} d={40} dusk />
    <Box p={[0, 0.6, -34]} s={[120, 3, 4]} color="#2a3a4a" line={0} />
    <Glow p={[0, 4, -33]} r={6} color="rgba(255,170,90,1)" o={0.5} />
    {[[-8, -24], [-4, -26], [6, -25], [10, -23]].map(([x, z], i) => <Pine key={i} p={[x, 0, z]} s={1.6} />)}
    <Hydrilla p={[1.6, 0.02, -2.0]} s={1.3} t={t} seed={4} bac={lit} dead={dead} /><Hydrilla p={[3.4, 0.02, -2.8]} s={1.1} t={t} seed={7} bac={lit} dead={dead} /><Hydrilla p={[-0.6, 0.02, -3.4]} s={1.1} t={t} seed={1} />
    <SprayBoat p={[bx, 0.0, -2.0]} t={t} spray={spray} />
    <Person p={[bx - 0.9, 0.35, -2.0]} h={1.9} look={{ ...bio, body: "#3a4a6a", hat: "#e0482a" }} f={f} shadow={false} pose={{ mood: "deadpan", lookX: 0.6, arms: "hold", armK: 0.5 }} />
    <Snag p={[4.4, 0, -4.4]} h={5.0} ph={3.4} reach={1.3} />
    <Glow p={[SNAG_PERCH([4.4, 0, -4.4], 3.4, 1.3)[0], 3.6, -4.3]} r={0.8} color="rgba(255,200,130,1)" o={0.25 * seg(t, 49.0, 49.6)} />
    {t > 48.8 ? <Feather p={[5.2 + Math.sin(t * 2) * 0.2, lerp(3.4, 1.6, seg(t, 48.8, 50.1, Easing.linear)), -4.2]} s={0.9} /> : null}
  </>);
};

export const EK_FRAMES = 1503;
const CUTS = [0, 5.17, 7.17, 12.84, 15.04, 17.07, 21.54, 24.25, 28.19, 31.99, 33.68, 35.65, 38.94, 40.7, 42.52, 44.8, EK_FRAMES / 30];
const TINT = ["rgba(255,200,120,.04)", "rgba(80,140,255,.06)", "rgba(255,130,60,.07)", "rgba(120,200,255,.05)", "rgba(255,190,110,.05)", "rgba(120,200,255,.04)", "rgba(60,160,255,.06)", "rgba(40,200,120,.05)", "rgba(255,220,150,.04)", "rgba(255,220,150,.04)", "rgba(170,80,255,.07)", "rgba(80,200,255,.05)", "rgba(255,170,80,.05)", "rgba(190,80,255,.07)", "rgba(255,190,110,.05)", "rgba(255,140,70,.07)"];
export const EagleKiller: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16];
  const tr = ["ghost", "zoom", "whip", "flash", "ghost", "whip", "zoom", "ghost", "whip", "zoom", "flash", "ghost", "zoom", "flash", "whip", "ghost"] as const;
  const bg = ["#5a9ad8", "#4a7ab8", "#3a4a8a", "#a8d0d8", "#6a4a32", "#cfe4e8", "#3a4a6a", "#020608", "#6aa8e8", "#6aa8e8", "#1a0a3a", "#2a4a5a", "#2a4a5a", "#2a4a5a", "#7a5232", "#4a5aa8"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
void Sign;
