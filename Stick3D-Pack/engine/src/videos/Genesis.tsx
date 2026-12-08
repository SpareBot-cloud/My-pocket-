// "Installed Backwards" (NASA Genesis sample-return capsule crash, Utah 2004) — 9:16 720x1280 30fps, 11 scenes, timed on Arghya's voiceover.
// S1 Utah desert: recovery helicopter hovers, hook trailing; a dashed ghost parafoil shows what should arrive.  S2 pilot sees a dark speck streaking down; shock.
// S3 space: Genesis spacecraft a million miles out, solar wind particles stream into its collectors, green check.  S4 clean room: engineer carries the glowing sample canister into the capsule, points at its one parachute.
// S5 micro scale: tiny engineer beside a giant g-switch; a jolt pushes the weight into the contact, light goes green.  S6 test lab: checklist ticks, the last row "SWITCH DIRECTION" gets a red "?".
// S7 blueprint table: the switch goes in arrow-backwards, matching the blueprint; red circle on the drawing.  S8 capsule slams into the atmosphere, fireball.
// S9 inside: the backwards switch; jolt pushes the weight AWAY from its contact; light stays dark, display NO SIGNAL.  S10 capsule streaks past the helicopter; ghost parafoil slashed with a red X.
// S11 impact: dust burst and crater in the desert, pull back, dial sweeps to 190+ MPH.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, CanvasPlane, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Clock, Sign, Calendar, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Shaft, Plant, Shelf, Lamp, Chair, Cabinet, Monitor, Dust } from "../style/props";
import { Cam, Key, FaceGroup, hand, Stars, HangLamp, Mug } from "../style/extra";
import { Sparkle } from "../style/steel";
import { Heli, Capsule, GSwitch, Mesa, Sage, Rock, GhostFoil, Dial } from "../style/genesis";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const pilot: Look = { skin: "#fbf3ea", body: "#4a5a3a", outfit: "leather", shirt: "#d8d0b0", hair: "short", hairColor: "#2a1a10", hat: "#2a3a2a", shoe: INK };
const eng: Look = { skin: "#fbf3ea", body: "#eef2f8", outfit: "hoodie", shirt: "#ffffff", hair: "none", hat: "#2a5ad8", shoe: "#c8d0e0" };
const lead: Look = { skin: "#f3ddc6", body: "#3a5a8a", outfit: "shirt", shirt: "#dfe8f6", tie: "#1a2a5a", hair: "swept", hairColor: "#3a2416", glasses: true, hat: "#1a2a5a", badge: "#ffc23a", shoe: INK };

/* desert set shared by S1 / S2 / S10 / S11 (different cameras, times, actions) */
const Desert: React.FC<{ t: number }> = ({ t }) => (<>
  <Stars p={[0, 20, -130]} s={[400, 120]} t={t} top="#2a6ad0" bottom="#ffd0a0" n={0} />
  <Box p={[0, -0.05, -60]} s={[400, 0.1, 300]} color="#dca06a" line={0} />
  {Array.from({ length: 10 }, (_, i) => <Box key={i} p={[-30 + i * 7, 0.01, -20 - (i % 4) * 9]} s={[5 + (i % 3) * 3, 0.02, 0.5]} color="#cf9058" line={0} rot={[0, (i % 5) * 0.3, 0]} />)}
  <Mesa p={[-40, 0, -90]} w={36} h={12} color="#c98a6a" /><Mesa p={[10, 0, -110]} w={50} h={18} color="#b87a62" /><Mesa p={[60, 0, -80]} w={28} h={10} color="#c98a6a" /><Mesa p={[-90, 0, -70]} w={30} h={9} color="#d09a7a" />
  {Array.from({ length: 14 }, (_, i) => <Sage key={i} p={[-14 + ((i * 37) % 28), 0, -16 + ((i * 53) % 22)]} s={1 + (i % 3) * 0.3} seed={i} />)}
  {Array.from({ length: 8 }, (_, i) => <Rock key={i} p={[-10 + ((i * 29) % 22), 0.1, -8 + ((i * 41) % 14)]} s={1 + (i % 2)} seed={i} />)}
  <Box p={[0, 0.02, -6]} s={[0.4, 0.04, 6]} color="#f4f0e6" line={0} /><Box p={[0, 0.02, -6]} s={[6, 0.04, 0.4]} color="#f4f0e6" line={0} />
  <group position={[9, 0, -12]}><Box p={[0, 0.9, 0]} s={[3.2, 1.4, 1.6]} color="#e8e4dc" /><Box p={[1.4, 1.9, 0]} s={[1.0, 0.8, 1.5]} color="#e8e4dc" />{[-1, 1].map((x) => [-0.8, 0.8].map((z) => <Cyl key={x + "" + z} p={[x, 0.3, z]} rt={0.3} h={0.2} color={INK} rot={[Math.PI / 2, 0, 0]} />))}</group>
  <group position={[-9, 0, -10]}><Cyl p={[0, 2, 0]} rt={0.06} h={4} color="#c8ccd8" /><Cyl p={[0.6, 3.7, 0]} rt={0.12} rb={0.3} h={1.2} color="#ff7a1a" rot={[0, 0, Math.PI / 2 - 0.2 + Math.sin(t * 3) * 0.08]} /></group>
</>);

/* =================== S1 0 – 6.79  helicopter hovers, hook trailing, waiting =================== */
const K1: Key[] = [
  { t: 0, pos: [-6, 12, 22], look: [0, 6, -2], fov: 58 },
  { t: 2.4, pos: [-1, 8.5, 12], look: [0, 6, -2], fov: 56 },
  { t: 3.4, pos: [0.5, 6, 10], look: [-0.4, 3.4, -2], fov: 54 },
  { t: 5.0, pos: [3.5, 8, 9], look: [1.5, 8, -2], fov: 56 },
  { t: 6.9, pos: [4.5, 9.5, 8], look: [2.5, 11, -4], fov: 58 },
];
const S1 = ({ t, f }: Ctx) => {
  const bob = Math.sin(t * 1.6) * 0.15, ghost = seg(t, 5.0, 5.9);
  return (<>
    <Cam t={t} keys={K1} />
    <Lights warm="#ffe0b0" />
    <Desert t={t} />
    <Heli p={[0, 6 + bob, -2]} t={t} hook={3.2} color="#2a5ad8">
      <Person p={[1.5, 0.5, 1.7]} h={2.4} look={pilot} f={f} shadow={false} pose={{ mood: t < 4.2 ? "deadpan" : "smile", lookX: t > 4.6 ? 0.6 : 0.2, arms: "chest", armK: 0.4 }} />
    </Heli>
    <Heli p={[-16, 8, -22]} t={t + 1} s={0.6} hook={2} color="#e8e4dc" />
    <GhostFoil p={[3, 12.5, -5]} s={1.2} k={ghost * 0.9} />
    <Dust t={t} area={[14, 4, 6]} color="rgba(255,220,170,.8)" />
  </>);
};

/* =================== S2 6.79 – 9.98  a dark speck falling far too fast =================== */
const K2: Key[] = [
  { t: 6.6, pos: [6.5, 7.0, 7.5], look: [2.0, 7.6, 0], fov: 54 },
  { t: 8.4, pos: [6.0, 7.0, 7.0], look: [2.6, 8.6, -4], fov: 54 },
  { t: 9.3, pos: [5.2, 7.2, 6.0], look: [1.8, 7.8, 0], fov: 48 },
  { t: 10.2, pos: [4.8, 7.2, 5.4], look: [1.6, 7.8, 0], fov: 46 },
];
const S2 = ({ t, f }: Ctx) => {
  const k = seg(t, 7.3, 10.4, Easing.in(Easing.quad));
  const sp: V3 = [lerp(-4, -10, k), lerp(26, -2, k), lerp(-26, -22, k)];
  const shock = seg(t, 8.75, 9.0, Easing.out(Easing.back(2)));
  return (<>
    <Cam t={t} keys={K2} fovKick={[7.91, 9.32]} />
    <Lights warm="#ffe0b0" />
    <Desert t={t} />
    {[0, 1, 2, 3, 4, 5].map((i) => { const kk = clamp(k - i * 0.025); return kk > 0 ? <Ball key={i} p={[lerp(-4, -10, kk), lerp(26, -2, kk), lerp(-26, -22, kk)]} r={0.35 + i * 0.12} color={i === 0 ? "#1a1418" : "#6a5a5a"} ink={0} /> : null; })}
    {k > 0 ? <Glow p={sp} r={1.2} color="rgba(255,170,90,1)" o={0.4} /> : null}
    <Heli p={[0, 6 + Math.sin(t * 1.6) * 0.15, -2]} t={t} hook={3.2} color="#2a5ad8">
      <Person p={[1.5, 0.5 + shock * 0.08, 1.7]} h={2.4} look={pilot} f={f} shadow={false} pose={{ mood: t < 7.9 ? "deadpan" : t < 8.75 ? "worry" : "shock", lookX: 1, arms: t < 8.75 ? "chest" : "head", armK: t < 8.75 ? 0.4 : shock, squash: t > 8.75 && t < 9.0 ? 0.06 : 0, sweat: t > 8.4 ? 0.8 : 0 }} />
    </Heli>
  </>);
};

/* =================== S3 9.98 – 16.41  Genesis a million miles out, catching the Sun =================== */
const K3: Key[] = [
  { t: 9.8, pos: [2, 3.2, 9], look: [0, 2.4, -1], fov: 56 },
  { t: 13.0, pos: [-2.5, 3.8, 10], look: [-1, 2.6, -2], fov: 60 },
  { t: 15.3, pos: [1.0, 3.0, 6.4], look: [0.4, 2.6, -1], fov: 50 },
  { t: 16.6, pos: [1.4, 3.0, 5.8], look: [0.4, 2.6, -1], fov: 48 },
];
const S3 = ({ t }: Ctx) => {
  const year = t < 10.3 ? "2004" : t < 10.6 ? "2003" : t < 10.9 ? "2002" : "2001";
  const line = seg(t, 12.4, 13.3, Easing.linear), lid = seg(t, 13.5, 14.0, io), ok = seg(t, 15.55, 15.85, Easing.out(Easing.back(2.5)));
  const C: V3 = [0.4, 2.6, -1], sun: V3 = [-9, 5, -10], earth: V3 = [7, 0.4, -8];
  return (<>
    <Cam t={t} keys={K3} fovKick={[14.52]} />
    <ambientLight intensity={1.2} /><directionalLight position={[-9, 5, -4]} intensity={1.6} color="#fff0c0" />
    <Stars p={[0, 4, -24]} s={[70, 40]} t={t} top="#03040f" bottom="#121a3a" n={160} />
    <Ball p={sun} r={3} color="#ffcf3a" ink={0} /><Glow p={add(sun, [0, 0, 1])} r={7} color="rgba(255,200,80,1)" o={0.6} />
    <Ball p={earth} r={0.55} color="#2a7ad8" /><Ball p={add(earth, [0.15, 0.2, 0.3])} r={0.22} color="#3aa05a" ink={0} />
    {Array.from({ length: 16 }, (_, i) => { const kk = i / 16; return kk < line ? <Box key={i} p={[lerp(earth[0], C[0] + 1, kk), lerp(earth[1], C[1] - 1, kk), lerp(earth[2], C[2], kk)]} s={[0.25, 0.05, 0.05]} color="#ffffff" line={0} /> : null; })}
    {line > 0.95 ? <Sign p={[4.6, 0.2, -4]} s={[3.0, 0.6]} text="1,000,000 MILES" bg="#121a3a" fg="#ffffff" size={52} frame="#ffc23a" /> : null}
    <Calendar p={[-2.4, 5.6, -4]} month="GENESIS" day={year} s={1.2} />
    {/* spacecraft */}
    <group position={C} rotation={[0.15, 0.4 + t * 0.03, 0]}>
      <Cyl p={[0, 0, 0]} rt={1.0} h={1.4} color="#c8ccd8" /><Cyl p={[0, 0.75, 0]} rt={1.02} h={0.1} color="#c8a040" line={2} />
      {[-1, 1].map((s) => <group key={s}><Box p={[s * 2.4, 0, 0]} s={[3.0, 0.08, 1.4]} color="#1d3a8a" />{[0, 1, 2].map((i) => <Box key={i} p={[s * (1.4 + i), 0.06, 0]} s={[0.04, 0.04, 1.4]} color="#c8ccd8" line={0} />)}</group>)}
      <Capsule p={[0, -1.1, 0]} rot={[Math.PI, 0, 0]} s={0.8} />
      <group position={[0, 0.8, 0]}>{[0, 1, 2].map((i) => <Cyl key={i} p={[0, 0.1 + i * 0.16, 0]} rt={0.8} h={0.08} color="#2a2a3a" line={1} />)}
        <group position={[0, 0.5, -0.8]} rotation={[-lid * 1.4, 0, 0]}><Cyl p={[0, 0, 0.8]} rt={0.82} h={0.08} color="#c8ccd8" line={1} /></group>
        <Cyl p={[0, 0.06, 0]} rt={0.72} h={0.04} color="#ffd24a" line={0} /></group>
    </group>
    {lid > 0.5 ? Array.from({ length: 18 }, (_, i) => { const kk = ((t * 0.7 + i / 18) % 1); return <Ball key={i} p={[lerp(sun[0] + 3, C[0], kk) + Math.sin(i * 3) * 0.6 * (1 - kk), lerp(sun[1], C[1] + 1.2, kk) + Math.cos(i * 5) * 0.6 * (1 - kk), lerp(sun[2], C[2], kk)]} r={0.07} color="#ffe680" ink={0} />; }) : null}
    <Glow p={add(C, [0, 1.2, 0.6])} r={1.3} color="rgba(255,220,120,1)" o={lid * 0.5} />
    {ok > 0 ? <group position={[2.6, 4.4, -1]} scale={ok}><Ball p={[0, 0, 0]} r={0.6} color="#2fd46a" /><Box p={[-0.12, -0.05, 0.6]} s={[0.36, 0.1, 0.04]} rot={[0, 0, -0.8]} color="#fff" line={0} /><Box p={[0.12, 0.05, 0.6]} s={[0.6, 0.1, 0.04]} rot={[0, 0, 0.9]} color="#fff" line={0} /></group> : null}
  </>);
};

/* =================== S4 16.41 – 21.77  clean room: precious canister into the capsule; one parachute =================== */
const K4: Key[] = [
  { t: 16.2, pos: [-2.6, 3.6, 7.6], look: [-1.4, 2.0, -0.5], fov: 54 },
  { t: 17.7, pos: [-2.2, 3.0, 5.2], look: [-1.6, 2.2, -0.5], fov: 46 },
  { t: 19.4, pos: [0.4, 3.4, 7.2], look: [0.6, 1.8, -0.5], fov: 54 },
  { t: 21.0, pos: [1.4, 4.4, 6.4], look: [1.8, 2.6, -0.8], fov: 50 },
  { t: 21.9, pos: [1.6, 4.6, 6.0], look: [1.8, 2.8, -0.8], fov: 48 },
];
const S4 = ({ t, f }: Ctx) => {
  const h = 3.4, x0 = -2.6, walkK = seg(t, 18.1, 19.4, Easing.linear), x = lerp(x0, -0.6, walkK);
  const P: V3 = [x, 0, 0.2], cap: V3 = [1.8, 1.1, -0.6];
  const place = seg(t, 19.5, 19.95, io), lidDown = seg(t, 20.0, 20.4, io), point = seg(t, 20.8, 21.1, io);
  const R: [number, number] = t < 19.5 ? [0.16, 0.42] : t < 20.4 ? [lerp(0.16, 0.48, place), lerp(0.42, 0.5, place)] : [lerp(0.48, 0.5, point), lerp(0.5, 0.78, point)];
  const L: [number, number] = t < 19.5 ? [-0.06, 0.42] : [lerp(-0.06, -0.2, place), lerp(0.42, 0.34, place)];
  const inCap = t > 19.95, handL = hand(h, [t < 19.5 ? 0.05 : R[0], R[1]], 0, false, 0.3);
  const prec = seg(t, 17.6, 17.9) * (1 - seg(t, 19.0, 19.4));
  return (<>
    <Cam t={t} keys={K4} fovKick={[17.62]} />
    <Lights warm="#f0f6ff" />
    <Floor kind="tile" a="#e8eef6" b="#dde4ee" unit={1.2} />
    <WallDoor z={-4} W={22} kind="plain" a="#cfdcec" b="#c6d4e6" base="#8a9ab8" />
    <SideWall x={-7} kind="plain" a="#c6d4e6" b="#bccbe0" />
    <Sign p={[-1.4, 5.6, -3.9]} s={[4.6, 0.8]} text="GENESIS · CLEAN ROOM" bg="#1a2a5a" fg="#ffffff" size={56} frame="#2a5ad8" />
    {[-4, 0, 4].map((xx) => <group key={xx}><Box p={[xx, 6.8, -1]} s={[2.4, 0.1, 1.2]} color="#ffffff" line={2} /><Glow p={[xx, 6.2, -1]} r={1.6} color="rgba(220,240,255,1)" o={0.4} /></group>)}
    <Box p={[cap[0], 0.4, cap[2]]} s={[2.4, 0.8, 2.4]} color="#8a9ab8" /><Cyl p={[cap[0], 0.84, cap[2]]} rt={1.2} h={0.08} color="#c8ccd8" line={1} />
    <Capsule p={add(cap, [0, 0.2, 0])} s={1.1} open={1 - lidDown} />
    <Desk p={[-4.6, 0, -1.4]} w={2.4} top="#eef2f8" leg="#8a9ab8" />
    {t < 18.1 ? null : <Box p={[-4.4, 1.15, -1.2]} s={[0.6, 0.1, 0.6]} color="#c8ccd8" line={1} />}
    <Shelf p={[-5.6, 0, -3.4]} w={2} rows={4} seed={9} wood="#8a9ab8" />
    <Cabinet p={[5.4, 0, -2.6]} color="#b8c4dc" /><Cabinet p={[3.8, 0, -3.0]} color="#a8b6d0" />
    <Monitor p={[-3.8, 1.1, -1.6]} s={0.8} screen="#1a3a7a" />
    <Clock p={[3.6, 5.0, -3.9]} r={0.5} t={t + 8} />
    <group position={[5.6, 0, 0.6]}><Box p={[0, 0.9, 0]} s={[1.2, 0.1, 0.8]} color="#c8ccd8" /><Box p={[0, 0.4, 0]} s={[1.2, 0.1, 0.8]} color="#c8ccd8" />{[-0.5, 0.5].map((xx) => <Cyl key={xx} p={[xx, 0.5, 0]} rt={0.04} h={1.0} color="#8a9ab8" />)}</group>
    <Plant p={[-6.2, 0, 1.2]} pot="#8a9ab8" />
    {/* parachute pack label on the capsule top */}
    {point > 0.3 ? <Sign p={[cap[0] + 1.6, 3.9, cap[2]]} s={[2.4, 0.7]} text="1 PARACHUTE" bg="#d0242e" fg="#ffffff" size={60} frame={INK} /> : null}
    <Person p={P} h={h} look={eng} f={f} pose={{ mood: t < 17.5 ? "smile" : t < 20.6 ? "deadpan" : "smile", armR: R, armL: L, walk: walkK > 0 && walkK < 1 ? (x - x0) * 3.4 : undefined, speed: walkK > 0 && walkK < 1 ? 0.6 : 0, lookX: 0.6 }} />
    {!inCap ? <FaceGroup p={P}><group position={handL}><Cyl p={[0, 0, 0]} rt={0.24} h={0.5} color="#e0b040" /><Cyl p={[0, 0.27, 0]} rt={0.18} h={0.06} color="#c8ccd8" line={1} /></group><Glow p={add(handL, [0, 0, 0.2])} r={0.8 + prec * 0.6} color="rgba(255,220,120,1)" o={0.5 + prec * 0.3} /><Sparkle p={add(handL, [0.35, 0.3, 0.3])} k={0.5 + prec * 0.5} s={0.5} t={t} /></FaceGroup> : <Glow p={add(cap, [0, 1.0, 0.3])} r={0.9} color="rgba(255,220,120,1)" o={0.5 * (1 - lidDown * 0.6)} />}
    <Dust t={t} area={[8, 5, 3]} color="rgba(230,240,255,.8)" />
  </>);
};

/* =================== S5 21.77 – 27.91  micro scale: the gravity switch and its jolt =================== */
const K5: Key[] = [
  { t: 21.6, pos: [-3.8, 1.8, 11.5], look: [-0.2, 2.2, 0], fov: 58 },
  { t: 24.2, pos: [-2.2, 1.4, 10.2], look: [0, 2.4, 0], fov: 56 },
  { t: 26.0, pos: [1.0, 2.4, 10.0], look: [0.2, 2.6, 0], fov: 56 },
  { t: 28.0, pos: [1.8, 2.8, 10.4], look: [0.2, 2.6, 0], fov: 56 },
];
const S5 = ({ t, f }: Ctx) => {
  const jolt = 26.09, w = seg(t, jolt, jolt + 0.15, Easing.in(Easing.quad)), on = clamp((t - jolt - 0.15) / 0.1);
  const pulse = clamp((t - jolt - 0.2) / 0.8), sig = seg(t, 21.9, 22.4);
  const jump = t > jolt && t < jolt + 0.5 ? Math.sin(((t - jolt) / 0.5) * Math.PI) * 0.4 : 0;
  return (<>
    <Cam t={t} keys={K5} impacts={[[jolt, 0.05]]} fovKick={[24.2]} />
    <ambientLight intensity={1.3} /><directionalLight position={[3, 8, 6]} intensity={1.0} color="#d8ffe0" /><pointLight position={[0.8, 6, 2]} intensity={4} distance={10} color={on > 0.5 ? "#5aff7a" : "#5a8aff"} />
    <Floor kind="tile" a="#1f6a3a" b="#1a5e33" unit={1.0} />
    <Box p={[0, 4, -6]} s={[30, 12, 0.2]} color="#0e2a1a" line={0} />
    {[-5, -2.6, 3.8, 6].map((x, i) => <Box key={x} p={[x, 0.6, -2.5 + (i % 2)]} s={[1.6, 1.2, 1.2]} color="#1a1a22" />)}
    {[-5, -2.6, 3.8, 6].map((x, i) => [-0.6, -0.2, 0.2, 0.6].map((dx) => <Box key={x + "" + dx} p={[x + dx, 0.08, -1.85 + (i % 2)]} s={[0.1, 0.16, 0.3]} color="#c8ccd8" line={0} />))}
    {[-1.6, -0.6].map((z, i) => <Box key={z} p={[-3.0, 0.03, z]} s={[8, 0.04, 0.14]} color={pulse > 0 && pulse < 1 && i === 0 ? "#9effa0" : "#c8a040"} line={0} />)}
    <Cyl p={[-4.8, 0.3, 2]} rt={0.4} h={0.6} color="#2a5ad8" /><Cyl p={[5.4, 0.4, 1.6]} rt={0.5} h={0.8} color="#d07a3a" />
    <GSwitch p={[0.8, 0, 0]} s={1.6} w={w} on={on} />
    <group position={[-6.2, 0, -1.2]}><Box p={[0, 1.0, 0]} s={[1.8, 2.0, 1.4]} color="#3a3f4a" /><Sign p={[0, 1.4, 0.72]} s={[1.6, 0.5]} text="PARACHUTE" bg="#1a1a22" fg={on > 0.5 && pulse >= 1 ? "#9effa0" : "#6a7090"} size={44} frame={INK} /></group>
    {sig > 0 ? <Sign p={[3.6, 5.6, -1]} s={[3.2, 0.7]} text={on > 0.5 ? "JOLT = OPEN CHUTE" : "G-SWITCH"} bg={on > 0.5 ? "#2fd46a" : "#1a2a5a"} fg="#ffffff" size={58} frame={INK} /> : null}
    <Person p={[-1.3, jump, 2.4]} h={1.7} look={eng} f={f} sy={0} pose={{ mood: t < jolt ? "smile" : t < jolt + 0.5 ? "shock" : "grin", arms: t > 23.6 && t < jolt ? "point" : t > jolt + 0.5 ? "up" : "down", armK: 1, squash: t > jolt && t < jolt + 0.1 ? 0.08 : 0 }} />
    <Dust t={t} area={[8, 5, 3]} color="rgba(180,255,200,.8)" />
  </>);
};

/* =================== S6 27.91 – 32.47  tested almost everything... except =================== */
const ROWS = ["HEAT SHIELD", "RADIO", "BATTERY", "PARACHUTE", "SWITCH DIRECTION"];
const TICK = [28.65, 29.0, 29.3, 29.6];
const K6: Key[] = [
  { t: 27.7, pos: [-1.2, 3.0, 9.4], look: [-0.4, 2.6, -2.5], fov: 56 },
  { t: 29.8, pos: [-0.6, 2.8, 8.4], look: [-0.2, 2.4, -2.5], fov: 54 },
  { t: 30.6, pos: [0.4, 2.0, 5.4], look: [0.6, 1.6, -3.0], fov: 52 },
  { t: 32.6, pos: [0.4, 1.8, 4.8], look: [0.6, 1.4, -3.0], fov: 50 },
];
const S6 = ({ t, f }: Ctx) => {
  const h = 3.4, P: V3 = [-2.3, 0, -1.6], q = seg(t, 31.83, 32.05, Easing.out(Easing.back(3)));
  const row = TICK.findIndex((ti) => t < ti + 0.15); const ri = row < 0 ? (t < 30.2 ? 3 : -1) : row;
  const rowY = (i: number) => 3.7 - i * 0.62;
  const R: [number, number] = ri >= 0 ? [0.41, rowY(ri) / h] : [0.2, 0.42];
  return (<>
    <Cam t={t} keys={K6} fovKick={[31.83]} />
    <Lights warm="#fff2d8" />
    <Floor kind="tile" a="#4a5a7a" b="#42506e" unit={1.4} />
    <WallDoor z={-4} W={22} kind="plain" a="#d8dce6" b="#cfd4e0" base="#4a5068" />
    <Box p={[1.0, 2.5, -3.75]} s={[4.6, 3.6, 0.1]} color="#ffffff" />
    <Sign p={[1.0, 4.6, -3.7]} s={[4.0, 0.5]} text="FLIGHT TESTS" bg="#1a2a5a" fg="#ffffff" size={50} frame={INK} />
    {ROWS.map((r, i) => <group key={r}>
      <Box p={[-0.9, rowY(i), -3.66]} s={[0.4, 0.4, 0.05]} color="#ffffff" line={3} />
      <Sign p={[1.5, rowY(i), -3.67]} s={[3.2, 0.42]} text={r} bg="#ffffff" fg={i === 4 && t > 30.2 ? "#d0242e" : "#1a1a22"} size={52} frame="#ffffff" />
      {i < 4 && t > TICK[i] ? <group position={[-0.9, rowY(i), -3.6]} scale={seg(t, TICK[i], TICK[i] + 0.12, Easing.out(Easing.back(3)))}><Box p={[-0.08, -0.05, 0]} s={[0.2, 0.07, 0.03]} rot={[0, 0, -0.8]} color="#2fb45a" line={0} /><Box p={[0.08, 0.04, 0]} s={[0.36, 0.07, 0.03]} rot={[0, 0, 0.9]} color="#2fb45a" line={0} /></group> : null}
    </group>)}
    {q > 0 ? <Sign p={[-0.9, rowY(4), -3.6]} s={[0.42 * q + 0.01, 0.42 * q + 0.01]} text="?" bg="#d0242e" fg="#ffffff" size={80} frame={INK} /> : null}
    {/* test gear */}
    <group position={[-5.2, 0, -2.2]}><Cyl p={[0, 1.6, 0]} rt={1.3} h={3.2} color="#9aa4b8" /><Cyl p={[0, 1.6, 1.3]} rt={0.8} h={0.1} color="#5a6478" rot={[Math.PI / 2, 0, 0]} /><Sign p={[0, 3.6, 0.6]} s={[2.0, 0.4]} text="VACUUM" bg="#1a2a5a" fg="#fff" size={44} /></group>
    <group position={[5.0, 0, -2.0]}><Box p={[0, 0.5, 0]} s={[2.2, 1.0, 1.6]} color="#5a6478" /><Box p={[0, 1.1, 0]} s={[1.8, 0.2, 1.4]} color="#c8a040" /><Sign p={[0, 0.5, 0.82]} s={[1.6, 0.36]} text="SHAKE TABLE" bg="#1a1a22" fg="#ffc23a" size={36} /></group>
    <Desk p={[4.6, 0, 1.0]} w={2.2} top="#c8ccd8" leg="#5a6478" /><Monitor p={[4.4, 1.1, 0.9]} s={0.7} /><Mug p={[5.2, 1.1, 1.1]} color="#d0242e" />
    <HangLamp p={[1.0, 6.4, -1.4]} color="#2a5ad8" /><Lamp p={[-6.6, 0, 0.4]} color="#fff2c0" /><Chair p={[3.4, 0, 1.6]} rotY={0.6} />
    {[-6.4, -6.0].map((x) => <Cyl key={x} p={[x, 0.03, -0.4]} rt={0.06} h={0.06} color="#1a1a22" />)}
    <Person p={P} h={h} look={lead} f={f} pose={{ mood: t < 30.1 ? "smile" : t < 31.8 ? "deadpan" : "worry", armR: R, armRK: 1, lookX: 0.8, sweat: t > 31.9 ? 0.6 : 0 }} />
    <FaceGroup p={P}><group position={hand(h, R, 0, false, 0.3)}><Cyl p={[0, 0.15, 0]} rt={0.05} h={0.35} color="#1a1a22" line={1} /></group></FaceGroup>
    <Dust t={t} area={[8, 5, 3]} />
  </>);
};

/* =================== S7 32.47 – 37.13  installed backwards, as drawn on the blueprint =================== */
const K7: Key[] = [
  { t: 32.3, pos: [0.4, 4.4, 5.6], look: [0.4, 1.6, -0.4], fov: 54 },
  { t: 33.6, pos: [0.6, 3.8, 4.2], look: [0.8, 1.6, -0.4], fov: 48 },
  { t: 34.6, pos: [-0.4, 6.8, 2.6], look: [-0.8, 1.0, -0.2], fov: 50 },
  { t: 35.6, pos: [-0.2, 6.4, 3.0], look: [-0.6, 1.0, -0.2], fov: 48 },
  { t: 37.3, pos: [0.4, 6.6, 6.6], look: [0, 1.2, -0.6], fov: 56 },
];
const S7 = ({ t, f }: Ctx) => {
  const h = 3.4, P: V3 = [1.4, 0, -1.8];
  const ins = seg(t, 32.6, 33.2, io), stamp = seg(t, 33.27, 33.45, Easing.out(Easing.back(2.5))), circ = seg(t, 34.85, 35.4, Easing.linear), ok = seg(t, 36.45, 36.7, Easing.out(Easing.back(2)));
  const sw: V3 = [lerp(1.2, 1.4, ins), lerp(2.6, 1.32, ins), lerp(-0.9, -0.5, ins)];
  const R: [number, number] = t < 33.2 ? [lerp(-0.05, 0.0, ins), sw[1] / h + 0.04] : [0.2, 0.42];
  return (<>
    <Cam t={t} keys={K7} />
    <Lights warm="#fff0d8" />
    <Floor kind="plank" a="#5a4030" b="#523a2a" unit={1.6} />
    <WallDoor z={-5} W={22} kind="wood" a="#6a4a3a" b="#604232" base="#2a1a10" />
    <Desk p={[0, 0, -0.4]} w={5.4} d={2.6} top="#7a5a3a" leg="#3a2a1a" />
    <CanvasPlane p={[-0.8, 1.13, -0.2]} s={[2.8, 2.0]} rot={[-Math.PI / 2, 0, 0]} px={[560, 400]} draw={(c, W, H) => {
      c.fillStyle = "#1d4fa0"; c.fillRect(0, 0, W, H); c.strokeStyle = "rgba(255,255,255,.18)"; c.lineWidth = 1; for (let x = 0; x < W; x += 20) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); } for (let y = 0; y < H; y += 20) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
      c.strokeStyle = "#fff"; c.lineWidth = 4; c.strokeRect(150, 70, 120, 240); c.strokeRect(170, 230, 80, 50); c.beginPath(); c.moveTo(210, 90); c.lineTo(210, 230); c.stroke();
      c.lineWidth = 8; c.beginPath(); c.moveTo(330, 110); c.lineTo(330, 270); c.stroke(); c.beginPath(); c.moveTo(300, 240); c.lineTo(330, 280); c.lineTo(360, 240); c.stroke();
      c.fillStyle = "#fff"; c.font = "900 28px Inter, Arial"; c.fillText("G-SWITCH  DWG 3-A", 150, 50); c.font = "700 22px Inter, Arial"; c.fillText("SENSE AXIS", 380, 200);
      if (circ > 0) { c.strokeStyle = "#ff3a3a"; c.lineWidth = 10; c.beginPath(); c.arc(330, 190, 110, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * circ); c.stroke(); }
    }} />
    <group position={[1.4, 1.12, -0.5]}><Box p={[0, 0.1, 0]} s={[1.4, 0.2, 1.0]} color="#3a3f4a" /><Box p={[0, 0.22, 0]} s={[0.6, 0.06, 0.6]} color={INK} line={0} /></group>
    <GSwitch p={sw} s={0.32} flip arrow={t > 33.27 ? "#ff3a3a" : "#2fd46a"} />
    {stamp > 0 ? <Sign p={[-1.0, 3.2 + (1 - stamp) * 0.4, -1.6]} s={[2.6 * stamp + 0.01, 0.6 * stamp + 0.01]} rot={[0, 0, 0.12]} text="BACKWARDS" bg="#d0242e" fg="#ffffff" size={54} frame={INK} /> : null}
    {ok > 0 ? <Sign p={[-0.8, 2.6, -1.2]} s={[2.6 * ok + 0.01, 0.55 * ok + 0.01]} text="MATCHES DRAWING" bg="#2fb45a" fg="#ffffff" size={40} frame={INK} /> : null}
    <Shelf p={[-5.0, 0, -4.4]} w={2} rows={4} seed={12} wood="#4a2a1a" /><Cabinet p={[4.8, 0, -4.0]} color="#6a5a4a" />
    <HangLamp p={[0, 5.6, -0.4]} color="#c0643a" /><Glow p={[0, 4.6, -0.4]} r={2.0} color="rgba(255,220,160,1)" o={0.4} />
    <Box p={[-2.4, 1.2, -0.8]} s={[0.8, 0.12, 0.6]} color="#e8e4dc" line={2} /><Mug p={[2.6, 1.1, 0.4]} color="#2a5ad8" />
    {[-1.6, -1.2].map((x) => <Cyl key={x} p={[x, 1.16, 0.6]} rt={0.03} h={0.6} color="#ffc23a" rot={[Math.PI / 2, 0, 0.4]} />)}
    <Plant p={[-6, 0, -2]} /><Clock p={[3.6, 4.4, -4.9]} r={0.5} t={t} /><Calendar p={[-3.2, 4.4, -4.9]} month="AUG" day="2001" s={1.0} />
    <Person p={P} h={h} look={eng} f={f} pose={{ mood: t < 36.4 ? "deadpan" : "smile", armR: R, armRK: 1, lookX: -0.5, arms: t > 36.6 ? "chest" : undefined }} />
  </>);
};

/* =================== S8 37.13 – 39.54  slammed into the air =================== */
const K8: Key[] = [
  { t: 36.9, pos: [3.6, 2.6, 7.0], look: [0, 1.4, 0], fov: 54 },
  { t: 38.2, pos: [2.8, 1.8, 6.4], look: [0, 1.0, 0], fov: 50 },
  { t: 39.7, pos: [2.4, 1.4, 6.8], look: [0, 1.0, 0], fov: 50 },
];
const S8 = ({ t }: Ctx) => {
  const heat = seg(t, 37.3, 37.9), fl = seg(t, 37.88, 37.95) * (1 - seg(t, 38.0, 38.5));
  return (<>
    <Cam t={t} keys={K8} impacts={[[37.88, 0.08]]} fovKick={[37.88]} />
    <ambientLight intensity={1.1} /><directionalLight position={[2, 6, 6]} intensity={1.2} color="#ffd0a0" /><pointLight position={[0, -1, 2]} intensity={6 * heat} distance={10} color="#ff7a2a" />
    <Stars p={[0, 2, -30]} s={[80, 60]} t={t} top="#060a24" bottom="#ff8a3a" n={80} />
    <Ball p={[0, -44, -20]} r={40} color="#2a6ad0" /><Glow p={[0, -4, -18]} r={20} color="rgba(120,180,255,1)" o={0.5} />
    {Array.from({ length: 22 }, (_, i) => { const kk = ((t * 2.2 + i / 22) % 1); return <Box key={i} p={[Math.sin(i * 7) * 4, -3 + kk * 10, -2 + Math.cos(i * 3) * 2]} s={[0.04, 1.2 + (i % 3) * 0.5, 0.04]} color={i % 3 ? "#ffe0b0" : "#ffffff"} line={0} />; })}
    {Array.from({ length: 10 }, (_, i) => { const kk = ((t * 1.6 + i / 10) % 1); return heat > 0.2 ? <Ball key={i} p={[Math.sin(i * 2.3) * 1.2 * (1 + kk), 0.2 + kk * 5, -1.2 + Math.cos(i * 2.3) * 0.6]} r={0.12 + kk * 0.2} color={kk < 0.4 ? "#ffd04a" : "#ff6a2a"} ink={0} /> : null; })}
    <Capsule p={[0, 1.2, 0]} rot={[0.2, t * 0.3, -0.15]} s={1.4} heat={heat} />
    <Glow p={[0, 0.4, 1]} r={3 + fl * 4} color="rgba(255,240,200,1)" o={0.4 * heat + fl * 0.5} />
    <Sign p={[-0.6, 4.8, -3]} s={[3.2, 0.6]} text="ATMOSPHERE" bg="#1a1a22" fg="#ffc23a" size={48} frame="#ff6a2a" />
  </>);
};

/* =================== S9 39.54 – 41.8  the backwards switch reads nothing =================== */
const K9: Key[] = [
  { t: 39.3, pos: [3.4, 3.4, 11], look: [0.8, 2.6, 0], fov: 54 },
  { t: 40.6, pos: [2.6, 3.4, 9.6], look: [0.8, 2.6, 0], fov: 52 },
  { t: 41.95, pos: [2.2, 3.6, 9.0], look: [1.4, 2.8, 0], fov: 50 },
];
const S9 = ({ t, f }: Ctx) => {
  const jolt = 39.81, w = seg(t, jolt, jolt + 0.15, Easing.in(Easing.quad)), zero = seg(t, 40.82, 41.0, Easing.out(Easing.back(2)));
  return (<>
    <Cam t={t} keys={K9} impacts={[[jolt, 0.06]]} fovKick={[40.82]} />
    <ambientLight intensity={1.1} /><directionalLight position={[3, 7, 6]} intensity={0.9} color="#ffc8a0" /><pointLight position={[-3, 3, 2]} intensity={5} distance={10} color="#ff7a2a" />
    <Floor kind="tile" a="#2a2f3a" b="#252a34" unit={1.0} />
    <Box p={[0, 4, -3]} s={[20, 10, 0.2]} color="#3a3f4a" />
    {[-4, -2.4, 3.2, 4.8].map((x, i) => <Box key={x} p={[x, 1.6 + (i % 2) * 1.6, -2.8]} s={[1.2, 1.0, 0.4]} color="#5a6478" />)}
    {[0, 1, 2, 3].map((i) => <Cyl key={i} p={[-1.6 + i * 0.3, 3, -2.7]} rt={0.06} h={6} color={["#d0242e", "#2a5ad8", "#ffc23a", "#2fb45a"][i]} line={0} />)}
    <group position={[-4.4, 4.4, -2.85]}><Cyl p={[0, 0, 0]} rt={1.0} h={0.2} color="#9aa4b8" rot={[Math.PI / 2, 0, 0]} /><Cyl p={[0, 0, 0.08]} rt={0.8} h={0.1} color="#ff8a2a" rot={[Math.PI / 2, 0, 0]} line={0} /></group>
    <Glow p={[-4.4, 4.4, -2.5]} r={1.8} color="rgba(255,140,50,1)" o={0.6 + 0.2 * Math.sin(t * 20)} />
    <GSwitch p={[0.4, 0.1, 0]} s={1.5} flip w={w} on={0} arrow="#ff3a3a" />
    <Sign p={[3.6, 5.0, -2.6]} s={[2.4, 1.0]} text={t < 40.82 ? "--" : "0.0 G"} bg="#0a0e1a" fg={t < 40.82 ? "#5a6478" : "#ff3a3a"} size={110} frame={INK} />
    {zero > 0 ? <Sign p={[3.6, 3.9, -2.5]} s={[2.4 * zero + 0.01, 0.55 * zero + 0.01]} text="NO SIGNAL" bg="#d0242e" fg="#ffffff" size={52} frame={INK} /> : null}
    <Dust t={t} area={[6, 5, 3]} color="rgba(255,180,120,.8)" />
  </>);
};

/* =================== S10 41.8 – 43.54  no chute, no parafoil: it streaks past the helicopter =================== */
const K10: Key[] = [
  { t: 41.6, pos: [-1.6, 8.4, 13], look: [-0.6, 7.6, -3], fov: 56 },
  { t: 43.7, pos: [-1.2, 8.0, 11.6], look: [-0.6, 7.4, -3], fov: 54 },
];
const S10 = ({ t, f }: Ctx) => {
  const k = seg(t, 41.85, 42.35, Easing.linear), cy = lerp(18, -6, k), x = seg(t, 42.71, 43.0, Easing.linear), shock = seg(t, 42.0, 42.2, Easing.out(Easing.back(2)));
  return (<>
    <Cam t={t} keys={K10} impacts={[[42.1, 0.02]]} />
    <Lights warm="#ffe0b0" />
    <Desert t={t} />
    <Heli p={[0, 6 + Math.sin(t * 1.6) * 0.15, -2]} t={t} hook={3.2} color="#2a5ad8">
      <Person p={[1.5, 0.5, 1.7]} h={2.4} look={pilot} f={f} shadow={false} pose={{ mood: t < 42.0 ? "worry" : "shock", lookX: -0.4, arms: t < 42.0 ? "chest" : "head", armK: t < 42.0 ? 0.4 : shock, sweat: 0.8, nerv: t > 42.0 ? 0.6 : 0 }} />
    </Heli>
    {k > 0 && k < 1 ? <><Capsule p={[3.6, cy, -5]} s={0.8} rot={[0.3, 0, 0.2]} />{[1, 2, 3, 4].map((i) => <Ball key={i} p={[3.6, cy + i * 0.9, -5]} r={0.2 + i * 0.1} color="#8a7a7a" ink={0} />)}</> : null}
    <GhostFoil p={[-3.6, 10.5, -4]} s={1.0} k={seg(t, 41.8, 42.0)} x={x} />
  </>);
};

/* =================== S11 43.54 – end  a hole in the Utah desert floor at 190+ mph =================== */
const K11: Key[] = [
  { t: 43.3, pos: [3.6, 1.4, 8.0], look: [0, 1.6, -1], fov: 58 },
  { t: 44.3, pos: [3.2, 1.6, 7.6], look: [0, 1.0, -1], fov: 56 },
  { t: 46.0, pos: [5, 7, 14], look: [0, 1.4, -1], fov: 58 },
  { t: 48.3, pos: [6, 11, 18], look: [0, 2.6, -2], fov: 58 },
];
const S11 = ({ t }: Ctx) => {
  const hit = 43.84, fall = seg(t, 43.5, hit, Easing.in(Easing.quad)), after = t - hit;
  const cap: V3 = t < hit ? [lerp(-3, 0, fall), lerp(14, 0.4, fall), -1] : [0, 0.4, -1];
  const dial = seg(t, 45.65, 46.9, Easing.out(Easing.cubic)), dk = seg(t, 45.4, 45.7, Easing.out(Easing.back(2)));
  return (<>
    <Cam t={t} keys={K11} impacts={[[hit, 0.12]]} />
    <Lights warm="#ffe0b0" />
    <Desert t={t} />
    {after > 0 ? <><Cyl p={[0, 0.03, -1]} rt={2.2} h={0.06} color="#6a3a1e" line={0} /><Cyl p={[0, 0.05, -1]} rt={1.5} h={0.06} color="#3a2010" line={0} />
      {Array.from({ length: 12 }, (_, i) => { const a = i * 0.52, v = 2 + (i % 3), tt = Math.min(after, 1.1); const y = 0.4 + v * 1.4 * tt - 4.9 * tt * tt; return <Ball key={i} p={[Math.cos(a) * v * tt, Math.max(0.15, y), -1 + Math.sin(a) * v * tt * 0.6]} r={0.16} color="#8a5a3e" />; })}
      {Array.from({ length: 9 }, (_, i) => { const k = clamp(after / 2.2), a = i * 0.7; return <Ball key={i} p={[Math.cos(a) * (1.2 + k * 3), 0.4 + k * 1.6 + (i % 3) * 0.4, -2.0 + Math.sin(a) * k]} r={0.3 + k * 0.7} color="#ecd2b0" ink={0} />; })}</> : null}
    <Capsule p={cap} rot={t < hit ? [0.3, 0, 0.25] : [0.45, 0.4, 0.3]} s={1.0} />
    {t < hit && fall > 0 ? [1, 2, 3].map((i) => <Ball key={i} p={[cap[0] - i * 0.3, cap[1] + i * 1.2, -1]} r={0.2 + i * 0.1} color="#8a7a7a" ink={0} />) : null}
    {after > 0 && after < 0.3 ? <Glow p={[0, 1, -0.4]} r={3} color="rgba(255,230,180,1)" o={1 - after / 0.3} /> : null}
    {dk > 0 ? <Dial p={[3.0, 0, 0.8]} v={dial * (t > 46.9 ? 1 : 0.99)} max={190} label="MPH" s={dk * 1.5} /> : null}
    <Heli p={[-2, 9 + Math.sin(t * 1.6) * 0.15, -6]} t={t} hook={3.2} s={0.8} color="#2a5ad8" />
  </>);
};

export const GN_FRAMES = 1444;
const CUTS = [0, 6.79, 9.98, 16.41, 21.77, 27.91, 32.47, 37.13, 39.54, 41.8, 43.54, GN_FRAMES / 30];
const TINT = ["rgba(255,170,90,.05)", "rgba(255,140,80,.06)", "rgba(40,60,180,.08)", "rgba(120,180,255,.05)", "rgba(0,160,90,.06)", "rgba(60,80,180,.05)", "rgba(255,140,60,.06)", "rgba(255,90,30,.08)", "rgba(255,110,40,.07)", "rgba(255,160,90,.05)", "rgba(255,150,80,.06)"];
export const Genesis: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11];
  const tr = ["ghost", "zoom", "flash", "ghost", "zoom", "whip", "ghost", "flash", "zoom", "whip", "zoom"] as const;
  const bg = ["#2a6ad0", "#2a6ad0", "#03040f", "#e8eef6", "#0e2a1a", "#d8dce6", "#3a2a1a", "#060a24", "#2a2f3a", "#2a6ad0", "#2a6ad0"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
