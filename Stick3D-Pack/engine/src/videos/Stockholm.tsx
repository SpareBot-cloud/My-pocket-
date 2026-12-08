// "Stockholm Syndrome" (Norrmalmstorg bank siege, Stockholm, August 1973) — 9:16 720x1280 30fps, 12 scenes, timed on Arghya's voiceover.
// S1 vault: Kristin lifts the phone; the call travels to the Prime Minister (flag).  S2 low two-shot: "SAVE ME?" crossed out; she steps in front of her captor, arms wide.
// S3 vault wall: calendar AUG 1973, days flip 23 -> 28, window cycles day/night, clock spins.  S4 bank hall: Olsson walks in through the doorway, four employees raise hands, gun held, STOCKHOLM.
// S5 corridor: Clark Olofsson walks in past the open cell gate, arm on his friend's shoulder.  S6 vault close-up: "I trust them" heart; police caps peek through the hatch; she flinches.
// S7 cross-section: police drill through the ceiling, hole opens, tear-gas canister drops, cloud fills the vault, hostages cower.
// S8 street: hostages stumble out of the bank doorway past press flashes; ALIVE.  S9 courtroom: they won't turn on the captors; months later they refuse to testify.
// S10 café: one hostage and Olofsson clink mugs, heart.  S11 office: psychiatrist strings the case board, names it.  S12 dark stage: STOCKHOLM SYNDROME drops; a glowing bond ties the terrified hostage to the captor who holds her heart.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, CanvasPlane, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Clock, Sign, Calendar, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Plant, Shelf, Lamp, Chair, Cabinet, Rug, Frame, WindowCity, Dust } from "../style/props";
import { Cam, Key, FaceGroup, hand, HangLamp, Mug, StreetLamp, Barrier, PressCam, Taxi, Bench, Bin, Hydrant, SpotCone, Curtain } from "../style/extra";
import { VaultDoor, DepositWall, Phone, Receiver, Rifle, Drill, GasCloud, SwedenFlag, Heart, CaseBoard, Stand } from "../style/stockholm";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin), pop = (t: number, a: number) => seg(t, a, a + 0.3, Easing.out(Easing.back(2.2)));
const W = 3.4; // walk phase per unit distance
const kristin: Look = { skin: "#fbe6d4", body: "#c8406a", outfit: "blazer", shirt: "#fff2f4", hair: "bob", hairColor: "#5a3418", shoe: INK };
const olsson: Look = { skin: "#f3ddc6", body: "#2a2a32", outfit: "leather", shirt: "#5a5a6a", hair: "short", hairColor: "#1a1010", hat: "#3a2a1a", glasses: true, shoe: INK };
const clark: Look = { skin: "#f3ddc6", body: "#6a7a3a", outfit: "shirt", shirt: "#e8e0c8", hair: "swept", hairColor: "#8a5a2a", shoe: INK };
const emp: Look[] = [
  { skin: "#fbe6d4", body: "#3a7ad8", outfit: "blazer", shirt: "#ffffff", hair: "bob", hairColor: "#e0c070", shoe: INK },
  { skin: "#f3ddc6", body: "#e0a030", outfit: "shirt", shirt: "#fff6e0", hair: "bob", hairColor: "#2a1a10", shoe: INK },
  { skin: "#f3ddc6", body: "#4a4a6a", outfit: "suit", tie: "#c8202e", shirt: "#ffffff", hair: "short", hairColor: "#3a2416", shoe: INK },
];
const police: Look = { skin: "#f3ddc6", body: "#1a2a5a", outfit: "suit", tie: "#0a1020", shirt: "#dfe8f6", hair: "short", hairColor: "#2a1a10", hat: "#1a2a5a", badge: "#ffc23a", shoe: INK };
const psych: Look = { skin: "#f3ddc6", body: "#6a4a3a", outfit: "blazer", shirt: "#f4efe6", tie: "#2a4a6a", hair: "grey", hairColor: "#c8c8c8", glasses: true, shoe: INK };
const judge: Look = { skin: "#f3ddc6", body: "#1a1a22", outfit: "suit", tie: "#1a1a22", shirt: "#ffffff", hair: "grey", hairColor: "#dcdcdc", glasses: true, shoe: INK };
const pros: Look = { skin: "#f3ddc6", body: "#5a5e6a", outfit: "suit", tie: "#2a5ad8", shirt: "#ffffff", hair: "swept", hairColor: "#3a2416", shoe: INK };

/* vault set shared by S1 / S2 / S6 (different cameras and actions) */
const Vault: React.FC<{ t: number; hatch?: number }> = ({ t, hatch = 0 }) => (<>
  <Floor kind="tile" a="#8a8e9a" b="#7e828e" unit={1.2} />
  <Box p={[0, 4.5, -4.1]} s={[24, 9, 0.2]} color="#9aa0ae" line={0} />
  <SideWall x={-6} kind="plain" a="#8e94a2" b="#868c9a" />
  <DepositWall p={[-2.2, 0.2, -3.95]} cols={9} rows={6} cell={0.66} />
  <VaultDoor p={[4.0, 1.9, -3.95]} r={1.6} t={0.2} />
  {[-4, 0, 4].map((x) => <group key={x}><Cyl p={[x, 6.4, -1]} rt={0.5} h={0.12} color="#e8e4dc" line={1} /><Glow p={[x, 6.0, -1]} r={1.5} color="rgba(255,240,200,1)" o={0.45} /></group>)}
  <Box p={[-5.2, 0.5, -2.8]} s={[1.0, 1.0, 1.0]} color="#5a6a4a" /><Box p={[-5.2, 1.2, -2.8]} s={[0.8, 0.4, 0.8]} color="#6a7a5a" />
  <Cabinet p={[5.6, 0, -2.6]} color="#6a7088" />
  <Box p={[2.2, 0.3, -3.3]} s={[0.9, 0.6, 0.6]} color="#c8a060" /><Box p={[2.4, 0.8, -3.3]} s={[0.6, 0.4, 0.5]} color="#b89050" />
  <Rug p={[0, 0.02, 0.6]} s={[5, 3]} a="#8a2a3a" b="#7a2232" />
  <Clock p={[1.0, 5.2, -3.95]} r={0.45} t={t + 3} />
  <Box p={[-1.2, 0.03, 2.2]} s={[1.4, 0.04, 0.9]} color="#f4efe6" line={1} rot={[0, 0.3, 0]} />
  {hatch > 0 ? <CanvasPlane p={[1.0, 3.3, -3.98]} s={[1.6, 1.0]} px={[320, 200]} frame="#3a3e48" draw={(c, Wd, H) => {
    c.fillStyle = "#1a1e28"; c.fillRect(0, 0, Wd, H);
    for (const [x, d] of [[90, 0], [230, 0.15]] as const) { const y = H + 20 - clamp(hatch - d) * 120; c.fillStyle = "#f3ddc6"; c.beginPath(); c.arc(x, y + 30, 46, 0, 7); c.fill(); c.fillStyle = "#1a2a5a"; c.fillRect(x - 54, y - 30, 108, 34); c.fillStyle = "#ffc23a"; c.fillRect(x - 10, y - 24, 20, 16); c.fillStyle = INK; c.beginPath(); c.arc(x - 16, y + 26, 7, 0, 7); c.arc(x + 16, y + 26, 7, 0, 7); c.fill(); }
    c.fillStyle = "#6a6e7a"; for (let i = 1; i < 6; i++) c.fillRect(i * Wd / 6 - 5, 0, 10, H);
  }} /> : <Box p={[1.0, 3.3, -3.98]} s={[1.7, 1.1, 0.06]} color="#3a3e48" />}
</>);

/* =================== S1 0 – 4.75  Kristin picks up the phone in the vault, calls the Prime Minister =================== */
const K1: Key[] = [
  { t: 0, pos: [3.5, 6.5, 10], look: [1.5, 2.4, -3], fov: 58 },
  { t: 1.6, pos: [0.6, 3.8, 7.4], look: [-0.9, 1.5, -0.5], fov: 54 },
  { t: 3.3, pos: [-1.6, 3.6, 7.2], look: [-1.8, 2.4, -2], fov: 56 },
  { t: 4.9, pos: [-2.2, 4.0, 7.0], look: [-2.6, 3.0, -3], fov: 54 },
];
const S1 = ({ t, f }: Ctx) => {
  const h = 2.6, P: V3 = [-0.5, 0, 0.6], ph: V3 = [-1.7, 1.12, 0.4];
  const reach = seg(t, 0.75, 1.1, io), lift = seg(t, 1.15, 1.55, io), lifted = t > 1.12;
  const L: [number, number] = !lifted ? [lerp(-0.1, -0.44, reach), lerp(0.4, 0.46, reach)] : [lerp(-0.44, -0.16, lift), lerp(0.46, 0.84, lift)];
  const call = seg(t, 2.8, 3.6, Easing.linear), pm = pop(t, 3.22), fl = pop(t, 4.09);
  const A: V3 = [-1.0, 3.0, 0.4], B: V3 = [-3.2, 4.4, -3.6];
  return (<>
    <Cam t={t} keys={K1} fovKick={[3.6]} />
    <Lights warm="#fff0d8" />
    <Vault t={t} />
    <Desk p={[-1.9, 0, 0.3]} w={2.0} top="#8a5a32" leg="#5a3418" d={1.1} />
    <Phone p={ph} lifted={lifted} />
    <Box p={[-2.5, 1.18, 0.4]} s={[0.5, 0.06, 0.7]} color="#f4efe6" line={1} />
    <Person p={P} h={h} look={kristin} f={f} pose={{ mood: t < 2.6 ? "worry" : "deadpan", armL: L, armLK: 1, lookX: lifted ? 0.2 : -0.6 }} />
    {lifted ? <FaceGroup p={P}><Receiver p={hand(h, L, 0, false, 0.2)} rot={[0, 0, lift * 0.2 - 1.4 * (1 - lift)]} s={0.7} /></FaceGroup> : null}
    {Array.from({ length: 12 }, (_, i) => i / 12 < call ? <Ball key={i} p={[lerp(A[0], B[0], i / 12), lerp(A[1], B[1], i / 12) + Math.sin(i * 1.3 + t * 8) * 0.08, lerp(A[2], B[2], i / 12)]} r={0.07} color="#ffd24a" ink={0} /> : null)}
    {pm > 0 ? <group position={[B[0], B[1] + 0.2, B[2] - 0.3]} scale={pm}><Sign p={[0, 0, 0]} s={[2.6, 0.7]} text="PRIME MINISTER" bg="#1b5fae" fg="#ffcd00" size={58} frame={INK} /></group> : null}
    {fl > 0 ? <group scale={fl} position={[-0.8, 3.6, -3.7]}><SwedenFlag p={[0, 0, 0]} s={0.8} t={t} /></group> : null}
  </>);
};

/* =================== S2 4.75 – 7.71  not begging — defending her captor =================== */
const K2: Key[] = [
  { t: 4.5, pos: [-1.2, 1.6, 7.6], look: [0, 1.6, -0.5], fov: 56 },
  { t: 6.2, pos: [-0.4, 1.5, 7.0], look: [0.2, 1.7, -0.5], fov: 54 },
  { t: 7.9, pos: [0.6, 1.4, 6.6], look: [0.5, 1.8, -0.5], fov: 50 },
];
const S2 = ({ t, f }: Ctx) => {
  const h = 2.6, step = seg(t, 6.35, 6.95, io), x = lerp(-1.4, -0.1, step), P: V3 = [x, 0, 0.9];
  const save = pop(t, 4.95), cross = seg(t, 5.65, 5.95, Easing.out(Easing.cubic)), wide = seg(t, 6.7, 7.0, Easing.out(Easing.back(1.6)));
  const moving = step > 0 && step < 1;
  return (<>
    <Cam t={t} keys={K2} fovKick={[6.5]} />
    <Lights warm="#ffe8c8" />
    <Vault t={t} />
    <Person p={[1.0, 0, -0.6]} h={2.8} look={olsson} f={f} pose={{ mood: t < 6.6 ? "deadpan" : "shock", armR: [0.1, 0.46], armL: [-0.14, 0.5], lookX: -0.5 }} />
    <FaceGroup p={[1.0, 0, -0.6]}><Rifle p={hand(2.8, [0, 0.47], 0, false, 0.12)} ang={-0.5} s={1.1} /></FaceGroup>
    <Person p={P} h={h} look={kristin} f={f} pose={{ mood: t < 6.4 ? "deadpan" : "angry", walk: moving ? (x + 1.4) * W : undefined, speed: moving ? 0.6 : 0, armR: [lerp(0.12, 0.48, wide), lerp(0.42, 0.62, wide)], armL: [lerp(-0.12, -0.48, wide), lerp(0.42, 0.62, wide)], lookX: 0.1 }} />
    {save > 0 ? <group position={[-0.6, 3.9, 0.2]} scale={save * (1 - seg(t, 6.3, 6.5))}><Sign p={[0, 0, 0]} s={[2.4, 0.8]} text="SAVE ME?" bg="#ffffff" fg="#1a1a22" size={72} frame={INK} />
      {cross > 0 ? [0.4, -0.4].map((a) => <Box key={a} p={[0, 0, 0.08]} s={[2.6 * cross, 0.16, 0.05]} rot={[0, 0, a]} color="#e0182d" line={0} />) : null}</group> : null}
    {wide > 0 ? <Glow p={[x, 1.6, 1.0]} r={2.2} color="rgba(255,90,120,1)" o={0.25 * wide} /> : null}
  </>);
};

/* =================== S3 7.71 – 10.67  August 1973, six days =================== */
const K3: Key[] = [
  { t: 7.5, pos: [2.0, 3.4, 8.4], look: [0, 2.8, -3], fov: 56 },
  { t: 9.6, pos: [0.8, 3.4, 7.4], look: [0, 3.0, -3], fov: 52 },
  { t: 10.8, pos: [0.4, 3.4, 7.0], look: [0, 3.0, -3], fov: 50 },
];
const S3 = ({ t, f }: Ctx) => {
  const n = t < 9.77 ? 0 : Math.min(5, Math.floor((t - 9.77) / 0.13)), dayK = (t - 9.77) / 0.78;
  const night = t > 9.77 && t < 10.6 ? 0.5 + 0.5 * Math.sin(dayK * Math.PI * 2 * 5.5 - Math.PI / 2) : 0;
  const cal = pop(t, 7.87), yr = pop(t, 8.22), six = pop(t, 9.77);
  return (<>
    <Cam t={t} keys={K3} />
    <ambientLight intensity={1.4 - night * 0.6} /><directionalLight position={[4, 8, 6]} intensity={1.2} color={night > 0.5 ? "#8aa0ff" : "#ffe8c8"} />
    <Floor kind="plank" a="#7a5a3a" b="#6e5034" unit={1.0} />
    <WallDoor z={-3.6} W={22} kind="brick" a="#b85a3a" b="#a84e32" base="#4a2a1a" />
    <CanvasPlane p={[2.8, 3.6, -3.5]} s={[2.2, 2.6]} px={[220, 260]} frame="#4a2a1a" draw={(c, Wd, H) => {
      const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, night > 0.5 ? "#0a1240" : "#5ab0ff"); g.addColorStop(1, night > 0.5 ? "#2a2a6a" : "#ffe0b0"); c.fillStyle = g; c.fillRect(0, 0, Wd, H);
      c.fillStyle = night > 0.5 ? "#f4f0d0" : "#ffd24a"; c.beginPath(); c.arc(Wd * 0.5 + Math.cos(dayK * 34) * 50, H * 0.35, 26, 0, 7); c.fill();
      c.fillStyle = "#2a3050"; for (let i = 0; i < 6; i++) c.fillRect(i * 38, H - 60 - (i % 3) * 30, 34, 200); c.strokeStyle = "#4a2a1a"; c.lineWidth = 8; c.strokeRect(Wd / 2 - 4, 0, 8, H); c.beginPath(); c.moveTo(0, H / 2); c.lineTo(Wd, H / 2); c.stroke();
    }} />
    {cal > 0 ? <group scale={cal} position={[-0.6, 3.6, -3.4]}><Calendar p={[0, 0, 0]} month={t < 8.22 ? "AUGUST" : "AUG 1973"} day={`${23 + n}`} s={2.0} /></group> : null}
    {six > 0 ? <group scale={six} position={[-0.6, 5.4, -3.2]}><Sign p={[0, 0, 0]} s={[2.0, 0.6]} text={`DAY ${n + 1}`} bg="#e0182d" fg="#ffffff" size={64} frame={INK} /></group> : null}
    {yr > 0 && t < 9.4 ? <group scale={yr} position={[-3.6, 5.2, -3.3]}><Sign p={[0, 0, 0]} s={[1.8, 0.7]} text="1973" bg="#1a1a22" fg="#ffd24a" size={80} frame={INK} /></group> : null}
    <Clock p={[-3.6, 3.6, -3.4]} r={0.6} t={t < 9.77 ? t : 9.77 + (t - 9.77) * 40} speed={t < 9.77 ? 1 : 30} />
    <Lamp p={[4.6, 0, -2.4]} color={night > 0.5 ? "#ffd24a" : "#ffe9a8"} />{night > 0.5 ? <Glow p={[4.6, 2.5, -2.2]} r={1.4} color="rgba(255,210,90,1)" o={0.6} /> : null}
    <Chair p={[-4.4, 0, -1.6]} rotY={0.4} color="#6a3a2a" /><Plant p={[5.6, 0, -1.2]} /><Bin p={[-5.4, 0, -2.4]} color="#5a6a4a" />
    <Box p={[3.4, 0.25, -2.6]} s={[1.4, 0.5, 0.8]} color="#c8a060" /><Box p={[-2.6, 0.2, 0.4]} s={[0.6, 0.4, 0.6]} color="#c8a060" />
    <Person p={[1.7, 0, -1.4]} h={2.5} look={kristin} f={f} pose={{ mood: n > 3 ? "gulp" : "worry", hunch: clamp(n / 5) * 0.8, sweat: n > 2 ? 0.6 : 0, lookX: -0.7, arms: "chest", armK: 0.6 }} />
    <Dust t={t} area={[8, 5, 3]} color="rgba(255,230,190,.8)" />
  </>);
};

/* =================== S4 10.67 – 16.33  escaped convict Jan-Erik Olsson holds four employees, Stockholm =================== */
const K4: Key[] = [
  { t: 10.5, pos: [4.6, 3.2, 6.0], look: [3.4, 2.4, -3], fov: 56 },
  { t: 12.2, pos: [2.6, 3.6, 8.0], look: [1.4, 2.0, -0.5], fov: 52 },
  { t: 13.6, pos: [0.4, 4.4, 10.0], look: [-0.4, 1.8, -1.5], fov: 58 },
  { t: 14.9, pos: [1.0, 3.8, 9.0], look: [0, 1.9, -1.2], fov: 54 },
  { t: 16.5, pos: [0.2, 5.4, 12.5], look: [-0.4, 2.6, -2.5], fov: 60 },
];
const S4 = ({ t, f }: Ctx) => {
  const h = 2.8, wk = seg(t, 10.7, 12.0, Easing.linear), A: V3 = [3.6, 0, -6.0], B: V3 = [1.8, 0, 0.6];
  const P: V3 = [lerp(A[0], B[0], wk), 0, lerp(A[2], B[2], wk)], dist = Math.hypot(B[0] - A[0], B[2] - A[2]) * wk, moving = wk > 0 && wk < 1;
  const aim = seg(t, 14.6, 14.95, io), conv = pop(t, 10.85), nm = pop(t, 12.12), sto = pop(t, 15.45);
  const R: [number, number] = [lerp(0.1, 0.36, aim), lerp(0.46, 0.6, aim)], Lh: [number, number] = [lerp(-0.14, 0.12, aim), lerp(0.5, 0.6, aim)];
  return (<>
    <Cam t={t} keys={K4} fovKick={[14.77]} />
    <Lights warm="#fff2d8" />
    <Floor kind="marble" a="#e8e0d0" b="#d8ccb8" unit={1.4} />
    <WallDoor z={-4} W={22} kind="wood" a="#a06a3a" b="#946034" door={{ x: 3.6, w: 2.2, h: 3.6 }} base="#4a2a1a" />
    <Box p={[3.6, 1.8, -7.5]} s={[4, 3.6, 0.2]} color="#e8e4dc" line={0} /><Box p={[3.6, 0.01, -5.8]} s={[2.4, 0.02, 3.6]} color="#c8c0b0" line={0} />
    <Box p={[2.5, 1.8, -3.4]} s={[0.1, 3.6, 1.2]} color="#7a4a26" rot={[0, -1.2, 0]} />
    <WindowCity p={[-4.6, 3.6, -3.9]} s={[3.0, 2.6]} />
    <Box p={[-1.4, 0.6, -1.4]} s={[6.4, 1.2, 0.8]} color="#7a4a26" /><Box p={[-1.4, 1.24, -1.4]} s={[6.6, 0.1, 0.9]} color="#3a2a1a" />
    {[-3.6, -1.4, 0.8].map((x) => <Box key={x} p={[x, 1.9, -1.45]} s={[0.06, 1.2, 0.06]} color="#c8a040" line={0} />)}
    <Sign p={[-1.4, 5.4, -3.9]} s={[5.0, 0.8]} text="KREDITBANKEN" bg="#14325a" fg="#ffd24a" size={70} frame={INK} />
    {[0, 1, 2, 3].map((i) => { const up = seg(t, 13.47 + i * 0.16, 13.75 + i * 0.16, Easing.out(Easing.back(1.8))); const lk = i === 0 ? kristin : emp[i - 1];
      return <Person key={i} p={[-3.8 + i * 1.6, 0, -2.2]} h={2.7} look={lk} f={f} shadow={false} pose={{ mood: up > 0.5 ? "shock" : "smile", arms: up > 0 ? "up" : "down", armK: up, sweat: up > 0.5 ? 0.6 : 0, nerv: t > 14.8 ? 0.6 : 0, lookX: 0.8 }} />; })}
    {conv > 0 ? <group scale={conv} position={[0.9, 3.4, -3.85]}><Sign p={[0, 0, 0]} s={[1.5, 1.7]} text={"ESCAPED\nCONVICT"} bg="#f4e8c8" fg="#c8202e" size={50} frame="#4a2a1a" /></group> : null}
    <Person p={P} h={h} look={olsson} f={f} pose={{ mood: t < 14.7 ? "deadpan" : "angry", walk: moving ? dist * W : undefined, speed: moving ? 0.6 : 0, flip: true, armR: R, armL: Lh, lookX: -0.8 }} />
    <FaceGroup p={P}><group rotation={[0, Math.PI, 0]}><Rifle p={[-R[0] * h * 0.5, lerp(0.47, 0.6, aim) * h, -0.12]} ang={lerp(-0.6, 0.0, aim)} s={1.1} /></group></FaceGroup>
    {nm > 0 ? <group scale={nm} position={[B[0], 3.6, B[2]]}><Sign p={[0, 0, 0]} s={[2.8, 0.6]} text="JAN-ERIK OLSSON" bg="#1a1a22" fg="#ffffff" size={52} frame="#e0182d" face /></group> : null}
    {sto > 0 ? <group scale={sto} position={[-4.6, 5.3, -3.8]}><Sign p={[0, 0, 0]} s={[3.0, 0.6]} text="STOCKHOLM" bg="#1b5fae" fg="#ffcd00" size={62} frame={INK} /></group> : null}
    <Plant p={[-6.2, 0, -2.8]} /><Plant p={[5.8, 0, -3]} /><Bench p={[-5.2, 0, 1.4]} rotY={0.4} /><Clock p={[0.9, 5.4, -3.9]} r={0.4} t={t} /><HangLamp p={[-1.4, 6.6, -1.4]} color="#c8a040" />
  </>);
};

/* =================== S5 16.33 – 18.39  alongside his friend Clark Olofsson =================== */
const K5: Key[] = [
  { t: 16.1, pos: [-2.6, 2.8, 6.4], look: [-1.8, 2.2, -0.5], fov: 54 },
  { t: 17.4, pos: [-0.6, 2.8, 6.2], look: [-0.2, 2.4, -0.5], fov: 52 },
  { t: 18.6, pos: [0.2, 3.0, 5.6], look: [0.2, 2.6, -0.5], fov: 48 },
];
const S5 = ({ t, f }: Ctx) => {
  const h = 2.7, wk = seg(t, 16.33, 17.25, Easing.out(Easing.quad)), x = lerp(-4.6, -0.75, wk), P: V3 = [x, 0, 0.2], moving = wk > 0.02 && wk < 0.98;
  const arm = seg(t, 17.1, 17.45, io), nm = pop(t, 17.67), fr = pop(t, 17.04);
  return (<>
    <Cam t={t} keys={K5} />
    <ambientLight intensity={1.2} /><directionalLight position={[-4, 8, 5]} intensity={1.3} color="#ffe6b0" />
    <Floor kind="tile" a="#5a6a5a" b="#526252" unit={1.0} />
    <WallDoor z={-3} W={22} kind="brick" a="#6a7a6a" b="#5e6e5e" base="#2a3a2a" />
    <group position={[-4.4, 0, -2.6]}>{Array.from({ length: 7 }, (_, i) => <Cyl key={i} p={[-1.6 + i * 0.4, 1.8, 0]} rt={0.05} h={3.6} color="#3a3e48" />)}<Box p={[-0.4, 3.6, 0]} s={[2.8, 0.12, 0.12]} color="#3a3e48" /></group>
    <group position={[-2.6, 0, -2.6]} rotation={[0, -1.3, 0]}>{Array.from({ length: 4 }, (_, i) => <Cyl key={i} p={[0.2 + i * 0.4, 1.8, 0]} rt={0.05} h={3.6} color="#3a3e48" />)}<Box p={[0.8, 3.0, 0]} s={[1.6, 0.1, 0.1]} color="#3a3e48" /></group>
    {[-5, 0, 5].map((xx) => <group key={xx}><Cyl p={[xx, 6.2, -1]} rt={0.3} h={0.3} color="#3a3e48" /><Glow p={[xx, 5.8, -1]} r={1.2} color="rgba(255,230,160,1)" o={0.5} /></group>)}
    <Sign p={[3.2, 4.6, -2.9]} s={[2.6, 0.6]} text="CELL BLOCK C" bg="#2a3a2a" fg="#e8e4dc" size={52} frame={INK} />
    <Bench p={[4.4, 0, -2.2]} /><Bin p={[5.6, 0, -1.4]} color="#3a3e48" /><Box p={[2.0, 0.4, -2.5]} s={[1.0, 0.8, 0.6]} color="#8a7a5a" />
    <Person p={[-5.4, 0, -1.0]} h={2.7} look={police} f={f} pose={{ mood: "deadpan", arms: "chest", armK: 0.5, lookX: 0.6 }} />
    <Person p={[0.75, 0, 0.2]} h={2.8} look={olsson} f={f} pose={{ mood: t < 17.0 ? "smile" : "grin", flip: true, lookX: -0.7, arms: t > 17.0 ? "up" : "down", armK: seg(t, 17.0, 17.3) * 0.6 }} />
    <Person p={P} h={h} look={clark} f={f} pose={{ mood: "grin", walk: moving ? (x + 4.6) * W : undefined, speed: moving ? 0.6 : 0, armR: [lerp(0.15, 0.5, arm), lerp(0.42, 0.66, arm)], armRK: 1, lookX: 0.7 }} />
    {fr > 0 ? <Heart p={[0, 3.9, 0.3]} s={fr * 0.9} /> : null}
    {nm > 0 ? <group scale={nm} position={[x, 3.6, 0.4]}><Sign p={[0, 0, 0]} s={[2.8, 0.6]} text="CLARK OLOFSSON" bg="#1a1a22" fg="#ffffff" size={52} frame="#e0182d" face /></group> : null}
    <Dust t={t} area={[8, 5, 3]} color="rgba(230,240,200,.8)" />
  </>);
};

/* =================== S6 18.39 – 23.31  "I trust them completely" … it's the police she fears =================== */
const K6: Key[] = [
  { t: 18.2, pos: [-2.4, 3.6, 6.4], look: [-0.4, 1.7, -1.0], fov: 54 },
  { t: 20.8, pos: [-1.6, 3.6, 7.0], look: [0, 1.9, -1.6], fov: 54 },
  { t: 22.0, pos: [-1.0, 3.8, 7.0], look: [0.6, 2.4, -3], fov: 52 },
  { t: 23.4, pos: [-0.6, 3.8, 6.4], look: [0.8, 2.6, -3], fov: 48 },
];
const S6 = ({ t, f }: Ctx) => {
  const h = 2.6, P: V3 = [-0.6, 0, -0.3], L: [number, number] = [-0.16, 0.84];
  const tr = pop(t, 20.06), two = pop(t, 20.56), pol = seg(t, 22.0, 22.5, io), fear = seg(t, 22.58, 22.8, Easing.out(Easing.back(2)));
  return (<>
    <Cam t={t} keys={K6} fovKick={[22.03]} />
    <Lights warm="#fff0d8" />
    <Vault t={t} hatch={pol} />
    <Desk p={[-2.2, 0, -0.4]} w={1.6} top="#8a5a32" leg="#5a3418" d={1.0} /><Phone p={[-2.2, 1.12, -0.3]} lifted />
    <Person p={[1.4, 0, -1.8]} h={2.7} look={olsson} f={f} pose={{ mood: "smile", lookX: -0.5, arms: "chest", armK: 0.3 }} />
    <Person p={[2.6, 0, -2.0]} h={2.6} look={clark} f={f} pose={{ mood: "smile", lookX: -0.6, arms: "down" }} />
    <Person p={P} h={h} look={kristin} f={f} pose={{ mood: t < 22.4 ? "smile" : "shock", armL: L, armLK: 1, lookX: t < 21.9 ? 0.5 : 1, sweat: t > 22.5 ? 0.9 : 0, squash: t > 22.58 && t < 22.75 ? 0.06 : 0, nerv: t > 22.8 ? 0.6 : 0, hunch: fear * 0.5 }} />
    <FaceGroup p={P}><Receiver p={hand(h, L, 0, false, 0.2)} rot={[0, 0, 0.2]} s={0.7} /></FaceGroup>
    {tr > 0 ? <group position={[0.4, 4.0, -0.6]} scale={tr * (1 - fear)}><Heart p={[0, 0, 0]} s={1.1 + Math.sin(t * 8) * 0.05} /></group> : null}
    {two > 0 && t < 22.5 ? <group scale={two} position={[2.0, 3.8, -1.9]}><Sign p={[0, 0, 0]} s={[2.0, 0.6]} text="I TRUST THEM" bg="#ffffff" fg="#c8202e" size={50} frame={INK} face /></group> : null}
    {fear > 0 ? <group scale={fear} position={[1.0, 4.6, -3.6]}><Sign p={[0, 0, 0]} s={[1.8, 0.6]} text="POLICE?!" bg="#e0182d" fg="#ffffff" size={60} frame={INK} /></group> : null}
  </>);
};

/* =================== S7 23.31 – 27.0  drill through the ceiling, flood the vault with tear gas =================== */
const K7: Key[] = [
  { t: 23.1, pos: [0.6, 6.4, 8.6], look: [0.4, 5.0, -1], fov: 54 },
  { t: 24.8, pos: [0.8, 5.4, 8.8], look: [0.4, 4.0, -1], fov: 54 },
  { t: 25.8, pos: [0.6, 3.6, 9.6], look: [0.2, 2.4, -1], fov: 56 },
  { t: 27.2, pos: [0.2, 3.0, 9.0], look: [0.0, 1.8, -1], fov: 54 },
];
const S7 = ({ t, f }: Ctx) => {
  const on = clamp((t - 23.53) / 0.2), dn = seg(t, 24.06, 24.66, Easing.linear), hole = t > 24.66;
  const can = seg(t, 25.27, 25.75, Easing.in(Easing.quad)), gas = seg(t, 25.6, 26.9, Easing.out(Easing.quad)), Y = 4.4, hx = 0.4;
  return (<>
    <Cam t={t} keys={K7} impacts={[[24.66, 0.04]]} />
    <Lights warm="#fff0d8" />
    <Box p={[0, -0.05, -1]} s={[14, 0.1, 6]} color="#7e828e" line={0} />
    <Box p={[0, 2.2, -4]} s={[14, 4.4, 0.2]} color="#9aa0ae" line={0} /><Box p={[0, 7.0, -4]} s={[14, 4.6, 0.2]} color="#e8dcc0" line={0} />
    <DepositWall p={[-3.0, 0.2, -3.85]} cols={7} rows={5} cell={0.6} />
    {hole ? <><Box p={[-3.3, Y, -1]} s={[7.4, 0.5, 6]} color="#c8c0b0" /><Box p={[4.0, Y, -1]} s={[7.2, 0.5, 6]} color="#c8c0b0" /><Box p={[hx, Y, -3.0]} s={[0.6, 0.5, 2]} color="#c8c0b0" line={0} /><Box p={[hx, Y, 1.0]} s={[0.6, 0.5, 2]} color="#c8c0b0" line={0} /></> : <Box p={[0, Y, -1]} s={[14, 0.5, 6]} color="#c8c0b0" />}
    <Box p={[0, Y - 0.24, -1]} s={[14, 0.02, 6]} color="#6a6e7a" line={0} />
    {hole ? Array.from({ length: 8 }, (_, i) => { const tt = t - 24.66; const y = Y - 0.3 - 4.9 * tt * tt * (0.8 + (i % 3) * 0.2); return y > 0.1 ? <Box key={i} p={[hx + Math.sin(i * 2) * 0.4, y, Math.cos(i * 3) * 0.4]} s={[0.12, 0.1, 0.12]} color="#a8a090" line={0} rot={[i, tt * 6, 0]} /> : <Box key={i} p={[hx + Math.sin(i * 2) * 0.6, 0.05, Math.cos(i * 3) * 0.5]} s={[0.12, 0.08, 0.12]} color="#a8a090" line={0} />; }) : null}
    {/* upstairs: two officers, one drilling */}
    <Person p={[-0.4, Y + 0.25, 0]} h={2.4} look={police} f={f} sy={Y + 0.25} pose={{ mood: t < 25.2 ? "angry" : "deadpan", armR: [0.36, lerp(0.42, 0.3, dn)], armL: [0.2, lerp(0.5, 0.38, dn)], lookX: 0.6, nerv: on > 0.5 && !hole ? 0.55 : 0 }} />
    <Drill p={[hx, Y + 0.25 + 1.0 - dn * 0.55, 0.06]} t={t} on={hole ? 0 : on} />
    <Person p={[2.2, Y + 0.25, -0.4]} h={2.4} look={police} f={f} sy={Y + 0.25} pose={{ mood: "deadpan", flip: true, armR: [0.3, lerp(0.5, 0.42, can)], lookX: -0.6 }} />
    <Box p={[-4.4, Y + 0.65, -2.4]} s={[1.6, 0.8, 0.8]} color="#7a4a26" /><Cabinet p={[5.2, Y + 0.25, -3]} color="#a89a80" /><Plant p={[-5.8, Y + 0.25, -2.6]} />
    {/* canister */}
    {t > 25.2 ? <Cyl p={[lerp(2.0, hx, can), can < 1 ? lerp(Y + 1.4, 0.2, can) : 0.2, 0]} rt={0.14} h={0.4} color="#6a7a3a" rot={[0, 0, can * 3]} /> : null}
    <GasCloud p={[hx, 0.4, 0]} to={[hx, 2.2, -1]} k={gas} t={t} n={26} spread={5} />
    {/* downstairs: hostages and captors, cowering when the gas arrives */}
    {[0, 1, 2, 3].map((i) => { const c = seg(t, 25.8 + i * 0.1, 26.2 + i * 0.1); return <Person key={i} p={[-3.6 + i * 1.1, 0, 0.4]} h={1.9} look={i === 0 ? kristin : emp[i - 1]} f={f} pose={{ mood: t < 24.6 ? "worry" : "shock", arms: c > 0 ? "head" : "down", armK: c, hunch: c * 0.8, lookX: 0.8, sweat: t > 24.7 ? 0.6 : 0 }} />; })}
    <Person p={[2.6, 0, 0.2]} h={2.0} look={olsson} f={f} pose={{ mood: t < 25.6 ? "angry" : "shock", flip: true, lookX: -0.4, arms: gas > 0.3 ? "head" : "chest", armK: 0.8 }} />
    <Person p={[3.8, 0, -0.2]} h={1.95} look={clark} f={f} pose={{ mood: t < 25.6 ? "worry" : "shock", flip: true, arms: gas > 0.4 ? "head" : "down", armK: 0.8 }} />
    {[-4, 0, 4].map((x) => <Glow key={x} p={[x, 3.8, -1]} r={1.2} color="rgba(255,240,200,1)" o={0.35} />)}
    {pop(t, 26.14) > 0 ? <group scale={pop(t, 26.14)} position={[4.6, 3.0, -3.8]}><Sign p={[0, 0, 0]} s={[2.2, 0.6]} text="TEAR GAS" bg="#6a7a3a" fg="#ffffff" size={60} frame={INK} /></group> : null}
  </>);
};

/* =================== S8 27.0 – 28.9  the hostages stumble out alive =================== */
const K8: Key[] = [
  { t: 26.8, pos: [1.2, 1.4, 6.0], look: [0, 2.4, -3], fov: 56 },
  { t: 28.0, pos: [1.8, 1.8, 8.0], look: [0, 2.2, -2], fov: 58 },
  { t: 29.1, pos: [2.2, 2.4, 9.4], look: [0, 2.4, -2], fov: 58 },
];
const S8 = ({ t, f }: Ctx) => {
  const al = pop(t, 28.38);
  return (<>
    <Cam t={t} keys={K8} />
    <ambientLight intensity={1.4} /><directionalLight position={[5, 9, 6]} intensity={1.4} color="#fff2d0" />
    <Box p={[0, -0.05, 0]} s={[30, 0.1, 20]} color="#9a9488" line={0} />
    {Array.from({ length: 12 }, (_, i) => <Box key={i} p={[-9 + i * 1.6, 0.01, 0]} s={[0.04, 0.02, 20]} color="#867e72" line={0} />)}
    <WallDoor z={-4} W={26} kind="brick" a="#d8c8a8" b="#ccbc9a" door={{ x: 0, w: 2.6, h: 3.6 }} base="#6a5a4a" />
    <Box p={[0, 1.8, -6.5]} s={[4, 3.6, 0.2]} color="#2a2e36" line={0} />
    <GasCloud p={[0, 0.8, -6.0]} to={[0, 1.6, -4.8]} k={0.7} t={t} n={10} spread={1.0} />
    <Sign p={[0, 4.4, -3.9]} s={[4.6, 0.7]} text="KREDITBANKEN" bg="#14325a" fg="#ffd24a" size={66} frame={INK} />
    {[-1.6, 1.6].map((x) => <Box key={x} p={[x, 1.9, -3.85]} s={[0.3, 3.8, 0.3]} color="#e8dcc0" />)}
    <StreetLamp p={[-4.4, 0, -2.4]} /><StreetLamp p={[4.6, 0, -2.6]} flip />
    <Barrier p={[-3.4, 0, 1.6]} rotY={0.3} /><Barrier p={[3.6, 0, 1.4]} rotY={-0.3} />
    <Taxi p={[6.6, 0, 0.4]} rotY={-0.4} color="#e8eef8" /><Hydrant p={[-5.4, 0, 0.2]} /><Bin p={[5.2, 0, -2.8]} />
    {[[-5.0, 2.6], [-6.2, 1.2], [5.6, 2.8]].map(([x, z], i) => <group key={i}><Person p={[x, 0, z]} h={2.4} look={i === 2 ? police : emp[2]} f={f} pose={{ mood: "shock", arms: i < 2 ? "hold" : "down", lookX: x < 0 ? 0.7 : -0.7 }} />{i < 2 ? <PressCam p={[x + 0.3, 1.4, z + 0.2]} s={0.8} /> : null}{i < 2 && Math.sin(t * 9 + i * 2) > 0.85 ? <Glow p={[x + 0.4, 1.5, z + 0.5]} r={1.2} color="rgba(255,255,255,1)" o={0.9} /> : null}</group>)}
    {[0, 1, 2, 3].map((i) => { const wk = seg(t, 27.0 + i * 0.28, 28.6 + i * 0.18, Easing.out(Easing.quad)); if (wk <= 0) return null; const A: V3 = [(i - 1.5) * 0.4, 0, -5.4], B: V3 = [(i - 1.5) * 1.3, 0, -0.4 + (i % 2) * 0.6];
      const P: V3 = [lerp(A[0], B[0], wk), 0, lerp(A[2], B[2], wk)], mv = wk < 0.98;
      return <Person key={i} p={P} h={2.4} look={i === 0 ? kristin : emp[i - 1]} f={f} pose={{ mood: t < 28.3 ? "gulp" : "smile", walk: mv ? wk * 5.2 * W : undefined, speed: mv ? 0.5 : 0, tilt: mv ? Math.sin(t * 5 + i) * 0.12 : 0, hunch: mv ? 0.5 : 0.2, arms: mv ? "chest" : "down", armK: 0.6 }} />; })}
    {al > 0 ? <group scale={al} position={[0, 5.4, -3.6]}><Sign p={[0, 0, 0]} s={[2.4, 0.8]} text="ALIVE" bg="#2fd46a" fg="#ffffff" size={86} frame={INK} /></group> : null}
  </>);
};

/* =================== S9 28.9 – 33.41  they won't turn on their captors; refuse to testify =================== */
const K9: Key[] = [
  { t: 28.7, pos: [0, 4.6, 10], look: [0, 2.4, -2], fov: 58 },
  { t: 30.6, pos: [0.8, 3.8, 8.4], look: [0.6, 2.4, -2], fov: 54 },
  { t: 31.8, pos: [2.0, 3.2, 6.6], look: [2.0, 2.4, -1], fov: 50 },
  { t: 33.6, pos: [2.4, 3.0, 5.8], look: [2.2, 2.4, -1], fov: 48 },
];
const S9 = ({ t, f }: Ctx) => {
  const pt = seg(t, 29.4, 29.7, io), shake = t > 29.6 && t < 30.6 ? Math.sin((t - 29.6) * 14) * 0.9 : 0, ml = pop(t, 30.74), no = pop(t, 31.6), cross = seg(t, 31.5, 31.8, io);
  return (<>
    <Cam t={t} keys={K9} fovKick={[31.53]} />
    <Lights warm="#ffe8c0" />
    <Floor kind="plank" a="#8a5a32" b="#7e522e" unit={0.9} />
    <WallDoor z={-4.2} W={22} kind="wood" a="#6a3a1e" b="#60341a" base="#3a1a0a" />
    <Curtain p={[-5.6, 3.6, -4.0]} s={[2.0, 7]} color="#7a1a2a" /><Curtain p={[5.6, 3.6, -4.0]} s={[2.0, 7]} color="#7a1a2a" />
    <Stand p={[0, 0, -3.0]} w={3.4} h={1.8} label="TINGSRÄTT" />
    <Person p={[0, 0, -3.6]} h={3.0} look={judge} f={f} shadow={false} pose={{ mood: "deadpan", arms: "chest", armK: 0.4 }} />
    <SwedenFlag p={[-2.6, 3.6, -3.9]} s={0.7} t={t} /><Clock p={[2.6, 5.2, -4.1]} r={0.45} t={t} />
    {ml > 0 ? <group scale={ml} position={[2.8, 3.8, -4.0]}><Calendar p={[0, 0, 0]} month="1974" day="?" s={1.2} /></group> : null}
    <Stand p={[-3.4, 0, -0.6]} w={2.6} h={1.3} label="DOCK" />
    <Person p={[-4.0, 0, -1.2]} h={2.6} look={olsson} f={f} shadow={false} pose={{ mood: t < 31.5 ? "worry" : "smile", lookX: 0.6 }} />
    <Person p={[-2.8, 0, -1.2]} h={2.6} look={clark} f={f} shadow={false} pose={{ mood: t < 31.5 ? "worry" : "grin", lookX: 0.6 }} />
    <Stand p={[2.4, 0, -0.4]} w={1.8} h={1.3} label="WITNESS" />
    <Person p={[2.4, 0, -1.0]} h={2.6} look={kristin} f={f} shadow={false} pose={{ mood: t < 31.5 ? "deadpan" : "angry", lookX: shake !== 0 ? shake : -0.4, arms: "chest", armK: cross }} />
    <Person p={[0.2, 0, 1.0]} h={2.7} look={pros} f={f} pose={{ mood: t < 32.6 ? "angry" : "worry", flip: true, arms: t < 32.6 ? "point" : "shrug", armK: t < 32.6 ? pt : seg(t, 32.6, 32.9), lookX: -0.6 }} />
    <Chair p={[4.6, 0, 1.0]} rotY={-0.5} color="#5a3418" /><Chair p={[-5.4, 0, 1.6]} rotY={0.5} color="#5a3418" /><Lamp p={[5.4, 0, -2.6]} color="#ffe0a0" />
    {no > 0 ? <group scale={no} position={[2.4, 3.9, -0.6]}><Sign p={[0, 0, 0]} s={[2.4, 0.7]} text="NO TESTIMONY" bg="#e0182d" fg="#ffffff" size={52} frame={INK} face /></group> : null}
  </>);
};

/* =================== S10 33.41 – 35.65  one even befriends Olofsson =================== */
const K10: Key[] = [
  { t: 33.2, pos: [-3.0, 3.0, 6.0], look: [0, 2.2, -0.6], fov: 54 },
  { t: 34.6, pos: [0, 2.8, 5.6], look: [0, 2.3, -0.6], fov: 50 },
  { t: 35.9, pos: [2.6, 3.0, 5.8], look: [0, 2.3, -0.6], fov: 52 },
];
const S10 = ({ t, f }: Ctx) => {
  const h = 2.6, clink = seg(t, 34.0, 34.34, io), back = seg(t, 34.6, 34.9, io), k = clink * (1 - back), hrt = pop(t, 34.4);
  const A: V3 = [-1.0, 0, 0], B: V3 = [1.0, 0, 0];
  const RA: [number, number] = [lerp(0.18, 0.34, k), lerp(0.44, 0.58, k)], RB: [number, number] = [lerp(0.18, 0.34, k), lerp(0.44, 0.58, k)];
  return (<>
    <Cam t={t} keys={K10} />
    <ambientLight intensity={1.35} /><directionalLight position={[4, 8, 6]} intensity={1.2} color="#ffd8a0" />
    <Floor kind="plank" a="#a8703a" b="#9a6634" unit={0.8} />
    <WallDoor z={-3.4} W={22} kind="wood" a="#e8c890" b="#dcbc84" base="#6a3a1e" />
    <WindowCity p={[-3.2, 3.4, -3.3]} s={[3.0, 2.4]} dusk /><Frame p={[2.6, 3.8, -3.3]} s={[1.4, 1.0]} art={2} /><Frame p={[4.4, 3.4, -3.3]} s={[1.0, 1.3]} art={1} />
    <Shelf p={[5.6, 0, -2.8]} w={1.6} rows={4} seed={4} /><Plant p={[-5.6, 0, -2.4]} /><HangLamp p={[0, 6.6, -0.2]} color="#c8402a" /><Glow p={[0, 5.4, -0.2]} r={1.6} color="rgba(255,200,120,1)" o={0.5} />
    <Cyl p={[0, 0.65, -0.1]} rt={0.08} h={1.3} color="#3a2a1a" /><Cyl p={[0, 1.32, -0.1]} rt={0.7} h={0.08} color="#6a3a1e" /><Cyl p={[0, 0.03, -0.1]} rt={0.4} h={0.06} color="#3a2a1a" />
    <Box p={[-4.4, 1.1, -2.8]} s={[2.4, 0.12, 0.8]} color="#6a3a1e" /><Box p={[-4.4, 0.55, -2.8]} s={[2.2, 1.0, 0.6]} color="#8a5a32" /><Mug p={[-4.8, 1.3, -2.7]} color="#e8e4dc" /><Mug p={[-4.2, 1.3, -2.7]} color="#c8402a" />
    <Chair p={[3.4, 0, 0.6]} rotY={-0.6} color="#6a3a1e" />
    <Person p={A} h={h} look={kristin} f={f} pose={{ mood: t < 34.3 ? "smile" : "laugh", armR: RA, armRK: 1, lookX: 0.7 }} />
    <Person p={B} h={2.7} look={clark} f={f} pose={{ mood: t < 34.3 ? "smile" : "laugh", flip: true, armR: RB, armRK: 1, lookX: -0.7 }} />
    <FaceGroup p={A}><Mug p={hand(h, RA, 0, false, 0.12)} s={0.9} color="#ffffff" /></FaceGroup>
    <FaceGroup p={B}><Mug p={hand(2.7, RB, 0, true, 0.12)} s={0.9} color="#2a5ad8" /></FaceGroup>
    {hrt > 0 ? <Heart p={[0, 3.6 + (t - 34.4) * 0.3, 0]} s={hrt * 0.8} /> : null}
    {pop(t, 34.0) > 0 ? <group scale={pop(t, 34.0)} position={[0.4, 4.2, 0.2]}><Sign p={[0, 0, 0]} s={[1.9, 0.55]} text="OLOFSSON" bg="#1a1a22" fg="#ffffff" size={52} frame="#e0182d" face /></group> : null}
  </>);
};

/* =================== S11 35.65 – 38.18  a psychiatrist studying the case gave it a name =================== */
const K11: Key[] = [
  { t: 35.4, pos: [3.2, 3.8, 7.6], look: [0.4, 2.4, -2.5], fov: 54 },
  { t: 37.0, pos: [1.6, 3.6, 7.2], look: [0.2, 2.6, -2.5], fov: 52 },
  { t: 38.3, pos: [0.6, 3.8, 6.4], look: [0, 2.8, -2.5], fov: 48 },
];
const S11 = ({ t, f }: Ctx) => {
  const str = seg(t, 36.38, 37.2, Easing.linear), pt = seg(t, 37.3, 37.6, io), nm = pop(t, 37.59);
  return (<>
    <Cam t={t} keys={K11} fovKick={[37.59]} />
    <ambientLight intensity={1.3} /><directionalLight position={[4, 8, 6]} intensity={1.2} color="#ffe8c8" />
    <Floor kind="carpet" a="#3a5a4a" b="#365444" unit={1.0} />
    <WallDoor z={-3.2} W={22} kind="wood" a="#c8a878" b="#bc9c6c" base="#4a2a1a" />
    <CaseBoard p={[-0.6, 3.4, -3.05]} strings={str} />
    <Shelf p={[-4.6, 0, -2.6]} w={2.2} rows={5} seed={7} /><Shelf p={[4.6, 0, -2.6]} w={2.0} rows={5} seed={3} />
    <Desk p={[2.6, 0, 0.6]} w={2.4} top="#6a3a1e" leg="#4a2a1a" /><Lamp p={[3.4, 1.1, 0.4]} h={1.0} /><Box p={[2.2, 1.14, 0.6]} s={[0.8, 0.06, 0.6]} color="#f4efe6" line={1} />
    <Chair p={[2.4, 0, 1.6]} rotY={3.1} color="#5a3418" /><Plant p={[-5.8, 0, 0.6]} /><Rug p={[0, 0.02, 0.4]} s={[4.4, 2.6]} a="#7a2a2a" b="#6e2626" />
    <Frame p={[3.6, 4.2, -3.1]} s={[1.0, 1.2]} art={3} /><Clock p={[-3.8, 5.4, -3.1]} r={0.4} t={t} />
    <Person p={[0.9, 0, -1.8]} h={2.7} look={psych} f={f} pose={{ mood: t < 37.4 ? "deadpan" : "smile", flip: true, arms: "point", armK: t < 36.4 ? 0.3 : t < 37.3 ? 0.6 : pt, lookX: -0.8 }} />
    {nm > 0 ? <group scale={nm} position={[-0.6, 5.3, -2.9]}><Sign p={[0, 0, 0]} s={[2.6, 0.6]} text="A NEW NAME?" bg="#ffd24a" fg="#1a1a22" size={56} frame={INK} /></group> : null}
    <Dust t={t} area={[8, 5, 3]} color="rgba(255,230,190,.8)" />
  </>);
};

/* =================== S12 38.18 – end  Stockholm syndrome: the bond with the one controlling survival =================== */
const K12: Key[] = [
  { t: 38.0, pos: [0, 4.2, 7.2], look: [0, 4.0, -1], fov: 54 },
  { t: 39.4, pos: [0, 3.4, 8.0], look: [0, 2.0, -1], fov: 54 },
  { t: 41.6, pos: [-0.8, 3.4, 7.6], look: [-0.4, 1.3, -1], fov: 50 },
  { t: 42.6, pos: [0.8, 3.6, 7.6], look: [0.8, 1.4, -1], fov: 50 },
  { t: 44.0, pos: [0.4, 4.6, 10.4], look: [0, 2.0, -1], fov: 56 },
];
const S12 = ({ t, f }: Ctx) => {
  const drop = seg(t, 38.18, 38.6, Easing.bounce), bond = seg(t, 39.59, 40.3, Easing.linear), terr = t > 40.54, ctl = seg(t, 42.44, 43.0, io);
  const A: V3 = [-1.6, 0, 0.2], B: V3 = [1.6, 0, -0.2], hB = 2.8, RB: [number, number] = [lerp(0.12, 0.38, ctl), lerp(0.42, 0.56, ctl)];
  const hp: V3 = [lerp(0, B[0] + RB[0] * hB * 0.8, ctl), lerp(2.2, RB[1] * hB, ctl), lerp(0.3, B[2] + 0.3, ctl)];
  return (<>
    <Cam t={t} keys={K12} impacts={[[38.5, 0.05]]} />
    <ambientLight intensity={0.8} /><directionalLight position={[2, 9, 5]} intensity={1.0} color="#c8d0ff" />
    <Box p={[0, -0.05, 0]} s={[30, 0.1, 20]} color="#1a1e2e" line={0} />
    <Box p={[0, 5, -4.2]} s={[30, 10, 0.2]} color="#141828" line={0} />
    <VaultDoor p={[0, 2.2, -4.0]} r={2.0} open={0} t={t * 0.1} />
    <SpotCone p={[A[0], 7, A[2]]} h={7} r={1.6} color="#c8d8ff" o={0.25} /><SpotCone p={[B[0], 7, B[2]]} h={7} r={1.6} color="#ffd0a0" o={0.25} />
    <Cyl p={[A[0], 0.02, A[2]]} rt={1.4} h={0.03} color="#3a4a7a" line={0} /><Cyl p={[B[0], 0.02, B[2]]} rt={1.4} h={0.03} color="#6a4a2a" line={0} />
    <group position={[0, lerp(9, 4.8, drop), -1.6]}><Sign p={[0, 0, 0]} s={[5.2, 1.4]} text={"STOCKHOLM\nSYNDROME"} bg="#e0182d" fg="#ffffff" size={92} frame={INK} /></group>
    <Person p={A} h={2.6} look={kristin} f={f} pose={{ mood: terr ? "worry" : "deadpan", sweat: terr ? 0.8 : 0, nerv: terr && t < 42.4 ? 0.65 : 0, hunch: terr ? 0.5 : 0, lookX: 0.7, arms: t > 42.6 ? "point" : "chest", armK: t > 42.6 ? seg(t, 42.6, 42.9) : 0.5 }} />
    <Person p={B} h={hB} look={olsson} f={f} pose={{ mood: t < 42.4 ? "deadpan" : "smile", flip: true, armR: RB, armRK: ctl, lookX: -0.6 }} />
    {bond > 0 ? Array.from({ length: 16 }, (_, i) => { const k = i / 15; if (k > bond) return null; const x = lerp(A[0] + 0.3, hp[0], k), y = lerp(1.6, hp[1], k) - Math.sin(k * Math.PI) * 0.4 + Math.sin(t * 6 + i) * 0.04; return <Ball key={i} p={[x, y, lerp(A[2] + 0.3, hp[2], k)]} r={0.07} color="#ff8aa0" ink={0} />; }) : null}
    {bond > 0.95 ? <><Heart p={hp} s={0.7 + Math.sin(t * 7) * 0.04} /><Glow p={[hp[0], hp[1], hp[2] + 0.2]} r={1.0} color="rgba(255,90,120,1)" o={0.5} /></> : null}
    {pop(t, 42.44) > 0 ? <group scale={pop(t, 42.44)} position={[B[0] + 0.4, 4.0, B[2]]}><Sign p={[0, 0, 0]} s={[2.2, 0.55]} text="SURVIVAL" bg="#1a1a22" fg="#ffd24a" size={56} frame={INK} face /></group> : null}
    <Dust t={t} area={[8, 5, 3]} color="rgba(200,210,255,.8)" />
  </>);
};

export const SH_FRAMES = 1316;
const CUTS = [0, 4.75, 7.71, 10.67, 16.33, 18.39, 23.31, 27.0, 28.9, 33.41, 35.65, 38.18, SH_FRAMES / 30];
const TINT = ["rgba(80,120,200,.05)", "rgba(200,60,90,.05)", "rgba(255,140,60,.06)", "rgba(255,190,90,.05)", "rgba(90,160,90,.06)", "rgba(80,120,200,.05)", "rgba(120,170,80,.07)", "rgba(255,220,160,.05)", "rgba(160,60,40,.06)", "rgba(255,150,60,.07)", "rgba(60,140,100,.05)", "rgba(40,40,140,.08)"];
export const Stockholm: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12];
  const tr = ["ghost", "zoom", "flash", "whip", "ghost", "zoom", "ghost", "flash", "whip", "ghost", "zoom", "flash"] as const;
  const bg = ["#9aa0ae", "#9aa0ae", "#b85a3a", "#a06a3a", "#6a7a6a", "#9aa0ae", "#9aa0ae", "#d8c8a8", "#6a3a1e", "#e8c890", "#c8a878", "#141828"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
