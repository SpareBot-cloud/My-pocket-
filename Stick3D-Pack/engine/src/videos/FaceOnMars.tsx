// "The Face on Mars" (Viking 1 1976 -> Mars Global Surveyor 1998 -> pareidolia) — 9:16 720x1280 30fps, 17 scenes, timed on Arghya's voiceover.
// In-world text only: lab sign, calendars (JULY 1976 / JULY 31 / APRIL 1998), lectern NASA, newspaper "FACE ON MARS!", book, TV, placard, chalkboard PAREIDOLIA.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, CanvasPlane, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Sign, Calendar, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Plant, Shelf, Lamp, Cabinet, Monitor, Dust, Rug, Frame, WindowCity } from "../style/props";
import { Cam, Key, FaceGroup, hand, Stars, Lectern, PressCam, Building, StreetLamp, Bench, Bin, SpotCone } from "../style/extra";
import { Sage } from "../style/genesis";
import { Bubble } from "../style/zeigarnik";
import { MarsGlobe, MarsGround, FaceMesa, Ring, drawPhoto1976, drawPhoto1998, Viking, Surveyor, ScanBeam, LightTable, StripPrinter, WallScreen, Paper, PaperStack, TV, Armchair, Book, Outlet, Cloud, Telescope, Placard, Fence } from "../style/mars";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const pop = Easing.out(Easing.back(2.2));
const lead: Look = { skin: "#f3ddc6", body: "#f4f4f0", outfit: "shirt", shirt: "#f4f4f0", tie: "#2a3a8a", hair: "swept", hairColor: "#3a2416", glasses: true, hat: "#2a3a8a", shoe: INK };
const lead98: Look = { ...lead, hair: "grey", hairColor: "#c8c8c8", body: "#3a5a8a", shirt: "#dfe8f6", tie: "#8a1a2a", hat: "#8a1a2a" };
const tech: Look = { skin: "#e8c4a0", body: "#c86a2a", outfit: "shirt", shirt: "#f0d8b0", hair: "bob", hairColor: "#6a3a1a", hat: "#c86a2a", shoe: "#3a2a1a" };
const tech2: Look = { skin: "#c89870", body: "#4a6a3a", outfit: "blazer", shirt: "#e8e0c8", hair: "short", hairColor: "#1a1008", hat: "#4a6a3a", shoe: INK };
const spoke: Look = { skin: "#f3ddc6", body: "#2a2f4a", outfit: "suit", shirt: "#ffffff", tie: "#c8202a", hair: "short", hairColor: "#5a3a1a", hat: "#2a2f4a", shoe: INK };
const viewer: Look = { skin: "#f0d0b0", body: "#3a8a5a", outfit: "hoodie", shirt: "#ffffff", hair: "short", hairColor: "#2a1a10", hat: "#3a8a5a", shoe: "#2a2a2a" };
const prot: Look = { skin: "#d8a880", body: "#8a2a5a", outfit: "leather", shirt: "#f0e0d0", hair: "swept", hairColor: "#2a1a10", hat: "#8a2a5a", shoe: INK };
const prot2: Look = { skin: "#f3ddc6", body: "#d8a020", outfit: "hoodie", shirt: "#fff", hair: "bob", hairColor: "#c86a2a", hat: "#d8a020", shoe: INK };
const guard: Look = { skin: "#c89870", body: "#2a3a5a", outfit: "suit", shirt: "#c8d0e0", tie: "#1a1a2a", hair: "short", hairColor: "#1a1008", hat: "#1a1a2a", badge: "#ffc23a", shoe: INK };

/* shared 1976 image-lab set */
const Lab76: React.FC<{ t: number }> = ({ t }) => (<>
  <Floor kind="carpet" a="#c8742a" b="#b8662a" />
  <WallDoor z={-4} W={22} kind="wood" a="#8a5a32" b="#7a4e2a" base="#4a2a14" />
  <SideWall x={-7} kind="wood" a="#7a4e2a" b="#6e4424" />
  <Sign p={[0, 5.4, -3.9]} s={[5.2, 0.8]} text="IMAGE PROCESSING LAB" bg="#1a2a5a" fg="#ffffff" size={52} frame="#c8a040" />
  <Calendar p={[-4.2, 4.0, -3.9]} month="JULY" day="1976" s={1.2} />
  <Shelf p={[-5.4, 0, -3.3]} w={2.2} rows={4} seed={3} wood="#5a3a1e" />
  <Cabinet p={[4.4, 0, -3.2]} color="#9a9a8a" /><Cabinet p={[6.0, 0, -3.2]} color="#8a8a7a" />
  {[-2.8, 2.8].map((x) => <group key={x}><Box p={[x, 6.6, -1]} s={[2.0, 0.1, 0.8]} color="#fff6d8" line={2} /><Glow p={[x, 6.1, -1]} r={1.4} color="rgba(255,240,200,1)" o={0.35} /></group>)}
  <Monitor p={[4.8, 2.3, -3.0]} screen="#1a3a2a" /><Monitor p={[-2.8, 2.6, -3.6]} screen="#1a2a3a" s={0.8} />
  <Plant p={[6.4, 0, -1.6]} /><Lamp p={[-6.2, 0, -1.2]} />
  <Frame p={[2.6, 3.8, -3.9]} s={[1.4, 1.0]} art={2} />
  <Dust t={t} area={[10, 5, 4]} color="rgba(255,230,190,.7)" />
</>);

/* =================== S1 0 – 3.24  an image team freezes over a photo from orbit =================== */
const K1: Key[] = [
  { t: 0, pos: [0.5, 5.2, 10.5], look: [0, 2.2, -1], fov: 56 },
  { t: 2.0, pos: [0.2, 3.8, 7.4], look: [0, 2.0, -1], fov: 52 },
  { t: 3.5, pos: [0, 3.4, 6.4], look: [0, 2.1, -1], fov: 46 },
];
const S1 = ({ t, f }: Ctx) => {
  const k = seg(t, 0.2, 1.9, Easing.inOut(Easing.quad)), lean = seg(t, 0.5, 1.1, io), frz = t > 1.14;
  const fz = frz ? seg(t, 1.14, 1.3, pop) : 0;
  return (<>
    <Cam t={t} keys={K1} fovKick={[1.14]} />
    <Lights warm="#ffe0b0" />
    <Lab76 t={t} />
    <StripPrinter p={[0, 0, -1.2]} k={k} draw={(c, W, H) => drawPhoto1976(c, W, H)} />
    <Person p={[-1.7, 0, -0.4]} h={2.6} look={lead} f={f} pose={{ mood: frz ? "shock" : "smile", lookX: 0.7, tilt: lean * 0.08 * (frz ? 0.5 : 1), arms: frz ? "chest" : "down", armK: fz, squash: frz && t < 1.3 ? 0.05 : 0 }} />
    <Person p={[1.75, 0, -0.3]} h={2.45} look={tech} f={f + 7} pose={{ mood: frz ? "shock" : "deadpan", lookX: -0.7, tilt: -lean * 0.08, arms: frz ? "head" : "down", armK: fz * 0.6 }} />
    <Person p={[3.0, 0, -1.2]} h={2.5} look={tech2} f={f + 13} pose={{ mood: frz ? "gulp" : "smile", lookX: -0.9, arms: "hold", armK: 0.4, sweat: frz ? 0.6 : 0 }} />
  </>);
};

/* =================== S2 3.24 – 8.64  July 1976: Viking 1 scouts Mars for a safe landing spot =================== */
const K2: Key[] = [
  { t: 3.0, pos: [-3, 4.5, 9], look: [0, 2.2, -2], fov: 58 },
  { t: 6.2, pos: [0, 5.5, 8], look: [0.5, 1.8, -3], fov: 56 },
  { t: 8.8, pos: [2.2, 4.2, 5.4], look: [1.4, 1.0, -3.5], fov: 50 },
];
const S2 = ({ t }: Ctx) => {
  const ox = lerp(-4, 3.2, seg(t, 3.0, 8.8, Easing.linear)), scan = seg(t, 6.2, 6.6) * (1 - seg(t, 8.3, 8.6)), tgt = seg(t, 7.6, 8.1, Easing.linear);
  const cal = seg(t, 3.35, 3.7, pop);
  return (<>
    <Cam t={t} keys={K2} />
    <ambientLight intensity={1.15} /><directionalLight position={[-8, 6, 4]} intensity={1.7} color="#fff0d8" />
    <Stars p={[0, 4, -30]} s={[80, 46]} t={t} top="#02030c" bottom="#140a1e" n={170} />
    <MarsGlobe p={[0, -6, -4]} r={7} rotY={t * 0.04} />
    <Viking p={[ox, 4.2, -2.6]} rot={[0.15, t * 0.1, 0.1]} s={0.75} cam={scan * 0.6} />
    <ScanBeam p={[ox, 3.6, -2.6]} h={2.8} r={1.4} o={scan} />
    {scan > 0 ? <Glow p={[ox, 1.0, -2.8]} r={1.3} color="rgba(150,230,255,1)" o={scan * 0.5} /> : null}
    <Ring p={[1.6, 0.95, -3.2]} r={0.7} k={tgt} color="#4aff7a" />
    {tgt > 0.9 ? <Ring p={[1.6, 0.95, -3.2]} r={0.35} k={1} color="#4aff7a" /> : null}
    {cal > 0 ? <Calendar p={[1.6, 6.0, -1.5]} month="JULY" day="1976" s={1.1 * cal} /> : null}
  </>);
};

/* =================== S3 8.64 – 10.93  instead, the picture shows a face =================== */
const K3: Key[] = [
  { t: 8.4, pos: [0, 5.6, 7.6], look: [0, 1.4, -0.6], fov: 58 },
  { t: 10.1, pos: [0, 5.0, 6.6], look: [0, 1.5, -0.6], fov: 54 },
  { t: 11.1, pos: [0, 4.8, 6.4], look: [0, 1.6, -0.6], fov: 56 },
];
const S3 = ({ t, f }: Ctx) => {
  const rev = seg(t, 8.7, 10.05, Easing.linear), sh = t > 10.18, jb = seg(t, 10.18, 10.5, pop);
  return (<>
    <Cam t={t} keys={K3} fovKick={[10.18]} />
    <Lights warm="#ffe8c8" />
    <Lab76 t={t} />
    <LightTable p={[0, 0, -0.6]} draw={(c, W, H) => drawPhoto1976(c, W, H, rev)} />
    <Box p={[1.0, 1.12, -0.05]} s={[0.5, 0.05, 0.12]} color="#c8202a" line={1} />
    <Ball p={[-1.0, 1.18, -1.1]} r={0.12} color="#e8e4dc" />
    <Person p={[-0.85, 0, -2.0 - jb * 0.3]} h={2.6} look={lead} f={f} pose={{ mood: sh ? "shock" : "worry", lookX: 0.6, tilt: sh ? -0.08 * jb : 0.1, arms: sh ? "head" : "point", armK: sh ? jb : seg(t, 8.9, 9.3) * 0.7, squash: sh && t < 10.4 ? 0.05 : 0 }} />
    <Person p={[0.95, 0, -2.0 - jb * 0.25]} h={2.45} look={tech} f={f + 7} pose={{ mood: sh ? "shock" : "deadpan", lookX: -0.6, tilt: sh ? 0.08 * jb : -0.08, arms: sh ? "chest" : "down", armK: jb }} />
  </>);
};

/* =================== S4 10.93 – 16.42  two eyes, a nose, a mouth, a mile wide, staring straight up =================== */
const K4: Key[] = [
  { t: 10.7, pos: [5, 6, 6], look: [0, 1.5, -6], fov: 54 },
  { t: 12.6, pos: [2.5, 8.5, 3], look: [0, 1.6, -6], fov: 52 },
  { t: 14.2, pos: [0, 11, 0.5], look: [0, 1.4, -6], fov: 56 },
  { t: 16.6, pos: [0, 15.5, -3.2], look: [0, 1.4, -6], fov: 50 },
];
const S4 = ({ t }: Ctx) => {
  const e = seg(t, 11.15, 11.6, Easing.linear), n = seg(t, 11.79, 12.2, Easing.linear), m = seg(t, 12.48, 12.95, Easing.linear);
  const fade = 1 - seg(t, 13.3, 13.7), mile = seg(t, 13.5, 14.0);
  return (<>
    <Cam t={t} keys={K4} />
    <ambientLight intensity={1.05} /><directionalLight position={[-12, 3, -4]} intensity={2.0} color="#ffd8b0" />
    <Stars p={[0, 20, -90]} s={[300, 80]} t={t} top="#e8a070" bottom="#f4c8a0" n={0} />
    <MarsGround seed={4} />
    <FaceMesa p={[0, 0, -6]} shadow={1} ridges={0} glowEyes={e * fade} glowNose={n * fade} glowMouth={m * fade} />
    {mile > 0 ? <group><Box p={[0, 0.25, -6 + 4.9]} s={[8.4 * mile, 0.08, 0.08]} color="#ffffff" line={2} />{[-1, 1].map((s) => <Box key={s} p={[s * 4.2 * mile, 0.4, -1.1]} s={[0.08, 0.4, 0.08]} color="#ffffff" line={2} />)}
      <Sign p={[0, 1.4, -0.9]} s={[3.6, 0.9]} text="1 MILE+" bg="#1a1a2a" fg="#ffffff" size={60} frame="#ffffff" rot={[-0.5, 0, 0]} /></group> : null}
    <Dust t={t} area={[12, 2, 6]} color="rgba(255,200,160,.7)" />
  </>);
};

/* =================== S5 16.42 – 21.07  within a week NASA shows the world: "a trick of light and shadow" =================== */
const K5: Key[] = [
  { t: 16.2, pos: [3.5, 3.6, 9.5], look: [0.4, 2.4, -2.5], fov: 56 },
  { t: 18.6, pos: [1.5, 3.4, 8.2], look: [0.3, 2.3, -2.5], fov: 54 },
  { t: 21.2, pos: [0, 3.4, 7.2], look: [0.5, 2.3, -2.5], fov: 52 },
];
const S5 = ({ t, f }: Ctx) => {
  const day = Math.min(31, 25 + Math.floor(seg(t, 16.5, 17.4, Easing.linear) * 6.99));
  const pt = seg(t, 18.2, 18.6, io), lamp = seg(t, 19.95, 20.3), shad = seg(t, 20.43, 20.8);
  const flash = (o: number) => { const q = ((t + o) * 1.3) % 1; return q < 0.08 ? 1 - q / 0.08 : 0; };
  return (<>
    <Cam t={t} keys={K5} />
    <Lights warm="#fff0d8" />
    <Floor kind="plank" a="#7a4a2a" b="#6a3e22" />
    <WallDoor z={-4} W={22} kind="plain" a="#2a3a6a" b="#26345e" base="#1a2448" />
    <Box p={[0, 0.2, -2.6]} s={[10, 0.4, 2.6]} color="#3a2a4a" />
    <WallScreen p={[1.8, 3.6, -3.85]} s={[3.6, 2.7]} draw={(c, W, H) => { drawPhoto1976(c, W, H); if (shad > 0) { c.strokeStyle = `rgba(255,225,74,${shad})`; c.lineWidth = 6; c.beginPath(); c.ellipse(W * 0.5, H * 0.5, W * 0.3, H * 0.33, 0, 0, 7 * shad); c.stroke(); } }} />
    <Calendar p={[-1.9, 4.6, -3.8]} month="JULY" day={String(day)} s={1.1} />
    <Lectern p={[-0.8, 0.4, -2.0]} h={1.1} color="#1a2a5a" label="NASA" />
    <Person p={[-0.8, 0.4, -3.1]} h={2.8} look={spoke} f={f} sy={0.4} pose={{ mood: t < 19.4 ? "smile" : "deadpan", lookX: 0.6, arms: "point", armK: pt, armR: [0.42, 0.62], armRK: pt }} />
    <SpotCone p={[-4.5, 6.5, -1.5]} h={4.5} r={1.3} o={0.25 * lamp} rot={[0, 0, -0.9]} />
    <Glow p={[1.8, 3.6, -3.6]} r={2.2} color="rgba(255,240,200,1)" o={0.3 * lamp} />
    {[[-3.4, 1.6, 0], [3.6, 1.3, 1], [-2.4, 2.4, 2]].map(([x, z, i]) => <group key={i}><Person p={[x, 0, z]} h={2.3} look={i === 1 ? tech2 : i === 2 ? prot2 : tech} f={f + i * 11} pose={{ mood: "deadpan", lookX: x < 0 ? 0.7 : -0.7, armR: [0.2, 0.72], armRK: 1, armL: [-0.1, 0.7], armLK: 1 }} />
      <FaceGroup p={[x, 0, z]}><PressCam p={hand(2.3, [0.08, 0.76], 0, false, 0.18)} s={0.9} /></FaceGroup>
      <Glow p={[x + 0.2, 1.75, z + 0.3]} r={0.9} color="rgba(255,255,255,1)" o={flash(i * 0.37)} /></group>)}
    {Array.from({ length: 6 }, (_, i) => <Box key={i} p={[-4 + i * 1.6, 0.5, 4.2]} s={[1.0, 1.0, 0.1]} color="#6a2a3a" line={2} />)}
  </>);
};

/* =================== S6 21.07 – 23.07  the story explodes anyway =================== */
const K6: Key[] = [
  { t: 20.9, pos: [0, 2.6, 8], look: [0, 1.8, -1], fov: 54 },
  { t: 23.2, pos: [0, 2.2, 6.2], look: [0, 2.2, -1], fov: 58 },
];
const S6 = ({ t, f }: Ctx) => {
  const ex = t - 21.69;
  return (<>
    <Cam t={t} keys={K6} impacts={[[21.69, 0.05]]} />
    <Lights warm="#fff0d0" />
    <Box p={[0, -0.05, -20]} s={[80, 0.1, 60]} color="#8a8a92" line={0} />
    <Box p={[0, 0.02, 1]} s={[30, 0.04, 3]} color="#b8b8c0" line={0} />
    <Building p={[-6, 0, -9]} s={[5, 9, 4]} color="#c86a4a" seed={2} /><Building p={[0, 0, -11]} s={[6, 12, 4]} color="#6a7ab8" seed={5} /><Building p={[6.5, 0, -9]} s={[5, 8, 4]} color="#d8a040" seed={7} />
    <group position={[-3.2, 0, -2.2]} name="newsstand"><Box p={[0, 1.2, 0]} s={[2.6, 2.4, 1.4]} color="#2a6a4a" /><Box p={[0, 2.6, 0.3]} s={[3.0, 0.2, 2.0]} color="#c8202a" />
      <Sign p={[0, 2.2, 0.72]} s={[2.2, 0.5]} text="NEWS" bg="#ffd24a" fg="#111" size={70} /></group>
    <PaperStack p={[0.4, 0, -0.6]} n={ex > 0 ? 4 : 9} />
    {ex > 0 ? Array.from({ length: 9 }, (_, i) => { const tt = Math.min(ex, 1.4), a = -1.2 + i * 0.3, v = 4 + (i % 3); return <Paper key={i} p={[0.4 + Math.sin(a) * v * tt * 0.8, 0.8 + v * 0.9 * tt - 2.2 * tt * tt, -0.6 + v * 0.7 * tt]} rot={[Math.sin(i) * 0.4 * tt, Math.cos(i) * 0.6 * tt, (i - 4) * 0.25 * tt]} s={0.55 + 0.1 * (i % 2)} head={"FACE ON\nMARS!"} />; }) : null}
    {ex > 0 && ex < 0.35 ? <Glow p={[0.4, 1, 0]} r={2} color="rgba(255,240,200,1)" o={1 - ex / 0.35} /> : null}
    <Person p={[2.8, 0, -0.6]} h={2.2} look={prot2} f={f} pose={{ mood: ex > 0 ? "laugh" : "grin", lookX: -0.4, arms: "up", armK: 0.9 }} />
    <FaceGroup p={[2.8, 0, -0.6]}><Paper p={[0, 2.35, 0.1]} s={0.45} head={"FACE ON\nMARS!"} /></FaceGroup>
    <StreetLamp p={[5.4, 0, -2]} on={0.3} /><Bin p={[4.2, 0, -1.6]} /><Bench p={[-6, 0, -1]} />
  </>);
};

/* =================== S7 23.07 – 26.58  books and TV swear a lost civilization carved it =================== */
const K7: Key[] = [
  { t: 22.9, pos: [-2.6, 3.4, 8.4], look: [-0.4, 1.8, -0.6], fov: 56 },
  { t: 25.0, pos: [-1.0, 3.2, 7.6], look: [0, 1.8, -0.6], fov: 54 },
  { t: 26.8, pos: [0, 3.0, 7.0], look: [0.2, 1.8, -0.6], fov: 52 },
];
const drawTV = (t: number) => (c: CanvasRenderingContext2D, W: number, H: number) => {
  c.fillStyle = "#e09060"; c.fillRect(0, 0, W, H); c.fillStyle = "#f4c8a0"; c.fillRect(0, 0, W, H * 0.4);
  c.fillStyle = "#b8582e"; c.beginPath(); c.ellipse(W * 0.55, H * 0.62, W * 0.3, H * 0.22, 0, 0, 7); c.fill();
  c.fillStyle = "#3a1a0e"; [[0.45, 0.55], [0.65, 0.55]].forEach(([x, y]) => { c.beginPath(); c.ellipse(W * x, H * y, 12, 7, 0, 0, 7); c.fill(); }); c.fillRect(W * 0.48, H * 0.72, W * 0.14, 6);
  for (let i = 0; i < 3; i++) { const x = W * (0.15 + i * 0.12), y = H * 0.82, sw = Math.sin(t * 12 + i * 2) * 0.6; c.strokeStyle = "#111"; c.lineWidth = 4; c.beginPath(); c.arc(x, y - 34, 8, 0, 7); c.stroke(); c.beginPath(); c.moveTo(x, y - 26); c.lineTo(x, y - 8); c.lineTo(x - 7, y + 6); c.moveTo(x, y - 8); c.lineTo(x + 7, y + 6); c.moveTo(x, y - 20); c.lineTo(x + 14, y - 26 + sw * 10); c.stroke(); }
  c.fillStyle = "rgba(0,0,0,.65)"; c.fillRect(0, H - 40, W, 40); c.fillStyle = "#ffd24a"; c.font = "900 26px Inter, Arial"; c.textAlign = "center"; c.fillText("LOST CIVILIZATION?", W / 2, H - 12);
  c.fillStyle = `rgba(255,255,255,${0.05 + 0.04 * Math.sin(t * 40)})`; for (let y = 0; y < H; y += 6) c.fillRect(0, y, W, 2);
};
const S7 = ({ t, f }: Ctx) => {
  const lift = seg(t, 23.1, 23.6, io), carved = seg(t, 25.88, 26.2, pop);
  const R: [number, number] = [0.2, lerp(0.42, 0.58, lift)];
  return (<>
    <Cam t={t} keys={K7} />
    <Lights warm="#ffd8a0" />
    <Floor kind="plank" a="#a8703a" b="#986230" />
    <WallDoor z={-4} W={22} kind="brick" a="#d8b890" b="#c8a880" base="#6a4a2a" />
    <SideWall x={-7} kind="plain" a="#e8c8a0" b="#dcbc94" />
    <Rug p={[0, 0.02, 0]} s={[7, 5]} a="#8a2a3a" b="#a83a48" />
    <Armchair p={[-1.6, 0, 0.3]} sy={0.37} />
    <Person p={[-1.6, 0, 0.42]} h={2.4} look={viewer} f={f} pose={{ sit: 1, mood: carved > 0 ? "shock" : "grin", lookX: 0.8, armR: R, armRK: 1, armL: [-0.14, 0.48], armLK: 0.8 }} />
    <FaceGroup p={[-1.6, 0, 0.42]}><Book p={hand(2.4, [R[0] + 0.02, R[1] + 0.06], 0, false, 0.18)} title={"THE FACE\nON MARS"} s={0.75} rot={[0, 0, -0.1]} /></FaceGroup>
    <TV p={[1.6, 0, -1.4]} rotY={-0.35} draw={drawTV(t)} />
    <Shelf p={[-4.6, 0, -3.3]} w={2.6} rows={4} seed={8} wood="#6a3e1e" />
    {[["MARS\nSECRETS", "#8a1a2a"], ["ANCIENT\nBUILDERS", "#1a4a3a"]].map(([ti, col], i) => <Book key={i} p={[-4.9 + i * 0.85, 3.4, -2.9]} title={ti} color={col} s={0.7} />)}
    <Lamp p={[-3.4, 0, -1.4]} /><Plant p={[4.2, 0, -2.6]} s={1.2} /><Frame p={[3.4, 4.0, -3.9]} s={[1.5, 1.1]} art={1} /><WindowCity p={[0, 4.2, -3.9]} s={[2.4, 1.8]} dusk />
    <Glow p={[1.4, 1.4, -0.6]} r={1.8} color="rgba(255,190,120,1)" o={0.3} />
  </>);
};

/* =================== S8 26.58 – 29.16  some accuse NASA of hiding the truth =================== */
const K8: Key[] = [
  { t: 26.4, pos: [1.5, 1.2, 7.5], look: [0, 2.6, -2], fov: 58 },
  { t: 29.3, pos: [-0.8, 1.0, 6.2], look: [0, 2.8, -2], fov: 52 },
];
const S8 = ({ t, f }: Ctx) => {
  const shake = Math.sin(t * 9) * 0.05, acc = seg(t, 27.0, 27.3, pop);
  return (<>
    <Cam t={t} keys={K8} fovKick={[27.43]} />
    <Lights warm="#e8eeff" />
    <Box p={[0, -0.05, -20]} s={[80, 0.1, 60]} color="#6a8a4a" line={0} />
    <Box p={[0, 0.01, 1.5]} s={[30, 0.04, 4]} color="#a8a8b0" line={0} />
    <Building p={[0, 0, -12]} s={[14, 7, 5]} color="#e8e4dc" seed={4} lit={0.2} />
    <Sign p={[0, 6.0, -9.45]} s={[3.6, 1.0]} text="NASA" bg="#1a2a8a" fg="#ffffff" size={130} />
    <Fence p={[0, 0, -2.4]} w={14} />
    <Person p={[1.8, 0, -4.4]} h={2.5} look={guard} f={f} pose={{ mood: "worry", lookX: -0.5, arms: "chest", armK: 0.7, sweat: t > 27.5 ? 0.5 : 0 }} />
    <Box p={[3.8, 1.2, -4.8]} s={[1.6, 2.4, 1.6]} color="#c8ccd8" />
    <Person p={[-0.6, 0, 0.2]} h={2.5} look={prot} f={f + 5} pose={{ mood: "angry", lookX: 0.3, armR: [0.16, 0.86 + shake], armRK: 1, armL: [-0.04, 0.84 + shake], armLK: 1 }} />
    <FaceGroup p={[-0.6, 0, 0.2]}><Placard p={hand(2.5, [0.06, 0.86 + shake], 0, false, 0.15)} text={"WHAT IS\nNASA HIDING?"} s={1.0} /></FaceGroup>
    <Person p={[1.6, 0, 0.8]} h={2.3} look={prot2} f={f + 9} pose={{ mood: "angry", lookX: -0.3, arms: "point", armK: acc, squash: Math.max(0, Math.sin(t * 7)) * 0.03 }} />
    <Person p={[-2.8, 0, -0.4]} h={2.4} look={tech2} f={f + 17} pose={{ mood: "angry", lookX: 0.6, arms: "up", armK: 0.5 + Math.sin(t * 6) * 0.2 }} />
    {[-6, -4.5, 5, 6.5].map((x, i) => <Sage key={i} p={[x, 0, -0.8 - (i % 2)]} s={1.4} seed={i + 2} />)}
    <StreetLamp p={[5.2, 0, -1.2]} on={0} />
  </>);
};

/* =================== S9 29.16 – 33.48  1998: Mars Global Surveyor flies over Cydonia =================== */
const K9: Key[] = [
  { t: 29.0, pos: [-5, 3, 6], look: [-1, 1.8, -2], fov: 56 },
  { t: 31.4, pos: [-1.5, 3.4, 6.5], look: [0.5, 1.4, -2.5], fov: 56 },
  { t: 33.6, pos: [2.5, 3.4, 5.4], look: [2.2, 0.6, -3], fov: 52 },
];
const S9 = ({ t }: Ctx) => {
  const x = lerp(-3.6, 2.8, seg(t, 29.0, 33.6, Easing.linear)), cal = seg(t, 29.42, 29.8, pop), cy = seg(t, 32.53, 33.0);
  return (<>
    <Cam t={t} keys={K9} />
    <ambientLight intensity={1.15} /><directionalLight position={[6, 7, 4]} intensity={1.7} color="#fff6e8" />
    <Stars p={[0, 4, -30]} s={[80, 46]} t={t} top="#02030c" bottom="#0a1230" n={170} />
    <MarsGlobe p={[1, -7, -5]} r={8} rotY={0.8 + t * 0.03} tilt={-0.15} />
    <Surveyor p={[x, 2.6, -1.6]} rot={[0.1, 0.25, -0.05]} s={0.55} />
    <Ring p={[2.4, 0.85, -3.2]} r={0.6} k={cy} color="#7ad8ff" />
    {cy > 0 ? <Glow p={[2.4, 0.95, -3.2]} r={0.9} color="rgba(122,216,255,1)" o={cy * 0.4} /> : null}
    {cal > 0 ? <Calendar p={[1.4, 4.8, -1.5]} month="APRIL" day="1998" s={1.1 * cal} /> : null}
  </>);
};

/* =================== S10 33.48 – 35.26  ...and takes a far sharper picture =================== */
const K10: Key[] = [
  { t: 33.3, pos: [2.8, -1.4, 4.2], look: [0, 1.0, -0.5], fov: 54 },
  { t: 35.4, pos: [1.8, -1.0, 3.2], look: [0, 0.8, -0.5], fov: 48 },
];
const S10 = ({ t }: Ctx) => {
  const sn = t - 34.16, fl = sn > 0 && sn < 0.4 ? 1 - sn / 0.4 : 0, beam = seg(t, 34.16, 34.4) * (1 - seg(t, 35.0, 35.3));
  return (<>
    <Cam t={t} keys={K10} fovKick={[34.16]} />
    <ambientLight intensity={1.15} /><directionalLight position={[6, 7, 4]} intensity={1.7} color="#fff6e8" />
    <Stars p={[0, 4, -24]} s={[70, 46]} t={t} top="#02030c" bottom="#0a1230" n={150} />
    <MarsGlobe p={[0, -16, -6]} r={13} rotY={1.2 + t * 0.02} />
    <Surveyor p={[0, 1.2, -0.5]} rot={[0.15, 0.4 + (t - 33.3) * 0.06, -0.05]} s={0.9} cam={fl} />
    <ScanBeam p={[0, 0.3, -0.3]} h={4} r={1.3} o={beam} />
    {fl > 0 ? <Glow p={[0, 0.2, -0.3]} r={3} color="rgba(220,245,255,1)" o={fl * 0.8} /> : null}
  </>);
};

/* =================== S11 35.26 – 39.99  no face: a worn-down mesa of rock and ridges, nothing carved =================== */
const K11: Key[] = [
  { t: 35.1, pos: [0, 15.5, -3.2], look: [0, 1.4, -6], fov: 50 },
  { t: 36.4, pos: [0, 13, -1.4], look: [0, 1.4, -6], fov: 52 },
  { t: 38.0, pos: [5.5, 4.2, 0.5], look: [0.5, 1.6, -6], fov: 54 },
  { t: 40.2, pos: [6.2, 2.6, -4.2], look: [0, 1.8, -6.5], fov: 50 },
];
const S11 = ({ t }: Ctx) => {
  const ghost = 1 - seg(t, 35.42, 36.0, Easing.linear), x = seg(t, 35.3, 35.6, pop) * (1 - seg(t, 35.8, 36.0));
  return (<>
    <Cam t={t} keys={K11} />
    <ambientLight intensity={1.3} /><directionalLight position={[2, 12, 3]} intensity={1.5} color="#fff4e8" />
    <Stars p={[0, 20, -90]} s={[300, 80]} t={t} top="#e0a888" bottom="#f4d0b0" n={0} />
    <MarsGround seed={4} />
    <FaceMesa p={[0, 0, -6]} shadow={0} ridges={1} />
    {ghost > 0 ? <CanvasPlane p={[0, 2.25, -6]} rot={[-Math.PI / 2, 0, 0]} s={[6.6, 7.6]} px={[330, 380]} additive draw={(c, W, H) => {
      c.clearRect(0, 0, W, H); c.setLineDash([14, 10]); c.strokeStyle = `rgba(255,255,255,${ghost})`; c.lineWidth = 5;
      c.beginPath(); c.ellipse(W * 0.32, H * 0.34, W * 0.12, H * 0.07, 0.15, 0, 7); c.stroke(); c.beginPath(); c.ellipse(W * 0.68, H * 0.34, W * 0.12, H * 0.07, -0.15, 0, 7); c.stroke();
      c.beginPath(); c.moveTo(W * 0.5, H * 0.42); c.lineTo(W * 0.43, H * 0.6); c.lineTo(W * 0.56, H * 0.6); c.closePath(); c.stroke(); c.beginPath(); c.ellipse(W * 0.5, H * 0.74, W * 0.2, H * 0.045, 0, 0, 7); c.stroke();
      if (x > 0) { c.setLineDash([]); c.strokeStyle = `rgba(255,60,60,${x})`; c.lineWidth = 18; c.beginPath(); c.moveTo(W * 0.2, H * 0.2); c.lineTo(W * 0.8, H * 0.85); c.moveTo(W * 0.8, H * 0.2); c.lineTo(W * 0.2, H * 0.85); c.stroke(); } }} /> : null}
    <Dust t={t} area={[12, 2, 6]} color="rgba(255,210,170,.7)" />
  </>);
};

/* =================== S12 39.99 – 42.78  the shadows that built the eyes and mouth are gone =================== */
const K12: Key[] = [
  { t: 39.8, pos: [-0.4, 3.6, 6.4], look: [0.3, 1.7, -0.6], fov: 54 },
  { t: 42.9, pos: [0.4, 3.6, 5.6], look: [0.4, 1.7, -0.6], fov: 50 },
];
const S12 = ({ t, f }: Ctx) => {
  const up = seg(t, 41.2, 42.1, io), h = 2.6, P: V3 = [-0.95, 0, -0.4];
  const R: [number, number] = [lerp(0.42, 0.3, up), lerp(0.42, 0.95, up)];
  const lp = hand(h, R, 0, false, 0.2), lampW: V3 = [P[0] + lp[0], lp[1], P[2] + 0.2];
  const M: V3 = [1.0, 1.1, -0.8];
  return (<>
    <Cam t={t} keys={K12} />
    <ambientLight intensity={0.55} /><directionalLight position={[3, 8, 5]} intensity={0.5} />
    <pointLight position={lampW} intensity={18} distance={8} color="#fff2c0" />
    <Floor kind="tile" a="#2a3448" b="#26303f" unit={1.2} />
    <WallDoor z={-4} W={22} kind="plain" a="#1e2a44" b="#1a253e" base="#10182c" />
    <Desk p={[1.0, 0, -0.8]} w={2.4} d={1.4} top="#5a6078" leg="#3a4058" />
    <FaceMesa p={M} s={0.18} shadow={1 - up} ridges={0.3} />
    <WallScreen p={[-2.4, 3.6, -3.85]} s={[2.4, 1.8]} draw={(c, W, H) => drawPhoto1976(c, W, H)} />
    <WallScreen p={[2.4, 3.6, -3.85]} s={[2.4, 1.8]} draw={(c, W, H) => drawPhoto1998(c, W, H)} />
    <Person p={P} h={h} look={lead98} f={f} pose={{ mood: up > 0.95 ? "smile" : "deadpan", lookX: 0.7, armR: R, armRK: 1 }} />
    <FaceGroup p={P}><Cyl p={lp} rt={0.08} rb={0.06} h={0.34} rot={[0, 0, lerp(-1.3, -2.6, up)]} color="#ffd24a" line={2} /></FaceGroup>
    <Glow p={lampW} r={0.7} color="rgba(255,240,180,1)" o={0.9} />
    <Shelf p={[4.8, 0, -3.3]} w={2} rows={4} seed={12} wood="#3a4058" /><Cabinet p={[-5, 0, -3.2]} color="#4a5068" /><Monitor p={[0.2, 1.1, -1.3]} screen="#1a3a5a" s={0.6} />
  </>);
};

/* =================== S13 42.78 – 44.07  your brain did the rest =================== */
const K13: Key[] = [
  { t: 42.6, pos: [0.4, 2.6, 6.0], look: [0.3, 2.5, -0.5], fov: 54 },
  { t: 44.2, pos: [0.3, 2.6, 5.4], look: [0.3, 2.6, -0.5], fov: 52 },
];
const S13 = ({ t, f }: Ctx) => {
  const k = seg(t, 42.95, 43.6, Easing.linear);
  return (<>
    <Cam t={t} keys={K13} />
    <Lights warm="#f0e0ff" />
    <Floor kind="tile" a="#3a2a5a" b="#342652" unit={1.2} />
    <WallDoor z={-4} W={22} kind="plain" a="#4a3a7a" b="#443672" base="#2a2048" />
    {Array.from({ length: 12 }, (_, i) => <Glow key={i} p={[-4 + (i % 6) * 1.6, 2 + Math.floor(i / 6) * 2.4, -3.8]} r={0.5} color="rgba(190,150,255,1)" o={0.25 + 0.15 * Math.sin(t * 4 + i)} />)}
    <Person p={[-0.4, 0, -0.5]} h={2.6} look={lead98} f={f} pose={{ mood: "smile", lookX: 0.5, arms: "head", armK: 0.35, tilt: 0.04 }} />
    <Bubble p={[1.0, 3.9, -0.2]} s={1.3} draw={(c, W, H) => {
      const cx = W / 2, cy = H * 0.42;
      c.fillStyle = "#b8582e"; [[-40, -22], [40, -22], [0, 8], [0, 44]].forEach(([x, y], i) => { c.beginPath(); c.ellipse(cx + x, cy + y, i === 3 ? 28 : 14, i === 3 ? 7 : 10, 0, 0, 7); c.fill(); });
      c.strokeStyle = "#e23b3b"; c.lineWidth = 6; c.lineCap = "round";
      c.beginPath(); c.ellipse(cx, cy + 4, 86, 70, 0, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * k); c.stroke();
      if (k > 0.6) { const q = (k - 0.6) / 0.4; c.beginPath(); c.arc(cx, cy + 24, 34, 0.25 * Math.PI, (0.25 + 0.5 * q) * Math.PI); c.stroke(); }
    }} />
  </>);
};

/* =================== S14 44.07 – 47.02  wired to find faces everywhere: in clouds =================== */
const K14: Key[] = [
  { t: 43.9, pos: [-2, 2.0, 7.5], look: [0, 2.4, -2], fov: 56 },
  { t: 45.6, pos: [-0.4, 1.6, 8.4], look: [0.6, 3.6, -3], fov: 58 },
  { t: 47.2, pos: [0.2, 1.5, 8.0], look: [0.9, 4.2, -4], fov: 56 },
];
const S14 = ({ t, f }: Ctx) => {
  const wk = seg(t, 44.07, 45.5, Easing.linear), x = lerp(-2.6, -0.4, wk), face = seg(t, 45.6, 46.4, io), see = seg(t, 46.26, 46.5, pop);
  return (<>
    <Cam t={t} keys={K14} />
    <Lights warm="#fff8e0" />
    <Stars p={[0, 10, -40]} s={[120, 50]} t={t} top="#3a8ae8" bottom="#bfe4ff" n={0} />
    <Box p={[0, -0.05, -20]} s={[80, 0.1, 60]} color="#5ab04a" line={0} />
    <Box p={[0, 0.01, 0.4]} s={[30, 0.03, 1.6]} color="#d8c090" line={0} />
    <Cloud p={[2.2, 7.4, -6]} s={1.1} face={face} t={t} />
    <Cloud p={[-6, 8.5, -10]} s={0.8} face={0} t={t + 3} /><Cloud p={[8, 9, -12]} s={0.9} face={0} t={t + 6} />
    {[-5.5, 4.6, 6.4].map((tx, i) => <group key={i} position={[tx, 0, -3 - i]} name="tree"><Cyl p={[0, 1.2, 0]} rt={0.22} h={2.4} color="#6a4022" /><Ball p={[0, 3.0, 0]} r={1.3} color="#3a9a3a" /></group>)}
    <Bench p={[3.2, 0, -1.4]} /><Bin p={[4.6, 0, -0.9]} /><StreetLamp p={[-4.2, 0, -1.2]} on={0} />
    <Person p={[x, 0, 0.4]} h={2.4} look={viewer} f={f} pose={{ walk: (x + 2.6) * 4.6, speed: wk < 1 ? 1 : 0, mood: see > 0 ? "laugh" : "smile", lookX: 0.6, arms: see > 0 ? "point" : "down", armK: see, armR: [0.3, 0.95], armRK: see, squash: t > 46.26 && t < 46.45 ? 0.05 : 0 }} />
  </>);
};

/* =================== S15 47.02 – 48.4  in electrical outlets =================== */
const K15: Key[] = [
  { t: 46.9, pos: [0.9, 1.8, 4.2], look: [0.4, 1.3, -1.6], fov: 54 },
  { t: 48.6, pos: [0.7, 1.7, 3.6], look: [0.4, 1.2, -1.6], fov: 50 },
];
const S15 = ({ t, f }: Ctx) => {
  const jb = seg(t, 47.67, 47.95, pop), eyes = seg(t, 47.6, 47.9);
  return (<>
    <Cam t={t} keys={K15} fovKick={[47.67]} />
    <Lights warm="#fff0d8" />
    <Floor kind="plank" a="#c89058" b="#b8804a" />
    <WallDoor z={-2} W={22} kind="plain" a="#7ac8b8" b="#72bfae" base="#e8e4dc" />
    <Outlet p={[1.0, 0.75, -1.94]} s={0.9} eyes={eyes} />
    <Person p={[-0.1 - jb * 0.25, 0, -0.7]} h={2.3} look={prot2} f={f} pose={{ mood: jb > 0 ? "laugh" : "deadpan", lookX: 0.8, hunch: 0.5 - jb * 0.3, arms: jb > 0 ? "chest" : "down", armK: jb }} />
    <Plant p={[2.6, 0, -1.4]} /><Frame p={[-1.6, 2.4, -1.95]} s={[1.0, 0.8]} art={3} /><Box p={[2.0, 0.2, -1.6]} s={[0.6, 0.4, 0.4]} color="#e23b3b" />
  </>);
};

/* =================== S16 48.4 – 49.69  even on another planet =================== */
const K16: Key[] = [
  { t: 48.2, pos: [-2.2, 1.6, 5.4], look: [0.4, 3.2, -3], fov: 56 },
  { t: 49.9, pos: [-1.2, 1.4, 4.6], look: [1.4, 4.6, -6], fov: 50 },
];
const S16 = ({ t, f }: Ctx) => {
  const glow = seg(t, 48.8, 49.2);
  return (<>
    <Cam t={t} keys={K16} />
    <ambientLight intensity={0.9} /><directionalLight position={[-3, 6, 5]} intensity={0.8} color="#b8c8ff" />
    <Stars p={[0, 8, -30]} s={[90, 50]} t={t} top="#03051a" bottom="#1a1a4a" n={200} />
    <Box p={[0, -0.05, -10]} s={[60, 0.1, 30]} color="#3a3a5a" line={0} />
    <Box p={[0, 0.4, -4]} s={[30, 0.8, 0.3]} color="#5a5a7a" />
    <MarsGlobe p={[4.5, 8.5, -16]} r={2.2} rotY={0.2} />
    <CanvasPlane p={[4.3, 8.9, -13.7]} s={[0.9, 0.9]} px={[120, 120]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.fillStyle = `rgba(60,16,8,${0.4 + glow * 0.5})`; c.beginPath(); c.ellipse(40, 44, 10, 7, 0, 0, 7); c.ellipse(80, 44, 10, 7, 0, 0, 7); c.fill(); c.beginPath(); c.moveTo(60, 52); c.lineTo(54, 72); c.lineTo(66, 72); c.fill(); c.beginPath(); c.ellipse(60, 88, 20, 5, 0, 0, 7); c.fill(); if (glow > 0) { c.strokeStyle = `rgba(255,225,74,${glow})`; c.lineWidth = 5; c.beginPath(); c.arc(60, 62, 52, 0, 7 * glow); c.stroke(); } }} />
    <Telescope p={[0.6, 0, -1.2]} aim={-0.85} yaw={-0.4} />
    <Person p={[-0.6, 0, -0.4]} h={2.4} look={viewer} f={f} pose={{ mood: glow > 0.5 ? "grin" : "smile", lookX: 0.9, armR: [0.24, 0.72], armRK: 0.8 }} />
    <Building p={[-8, 0, -8]} s={[4, 6, 3]} color="#2a2a4a" seed={3} lit={0.6} /><StreetLamp p={[-3.6, 0, -2.4]} on={1} />
  </>);
};

/* =================== S17 49.69 – end  scientists call it pareidolia =================== */
const K17: Key[] = [
  { t: 49.5, pos: [1.6, 3.4, 9.0], look: [0.2, 3.2, -2], fov: 56 },
  { t: 51.6, pos: [0.4, 3.4, 8.0], look: [0.2, 3.3, -2], fov: 54 },
];
const S17 = ({ t, f }: Ctx) => {
  const w = seg(t, 50.3, 50.95, Easing.linear), pt = seg(t, 49.8, 50.2, io);
  return (<>
    <Cam t={t} keys={K17} />
    <Lights warm="#fff0d0" />
    <Floor kind="plank" a="#8a5a32" b="#7a4e2a" />
    <WallDoor z={-4} W={22} kind="brick" a="#c8b8a0" b="#bca88e" base="#5a3a1e" />
    <CanvasPlane p={[0.5, 4.4, -3.85]} s={[4.8, 2.08]} px={[720, 312]} frame="#6a3a1e" draw={(c, W, H) => {
      c.fillStyle = "#20382c"; c.fillRect(0, 0, W, H); c.fillStyle = "rgba(255,255,255,.05)"; for (let i = 0; i < 30; i++) c.fillRect((i * 97) % W, (i * 53) % H, 40, 3);
      c.strokeStyle = "rgba(244,240,224,.85)"; c.lineWidth = 5; c.beginPath(); c.arc(110, 120, 60, 0, 7); c.stroke(); c.beginPath(); c.arc(88, 105, 8, 0, 7); c.arc(132, 105, 8, 0, 7); c.stroke(); c.beginPath(); c.arc(110, 128, 28, 0.2 * Math.PI, 0.8 * Math.PI); c.stroke();
      c.fillStyle = "#f4f0e0"; c.font = "900 76px Inter, Arial"; c.textAlign = "left"; c.textBaseline = "middle"; const s = "PAREIDOLIA"; c.fillText(s.slice(0, Math.ceil(s.length * w)), 200, H / 2 - 10);
      if (w >= 1) { c.fillRect(200, H / 2 + 40, 470, 6); } }} />
    <Desk p={[2.6, 0, -1.6]} w={2.4} d={1.2} top="#7a4e2a" leg="#5a3a1e" />
    <Book p={[2.2, 1.6, -1.6]} title={"FACES\nEVERYWHERE"} color="#1a4a3a" s={0.7} />
    <Person p={[-1.6, 0, -1.4]} h={2.6} look={lead98} f={f} pose={{ mood: w > 0.9 ? "grin" : "smile", lookX: 0.6, arms: "point", armK: pt }} />
    {[[-3.4, 2.2], [-1.2, 2.8], [1.4, 2.6], [3.4, 2.2]].map(([x, z], i) => <Person key={i} p={[x, 0, z]} h={2.0} look={[tech, tech2, prot2, viewer][i]} f={f + i * 7} pose={{ mood: w > 0.9 ? "smile" : "deadpan", lookX: -x * 0.2 }} />)}
    <Shelf p={[-5.6, 0, -3.3]} w={2} rows={4} seed={5} wood="#5a3a1e" /><Plant p={[5.6, 0, -2.6]} s={1.2} />
    <MarsGlobe p={[4.8, 2.0, -1.6]} r={0.45} rotY={t * 0.3} />
  </>);
};

export const FM_FRAMES = 1544;
const CUTS = [0, 3.24, 8.64, 10.93, 16.42, 21.07, 23.07, 26.58, 29.16, 33.48, 35.26, 39.99, 42.78, 44.07, 47.02, 48.4, 49.69, FM_FRAMES / 30];
const TINT = ["rgba(255,170,90,.05)", "rgba(255,110,60,.06)", "rgba(255,200,120,.05)", "rgba(255,120,60,.07)", "rgba(60,80,200,.05)", "rgba(255,200,80,.05)", "rgba(255,150,80,.06)", "rgba(60,120,255,.05)", "rgba(40,80,200,.07)", "rgba(120,200,255,.06)", "rgba(255,150,100,.05)", "rgba(255,220,140,.05)", "rgba(160,110,255,.06)", "rgba(120,200,255,.04)", "rgba(80,220,200,.05)", "rgba(60,60,200,.08)", "rgba(255,190,100,.05)"];
export const FaceOnMars: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17];
  const tr = ["ghost", "zoom", "flash", "ghost", "whip", "flash", "ghost", "whip", "zoom", "flash", "ghost", "zoom", "ghost", "whip", "zoom", "ghost", "flash"] as const;
  const bg = ["#7a4e2a", "#02030c", "#7a4e2a", "#e8a070", "#2a3a6a", "#6a7ab8", "#d8b890", "#6a8a4a", "#02030c", "#02030c", "#e0a888", "#1e2a44", "#4a3a7a", "#3a8ae8", "#7ac8b8", "#03051a", "#c8b8a0"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
