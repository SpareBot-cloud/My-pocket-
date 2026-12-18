// "The Roman Empire sold at auction" (Didius Julianus, 193 AD) — 9:16 720x1280 30fps, 13 scenes on Arghya's voiceover.
// Non-graphic: both deaths shown only as an empty throne and a falling laurel wreath. In-world text: FOR SALE, LOT 1, 25,000, SPQR, calendar 193 AD.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Calendar, Sign, Grade, seg, lerp, V3, clamp } from "../style/kit";
import { Floor, Glow, Dust, Shaft } from "../style/props";
import { Cam, Key, FaceGroup, hand, Curtain, SpotCone, Building, Stars } from "../style/extra";
import { Gavel, Paddle, Rostrum, Palm, Barrel } from "../style/wine";
import { Spear, Banner } from "../style/richard";
import { Column, Dais, RomanThrone, RTHRONE_SEAT, Laurel, CampWall, Ladder, CoinBag, Chest, Bench, Brazier, Drape, PURPLE } from "../style/roman";
import { Scene } from "./NvidiaV4";
import { Captions, WALK } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const tf = (t: number, a: number, b: number) => seg(t, a, b, io);
const H = 2.4;
const guard: Look = { skin: "#f2d6b8", body: "#b02a30", outfit: "shirt", shirt: "#b02a30", hair: "short", hairColor: "#2a1a10", hat: "#d0a848", crest: "#c41e2a", shoe: "#6a4626" };
const general: Look = { ...guard, body: "#6a1820", shirt: "#6a1820", hat: "#e8c050", crest: "#f0d040", mustache: "#2a1a10" };
const julian: Look = { skin: "#f4dcc4", body: "#f4f0e4", outfit: "shirt", shirt: "#f4f0e4", tie: PURPLE, hair: "grey", hairColor: "#b8b8b8", shoe: "#8a5a2a" };
const julianL: Look = { ...julian, laurel: true };
const senator = (i: number): Look => ({ ...julian, hair: i % 3 ? "short" : "grey", hairColor: ["#3a2616", "#bbb", "#1a1a1a", "#6a4a2a"][i % 4], skin: ["#f4dcc4", "#e8c8a8", "#f0d4b8"][i % 3] });
const citizen = (i: number): Look => ({ skin: ["#f2d6b8", "#e0b894", "#f4dcc4"][i % 3], body: ["#8a6a3a", "#3a6a9a", "#5a8a4a", "#9a4a3a"][i % 4], outfit: "shirt", shirt: ["#8a6a3a", "#3a6a9a", "#5a8a4a", "#9a4a3a"][i % 4], hair: i % 2 ? "short" : "bob", hairColor: ["#2a1a10", "#5a3a1a", "#1a1a1a"][i % 3], shoe: "#6a4626" });

/* ================= palace hall: throne on a dais at TH ================= */
const TH: V3 = [0, 0.4, -2.4], SEATP: V3 = [0, 0.4, -2.3];
const Hall: React.FC<{ t: number; dim?: number }> = ({ t, dim = 0 }) => (<>
  <ambientLight intensity={1.15 - dim * 0.5} /><directionalLight position={[3, 7, 5]} intensity={1.1 - dim * 0.6} color="#ffe2b0" />
  <pointLight position={[0, 3, 0]} intensity={1.6} distance={9} color="#ff9a4a" />
  <Floor kind="marble" a="#efe6d6" b="#d8ccb4" />
  <Box p={[0, 3.5, -4.2]} s={[18, 7, 0.3]} color="#c8b490" line={3} />
  <Curtain p={[0, 2.6, -4.0]} s={[3.4, 5.2]} color="#8a1424" />
  <Drape p={[-3.0, 4.2, -4.02]} text="SPQR" /><Drape p={[3.0, 4.2, -4.02]} text="SPQR" />
  {[-4.6, -2.0, 2.0, 4.6].map((x) => <Column key={x} p={[x, 0, -3.5]} h={6} />)}
  <Dais p={[0, 0, -2.4]} w={3} d={2} />
  <RomanThrone p={TH} />
  <Brazier p={[-2.3, 0, -1.6]} t={t} seed={1} /><Brazier p={[2.3, 0, -1.6]} t={t} seed={4} />
  {[-5.8, 5.8].map((x) => <Column key={x} p={[x, 0, -0.5]} h={6} />)}
  <Shaft p={[-1.2, 4, -2.5]} s={[1.6, 8]} rot={[0, 0, -0.35]} o={0.16 * (1 - dim)} />
  <Dust t={t} n={12} area={[7, 4, 3]} color="rgba(255,220,160,.6)" />
</>);
// laurel wreath that slides off the throne seat at t0 and lands/rolls on the floor
const fallLaurel = (t: number, t0: number) => {
  const k = seg(t, t0, t0 + 0.6, Easing.linear), r = seg(t, t0 + 0.6, t0 + 1.5, Easing.out(Easing.quad));
  const x = lerp(0, 0.9, k) + r * 0.7, y = k < 1 ? lerp(0.82, 0.06, k) + Math.sin(k * Math.PI) * 0.5 : 0.06 + Math.abs(Math.sin(r * 6)) * 0.12 * (1 - r), z = lerp(-2.2, -0.8, k) + r * 0.2;
  return { p: [x, y, z] as V3, rot: [k * Math.PI * 2 + Math.sin(r * Math.PI) * 0.5, 0, k * Math.PI * 2] as V3 }; // ends flat at rest spot [1.6, 0.06, -0.6]
};

/* ================= camp wall (Praetorian camp) ================= */
const WZ = -2, TOP = 2.6;
const Camp: React.FC<{ t: number; high?: boolean }> = ({ t, high }) => (<>
  <ambientLight intensity={1.3} /><directionalLight position={[-5, 8, 6]} intensity={1.4} color="#ffe0b0" />
  <Stars p={[0, high ? 14 : 6, -30]} s={[90, high ? 60 : 40]} t={t} top="#4a8ad8" bottom="#f8d8a0" n={0} />
  <Floor kind="tile" a="#d8b880" b="#ccaa70" unit={3} />
  <CampWall p={[0, 0, WZ]} w={14} />
  {[-5.5, 5.2].map((x, i) => <Banner key={x} p={[x, TOP, WZ - 0.3]} color="#9a1c2a" text="SPQR" wave={t * 2 + i} />)}
  <Palm p={[-6.5, 0, -5]} h={5.5} /><Palm p={[6.8, 0, -5.5]} h={6} />
  {[[-4.5, 0.6], [4.6, 0.3]].map(([x, z]) => <Barrel key={x} p={[x, 0, z]} />)}
  {[[-3.4, 2.4], [5.3, 2.2]].map(([x, z]) => <Spear key={x} p={[x, 1.55, z]} rot={[0, 0, 0.08]} />)}
  <Dust t={t} n={12} area={[10, 3, 4]} color="rgba(255,230,180,.7)" />
</>);

/* ============ S1 0 – 2.32  The Roman Empire was once sold at auction. ============ */
const K1: Key[] = [{ t: 0, pos: [1.0, 2.4, 7.5], look: [0.6, 1.4, -2], fov: 52 }, { t: 2.4, pos: [0.8, 2.0, 5.0], look: [0.5, 1.2, -2.2], fov: 48 }];
const AU: V3 = [1.9, 0, -0.6];
const S1 = ({ t, f }: Ctx) => {
  const sl = t < 1.72 ? tf(t, 1.3, 1.65) : 1 - tf(t, 1.72, 1.8);
  return (<>
    <Cam t={t} keys={K1} impacts={[[1.72, 0.012]]} fovKick={[1.72]} />
    <Hall t={t} />
    <Laurel p={[0, 0.82, -2.2]} s={0.9} />
    <Sign p={[0, 0.25, -1.38]} s={[1.3, 0.38]} text="FOR SALE" bg="#f4ead0" fg="#8a1424" size={64} />
    <Rostrum p={[AU[0], 0, 0.2]} lot="LOT 1" />
    <Person p={AU} h={H} look={guard} f={f} pose={{ mood: "grin", lookX: -0.6, flip: true, armR: [0.3, lerp(0.62, 0.78, sl)], armRK: 1 }} />
    <FaceGroup p={AU}><Gavel p={hand(H, [-0.3, lerp(0.62, 0.78, sl)], 0, false, 0.1)} rot={[0, 0, Math.PI / 2 - 0.3]} s={1.3} /></FaceGroup>
    {[[-1.3, 0.8, "1"], [-0.9, 2.0, "2"]].map(([x, z, n], i) => { const P: V3 = [x as number, 0, z as number]; const up = tf(t, 0.9 + i * 0.35, 1.2 + i * 0.35); return (<group key={i}>
      <Person p={P} h={2.3} look={senator(i)} f={f + i * 7} pose={{ mood: "smile", lookX: 0.4, armR: [0.28, lerp(0.45, 0.9, up)], armRK: 1 }} />
      <FaceGroup p={P}><Paddle p={hand(2.3, [0.28, lerp(0.45, 0.9, up)], 0, false, 0.1)} n={n as string} /></FaceGroup></group>); })}
  </>);
};

/* ============ S2 2.32 – 4.84  The emperor's own bodyguards had just murdered him ============ */
const K2: Key[] = [{ t: 2.2, pos: [-1.0, 1.9, 6.0], look: [0, 1.2, -1.5], fov: 56 }, { t: 4.9, pos: [-0.6, 1.3, 4.2], look: [0.4, 0.7, -1.6], fov: 50 }];
const S2 = ({ t, f }: Ctx) => {
  const L = fallLaurel(t, 4.1);
  return (<>
    <Cam t={t} keys={K2} fovKick={[4.1]} />
    <Hall t={t} dim={0.3} />
    <Laurel p={L.p} rot={L.rot} s={0.9} />
    {[[-1.5, -0.1], [1.6, -0.3], [-1.0, 0.0]].map(([x, z], i) => { const P: V3 = [x, 0, z]; return (<group key={i}>
      <Person p={P} h={H} look={guard} f={f + i * 9} pose={{ mood: i === 2 ? "gulp" : "deadpan", lookX: x > 0 ? -0.7 : 0.7, flip: x > 0, ...(i === 1 && t > 3.6 ? { arms: "shrug" as const, armK: tf(t, 3.6, 3.9) } : { arms: "hold" as const, armK: 0.6 }) }} />
      <Spear p={[x + (x > 0 ? -0.4 : 0.4), 1.6, z + 0.1]} rot={[0, 0, x > 0 ? 0.12 : -0.12]} /></group>); })}
  </>);
};

/* ============ S3 4.84 – 6.35  so they climbed their camp wall ============ */
const LX = 1.2;
const K3: Key[] = [{ t: 4.7, pos: [3.6, 0.6, 4.6], look: [0.6, 1.6, -1.4], fov: 54 }, { t: 6.4, pos: [3.0, 1.6, 4.2], look: [0.6, 2.6, -1.6], fov: 52 }];
const S3 = ({ t, f }: Ctx) => {
  const c = tf(t, 4.9, 5.95), y = c * TOP, step = tf(t, 5.95, 6.3);
  return (<>
    <Cam t={t} keys={K3} />
    <Camp t={t} />
    <Ladder p={[LX, 0, WZ + 0.95]} h={3.0} lean={0.1} />
    <Person p={[LX, y, lerp(WZ + 1.15, WZ - 0.1, step)]} h={H} look={guard} f={f} pose={{ mood: "grin", walk: c * 9 + step * 2, speed: step > 0 && step < 1 ? 1 : 0.3, armL: [-0.25, lerp(0.85, 0.75, Math.sin(c * 18) * 0.5 + 0.5)], armR: [0.25, lerp(0.75, 0.85, Math.sin(c * 18) * 0.5 + 0.5)], armLK: 1 - step, armRK: 1 - step, lookX: 0.2 }} />
    {[[-1.0, -0.3], [-2.4, -0.1]].map(([x, zo], i) => <Person key={i} p={[x, TOP, WZ + zo]} h={H} look={guard} f={f + 11 + i * 5} pose={{ mood: "grin", lookX: 0.6, arms: i ? "hold" : "point", armK: 0.7 }} />)}
    <Person p={[LX - 0.9, 0, WZ + 1.3]} h={H} look={guard} f={f + 3} pose={{ mood: "smile", lookX: 0.6, arms: "point", armK: 0.6 }} />
  </>);
};

/* ============ S4 6.35 – 8.65  offered the throne to anyone who could pay ============ */
const K4: Key[] = [{ t: 6.2, pos: [0.6, 0.7, 5.2], look: [-0.2, 3.3, -2], fov: 52 }, { t: 8.7, pos: [-0.2, 0.9, 4.4], look: [-0.4, 3.6, -2], fov: 50 }];
const RAISE: [number, number] = [0.26, 0.95];
const S4 = ({ t, f }: Ctx) => {
  const k = tf(t, 6.45, 6.85), P: V3 = [0.4, TOP, WZ - 0.1], hp = hand(H, RAISE, 0, false, 0.1);
  return (<>
    <Cam t={t} keys={K4} fovKick={[6.85]} />
    <Camp t={t} high />
    <RomanThrone p={[-1.4, TOP, WZ - 0.2]} />
    <Person p={P} h={H} look={guard} f={f} pose={{ mood: "laugh", lookX: 0.2, armR: RAISE, armRK: k, ...(t > 7.4 ? { armL: [-0.3, 0.55 + 0.05 * Math.sin(t * 9)] as [number, number], armLK: tf(t, 7.4, 7.6) } : {}) }} />
    <FaceGroup p={P}><Laurel p={[lerp(0.25, hp[0], k), lerp(1.0, hp[1] + 0.12, k), 0.12]} s={0.9} rot={[1.25, 0, 0]} /></FaceGroup>
    <Person p={[2.0, TOP, WZ - 0.3]} h={H} look={guard} f={f + 7} pose={{ mood: "grin", lookX: -0.4, flip: true, arms: "point", armK: tf(t, 7.9, 8.1) }} />
    <Person p={[-3.0, TOP, WZ - 0.3]} h={H} look={guard} f={f + 13} pose={{ mood: "smile", lookX: 0.5, arms: "up", armK: 0.5 + 0.1 * Math.sin(t * 6) }} />
  </>);
};

/* ============ S5 8.65 – 9.8  Only two men bid. ============ */
const K5: Key[] = [{ t: 8.5, pos: [0, 6.0, WZ - 0.5], look: [0.1, 0.4, 3.0], fov: 54 }, { t: 9.9, pos: [0, 5.4, WZ + 0.2], look: [0.1, 0.8, 3.0], fov: 50 }];
const S5 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K5} fovKick={[8.91, 9.35]} />
  <Camp t={t} />
  <Person p={[-0.9, 0, 2.6]} h={H} look={julian} f={f} pose={{ mood: "grin", lookX: 0.3, armR: [0.24, 0.95], armRK: tf(t, 8.85, 9.05) }} />
  <Person p={[1.0, 0, 3.3]} h={H} look={senator(5)} f={f + 9} pose={{ mood: "smile", lookX: -0.3, flip: true, armR: [0.24, 0.95], armRK: tf(t, 9.3, 9.5) }} />
</>);

/* ============ S6 9.8 – 12.01  A rich senator, Didius Julianus ============ */
const K6: Key[] = [{ t: 9.7, pos: [1.2, 1.9, 6.0], look: [0.4, 1.5, -0.5], fov: 52 }, { t: 12.1, pos: [0.6, 1.9, 3.6], look: [0.3, 1.7, 0], fov: 46 }];
const S6 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K6} fovKick={[10.83]} />
  <ambientLight intensity={1.2} /><directionalLight position={[4, 7, 5]} intensity={1.2} color="#ffe6c0" />
  <Floor kind="marble" a="#e8dcc8" b="#c8b8a0" />
  <Box p={[0, 3.5, -3.2]} s={[16, 7, 0.3]} color="#7a3a6a" line={3} />
  <Drape p={[-2.4, 4.0, -3.02]} color={PURPLE} /><Drape p={[2.6, 4.0, -3.02]} color={PURPLE} />
  {[-4, -1.3, 1.6, 4.2].map((x) => <Column key={x} p={[x, 0, -2.6]} h={6} />)}
  <Chest p={[1.3, 0, 0.1]} rot={[0, -0.3, 0]} />
  {[[1.9, 0.9], [2.4, 0.4], [-1.6, 0.8]].map(([x, z], i) => <CoinBag key={i} p={[x, 0.19, z]} />)}
  {[[-1.2, 1.2], [-0.8, 1.5], [2.0, 1.4], [0.6, 1.3]].map(([x, z], i) => <Cyl key={i} p={[x, 0.02, z]} rt={0.08} h={0.03} color="#ffd23a" line={1} />)}
  <Box p={[-2.6, 0.5, -0.6]} s={[0.9, 1.0, 0.9]} color="#e8dcc8" line={2} /><Ball p={[-2.6, 1.25, -0.6]} r={0.3} color="#c86a3a" ink={0.05} />
  <Person p={[0, 0, 0]} h={H} look={julian} f={f} pose={{ mood: t > 10.83 ? "grin" : "smile", lookX: 0.3, arms: t > 10.8 ? "chest" : "down", armK: tf(t, 10.8, 11.1) }} />
  <Glow p={[1.3, 0.8, 0.2]} r={1.2} color="rgba(255,210,80,1)" o={0.4} />
  <Dust t={t} n={10} area={[6, 3, 3]} color="rgba(255,230,150,.7)" />
</>);

/* ============ S7 12.01 – 14.94  won with 25,000 sesterces for every soldier ============ */
const K7: Key[] = [{ t: 11.9, pos: [-4.2, 1.4, 5.6], look: [0.4, 2.2, -1.6], fov: 54 }, { t: 15.0, pos: [-2.6, 1.6, 5.0], look: [0.8, 2.4, -1.8], fov: 52 }];
const JU: V3 = [-1.8, 0, 1.6], CATCH = [[-0.2, -0.2], [1.3, -0.4], [2.7, -0.2]];
const S7 = ({ t, f }: Ctx) => {
  const throwT = [12.33, 12.95, 13.6];
  const arm = throwT.reduce((a, t0) => Math.max(a, seg(t, t0 - 0.2, t0, io) * (1 - seg(t, t0, t0 + 0.25))), 0);
  return (<>
    <Cam t={t} keys={K7} fovKick={[12.33, 14.3]} />
    <Camp t={t} />
    <Sign p={[1.3, 1.5, WZ + 0.72]} s={[1.8, 0.7]} text="25,000" bg="#f4ead0" fg="#8a1424" size={110} />
    <Person p={JU} h={H} look={julian} f={f} pose={{ mood: "grin", lookX: 0.5, armR: [0.3, lerp(0.55, 0.95, arm)], armRK: 1 }} />
    {throwT.map((t0, i) => { const k = seg(t, t0, t0 + 0.6, Easing.linear); if (k <= 0) return null; const [cx, cz] = CATCH[i];
      const P: V3 = [lerp(JU[0] + 0.7, cx + 0.4, k), lerp(2.2, TOP + 1.3, k) + Math.sin(k * Math.PI) * 1.6, lerp(JU[2], WZ + cz + 0.1, k)];
      return k < 1 ? <CoinBag key={i} p={P} rot={[k * 6, k * 3, 0]} /> : null; })}
    {CATCH.map(([x, z], i) => { const got = t > throwT[i] + 0.6; const P: V3 = [x, TOP, WZ + z]; return (<group key={i}>
      <Person p={P} h={H} look={guard} f={f + i * 7} pose={{ mood: got ? "laugh" : "grin", lookX: -0.5, flip: true, armR: [0.24, got ? 0.85 + 0.05 * Math.sin(t * 8 + i) : 0.6], armRK: 1 }} />
      {got ? <FaceGroup p={P}><CoinBag p={hand(H, [-0.24, 0.85 + 0.05 * Math.sin(t * 8 + i)], 0, false, 0.12)} s={0.9} /></FaceGroup> : null}</group>); })}
  </>);
};

/* ============ S8 14.94 – 16.69  But Rome cursed him in the streets. ============ */
const jx8 = (t: number) => -2.6 + (t - 14.9) * 1.1;
const K8: Key[] = [{ t: 14.8, pos: [-2.4, 1.7, 5.2], look: [-1.8, 1.4, -0.5], fov: 54 }, { t: 16.8, pos: [-0.6, 1.6, 4.4], look: [-0.4, 1.4, -0.5], fov: 50 }];
const S8 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K8} fovKick={[15.36]} />
  <ambientLight intensity={1.2} /><directionalLight position={[-5, 8, 6]} intensity={1.2} color="#ffd8a8" />
  <Stars p={[0, 8, -30]} s={[90, 40]} t={t} top="#e08a4a" bottom="#f8d8a0" n={0} />
  <Floor kind="tile" a="#b8a890" b="#a89880" unit={1.2} />
  {[-6.5, -3.4, -0.3, 2.8, 5.9].map((x, i) => <Building key={x} p={[x, 0, -4.2]} s={[2.9, 4.5 + (i % 2) * 1.5, 2]} color={["#d8a878", "#c89060", "#e0b888"][i % 3]} trim="#8a4a2a" seed={i + 3} lit={0.1} />)}
  {[-4.9, 1.2, 4.3].map((x) => <Column key={x} p={[x, 0, -2.7]} h={3.6} r={0.22} />)}
  {Array.from({ length: 7 }, (_, i) => { const x = -4.4 + i * 1.3, z = -1.4 - (i % 2) * 0.5, up = Math.sin(t * 9 + i * 1.7) * 0.5 + 0.5; return <Person key={i} p={[x, 0, z]} h={2.25} look={citizen(i)} f={f + i * 5} pose={{ mood: "angry", lookX: x > jx8(t) ? -0.6 : 0.6, flip: x > jx8(t), arms: "up", armK: t > 15.3 ? 0.55 + up * 0.4 : 0.3 }} />; })}
  <Person p={[jx8(t), 0, 0.7]} h={H} look={julianL} f={f} pose={{ walk: (t - 14.9) * 1.1 * WALK, speed: 0.8, mood: t > 15.4 ? "worry" : "deadpan", sweat: t > 15.6 ? 0.6 : 0, hunch: 0.2, lookX: -0.3 }} />
  <Person p={[jx8(t) - 1.2, 0, 1.0]} h={H} look={guard} f={f + 4} pose={{ walk: (t - 14.9) * 1.1 * WALK, speed: 0.8, mood: "worry", lookX: -0.5 }} />
  <Dust t={t} n={10} area={[10, 3, 3]} color="rgba(255,220,170,.6)" />
</>);

/* ============ S9 16.69 – 19.31  Weeks later, a rival general marched on the city ============ */
const ax9 = (t: number) => -3.5 + (t - 16.6) * 1.2;
const K9: Key[] = [{ t: 16.6, pos: [-1.2, 1.2, 6.5], look: [-2.2, 1.6, 0], fov: 54 }, { t: 19.4, pos: [1.6, 2.4, 6.8], look: [0.6, 1.4, 0], fov: 52 }];
const S9 = ({ t, f }: Ctx) => {
  const w = (t - 16.6) * 1.2 * WALK;
  return (<>
    <Cam t={t} keys={K9} fovKick={[17.51, 18.31]} />
    <ambientLight intensity={1.25} /><directionalLight position={[-6, 8, 6]} intensity={1.3} color="#ffe4b8" />
    <Stars p={[0, 6, -40]} s={[120, 50]} t={t} top="#5a8ad0" bottom="#f0d8b0" n={0} />
    <Floor kind="carpet" a="#7aa04a" b="#6e9442" w={60} d={40} />
    <Box p={[2, 0.01, 0.6]} s={[40, 0.02, 2.4]} color="#c8a878" line={0} />
    {[[-10, -14, 4], [4, -18, 5], [16, -15, 4.5]].map(([x, z, r], i) => <Ball key={i} p={[x, -r * 0.4, z]} r={r} color="#6a9a46" ink={0.02} />)}
    <group position={[16, 0, -9]}>{[-4, 0, 4].map((x) => <Box key={x} p={[x, 1.6, 0]} s={[3.8, 3.2, 1.2]} color="#d8c8a4" line={3} />)}<Box p={[0, 3.8, 0]} s={[2, 1.4, 1.3]} color="#c8b894" line={3} /></group>
    <Palm p={[-6, 0, -3]} h={5} /><Palm p={[7, 0, -4]} h={5.5} />
    <Person p={[ax9(t) + 1.3, 0, 1.6]} h={H} look={general} f={f} pose={{ walk: w, speed: 1, mood: "angry", arms: "point", armK: tf(t, 18.2, 18.5) }} />
    {Array.from({ length: 8 }, (_, i) => { const x = ax9(t) - (i % 4) * 1.2, z = i < 4 ? 0.5 : -0.6; return (<group key={i}>
      <Person p={[x, 0, z]} h={2.3} look={guard} f={f + i * 3} pose={{ walk: w + i * 0.3, speed: 1, mood: "angry", arms: "hold", armK: 0.6 }} />
      <Spear p={[x + 0.4, 1.6, z + 0.1]} rot={[0, 0, -0.1]} /></group>); })}
    <Banner p={[ax9(t) - 4.6, 0, -0.2]} color="#6a1820" text="XIV" wave={t * 3} />
    <Dust t={t} n={14} area={[12, 2, 4]} color="rgba(240,220,170,.7)" />
  </>);
};

/* ============ S10 19.31 – 20.59  the Senate turned on him ============ */
const K10: Key[] = [{ t: 19.2, pos: [1.6, 2.8, 5.6], look: [0, 1.4, -1.5], fov: 54 }, { t: 20.7, pos: [0.8, 2.2, 4.4], look: [0, 1.5, -1.6], fov: 50 }];
const S10 = ({ t, f }: Ctx) => {
  const k = tf(t, 19.75, 20.05);
  return (<>
    <Cam t={t} keys={K10} fovKick={[19.79]} />
    <ambientLight intensity={1.15} /><directionalLight position={[3, 7, 5]} intensity={1.1} color="#fff0d0" />
    <Floor kind="marble" a="#e6dccb" b="#cfc2aa" />
    <Box p={[0, 3.5, -4.6]} s={[18, 7, 0.3]} color="#b8a888" line={3} />
    <Drape p={[0, 4.4, -4.42]} text="SPQR" />
    {[-4.2, -2.1, 2.1, 4.2].map((x) => <Column key={x} p={[x, 0, -4.0]} h={6} />)}
    <Bench p={[0, 0, -0.9]} w={6.4} /><Dais p={[0, 0, -3.0]} w={7.6} d={1.6} h={0.5} color="#d8ccb4" /><Bench p={[0, 0.5, -2.6]} w={6.4} />
    {[-2.4, -0.8, 0.8, 2.4].map((x, i) => <Person key={i} p={[x, 0, -1.6]} h={2.3} look={senator(i)} f={f + i * 5} pose={{ mood: k > 0.5 ? "angry" : "deadpan", lookX: x > 0 ? -0.5 : 0.5, flip: x > 0, arms: "point", armK: k }} />)}
    {[-3.0, -1.0, 1.0, 3.0].map((x, i) => <Person key={i} p={[x, 0.5, -3.3]} h={2.3} look={senator(i + 4)} f={f + i * 4 + 2} pose={{ mood: k > 0.5 ? "angry" : "deadpan", lookX: x > 0 ? -0.5 : 0.5, flip: x > 0, arms: i % 2 ? "point" : "up", armK: k * 0.8 }} />)}
    <Person p={[0.2, 0, 1.4]} h={H} look={julianL} f={f} pose={{ mood: k > 0.5 ? "shock" : "worry", sweat: 0.7, nerv: k > 0.5 ? 0.6 : 0, lookX: -0.2, arms: k > 0.5 ? "head" : "down", armK: tf(t, 19.95, 20.2) }} />
  </>);
};

/* ============ S11 20.59 – 22.66  a soldier killed him in his own palace (cut to empty throne) ============ */
const CUT11 = 21.16;
const K11a: Key[] = [{ t: 20.5, pos: [3.0, 1.6, 4.4], look: [0.4, 1.3, -2.0], fov: 52 }, { t: 21.3, pos: [2.4, 1.5, 3.8], look: [0.6, 1.3, -2.0], fov: 50 }];
const K11b: Key[] = [{ t: 21.1, pos: [-0.8, 1.0, 1.8], look: [0.2, 0.6, -1.8], fov: 48 }, { t: 22.8, pos: [-0.4, 0.9, 1.4], look: [0.6, 0.4, -1.3], fov: 44 }];
const S11 = ({ t, f }: Ctx) => {
  const pre = t < CUT11, sx = lerp(5.0, 2.3, tf(t, 20.6, 21.1)), L = fallLaurel(t, 21.25);
  return (<>
    <Cam t={t} keys={pre ? K11a : K11b} fovKick={pre ? [] : [21.46]} />
    <Hall t={t} dim={pre ? 0.4 : 0.6} />
    {pre ? <>
      <Person p={SEATP} h={H} look={julianL} f={f} pose={{ sit: 1, mood: "shock", sweat: 0.8, nerv: 0.65, lookX: 0.7 }} sy={TH[1]} />
      <Person p={[sx, 0, -0.9]} h={H} look={guard} f={f + 5} pose={{ walk: (5 - sx) * WALK, speed: sx > 2.35 ? 1 : 0, flip: true, mood: "angry", lookX: -0.6, arms: "hold", armK: 0.7 }} />
      <Spear p={[sx - 0.4, 1.6, -0.8]} rot={[0, 0, 0.5 * tf(t, 20.8, 21.1)]} />
    </> : <Laurel p={L.p} rot={L.rot} s={0.9} />}
  </>);
};

/* ============ S12 22.66 – 24.73  He bought Rome for sixty-six days ============ */
const K12: Key[] = [{ t: 22.6, pos: [1.8, 1.8, 3.8], look: [-0.6, 1.5, -2.6], fov: 52 }, { t: 24.8, pos: [1.0, 1.9, 3.0], look: [-1.2, 1.8, -3.0], fov: 48 }];
const S12 = ({ t, f }: Ctx) => {
  const day = Math.max(1, Math.round(lerp(1, 66, tf(t, 22.9, 24.25))));
  return (<>
    <Cam t={t} keys={K12} fovKick={[23.47, 24.16]} />
    <Hall t={t} dim={0.4} />
    <Laurel p={[1.6, 0.06, -0.6]} s={0.9} />
    <Calendar p={[-1.6, 2.1, -3.9]} month="193 AD" day={String(day)} s={1.1} />
    {[[-0.6, 0.42, -1.8], [0.4, 0.42, -1.6], [0.1, 0.39, -2.0], [-0.9, 0.02, -1.0]].map((q, i) => <Cyl key={i} p={q as V3} rt={0.08} h={0.03} color="#ffd23a" line={1} />)}
    <Glow p={[0, 1.2, -2.3]} r={1.6} color="rgba(255,210,120,1)" o={0.25} />
  </>);
};

/* ============ S13 24.73 – end  and paid for it with his life. ============ */
const K13: Key[] = [{ t: 24.6, pos: [0.2, 1.6, 2.6], look: [0, 1.2, -2.4], fov: 46 }, { t: 26.8, pos: [0.6, 4.6, 6.4], look: [0, 0.8, -2.0], fov: 52 }];
const S13 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K13} />
  <Hall t={t} dim={0.75} />
  <SpotCone p={[0, 6, -2.2]} h={6.2} r={1.5} o={0.14} />
  <Laurel p={[1.6, 0.06, -0.6]} s={0.9} />
  {[[-0.6, 0.42, -1.8], [0.4, 0.42, -1.6], [0.1, 0.39, -2.0], [-0.9, 0.02, -1.0]].map((q, i) => <Cyl key={i} p={q as V3} rt={0.08} h={0.03} color="#ffd23a" line={1} />)}
  <CoinBag p={[-1.0, 0.6, -1.9]} rot={[0, 0, 1.2]} />
</>);

export const DJ_FRAMES = 800;
const CUTS = [0, 2.32, 4.84, 6.35, 8.65, 9.8, 12.01, 14.94, 16.69, 19.31, 20.59, 22.66, 24.73, DJ_FRAMES / 30];
const TINT = ["rgba(255,180,60,.06)", "rgba(160,20,30,.09)", "rgba(255,200,120,.05)", "rgba(255,200,120,.05)", "rgba(255,200,120,.05)", "rgba(140,60,160,.07)", "rgba(255,200,80,.06)", "rgba(255,120,40,.07)", "rgba(255,210,140,.05)", "rgba(200,190,170,.05)", "rgba(160,20,30,.1)", "rgba(80,40,60,.1)", "rgba(40,20,40,.14)"];
export const Didius: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13];
  const tr = ["ghost", "whip", "zoom", "ghost", "whip", "zoom", "whip", "ghost", "whip", "zoom", "whip", "ghost", "ghost"] as const;
  const flash = seg(t, CUT11 - 0.05, CUT11) * (1 - seg(t, CUT11 + 0.05, CUT11 + 0.35));
  const dark = seg(t, 25.7, 26.6) * 0.45;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg="#1a1210" trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {flash > 0 ? <AbsoluteFill style={{ background: "#fff", opacity: flash * 0.9 }} /> : null}
      {dark > 0 ? <AbsoluteFill style={{ background: "#000", opacity: dark }} /> : null}
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
