// "Richard III under the car park" (Philippa Langley, Leicester 2012) — 9:16 720x1280 30fps, 16 scenes, timed on Arghya's voiceover.
// In-world text only: corkboard plaque RICHARD III, banner 1485, jar DIG FUND, screen MATCH, wall sign RESERVED, year counter 1485 -> 2012. Painted R on the asphalt.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, CanvasPlane, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Sign, Calendar, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Plant, Shelf, Lamp, Cabinet, Dust, Frame, Shaft } from "../style/props";
import { Cam, Key, FaceGroup, hand, Crown, StreetLamp, Bin, Building, Barrier, Stars } from "../style/extra";
import { CarPark, ParkedCar, Digger, Trench, Spoil, River, StoneBridge, Bone, Jar, Coin, WideHat, Shovel, Spear, Banner, Helix, drawTree, drawSkeleton, Friary, drawR } from "../style/richard";
import { Scene } from "./NvidiaV4";
import { Captions, WALK } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const pop = Easing.out(Easing.back(2.2));
const lang: Look = { skin: "#f3ddc6", body: "#2a4a8a", outfit: "blazer", shirt: "#f4f0e8", hair: "bob", hairColor: "#d8b070", hat: "#2a4a8a", shoe: INK };
const king: Look = { skin: "#f0d4b8", body: "#7a7a8a", outfit: "suit", shirt: "#c8202a", tie: "#ffc23a", hair: "bob", hairColor: "#3a2414", hat: "#c8202a", shoe: "#3a2a1a" };
const soldier: Look = { skin: "#e8c4a0", body: "#5a5a66", outfit: "leather", shirt: "#8a2a2a", hair: "short", hairColor: "#2a1a10", hat: "#3a3a44", shoe: "#2a2a2a" };
const friar: Look = { skin: "#e8c4a0", body: "#6a4a2a", outfit: "hoodie", shirt: "#6a4a2a", hair: "short", hairColor: "#3a2a1a", hat: "#6a4a2a", shoe: "#3a2a1a" };
const arch: Look = { skin: "#e8c4a0", body: "#ff8a1a", outfit: "shirt", shirt: "#f4f0e8", hair: "grey", hairColor: "#c8c8c8", glasses: true, hat: "#ff8a1a", shoe: "#3a2a1a" };
const sci: Look = { skin: "#f0d0b0", body: "#f4f4f0", outfit: "shirt", shirt: "#cfe0f0", tie: "#2a6a8a", hair: "short", hairColor: "#2a1a10", glasses: true, hat: "#2a6a8a", shoe: INK };
const maker: Look = { skin: "#f3ddc6", body: "#5a7a3a", outfit: "shirt", shirt: "#e8dcc0", hair: "swept", hairColor: "#5a3a1a", hat: "#5a7a3a", shoe: "#3a2a1a" };
const p1: Look = { skin: "#e8c4a0", body: "#c84a6a", outfit: "hoodie", shirt: "#fff", hair: "bob", hairColor: "#3a2a1a", hat: "#c84a6a", shoe: INK };
const p2: Look = { skin: "#d8a880", body: "#3a8a5a", outfit: "leather", shirt: "#f0e0d0", hair: "short", hairColor: "#1a1008", hat: "#3a8a5a", shoe: INK };
const GEN: Look[] = [
  { ...king, body: "#8a2a5a", outfit: "blazer", hair: "bob", hairColor: "#3a2414", hat: "#ffc23a" },
  { ...friar, body: "#7a3a6a", hair: "bob", hairColor: "#5a3a1a", hat: "#7a3a6a" }, { ...p1, body: "#5a6aa8", hat: "#5a6aa8" },
  { ...p1, body: "#c8823a", hairColor: "#8a5a2a", hat: "#c8823a" }, { ...p2, body: "#b84a4a", hair: "bob", hat: "#b84a4a" }, maker,
];

/* shared modern Leicester car park */
const Park: React.FC<{ t: number; glow?: number; cut?: [number, number, number, number]; noCars?: boolean }> = ({ t, glow = 0, cut, noCars }) => (<>
  <CarPark glow={glow} cut={cut} />
  <WallDoor z={-6} W={40} kind="brick" a="#9a4a32" b="#8a4028" base="#4a2a1a" />
  <Building p={[-9, 0, -10]} s={[7, 9, 3]} color="#7a6a8a" seed={2} lit={0.2} /><Building p={[8, 0, -10]} s={[8, 11, 3]} color="#6a7a8a" seed={5} lit={0.25} />
  {noCars ? null : <><ParkedCar p={[-7.8, 0, -2.2]} color="#2a6ac8" /><ParkedCar p={[-5.2, 0, -2.4]} color="#e8e4dc" /><ParkedCar p={[2.6, 0, -2.2]} color="#c8202a" /><ParkedCar p={[7.8, 0, -2.3]} color="#2a2a34" /></>}
  <StreetLamp p={[-10, 0, -4.8]} on={0.4} /><StreetLamp p={[5.2, 0, -4.8]} on={0.4} flip />
  <Bin p={[10.2, 0, -4.6]} /><Plant p={[-3.0, 0, -5.4]} s={1.1} />
  <Dust t={t} area={[14, 4, 6]} color="rgba(230,235,255,.6)" />
</>);
const R_X = 0; // centre x of the R bay (bay 4 of CarPark)

/* S1 0 – 4.38  Langley froze in a Leicester car park, certain she stood on a grave */
const K1: Key[] = [{ t: 0, pos: [-4, 3.2, 8.5], look: [-1, 1.4, -1], fov: 54 }, { t: 2.4, pos: [-1.6, 2.4, 6.2], look: [-0.6, 1.3, -1], fov: 50 }, { t: 4.6, pos: [-0.9, 1.9, 4.6], look: [-0.6, 1.2, -1], fov: 46 }];
const S1 = ({ t, f }: Ctx) => {
  const k = seg(t, 0, 0.83, Easing.out(Easing.quad)), x = lerp(-3.6, -1.3, k), frz = t > 0.83, jb = seg(t, 0.83, 1.05, pop), cold = seg(t, 3.5, 4.1);
  return (<>
    <Cam t={t} keys={K1} fovKick={[0.83]} />
    <Lights warm="#e8eeff" />
    <Park t={t} />
    {cold > 0 ? <Glow p={[-1.3, 0.05, -0.9]} r={1.4} color="rgba(170,210,255,1)" o={cold * 0.45} /> : null}
    <Person p={[x, 0, -0.9]} h={2.5} look={lang} f={f} pose={{ walk: frz ? 0 : (x + 3.6) * WALK, speed: frz ? 0 : 1, mood: frz ? (t > 2.6 ? "worry" : "shock") : "smile", lookX: frz ? -0.2 : 0.6, arms: frz ? "chest" : "down", armK: jb, squash: frz && t < 1.0 ? 0.05 : 0, nerv: t > 3.5 ? 0.55 : 0 }} />
  </>);
};

/* S2 4.38 – 7.22  right beside her, a painted white letter R */
const K2: Key[] = [{ t: 4.2, pos: [-1.4, 3.4, 5.0], look: [-0.8, 0.9, -1.4], fov: 54 }, { t: 6.0, pos: [-0.6, 4.4, 3.8], look: [-0.4, 0.3, -1.6], fov: 52 }, { t: 7.4, pos: [-0.3, 4.6, 3.4], look: [-0.2, 0.2, -1.7], fov: 48 }];
const S2 = ({ t, f }: Ctx) => {
  const pt = seg(t, 5.9, 6.4, io), g = seg(t, 7.0, 7.2);
  return (<>
    <Cam t={t} keys={K2} fovKick={[7.06]} />
    <Lights warm="#e8eeff" />
    <Park t={t} glow={g} />
    <Person p={[-1.3, 0, -0.9]} h={2.5} look={lang} f={f} pose={{ mood: g > 0 ? "shock" : "worry", lookX: 0.7, armR: [0.3, 0.3], armRK: pt, nerv: 0.3 }} />
  </>);
};

/* S3 7.22 – 9.42  she was hunting King Richard the Third */
const K3: Key[] = [{ t: 7.0, pos: [1.2, 3.0, 7.4], look: [0.2, 2.8, -2.5], fov: 56 }, { t: 9.6, pos: [0.8, 3.4, 5.4], look: [0.8, 3.6, -2.6], fov: 48 }];
const S3 = ({ t, f }: Ctx) => {
  const pt = seg(t, 7.9, 8.3, io), ring = seg(t, 8.82, 9.3, Easing.linear);
  return (<>
    <Cam t={t} keys={K3} />
    <Lights warm="#ffd8a8" />
    <Floor kind="plank" a="#7a4e2a" b="#6e4424" />
    <WallDoor z={-3} W={22} kind="plain" a="#3a4a6a" b="#34425e" base="#1a1a2a" />
    <CanvasPlane p={[1.0, 3.6, -2.92]} s={[3.6, 2.6]} px={[540, 390]} frame="#7a4e2a" draw={(c, W, H) => {
      c.fillStyle = "#c89a60"; c.fillRect(0, 0, W, H); c.fillStyle = "rgba(0,0,0,.08)"; for (let i = 0; i < 80; i++) c.fillRect((i * 97) % W, (i * 41) % H, 6, 6);
      c.fillStyle = "#f4ecd8"; c.fillRect(150, 30, 240, 280); c.fillStyle = "#3a2a4a"; c.fillRect(165, 45, 210, 250);
      c.fillStyle = "#f0d4b8"; c.beginPath(); c.ellipse(270, 150, 52, 64, 0, 0, 7); c.fill(); c.fillStyle = "#3a2414"; c.fillRect(214, 120, 22, 90); c.fillRect(304, 120, 22, 90); c.beginPath(); c.ellipse(270, 100, 58, 24, 0, Math.PI, 0); c.fill();
      c.fillStyle = "#ffc928"; c.beginPath(); c.moveTo(220, 92); c.lineTo(220, 58); c.lineTo(245, 78); c.lineTo(270, 50); c.lineTo(295, 78); c.lineTo(320, 58); c.lineTo(320, 92); c.closePath(); c.fill();
      c.fillStyle = INK; c.beginPath(); c.arc(252, 148, 6, 0, 7); c.arc(288, 148, 6, 0, 7); c.fill(); c.fillStyle = "#8a1a2a"; c.fillRect(200, 220, 140, 75);
      c.fillStyle = "#1a1a2a"; c.fillRect(140, 318, 260, 50); c.fillStyle = "#ffc928"; c.font = "900 34px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("RICHARD III", 270, 344);
      c.fillStyle = "#f4ecd8"; c.fillRect(20, 60, 100, 80); c.fillRect(420, 220, 100, 130); c.strokeStyle = "#c8202a"; c.lineWidth = 3; c.beginPath(); c.moveTo(70, 100); c.lineTo(200, 250); c.moveTo(470, 280); c.lineTo(340, 200); c.stroke();
      if (ring > 0) { c.strokeStyle = "#e5233a"; c.lineWidth = 9; c.beginPath(); c.ellipse(270, 170, 140, 175, 0, 0, 7 * ring); c.stroke(); }
    }} />
    <Desk p={[-2.4, 0, -1.6]} w={2.4} d={1.1} top="#6a3a1e" leg="#4a2a14" />
    <Lamp p={[-3.2, 1.1, -1.8]} h={1.0} /><Box p={[-1.8, 1.25, -1.6]} s={[0.7, 0.3, 0.5]} color="#2a5a8a" />
    <Shelf p={[-5.0, 0, -2.5]} w={1.8} rows={4} seed={7} wood="#4a2a14" /><Plant p={[4.6, 0, -2.2]} />
    <Person p={[-0.4, 0, -0.7]} h={2.5} look={lang} f={f} pose={{ mood: ring > 0 ? "grin" : "smile", lookX: 0.8, armR: [0.34, 0.66], armRK: pt }} />
    <Dust t={t} area={[8, 4, 3]} color="rgba(255,220,170,.7)" />
  </>);
};

/* S4 9.42 – 12.80  cut down in battle in 1485 (shown only as soldiers closing in and the crown falling) */
const K4: Key[] = [{ t: 9.2, pos: [3.5, 1.6, 7.5], look: [0, 2.0, -1], fov: 54 }, { t: 11.0, pos: [1.6, 1.0, 5.4], look: [0, 1.0, -1], fov: 52 }, { t: 13.0, pos: [0.8, 0.9, 4.2], look: [0.6, 0.3, -0.8], fov: 46 }];
const S4 = ({ t, f }: Ctx) => {
  const close = seg(t, 9.6, 10.2, io), fly = seg(t, 9.95, 10.75, Easing.linear), land = t > 10.75;
  const cx = lerp(0, 1.4, fly), cy = land ? 0.12 : 2.55 + Math.sin(fly * Math.PI) * 1.2 - fly * 2.43, cz = lerp(-1.0, 0.4, fly);
  const roll = land ? seg(t, 10.75, 11.6) : 0;
  return (<>
    <Cam t={t} keys={K4} impacts={[[9.91, 0.3]]} />
    <ambientLight intensity={1.2} /><directionalLight position={[-6, 8, 4]} intensity={1.5} color="#ffd0a0" />
    <Stars p={[0, 8, -30]} s={[90, 40]} t={t} top="#c86a3a" bottom="#f4b070" n={0} />
    <Floor kind="carpet" a="#5a8a3a" b="#4e7e34" />
    <Banner p={[-3.4, 0, -3.5]} color="#8a1a2a" text="1485" wave={t * 2} /><Banner p={[3.6, 0, -4.2]} color="#2a3a8a" wave={t * 2 + 1} />
    <Person p={[0, 0, -1.0]} h={2.4} look={king} f={f} pose={{ mood: close > 0.5 ? "shock" : "angry", lookX: 0.3, arms: close > 0.5 ? "up" : "point", armK: 0.8, tilt: close * 0.2 }} />
    {fly < 1 || land ? <Crown p={[cx + roll * 0.6, cy, cz]} s={0.26} rot={land ? [Math.PI / 2 * 0.9, roll * 4, 0] : [fly * 5, fly * 3, 0]} /> : null}
    {[[-2.6, -0.6], [2.4, -0.8], [-1.6, -2.4], [1.8, -2.6], [-3.2, -2.0]].map(([x, z], i) => { const xx = lerp(x, x * 0.45, close); return (<group key={i}>
      <Person p={[xx, 0, z + 0.2 * close]} h={2.3} look={soldier} f={f + i * 5} pose={{ walk: close * 3 * WALK, speed: close < 1 ? 1 : 0, mood: "angry", lookX: -Math.sign(x) * 0.8, flip: x > 0, arms: "hold", armK: 0.6 }} />
      <Spear p={[xx + Math.sign(x) * 0.35, 1.6, z + 0.25]} rot={[0, 0, Math.sign(x) * (0.35 + close * 0.4)]} /></group>); })}
    <Dust t={t} area={[10, 2, 5]} color="rgba(255,220,170,.8)" />
  </>);
};

/* S5 12.80 – 17.60  buried in a hurry; the friary is demolished; the grave vanishes */
const K5: Key[] = [{ t: 12.6, pos: [2.0, 2.6, 7.8], look: [0, 1.4, -1], fov: 54 }, { t: 15.0, pos: [0.5, 4.2, 10.5], look: [0, 2.4, -3], fov: 56 }, { t: 17.8, pos: [0, 5.2, 9.0], look: [0, 0.8, -1], fov: 52 }];
const S5 = ({ t, f }: Ctx) => {
  const dig = Math.sin(t * 14), mound = seg(t, 12.9, 14.2, Easing.linear), leave = seg(t, 14.2, 15.4, Easing.linear);
  const col = seg(t, 15.46, 16.1, Easing.in(Easing.quad)), flat = seg(t, 16.88, 17.4);
  const fx = (x: number) => x + leave * 6.5;
  return (<>
    <Cam t={t} keys={K5} impacts={[[15.9, 0.35]]} />
    <Lights warm="#ffe0b8" />
    <Stars p={[0, 8, -30]} s={[90, 40]} t={t} top="#6a9ad8" bottom="#d8e8f4" n={0} />
    <Floor kind="carpet" a="#6a9a42" b="#5e8e3a" />
    <Friary p={[0, 0, -5]} collapse={col} />
    {col > 0.05 && col < 1 || (t > 15.46 && t < 16.8) ? <Dust t={t} n={30} area={[8, 4, 3]} color="rgba(200,180,150,.9)" /> : null}
    {t > 15.46 && t < 16.9 ? <Glow p={[0, 1.2, -3.5]} r={3.5} color="rgba(210,190,160,1)" o={0.5 * (1 - seg(t, 16.0, 16.9))} /> : null}
    <group scale={[1, Math.max(0.01, 1 - flat), 1]}><Ball p={[0, 0, -1.0]} r={0.9} s={[1.6, 0.35 * mound + 0.05, 0.8]} color="#6a4428" /></group>
    {flat > 0 ? <Box p={[0, 0.02, -1.0]} s={[2.6 * flat, 0.04, 1.2 * flat]} color="#5e8e3a" line={0} /> : null}
    {leave < 1 ? [[-2.0, -0.9], [2.0, -1.1]].map(([x, z], i) => { const xx = fx(x), w = leave > 0; return (<group key={i}>
      <Person p={[xx, 0, z]} h={2.3} look={friar} f={f + i * 9} pose={{ walk: w ? leave * 6.5 * WALK : 0, speed: w ? 1 : 0, mood: "worry", lookX: w ? 0.8 : -Math.sign(x) * 0.7, flip: !w && x > 0, arms: "hold", armK: 0.7, tilt: w ? 0 : dig * 0.05, sweat: 0.4 }} />
      <Shovel p={[xx + (w ? 0.3 : -Math.sign(x) * 0.4), 1.1 + (w ? 0 : dig * 0.12), z + 0.2]} rot={[0, 0, (w ? 0.2 : Math.sign(x) * 0.6)]} /></group>); }) : null}
    <Plant p={[-5, 0, -2]} s={1.3} /><Plant p={[5.2, 0, -2.4]} s={1.1} />
  </>);
};

/* S6 17.60 – 20.08  legend: his bones ended up in a river */
const K6: Key[] = [{ t: 17.4, pos: [-4.5, 3.2, 6.5], look: [0, 2.0, -3], fov: 54 }, { t: 20.3, pos: [-2.0, 1.4, 4.2], look: [0.3, 0.6, -3], fov: 48 }];
const S6 = ({ t }: Ctx) => {
  const fall = (o: number) => seg(t, 18.4 + o, 19.3 + o, Easing.in(Easing.quad)), splash = (o: number) => seg(t, 19.3 + o, 19.9 + o);
  return (<>
    <Cam t={t} keys={K6} />
    <ambientLight intensity={1.0} /><directionalLight position={[-4, 6, 5]} intensity={1.2} color="#d8e0ff" />
    <Stars p={[0, 8, -40]} s={[100, 45]} t={t} top="#0a1a3a" bottom="#5a6a9a" n={60} />
    <Floor kind="carpet" a="#3a6a3a" b="#346034" />
    <River z={-3} t={t} />
    <StoneBridge p={[0.6, 0, -3]} />
    {[0, 0.18, 0.34].map((o, i) => { const k = fall(o), s = splash(o); return (<group key={i}>
      {s < 0.3 ? <Bone p={[0.6 + (i - 1) * 0.35, lerp(2.2, 0.1, k), -3 + 1.0 + i * 0.2]} rot={[k * 3, i, k * 4 + i]} s={0.8} /> : null}
      {s > 0 && s < 1 ? <Cyl p={[0.6 + (i - 1) * 0.35, 0.06, -2 + i * 0.2]} rt={0.2 + s * 0.7} h={0.02} color="#cfe8ff" line={2} /> : null}</group>); })}
    {[-6, -4.6, 4.4, 6.2].map((x) => <group key={x}>{[0, 0.2, -0.2].map((d) => <Cyl key={d} p={[x + d, 0.6, -0.3]} rt={0.03} h={1.2} rot={[0, 0, d]} color="#6a8a3a" line={1} />)}</group>)}
    <Building p={[-8, 0, -12]} s={[5, 7, 3]} color="#3a3a5a" seed={4} lit={0.5} />
  </>);
};

/* S7 20.08 – 22.12  Langley raised the money to dig anyway */
const K7: Key[] = [{ t: 19.9, pos: [2.4, 3.0, 6.6], look: [0, 1.6, -1.2], fov: 52 }, { t: 22.3, pos: [1.0, 2.6, 5.0], look: [0, 1.4, -1.2], fov: 46 }];
const COINS = [20.4, 20.75, 21.0, 21.3, 21.55, 21.8];
const S7 = ({ t, f }: Ctx) => {
  const fill = clamp(COINS.filter((c) => t > c + 0.3).length / COINS.length);
  return (<>
    <Cam t={t} keys={K7} />
    <Lights warm="#fff0d0" />
    <Floor kind="tile" a="#d8c8a8" b="#c8b898" />
    <WallDoor z={-4} W={22} kind="brick" a="#b86a4a" b="#a85e40" base="#4a2a1a" />
    <Frame p={[-2.6, 3.4, -3.9]} s={[1.6, 1.1]} art={1} /><Frame p={[2.8, 3.6, -3.9]} s={[1.2, 1.4]} art={4} />
    <Desk p={[0, 0, -1.6]} w={2.6} d={1.1} top="#c8202a" leg="#8a1a1a" />
    <group position={[0.8, 1.1, -1.6]} scale={0.6}><Jar p={[0, 0, 0]} fill={fill} label="DIG FUND" /></group>
    <Person p={[-0.4, 0, -2.75]} h={2.5} look={lang} f={f} pose={{ mood: fill > 0.4 ? "grin" : "smile", lookX: 0.4, arms: fill > 0.8 ? "up" : "chest", armK: fill > 0.8 ? seg(t, 21.85, 22.0, pop) : 0.6 }} />
    {[[-1.6, -0.3, p1], [1.7, -0.3, p2], [2.9, -0.6, sci]].map(([x, z, lk], i) => (
      <Person key={i} p={[x as number, 0, z as number]} h={2.3} look={lk as Look} f={f + i * 6} pose={{ mood: "smile", lookX: -Math.sign(x as number) * 0.8, flip: (x as number) > 0, armR: [0.34, 0.5], armRK: 0.5 + 0.5 * Math.sin(t * 6 + i) ** 2 }} />))}
    {COINS.map((c, i) => { const k = seg(t, c, c + 0.3, Easing.in(Easing.quad)); if (k <= 0 || k >= 1) return null; const sx = i % 2 ? 1.0 : -0.9; return <Coin key={i} p={[lerp(sx, 0.8, k), 1.2 + Math.sin(k * Math.PI) * 0.4 + 0.65 * (1 - k), lerp(-0.9, -1.6, k)]} />; })}
    <Plant p={[-4, 0, -3]} /><Cabinet p={[4.4, 0, -3.3]} color="#8a7a6a" />
  </>);
};

/* S8 22.12 – 26.58  archaeologist so doubtful he promised to eat his hat */
const K8: Key[] = [{ t: 21.9, pos: [-2.5, 2.4, 6.4], look: [0.2, 1.8, -1], fov: 52 }, { t: 24.6, pos: [-0.6, 2.2, 4.6], look: [0.6, 2.0, -1], fov: 46 }, { t: 26.8, pos: [0.2, 2.1, 4.0], look: [0.6, 2.0, -1], fov: 44 }];
const AH = 2.5;
const S8 = ({ t, f }: Ctx) => {
  const sh = seg(t, 23.5, 23.85, pop) * (1 - seg(t, 24.2, 24.4)), up = seg(t, 24.3, 24.8, io);
  const hp = hand(AH, [lerp(0.3, 0.12, up), lerp(0.42, 0.74, up)]);
  return (<>
    <Cam t={t} keys={K8} fovKick={[24.8]} />
    <Lights warm="#e8eeff" />
    <Park t={t} noCars />
    <ParkedCar p={[-7.8, 0, -2.2]} color="#2a6ac8" /><ParkedCar p={[7.8, 0, -2.3]} color="#2a2a34" />
    <Barrier p={[-2.8, 0, -3.0]} /><Barrier p={[3.6, 0, -3.0]} />
    <Digger p={[5.4, 0, -1.0]} yaw={Math.PI} arm={0} />
    <Person p={[-1.4, 0, -0.6]} h={2.4} look={lang} f={f} pose={{ mood: t > 25.6 ? "grin" : "smile", lookX: 0.8, arms: "chest", armK: 0.8 }} />
    <Person p={[1.0, 0, -0.4]} h={AH} look={arch} f={f + 5} pose={{ mood: up > 0.5 ? "laugh" : sh > 0.2 ? "deadpan" : "smile", lookX: -0.5, arms: sh > 0.05 ? "shrug" : undefined, armK: sh, armR: sh > 0.05 ? undefined : [hp[0] / AH, hp[1] / AH], armRK: sh > 0.05 ? 0 : 1 }} />
    <FaceGroup p={[1.0, 0, -0.4]}><WideHat p={[hp[0], hp[1] + 0.05, 0.12]} s={0.75} rot={[0.2 + up * 0.9, 0, -0.2]} /></FaceGroup>
  </>);
};

/* S9 26.58 – 30.88  first day: digger exposes two leg bones, close to the R */
const K9: Key[] = [{ t: 26.4, pos: [-1.0, 4.4, 8.0], look: [-2.6, 0.8, -1.5], fov: 56 }, { t: 28.6, pos: [-1.4, 5.2, 3.6], look: [-1.6, 0, -1.4], fov: 50 }, { t: 30.0, pos: [0, 6.4, 2.6], look: [-0.4, 0, -1.8], fov: 50 }, { t: 31.0, pos: [0.4, 6.8, 2.4], look: [-0.2, 0, -2.0], fov: 48 }];
const S9 = ({ t }: Ctx) => {
  const sw = seg(t, 27.6, 28.6, io), legs = seg(t, 28.7, 29.2), g = seg(t, 30.3, 30.6);
  return (<>
    <Cam t={t} keys={K9} />
    <Lights warm="#fff0d8" />
    <Park t={t} glow={g} noCars />
    <ParkedCar p={[-7.8, 0, -2.2]} color="#2a6ac8" /><ParkedCar p={[7.8, 0, -2.3]} color="#2a2a34" />
    <Barrier p={[3.0, 0, 0.6]} /><Barrier p={[-8.6, 0, 0.8]} />
    <Trench p={[-1.9, 0, -1.3]} w={2.6} d={1.3} legs={legs} />
    <Spoil p={[-3.2, 0, 0.6]} s={0.8} />
    <Digger p={[-5.6, 0, -1.6]} yaw={0} arm={0.4 + sw * 0.4} scoop={sw * 0.8} />
    <Calendar p={[-3.2, 2.4, -5.9]} month="DAY" day="1" s={1.2} />
    {legs > 0 ? <Glow p={[-1.2, 0.1, -1.3]} r={0.9} color="rgba(255,240,180,1)" o={legs * 0.35} /> : null}
  </>);
};

/* S10 30.88 – 34.25  a twisted spine; a skull hacked by battle wounds (top-down, no gore) */
const K10: Key[] = [{ t: 30.7, pos: [-1.9, 5.0, 1.4], look: [-1.9, 0, -1.3], fov: 50 }, { t: 32.3, pos: [-2.4, 4.2, 0.6], look: [-2.3, 0, -1.3], fov: 46 }, { t: 34.4, pos: [-2.9, 3.0, -0.3], look: [-2.8, 0, -1.3], fov: 40 }];
const S10 = ({ t, f }: Ctx) => {
  const sp = seg(t, 31.35, 31.9, Easing.linear), sk = seg(t, 32.5, 32.8), w = seg(t, 32.95, 33.5);
  return (<>
    <Cam t={t} keys={K10} fovKick={[32.56]} />
    <Lights warm="#fff0d8" />
    <Park t={t} noCars />
    <Trench p={[-1.9, 0, -1.3]} w={2.6} d={1.3} legs={1} spine={sp} skull={sk} wounds={w} />
    <Spoil p={[-4.2, 0, -0.4]} s={0.8} />
    <Person p={[-2.2, 0, -2.7]} h={2.4} look={arch} f={f} pose={{ mood: sk > 0 ? "shock" : "worry", lookX: 0.2, arms: sk > 0 ? "head" : "down", armK: sk }} />
    <Person p={[-0.6, 0, -2.8]} h={2.4} look={lang} f={f + 7} pose={{ mood: sk > 0 ? "shock" : "gulp", lookX: -0.4, arms: "chest", armK: sp }} />
  </>);
};

/* S11 34.25 – 36.68  skeletons don't carry name tags */
const K11: Key[] = [{ t: 34.0, pos: [1.6, 4.4, 4.6], look: [0.5, 1.1, -1.3], fov: 52 }, { t: 36.9, pos: [1.4, 3.8, 3.6], look: [0.8, 1.1, -1.2], fov: 48 }];
const S11 = ({ t, f }: Ctx) => {
  const flip = seg(t, 35.55, 36.0, io), sh = seg(t, 35.1, 35.4, pop);
  return (<>
    <Cam t={t} keys={K11} />
    <ambientLight intensity={1.3} /><directionalLight position={[2, 8, 4]} intensity={1.2} color="#e8f4ff" />
    <Floor kind="tile" a="#dfe8ee" b="#cfd8e0" />
    <WallDoor z={-4} W={22} kind="plain" a="#b8d8e0" b="#acccd6" base="#5a7a8a" />
    <Desk p={[0, 0, -1.4]} w={3.2} d={1.3} top="#e8eef4" leg="#8a9aa8" />
    <CanvasPlane p={[0, 1.115, -1.4]} rot={[-Math.PI / 2, 0, 0]} s={[3.0, 1.2]} px={[640, 256]} draw={(c, W, H) => drawSkeleton(c, W, H, 1, 1, 1, 1, "#1a2a4a")} />
    <group position={[1.42, 1.0, -0.72]}><Cyl p={[0, 0.06, 0]} rt={0.006} h={0.12} color="#c8a060" line={0} />
      <CanvasPlane p={[0, -0.12, 0]} rot={[0, flip * Math.PI, 0.1]} s={[0.4, 0.24]} px={[96, 56]} draw={(c, W, H) => { c.fillStyle = "#f4ecd0"; c.fillRect(0, 0, W, H); c.strokeStyle = INK; c.lineWidth = 3; c.strokeRect(1, 1, W - 2, H - 2); c.fillStyle = INK; c.beginPath(); c.arc(12, H / 2, 5, 0, 7); c.fill(); }} /></group>
    <Person p={[1.5, 0, 0.0]} h={2.5} look={sci} f={f} pose={{ mood: sh > 0.2 ? "deadpan" : "worry", lookX: -0.7, flip: true, arms: "shrug", armK: sh }} />
    <Cabinet p={[-4.2, 0, -3.3]} color="#c8d0d8" /><Shelf p={[3.8, 0, -3.4]} w={1.8} rows={4} seed={9} wood="#8a9aa8" /><Lamp p={[-2.6, 0, -2.8]} />
    <Shaft p={[0, 3.5, -1.4]} s={[3.2, 5]} color="220,240,255" o={0.18} />
  </>);
};

/* S12 36.68 – 40.50  scientists test a furniture maker descended from Richard's sister */
const K12: Key[] = [{ t: 36.5, pos: [-1.5, 2.8, 6.4], look: [0, 2.0, -1.5], fov: 52 }, { t: 38.6, pos: [0.4, 3.0, 5.4], look: [0.6, 2.4, -2], fov: 50 }, { t: 40.7, pos: [1.6, 3.6, 4.4], look: [2.2, 3.6, -2.8], fov: 46 }];
const S12 = ({ t, f }: Ctx) => {
  const sw = seg(t, 37.4, 37.9, io) * (1 - seg(t, 38.5, 38.8)), tree = seg(t, 38.9, 39.9, Easing.linear), hot = seg(t, 39.95, 40.2);
  const plane = Math.sin(t * 7) * (1 - sw);
  return (<>
    <Cam t={t} keys={K12} />
    <Lights warm="#ffe0b0" />
    <Floor kind="plank" a="#b8844a" b="#a87640" />
    <WallDoor z={-3} W={22} kind="wood" a="#8a5a32" b="#7a4e2a" base="#4a2a14" />
    <CanvasPlane p={[2.4, 3.6, -2.92]} s={[2.4, 2.8]} px={[360, 420]} frame="#5a3a1e" draw={(c, W, H) => drawTree(c, W, H, tree, hot)} />
    <group name="workbench" userData={{}}><Desk p={[-1.6, 0, -1.4]} w={2.4} d={1.0} top="#c8945a" leg="#7a4e2a" /></group>
    <Box p={[-1.6 + plane * 0.3, 1.2, -1.4]} s={[0.5, 0.12, 0.18]} color="#5a3a1e" line={2} />
    {[0, 1, 2].map((i) => <Ball key={i} p={[-2.3 + i * 0.25, 1.14, -1.2 + i * 0.1]} r={0.08} s={[1.4, 0.4, 1]} color="#f4d8a0" ink={0.02} />)}
    <Person p={[-1.6, 0, -0.35]} h={2.5} look={maker} f={f} pose={{ mood: sw > 0.5 ? "deadpan" : "smile", lookX: sw > 0.2 ? 0.6 : 0, armR: [0.1, 0.42], armRK: 1 - sw, armL: [-0.1, 0.42], armLK: 1 - sw }} />
    <Person p={[0.2, 0, -0.1]} h={2.4} look={sci} f={f + 5} pose={{ mood: "smile", lookX: -0.7, flip: true, armR: [0.42, 0.74], armRK: sw }} />
    {sw > 0.1 ? <FaceGroup p={[0.2, 0, -0.1]}><Cyl p={[...hand(2.4, [0.42, 0.74], 0, true).slice(0, 2), 0.1] as V3} rt={0.02} h={0.3} rot={[0, 0, 1.3]} color="#ffffff" line={1} /></FaceGroup> : null}
    <Shelf p={[-4.8, 0, -2.4]} w={1.8} rows={3} seed={2} wood="#6a3a1e" /><Box p={[4.8, 0.6, -2.0]} s={[1.0, 1.2, 1.0]} color="#a8743a" />
    <Dust t={t} area={[8, 4, 3]} color="rgba(255,220,160,.8)" />
  </>);
};

/* S13 40.50 – 42.22  his mitochondrial DNA */
const K13: Key[] = [{ t: 40.3, pos: [0, 2.4, 6.4], look: [0, 2.4, 0], fov: 56 }, { t: 42.4, pos: [2.6, 2.8, 4.2], look: [0, 2.6, 0], fov: 50 }];
const S13 = ({ t }: Ctx) => {
  const k = seg(t, 40.5, 41.4, Easing.linear), pulse = seg(t, 41.55, 41.8, pop);
  return (<>
    <Cam t={t} keys={K13} fovKick={[41.57]} />
    <ambientLight intensity={1.2} /><directionalLight position={[3, 6, 5]} intensity={1.0} color="#c8e0ff" />
    <Stars p={[0, 3, -20]} s={[60, 40]} t={t} top="#041030" bottom="#0a3a5a" n={90} />
    <Ball p={[0, 2.5, -2]} r={3.0} s={[1.3, 1, 0.3]} color="#1a4a7a" ink={0.02} />
    <Helix p={[0, 2.6, 0]} h={4.2} rotY={t * 1.2} k={k} />
    <Glow p={[0, 2.6, 0.2]} r={2.2 + pulse * 0.6} color="rgba(120,220,255,1)" o={0.35 + pulse * 0.25} />
  </>);
};

/* S14 42.22 – 44.92  passed mother to child for centuries ... matched */
const K14: Key[] = [{ t: 42.0, pos: [-6.0, 2.6, 6.0], look: [-5.0, 2.0, -1], fov: 52 }, { t: 44.0, pos: [4.6, 2.8, 6.0], look: [4.6, 2.2, -1], fov: 52 }, { t: 45.1, pos: [5.4, 3.6, 6.4], look: [5.4, 3.6, -1.6], fov: 50 }];
const GX = [-6.4, -3.8, -1.2, 1.4, 4.0, 6.4];
const S14 = ({ t, f }: Ctx) => {
  const ok = seg(t, 42.3, 44.0, Easing.linear) * 5, gi = Math.min(5, Math.floor(ok)), fr = ok - gi, m = seg(t, 44.39, 44.6, pop);
  const ox = gi < 5 ? lerp(GX[gi], GX[gi + 1], io(fr)) : GX[5], oy = 1.8 + Math.sin(fr * Math.PI) * (gi < 5 ? 0.5 : 0);
  return (<>
    <Cam t={t} keys={K14} />
    <Lights warm="#ffe8d0" />
    <Floor kind="marble" a="#e8dcc8" b="#d8ccb8" />
    <WallDoor z={-3} W={30} kind="plain" a="#5a3a6a" b="#523462" base="#2a1a3a" />
    {GEN.map((lk, i) => <Person key={i} p={[GX[i], 0, -1.2]} h={i % 2 ? 2.3 : 2.5} look={lk} f={f + i * 6} pose={{ mood: i === gi ? "grin" : "smile", lookX: 0.6, armR: [0.32, 0.6], armRK: i === gi || i === gi + 1 ? 0.9 : 0.2 }} />)}
    <Ball p={[ox, oy, -1.0]} r={0.16} color="#7affea" ink={0.02} /><Glow p={[ox, oy, -0.9]} r={0.6} color="rgba(120,255,230,1)" o={0.55} />
    <CanvasPlane p={[5.4, 4.2, -2.9]} s={[2.6, 1.4]} px={[390, 210]} frame="#1a1a2a" draw={(c, W, H) => {
      c.fillStyle = "#0a1a2a"; c.fillRect(0, 0, W, H); for (let i = 0; i < 14; i++) { const y = 20 + i * 9, l = 30 + ((i * 53) % 70); c.fillStyle = m > 0.5 ? "#4aff7a" : "#6ad0ff"; c.fillRect(30, y, l, 6); c.fillStyle = m > 0.5 ? "#4aff7a" : "#ff6ab0"; c.fillRect(W - 30 - l - (1 - m) * ((i * 31) % 40), y, l, 6); }
      if (m > 0) { c.fillStyle = `rgba(74,255,122,${m})`; c.font = "900 56px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("MATCH", W / 2, H / 2); }
    }} />
    <Plant p={[-8.4, 0, -2.2]} /><Lamp p={[8.6, 0, -2.2]} />
  </>);
};

/* S15 44.92 – 46.96  the painted R only meant Reserved */
const K15: Key[] = [{ t: 44.7, pos: [0, 2.6, 2.0], look: [R_X, 0.2, -2.2], fov: 46 }, { t: 46.0, pos: [0.4, 3.0, 4.2], look: [R_X, 1.6, -4.0], fov: 50 }, { t: 47.1, pos: [0.6, 3.1, 5.0], look: [R_X, 1.8, -4.0], fov: 50 }];
const S15 = ({ t, f }: Ctx) => {
  const sg = seg(t, 46.2, 46.5, pop), lg = t > 46.4;
  return (<>
    <Cam t={t} keys={K15} />
    <Lights warm="#fff0d8" />
    <Park t={t} glow={seg(t, 45.4, 45.6) * (1 - seg(t, 46.2, 46.6))} />
    <Cyl p={[R_X - 1.4, 1.3, -5.6]} rt={0.05} h={2.6} color="#8a8a90" line={2} />
    <group scale={[1, Math.max(0.02, sg), 1]} position={[R_X - 1.4, 2.6, -5.55]}><Sign p={[0, 0.3, 0]} s={[2.4, 0.7]} text="RESERVED" bg="#1a4aa8" fg="#ffffff" size={92} frame="#ffffff" /></group>
    <Person p={[0.9, 0, -0.5]} h={2.5} look={lang} f={f} pose={{ mood: lg ? "laugh" : "smile", lookX: -0.7, flip: true, arms: lg ? "chest" : "down", armK: seg(t, 46.4, 46.7) }} />
  </>);
};

/* S16 46.96 – end  that space had been taken for 527 years */
const K16: Key[] = [{ t: 46.8, pos: [0.6, 2.4, 3.6], look: [R_X, 0.6, -2.0], fov: 50 }, { t: 50.4, pos: [0, 9.5, 7.5], look: [R_X, 0.2, -2.4], fov: 54 }];
const S16 = ({ t }: Ctx) => {
  const yr = Math.round(lerp(1485, 2012, seg(t, 48.3, 49.7, Easing.inOut(Easing.quad)))), cg = seg(t, 47.4, 48.0);
  return (<>
    <Cam t={t} keys={K16} />
    <Lights warm="#ffd8b0" />
    <Park t={t} glow={0.5} />
    <Glow p={[R_X, 0.4, -2.0]} r={1.6} color="rgba(255,214,90,1)" o={cg * 0.4} />
    <Crown p={[R_X, 0.25 + Math.sin(t * 2) * 0.05, -1.6]} s={0.5 * cg} rot={[0, t * 0.8, 0]} />
    <Calendar p={[-1.9, 3.0, -5.9]} month="YEAR" day={String(yr)} s={1.5} />
  </>);
};

export const RI_FRAMES = 1507;
const CUTS = [0, 4.38, 7.22, 9.42, 12.8, 17.6, 20.08, 22.12, 26.58, 30.88, 34.25, 36.68, 40.5, 42.22, 44.92, 46.96, RI_FRAMES / 30];
const TINT = ["rgba(120,150,255,.05)", "rgba(120,150,255,.05)", "rgba(255,170,90,.06)", "rgba(255,120,60,.07)", "rgba(255,200,120,.05)", "rgba(60,80,200,.07)", "rgba(255,200,120,.05)", "rgba(120,150,255,.04)", "rgba(255,210,150,.05)", "rgba(255,200,140,.05)", "rgba(120,200,255,.05)", "rgba(255,180,100,.05)", "rgba(60,160,255,.07)", "rgba(200,120,255,.05)", "rgba(120,150,255,.04)", "rgba(255,190,100,.06)"];
export const RichardIII: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16];
  const tr = ["ghost", "zoom", "whip", "flash", "ghost", "whip", "zoom", "ghost", "whip", "zoom", "flash", "ghost", "zoom", "whip", "flash", "ghost"] as const;
  const bg = ["#4a4c52", "#4a4c52", "#3a4a6a", "#e8a070", "#9ac0e8", "#0a1a3a", "#b86a4a", "#4a4c52", "#4a4c52", "#4a4c52", "#b8d8e0", "#8a5a32", "#041030", "#5a3a6a", "#4a4c52", "#4a4c52"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
void drawR; void Ball; void SideWall;
