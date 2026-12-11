// "The Zeigarnik effect" (Berlin café 1927 -> Bluma Zeigarnik's lab) — 9:16 720x1280 30fps, 16 scenes on Arghya's voiceover (words.json).
// No floating labels: text only in-world (CAFÉ BERLIN sign, BERLIN 1927 poster, KAFFEE/KUCHEN/SUPPE menu board -> ZEIGARNIK EFFECT, chalk chart "2x").
// S1 plates fly from the cook to the waiter.  S2 he waves off the notepad, taps his head.  S3 table after table, plates land right.
// S4 Lewin + students watch, amazed.  S5 they pay and leave.  S6 minutes later (clock spins) Lewin pushes the door and walks back in.
// S7 "Remember our order?" waiter stares.  S8 Nothing: the juggled plates vanish one by one.  S9 money changes hands, memory bubble pops.
// S10 night street: Bluma can't let it go.  S11 lab: simple tasks.  S12 bell: half are interrupted.  S13 later: what do you remember?
// S14 chalk chart: interrupted bars ~2x.  S15 the unfinished block nags until he places it, then silence.  S16 café menu board: ZEIGARNIK EFFECT.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Sign, Grade, seg, lerp, V3, clamp } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Shaft, Dust, Shelf, Frame, Plant } from "../style/props";
import { Cam, Key, FaceGroup, hand, HangLamp, Building, StreetLamp, Stars } from "../style/extra";
import { Chalkboard, Ping } from "../style/blackjack";
import { Bill } from "../style/money";
import { Sparkle } from "../style/steel";
import { CafeTable, CafeChair, Plate, Cup, Counter, CoffeeMachine, Bubble, dishIcon, Blocks, Beads, Sketch, LabDesk, HandBell, Clipboard, ChalkChart, DoorLeaf, WallClock, Coin, BURG, BRASS, DARKWOOD } from "../style/zeigarnik";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
let THUMB = false;
const io = Easing.inOut(Easing.sin);
const HP = 2.3, HW = 2.4, SEAT = HP * 0.154, WK = 4.2; // patron height, waiter height, seat height, walk phase per unit
const FOODS = ["#c8742a", "#e8c050", "#7a4a2a", "#d8503a", "#8ab84a", "#f0d890"];
const waiter: Look = { skin: "#f3ddc6", body: "#17171f", outfit: "suit", tie: "#0b0b10", shirt: "#ffffff", hair: "swept", hairColor: "#1a1410", shoe: INK };
const cook: Look = { skin: "#f6dcc4", body: "#f2f0ea", outfit: "shirt", shirt: "#ffffff", hair: "short", hairColor: "#3a2416", hat: "#ffffff", shoe: INK };
const lewin: Look = { skin: "#f6dcc4", body: "#4a3a2e", outfit: "suit", tie: "#2a4a8a", shirt: "#f4f2ec", hair: "short", hairColor: "#2a1a10", glasses: true, shoe: INK };
const bluma: Look = { skin: "#fbe6d4", body: "#2f4f86", outfit: "blazer", shirt: "#f4f2ec", hair: "bob", hairColor: "#1e1410", shoe: INK };
const student: Look = { skin: "#f3ddc6", body: "#6a5a3a", outfit: "blazer", tie: "#7a2a2a", shirt: "#f4efe6", hair: "swept", hairColor: "#c89a4a", shoe: INK };
const patron = (i: number): Look => ({ skin: ["#f3ddc6", "#fbe6d4", "#e8c8a8", "#f6dcc4"][i % 4], body: ["#7a2a2a", "#2a4a6a", "#4a5a3a", "#6a4a7a", "#8a6a3a", "#3a3a4a", "#a85a3a"][i % 7], outfit: (["suit", "blazer", "shirt", "suit"] as const)[i % 4], tie: i % 2 ? "#c8a040" : "#2a2a3a", shirt: "#f4efe6", hair: (["short", "bob", "grey", "swept", "bob"] as const)[i % 5], hairColor: ["#3a2416", "#1a1410", "#8a5a2a", "#5a3a1a"][i % 4], hat: i % 5 === 2 ? "#2b2b3a" : undefined, shoe: INK });
const tf = (t: number, a: number, b: number) => seg(t, a, b, io);

/* ================= café set ================= */
// tables: back row (z -2.6), front row (z 0.9), Lewin's table (3.4, 0.9)
const BACK = [-4.8, -1.6, 1.6], FRONT = [-3.4, 0], BZ = -2.6, FZ = 0.9, LT: V3 = [3.4, 0, 0.9];
const LSEATS: [number, Look][] = [[2.72, student], [3.4, lewin], [4.08, bluma]];
// a seated person behind a table (camera side = +z) with a bentwood chair behind them
const Seated: React.FC<{ x: number; z: number; look: Look; f: number; pose?: object; sit?: number }> = ({ x, z, look, f, pose = {}, sit = 1 }) => (<>
  {sit > 0.01 ? null : null}
  <CafeChair p={[x, 0, z - 0.34]} sy={SEAT} />
  <Person p={[x, 0, z]} h={HP} look={look} f={f} pose={{ sit, mood: "smile", ...pose }} />
</>);
type CafeOpts = { t: number; f: number; served?: (i: number) => boolean; lewinGroup?: "seated" | "gone" | "custom"; board?: string[]; boardK?: number; door?: number; clockM?: number; dim?: number; cook?: boolean; front?: boolean; patronPose?: (i: number) => object };
const Cafe: React.FC<CafeOpts> = ({ t, f, served = () => true, lewinGroup = "seated", board = ["KAFFEE", "KUCHEN", "SUPPE"], boardK = 1, door = 0, clockM = 10, dim = 0, cook = true, front = true, patronPose = () => ({}) }) => {
  let pi = 0;
  return (<>
    <ambientLight intensity={1.15 - dim * 0.4} /><directionalLight position={[-4, 9, 7]} intensity={0.95 - dim * 0.3} color="#ffe6c0" /><directionalLight position={[6, 4, 4]} intensity={0.3} color="#ffd0a0" />
    <Floor kind="tile" a="#efe6d6" b="#3a2a22" w={18} d={16} unit={1.1} />
    <WallDoor z={-6} W={18} kind="wood" a="#6a3c24" b="#5e3420" base="#2a1810" door={{ x: 4.5, w: 1.0, h: 2.7 }} />
    {/* street seen through the door opening */}
    <Box p={[4.5, 1.5, -9]} s={[8, 3, 0.2]} color="#e8d8b0" line={2} /><Box p={[4.5, 0.02, -7.5]} s={[6, 0.04, 3]} color="#b8b0a0" line={0} />
    <DoorLeaf p={[3.75, 0, -6]} w={1.5} h={3.0} open={door} />
    <SideWall x={-9} kind="wood" a="#6a3c24" b="#5e3420" /><SideWall x={9} kind="wood" a="#6a3c24" b="#5e3420" />
    <Box p={[0, 1.0, -5.96]} s={[18, 0.06, 0.06]} color={BRASS} line={1} />
    <Counter p={[-3.6, 0, -4.6]} w={4.4} />
    <CoffeeMachine p={[-4.9, 1.06, -4.7]} t={t} />
    {[-3.6, -3.1, -2.6].map((x, i) => <Cup key={i} p={[x, 1.06, -4.4]} />)}
    {[0, 1, 2].map((i) => <Plate key={i} p={[-2.1, 1.06 + i * 0.04, -4.6]} />)}
    <Shelf p={[-3.6, 2.2, -5.85]} w={3.6} rows={2} seed={4} wood={DARKWOOD} />
    <Sign p={[-3.6, 4.0, -5.9]} s={[3.6, 0.8]} text="CAFÉ BERLIN" bg={BURG} fg="#f2d27a" size={110} frame={BRASS} />
    <Chalkboard p={[0.6, 2.7, -5.9]} s={[2.6, 1.9]} lines={board} k={boardK} />
    <Sign p={[2.6, 2.6, -5.9]} s={[1.3, 1.6]} text={"BERLIN\n1927"} bg="#f2e6c8" fg={BURG} size={78} frame={DARKWOOD} />
    <WallClock p={[4.5, 3.75, -5.88]} m={clockM} />
    <Frame p={[-7.4, 2.8, -5.9]} s={[1.6, 1.2]} art={2} /><Frame p={[7.2, 2.6, -5.9]} s={[0.9, 1.2]} art={1} />
    <Plant p={[-8.2, 0, -5.2]} s={1.2} /><Plant p={[8.2, 0, -5.2]} s={1.1} />
    <group name="coat rack" userData={{ solid: { kind: "round", r: 0.3, top: 2.4 } }} position={[6.6, 0, -5.3]}><Cyl p={[0, 1.2, 0]} rt={0.05} h={2.4} color={DARKWOOD} line={2} /><Cyl p={[0, 0.03, 0]} rt={0.3} h={0.06} color={DARKWOOD} line={2} /><Ball p={[0.15, 2.0, 0.1]} r={0.22} s={[1, 0.6, 1]} color="#2b2b3a" /></group>
    {[-5, -1, 3, 6.5].map((x, i) => <HangLamp key={i} p={[x, 5.3, -3.5 + (i % 2) * 2]} color="#e8c070" />)}
    {[-3, 2.5].map((x, i) => <Shaft key={i} p={[x, 3, -3]} s={[1.6, 7]} rot={[0, 0, 0.25]} o={0.12} />)}
    {/* back row */}
    {BACK.map((x, ti) => <group key={"b" + ti}>
      <CafeTable p={[x, 0, BZ]} />
      {served(ti) ? <><Plate p={[x - 0.2, 0.74, BZ + 0.2]} food={FOODS[ti]} /><Cup p={[x + 0.25, 0.74, BZ + 0.1]} /></> : <Cup p={[x + 0.25, 0.74, BZ + 0.1]} />}
      {[-0.45, 0.45].map((dx, j) => { const i = pi++; return <Seated key={j} x={x + dx} z={BZ - 0.95} look={patron(i)} f={f + i * 7} pose={{ mood: served(ti) ? "grin" : "smile", lookX: dx > 0 ? -0.3 : 0.3, ...patronPose(i) }} />; })}
    </group>)}
    {/* front row */}
    {(front ? FRONT : []).map((x, ti) => <group key={"f" + ti}>
      <CafeTable p={[x, 0, FZ]} />
      <Plate p={[x + 0.15, 0.74, FZ + 0.15]} food={FOODS[ti + 3]} /><Cup p={[x - 0.3, 0.74, FZ]} />
      {[-0.45, 0.45].map((dx, j) => { const i = pi++; return <Seated key={j} x={x + dx} z={FZ - 0.95} look={patron(i)} f={f + i * 7} pose={{ lookX: dx > 0 ? -0.3 : 0.3, ...patronPose(i) }} />; })}
    </group>)}
    <CafeTable p={LT} r={0.68} />
    {lewinGroup === "seated" ? <>{LSEATS.map(([x, lk], i) => <Seated key={i} x={x} z={-0.3} look={lk} f={f + i * 9} />)}<Plate p={[3.1, 0.74, 1.1]} food="#c8742a" /><Cup p={[3.75, 0.74, 1.0]} /><Cup p={[3.4, 0.74, 1.35]} /></> : null}
    {lewinGroup !== "seated" ? LSEATS.map(([x], i) => <CafeChair key={i} p={[x, 0, -0.64]} sy={SEAT} />) : null}
    <Dust t={t} n={14} area={[7, 3, 4]} color="rgba(255,230,180,.6)" />
  </>);
};

/* ============ S1 0 – 3.75  plates fly across a crowded Berlin café in 1927 ============ */
const W1: V3 = [0.4, 0, -1.3], CATCH: V3 = [W1[0] - 0.27 * HW, 0.55 * HW, W1[2] + 0.06], COOKH: V3 = [-2.55, 1.6, -4.9];
const THROWS = [0.35, 0.95, 1.55, 2.15, 2.75];
const K1: Key[] = [{ t: 0, pos: [1.6, 7.6, 9.0], look: [-0.9, 0.6, -3.0], fov: 56 }, { t: 3.9, pos: [1.4, 3.6, 3.4], look: [-0.9, 1.3, -2.8], fov: 54 }];
const S1 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K1} fovKick={[2.65]} />
  <Cafe t={t} f={f} front={false} served={(i) => i !== 1} />
  <Person p={[-3.0, 0, -5.3]} h={2.3} look={cook} f={f} pose={{ mood: "grin", armR: [0.3, 0.62 + 0.12 * Math.sin(t * 10.5)], armRK: 1 }} />
  <Person p={W1} h={HW} look={waiter} f={f} pose={{ mood: "grin", armL: [-0.27, 0.55], armLK: 1, armR: [0.25, 0.62], armRK: 1, lookX: -0.4 }} />
  {THROWS.map((t0, i) => { const k = clamp((t - t0) / 0.55); if (t < t0) return null; const top: V3 = [CATCH[0], CATCH[1] + 0.06 + i * 0.05, CATCH[2]];
    const p: V3 = [lerp(COOKH[0], top[0], k), lerp(COOKH[1], top[1], k) + Math.sin(Math.PI * k) * 1.3, lerp(COOKH[2], top[2], k)];
    return <Plate key={i} p={p} food={FOODS[i]} rot={[0, k < 1 ? t * 9 : 0, k < 1 ? Math.sin(k * 6) * 0.3 : 0]} />; })}
</>);

/* ============ S2 3.75 – 6.55  the waiter never writes a single order down ============ */
const K2: Key[] = [{ t: 3.6, pos: [1.6, 2.1, 3.6], look: [-1.0, 1.2, -2.3], fov: 50 }, { t: 6.7, pos: [1.2, 2.0, 2.6], look: [-1.0, 1.25, -2.3], fov: 48 }];
const S2 = ({ t, f }: Ctx) => {
  const slide = tf(t, 4.45, 4.85), tap = t > 5.55 && t < 6.4 ? Math.abs(Math.sin((t - 5.55) * 11)) : 0;
  return (<>
    <Cam t={t} keys={K2} fovKick={[5.63]} />
    <Cafe t={t} f={f} front={false} served={(i) => i !== 1} patronPose={(i) => i === 3 ? { arms: t < 4.4 ? "point" : "down", armK: 1, mood: t > 4.9 ? "shock" : "smile", lookX: 0.5 } : i === 2 ? { mood: t > 4.9 ? "shock" : "smile", lookX: 0.5 } : {}} />
    {/* notepad + pencil on the table, pushed toward the waiter, never touched */}
    <group position={[-1.45 + slide * 0.35, 0.745, -2.3 + slide * 0.12]} rotation={[0, 0.3, 0]}><Box p={[0, 0.012, 0]} s={[0.3, 0.024, 0.4]} color="#fbf8ef" line={2} /><Box p={[0.08, 0.035, 0]} s={[0.03, 0.03, 0.34]} color="#e8b030" line={1} /></group>
    <Person p={[-0.05, 0, -1.7]} h={HW} look={waiter} f={f} pose={{ mood: "grin", lookX: -0.5, arms: t > 4.9 && t < 5.4 ? "shrug" : "down", armK: tf(t, 4.9, 5.1) * (1 - tf(t, 5.3, 5.5)), armR: [0.19, 0.84 + tap * 0.03], armRK: tf(t, 5.4, 5.6), squash: tap * 0.01 }} />
  </>);
};

/* ============ S3 6.55 – 10.55  table after table, he gets them all right ============ */
const STOPS = [[6.55, 6.95, -7.0, -5.55], [7.4, 8.2, -5.55, -2.35], [8.65, 9.45, -2.35, 0.85], [9.9, 10.6, 0.85, 2.6]] as const; // [walkStart, walkEnd, x0, x1]
const PLACE = [6.95, 8.2, 9.45]; // placing starts
const w3x = (t: number) => { for (const [a, b, x0, x1] of STOPS) { if (t < a) return x0; if (t <= b) return lerp(x0, x1, tf(t, a, b)); } return STOPS[3][3]; };
const w3v = (t: number) => STOPS.some(([a, b]) => t > a && t < b) ? 1 : 0;
const K3: Key[] = [6.4, 7.0, 7.6, 8.2, 8.8, 9.4, 10.0, 10.7].map((tt) => { const cx = (w3x(tt - 0.25) + w3x(tt) + w3x(tt + 0.25)) / 3 + 0.4; return { t: tt, pos: [cx + 0.4, 2.6, 2.4] as V3, look: [cx, 1.1, -2.2] as V3, fov: 56 }; });
const S3 = ({ t, f }: Ctx) => {
  const x = w3x(t), placed = (i: number) => t > PLACE[i] + 0.4, reach = PLACE.reduce((m, p0) => Math.max(m, tf(t, p0, p0 + 0.2) * (1 - tf(t, p0 + 0.35, p0 + 0.5))), 0);
  return (<>
    <Cam t={t} keys={K3} />
    <Cafe t={t} f={f} front={false} served={placed} patronPose={(i) => i < 6 && placed(Math.floor(i / 2)) ? { mood: "grin", arms: "up", armK: 0.35 * (1 - tf(t, PLACE[Math.floor(i / 2)] + 1.0, PLACE[Math.floor(i / 2)] + 1.4)) } : {}} />
    <Person p={[x, 0, -1.25]} h={HW} look={waiter} f={f} pose={{ walk: x * WK, speed: w3v(t), mood: "grin", armL: [-0.27, 0.55], armLK: 1, armR: [0.45, 0.42], armRK: reach }} />
    <FaceGroup p={[x, 0, -1.25]}>{Array.from({ length: 3 - PLACE.filter((p0) => t > p0).length }, (_, i) => <Plate key={i} p={[...hand(HW, [-0.27, 0.57]).slice(0, 2), 0.1].map((v, j) => j === 1 ? (v as number) + i * 0.05 : v) as V3} food={FOODS[2 - i]} />)}</FaceGroup>
    {PLACE.map((p0, i) => { if (t < p0 || t > p0 + 0.4) return null; const k = tf(t, p0, p0 + 0.4), tx = BACK[i] + 0.1, a: V3 = [x + 0.45 * HW, 0.42 * HW, -1.19], b: V3 = [tx - 0.2, 0.74, BZ + 0.2];
      return <Plate key={i} p={[lerp(a[0], b[0], k), lerp(a[1], b[1], k) + Math.sin(Math.PI * k) * 0.25, lerp(a[2], b[2], k)]} food={FOODS[i]} />; })}
  </>);
};

/* ============ S4 10.55 – 13.6  Kurt Lewin and his students watch, amazed ============ */
const K4: Key[] = [{ t: 10.4, pos: [3.3, 1.7, 5.4], look: [3.4, 1.35, -0.2], fov: 52 }, { t: 13.8, pos: [3.4, 1.6, 3.9], look: [3.4, 1.4, -0.2], fov: 46 }];
const S4 = ({ t, f }: Ctx) => {
  const wx = lerp(1.6, 5.4, tf(t, 10.6, 12.2)), amazed = tf(t, 12.9, 13.1), look = lerp(-0.7, 0.7, tf(t, 10.6, 12.2));
  return (<>
    <Cam t={t} keys={K4} fovKick={[12.97]} />
    <Cafe t={t} f={f} lewinGroup="custom" />
    <Plate p={[3.1, 0.74, 1.1]} food="#c8742a" /><Cup p={[3.75, 0.74, 1.0]} /><Cup p={[3.4, 0.74, 1.35]} />
    {LSEATS.map(([x, lk], i) => <Seated key={i} x={x} z={-0.3} look={lk} f={f + i * 9} pose={{ lookX: look, mood: amazed > 0.5 ? (i === 1 ? "grin" : "shock") : "smile", arms: i === 2 ? "head" : i === 0 ? "up" : "chest", armK: amazed * (i === 0 ? 0.4 : 1), squash: t > 12.95 && t < 13.15 ? 0.04 : 0 }} />)}
    <Person p={[wx, 0, 2.1]} h={HW} look={waiter} f={f} pose={{ walk: wx * WK, speed: 0.7, mood: "grin", arms: "up", armK: 0.55 }} />
    <FaceGroup p={[wx, 0, 2.1]}>{[0, 1, 2].map((i) => <Plate key={i} p={[i === 1 ? 0 : (i - 1) * 0.55, 2.55 + (i === 1 ? 0.15 : 0), 0.05]} food={FOODS[i + 1]} />)}</FaceGroup>
  </>);
};

/* ============ S5 13.6 – 14.95  they pay the bill and leave ============ */
const K5: Key[] = [{ t: 13.5, pos: [6.6, 3.2, 3.4], look: [3.6, 0.9, -0.1], fov: 50 }, { t: 15.1, pos: [7.0, 3.0, 2.6], look: [4.3, 1.0, -0.2], fov: 50 }];
const S5 = ({ t, f }: Ctx) => {
  const pay = tf(t, 13.75, 14.05), up = tf(t, 14.38, 14.6), go = (i: number) => Math.max(0, t - 14.6 - (2 - i) * 0.06) * 2.6;
  return (<>
    <Cam t={t} keys={K5} />
    <Cafe t={t} f={f} lewinGroup="custom" />
    <Plate p={[3.1, 0.74, 1.1]} /><Cup p={[3.75, 0.74, 1.0]} />
    {pay > 0.5 ? <><Bill p={[3.45, 0.755, 0.55]} s={0.5} rot={[-Math.PI / 2, 0, 0.3]} /><Coin p={[3.65, 0.76, 0.62]} /><Coin p={[3.6, 0.78, 0.66]} /></> : null}
    {LSEATS.map(([x, lk], i) => { const px = x + go(i); return <group key={i}><CafeChair p={[x, 0, -0.64]} sy={SEAT} />
      <Person p={[px, 0, -0.3]} h={HP} look={lk} f={f + i * 9} pose={{ sit: 1 - up, walk: go(i) * WK, speed: go(i) > 0 ? 1 : 0, mood: "smile", armR: [0.22, 0.4], armRK: i === 1 ? pay * (1 - tf(t, 14.1, 14.3)) : 0 }} /></group>; })}
  </>);
};

/* ============ S6 14.95 – 16.95  minutes later, Lewin walks back in ============ */
const K6: Key[] = [{ t: 14.8, pos: [2.6, 2.4, 1.2], look: [4.3, 2.4, -5.6], fov: 50 }, { t: 17.1, pos: [3.0, 1.8, 0.4], look: [4.4, 1.5, -4.0], fov: 52 }];
const S6 = ({ t, f }: Ctx) => {
  const z = t < 15.55 ? lerp(-9.2, -6.55, tf(t, 14.95, 15.55)) : t < 16.0 ? -6.55 : lerp(-6.55, -3.7, tf(t, 16.0, 16.95));
  const push = tf(t, 15.55, 15.75) * (1 - tf(t, 16.05, 16.25)), open = tf(t, 15.65, 16.05);
  return (<>
    <Cam t={t} keys={K6} />
    <Cafe t={t} f={f} lewinGroup="gone" door={open} clockM={10 + 12 * seg(t, 14.95, 15.6, io)} />
    <Person p={[4.5, 0, z]} h={HP} look={lewin} f={f} pose={{ walk: -z * WK, speed: (t > 14.95 && t < 15.55) || t > 16.0 ? 0.9 : 0, mood: "smile", armR: [0.28, 0.55], armRK: push }} />
  </>);
};

/* ============ S7 16.95 – 19.45  "Remember our order?"  The waiter stares at him ============ */
const K7: Key[] = [{ t: 16.8, pos: [5.0, 2.0, 5.0], look: [5.2, 1.4, -0.1], fov: 52 }, { t: 18.2, pos: [5.1, 1.95, 4.4], look: [5.3, 1.45, -0.1], fov: 50 }, { t: 18.6, pos: [6.0, 2.0, 2.6], look: [6.3, 1.85, 0], fov: 42 }, { t: 19.6, pos: [6.05, 2.0, 2.3], look: [6.3, 1.85, 0], fov: 40 }];
const S7 = ({ t, f }: Ctx) => {
  const blink = t > 18.9 && t < 19.0;
  return (<>
    <Cam t={t} keys={K7} fovKick={[18.6]} />
    <Cafe t={t} f={f} lewinGroup="gone" />
    <Person p={[5.0, 0, 0.1]} h={HP} look={lewin} f={f} pose={{ mood: "grin", arms: "point", armK: tf(t, 17.0, 17.3), flip: true, lookX: -0.4 }} />
    <Person p={[6.3, 0, 0]} h={HW} look={waiter} f={f} pose={{ mood: blink ? "deadpan" : "deadpan", lookX: t < 18.4 ? -0.2 : -0.5, hunch: tf(t, 18.6, 19.0) * 0.4, squash: blink ? -0.01 : 0 }} />
  </>);
};

/* ============ S8 19.45 – 23.25  Nothing. The man who juggled every detail can't recall one dish ============ */
const K8: Key[] = [{ t: 19.3, pos: [1.0, 0.9, 0.4], look: [0.2, 2.1, -4.3], fov: 56 }, { t: 23.4, pos: [0.7, 1.0, -0.8], look: [0.2, 2.2, -4.3], fov: 52 }];
const VANISH = [21.82, 22.12, 22.53, 22.76];
const S8 = ({ t, f }: Ctx) => {
  const jug = t > 20.1 && t < 22.9, ph = (t - 20.1) * 4.2, glow = tf(t, 20.1, 20.4) * (1 - tf(t, 22.6, 23.0));
  const after = t > 22.76;
  return (<>
    <Cam t={t} keys={K8} />
    <Cafe t={t} f={f} lewinGroup="gone" dim={0.3 * (1 - glow)} />
    <Glow p={[0.2, 2.6, -4.2]} r={2.6} color="rgba(255,210,120,1)" o={0.45 * glow} />
    <Person p={[0.2, 0, -4.3]} h={HW} look={waiter} f={f} pose={{ mood: after ? "gulp" : jug ? "grin" : "deadpan", arms: after || t < 20.1 ? "shrug" : "down", armK: t < 20.1 ? tf(t, 19.55, 19.8) : tf(t, 22.8, 23.0),
      armR: [0.22, 0.72 + (jug ? 0.08 * Math.sin(ph * 2) : 0)], armL: [-0.22, 0.72 - (jug ? 0.08 * Math.sin(ph * 2) : 0)], armRK: jug ? 1 : 0, armLK: jug ? 1 : 0, sweat: after ? 0.6 : 0, lookX: jug ? 0.2 * Math.sin(ph) : 0 }} />
    <FaceGroup p={[0.2, 0, -4.3]}>{jug ? VANISH.map((tv, i) => { if (t > tv + 0.12) return null; const a = ph + i * Math.PI / 2, pop = t > tv;
      return pop ? <Glow key={i} p={[0.55 * Math.cos(a), 2.6 + 0.55 * Math.sin(a), 0.1]} r={0.5 + (t - tv) * 3} color="rgba(255,255,255,1)" o={0.9 * (1 - (t - tv) / 0.12)} />
        : <Plate key={i} p={[0.55 * Math.cos(a), 2.6 + 0.55 * Math.sin(a), 0.1]} rot={[Math.PI / 2 - 0.3, 0, a]} food={FOODS[i]} />; }) : null}</FaceGroup>
  </>);
};

/* ============ S9 23.25 – 26.0  the moment the money changed hands, the memory vanished ============ */
const K9: Key[] = [{ t: 23.1, pos: [1.4, 2.2, 5.8], look: [3.9, 1.5, 0.3], fov: 52 }, { t: 24.6, pos: [1.6, 2.5, 5.4], look: [4.1, 2.2, 0.3], fov: 52 }, { t: 26.2, pos: [1.7, 2.6, 5.3], look: [4.2, 2.35, 0.3], fov: 52 }];
const S9 = ({ t, f }: Ctx) => {
  const give = tf(t, 23.5, 23.9), pass = tf(t, 24.06, 24.5), pop = tf(t, 25.38, 25.6, );
  const R9 = (p: V3, lx: number, y: number): V3 => { const a = Math.atan2(1.5 - p[0], 5.5 - p[2]); return [p[0] + lx * Math.cos(a), y, p[2] - lx * Math.sin(a)]; }; // puppet-local x -> world (billboard yaw toward the S9 camera)
  const LP: V3 = [3.9, 0, -0.3], WP: V3 = [4.95, 0, 0.55], LH: V3 = R9(LP, 0.38 * HP, 0.5 * HP), WH: V3 = R9(WP, -0.36 * HW, 0.48 * HW);
  const bp: V3 = [lerp(LH[0], WH[0], pass), lerp(LH[1], WH[1], pass) + Math.sin(Math.PI * pass) * 0.12, lerp(LH[2], WH[2], pass)];
  return (<>
    <Cam t={t} keys={K9} fovKick={[24.51]} />
    <Cafe t={t} f={f} lewinGroup="custom" />
    <Plate p={[3.1, 0.74, 1.1]} /><Cup p={[3.75, 0.74, 1.0]} />
    <Seated x={3.9} z={-0.3} look={lewin} f={f} pose={{ mood: "smile", lookX: 0.5, armR: [0.38, 0.5], armRK: give * (1 - tf(t, 24.45, 24.7)) }} />
    <Seated x={3.0} z={-0.3} look={bluma} f={f + 9} pose={{ mood: pop > 0 ? "shock" : "smile", lookX: 0.6 }} />
    <Person p={WP} h={HW} look={waiter} f={f} pose={{ mood: pop > 0 ? "deadpan" : "grin", lookX: -0.4, armL: [-0.36, 0.48], armLK: tf(t, 23.7, 24.0) }} />
    {give > 0.3 ? <Bill p={bp} s={0.45} rot={[0, -0.5, 0.25]} /> : null}
    <Bubble p={[5.1, 3.2, 0.4]} s={0.8} o={tf(t, 23.3, 23.6)} pop={pop} draw={(c, W, H) => { [[0.33, 0.33], [0.62, 0.3], [0.4, 0.58], [0.68, 0.56]].forEach(([x, y], i) => dishIcon(c, W * x, H * y, 34, FOODS[i])); }} />
    {pop > 0 && pop < 1 ? Array.from({ length: 8 }, (_, i) => <Ball key={i} p={[5.1 + Math.cos(i * 0.8) * pop * 1.2, 3.2 + Math.sin(i * 0.8) * pop * 0.9, 0.4]} r={0.09 * (1 - pop) + 0.02} color="#ffffff" ink={0.03} />) : null}
  </>);
};

/* ============ S10 26.0 – 28.45  student Bluma Zeigarnik can't let it go (night street) ============ */
const K10: Key[] = [{ t: 25.8, pos: [-3.6, 0.8, 6.2], look: [-0.2, 2.0, -1.0], fov: 52 }, { t: 28.6, pos: [-1.6, 1.0, 6.6], look: [-0.6, 1.9, -1.0], fov: 48 }];
const S10 = ({ t, f }: Ctx) => {
  const x = lerp(1.4, -1.3, tf(t, 26.0, 27.35)), turned = t > 27.45;
  return (<>
    <Cam t={t} keys={K10} />
    <ambientLight intensity={0.75} /><directionalLight position={[-3, 6, 5]} intensity={0.5} color="#9ab0ff" /><pointLight position={[0.8, 2, 0]} intensity={8} distance={8} color="#ffc870" />
    <Stars p={[0, 12, -14]} s={[44, 18]} t={t} top="#060a24" bottom="#24306a" />
    <Box p={[0, -0.05, 3]} s={[30, 0.1, 12]} color="#3a3a46" line={0} /><Box p={[0, 0.08, 1.0]} s={[30, 0.16, 3.6]} color="#6a6a74" line={2} />
    <Box p={[0, 3.2, -1.6]} s={[11, 6.4, 0.4]} color="#5a2a2a" line={3} />
    <Box p={[0.8, 1.7, -1.38]} s={[3.4, 2.1, 0.05]} color="#ffd890" line={4} /><Glow p={[0.8, 1.7, -1.2]} r={2.6} color="rgba(255,200,110,1)" o={0.55} />
    {[-0.4, 0.5, 1.6].map((x2, i) => <Ball key={i} p={[x2, 1.6, -1.35]} r={0.28} s={[1, 1, 0.2]} color="#7a4a2a" ink={0} />)}
    <Box p={[-2.6, 1.4, -1.38]} s={[1.2, 2.8, 0.06]} color={BURG} line={3} /><Box p={[-2.6, 1.95, -1.33]} s={[0.8, 1.0, 0.02]} color="#ffd890" line={2} />
    <Sign p={[0.8, 3.3, -1.35]} s={[3.2, 0.7]} text="CAFÉ BERLIN" bg={BURG} fg="#f2d27a" size={100} frame={BRASS} />
    <Building p={[-10, 0, -3]} s={[8, 9, 4]} color="#4a4a6a" seed={3} lit={0.4} /><Building p={[10, 0, -3]} s={[8, 8, 4]} color="#5a4a5a" seed={5} lit={0.4} />
    <StreetLamp p={[-4.4, 0.16, 2.4]} on={1} /><Glow p={[-3.9, 5.1, 2.4]} r={1.8} color="rgba(255,220,140,1)" o={0.7} />
    <Person p={[x, 0.16, 1.2]} h={HP} look={bluma} f={f} pose={{ walk: x * WK, speed: t < 27.35 ? 0.85 : 0, flip: !turned, mood: turned ? "worry" : "smile", armR: [0.1, 0.72], armRK: tf(t, 27.55, 27.8), lookX: turned ? 0.5 : -0.3 }} />
  </>);
};

/* ================= lab set ================= */
const DX = [-3.3, -1.1, 1.1, 3.3], DZ = -1.0, PZ = -1.85;
const Lab: React.FC<{ t: number; dim?: number; chart?: React.ReactNode; clockM?: number }> = ({ t, dim = 0, chart, clockM = 0 }) => (<>
  <ambientLight intensity={1.25 - dim * 0.5} /><directionalLight position={[-5, 8, 6]} intensity={0.9 - dim * 0.3} color="#fff8ea" />
  <Floor kind="plank" a="#c8a878" b="#b8966a" w={16} d={14} />
  <WallDoor z={-3} W={16} kind="plain" a="#cfe0cf" b="#c6d8c6" base="#5a7a5a" />
  <SideWall x={-8} kind="plain" a="#cfe0cf" b="#c6d8c6" /><SideWall x={8} kind="plain" a="#cfe0cf" b="#c6d8c6" />
  <Box p={[-5.6, 2.8, -2.95]} s={[2.0, 2.4, 0.05]} color="#bfe4ff" line={4} /><Shaft p={[-5.0, 2.2, -1.6]} s={[1.6, 5]} rot={[0, 0, 0.35]} o={0.25 * (1 - dim)} />
  <Shelf p={[5.6, 0, -2.75]} w={2.6} rows={4} seed={7} />
  <WallClock p={[4.0, 3.6, -2.9]} m={clockM} />
  <Frame p={[-2.6, 3.4, -2.95]} s={[1.2, 0.9]} art={3} />
  {chart ?? <Chalkboard p={[0.6, 2.9, -2.94]} s={[3.0, 1.6]} lines={["AUFGABEN", ""]} k={1} />}
  <Plant p={[-7.2, 0, -2.3]} s={1.1} /><Plant p={[7.2, 0, -1.8]} s={1.0} />
  <HangLamp p={[-2.2, 5.2, -0.6]} color="#3a6a5a" o={1 - dim} /><HangLamp p={[2.2, 5.2, -0.6]} color="#3a6a5a" o={1 - dim} />
  <Dust t={t} n={12} area={[7, 3, 3]} color="rgba(255,250,230,.6)" />
</>);
const lab = (i: number) => patron(i + 3);
const Desk4: React.FC<{ t: number; f: number; tasks: { blocks?: number; beads?: number; sketch?: number; blocks2?: number }; mood?: (i: number) => object }> = ({ t, f, tasks, mood = () => ({}) }) => (<>
  {DX.map((x, i) => <group key={i}><LabDesk p={[x, 0, DZ]} /><CafeChair p={[x, 0, PZ - 0.34]} sy={SEAT} />
    <Person p={[x, 0, PZ]} h={HP} look={lab(i)} f={f + i * 8} pose={{ sit: 1, mood: "smile", ...mood(i) }} /></group>)}
  <Blocks p={[DX[0] + 0.35, 0.76, DZ - 0.15]} n={Math.floor(tasks.blocks ?? 1)} total={5} t={t} s={0.9} />
  <Beads p={[DX[1], 0.76, DZ + 0.05]} k={tasks.beads ?? 0.2} />
  <Sketch p={[DX[2], 0.77, DZ + 0.05]} k={tasks.sketch ?? 0} />
  <Blocks p={[DX[3] + 0.35, 0.76, DZ - 0.15]} n={Math.floor(tasks.blocks2 ?? 1)} total={5} t={t} s={0.9} />
</>);
const working = (t: number, i: number) => ({ armR: [0.2, 0.42 + 0.04 * Math.sin(t * 8 + i)] as [number, number], armRK: 1 });

/* ============ S11 28.45 – 30.95  in her lab she gives people simple tasks ============ */
const K11: Key[] = [{ t: 28.3, pos: [-1.2, 7.4, 8.6], look: [0, 0.6, -1.4], fov: 54 }, { t: 31.1, pos: [1.0, 7.0, 8.0], look: [0.4, 0.7, -1.4], fov: 54 }];
const S11 = ({ t, f }: Ctx) => {
  const bx = lerp(-4.5, 1.1, tf(t, 28.45, 29.6)), put = tf(t, 29.6, 29.9);
  return (<>
    <Cam t={t} keys={K11} />
    <Lab t={t} />
    <Desk4 t={t} f={f} tasks={{ blocks: 1 + 2 * tf(t, 28.6, 30.9), beads: lerp(0.1, 0.5, tf(t, 28.5, 30.9)), sketch: t > 29.9 ? tf(t, 30.1, 30.95) * 0.4 : 0, blocks2: 1 + 2.5 * tf(t, 28.6, 30.9) }} mood={(i) => i === 2 ? (t > 29.9 ? working(t, i) : { lookX: -0.4 }) : working(t, i)} />
    {put < 1 ? <Box p={[lerp(bx + 0.4, DX[2], put), lerp(0.95, 0.775, put), lerp(0.25, DZ + 0.05, put)]} s={[0.5, 0.01, 0.38]} color="#fbf8ef" line={2} /> : null}
    <Person p={[bx, 0, 0.25]} h={HP} look={bluma} f={f} pose={{ walk: bx * WK, speed: t < 29.6 ? 0.8 : 0, mood: "smile", armR: [0.2, 0.42], armRK: 1 - put, arms: "hold", armK: 0.6 }} />
    <FaceGroup p={[bx, 0, 0.25]}><Clipboard p={[...hand(HP, [-0.2, 0.45]).slice(0, 2), 0.12] as V3} /></FaceGroup>
  </>);
};

/* ============ S12 30.95 – 33.4  then interrupts half of them before they finish ============ */
const K12: Key[] = [{ t: 30.8, pos: [-6.2, 1.5, 2.4], look: [0, 1.1, -1.4], fov: 50 }, { t: 33.6, pos: [-4.4, 1.6, 1.4], look: [1.0, 1.1, -1.4], fov: 50 }];
const STOP = 31.23;
const S12 = ({ t, f }: Ctx) => {
  const stopped = t > STOP, ring = clamp((t - STOP) / 0.8);
  return (<>
    <Cam t={t} keys={K12} fovKick={[STOP]} />
    <Lab t={t} />
    <Desk4 t={t} f={f} tasks={{ blocks: stopped ? 2 : 2, beads: lerp(0.5, 1, tf(t, 30.95, 31.6)), sketch: stopped ? 0.55 : lerp(0.4, 0.55, tf(t, 30.95, STOP)), blocks2: 5 }}
      mood={(i) => i === 0 || i === 2 ? (stopped ? { mood: "shock", arms: "up", armK: 0.45 * tf(t, STOP, STOP + 0.2) } : working(t, i)) : { mood: "grin", ...(i === 1 && t < 31.6 ? working(t, i) : {}) }} />
    <Person p={[4.9, 0, 0.3]} h={HP} look={bluma} f={f} pose={{ mood: stopped ? "deadpan" : "smile", armR: [0.24, 0.95], armRK: tf(t, STOP - 0.25, STOP), lookX: -0.5 }} />
    <FaceGroup p={[4.9, 0, 0.3]}><HandBell p={hand(HP, [0.24, 0.98])} ring={ring} /></FaceGroup>
    {stopped && t < STOP + 0.5 ? <Ping p={[4.9 + 0.24 * HP, 0.98 * HP, 0.4]} k={(t - STOP) / 0.5} /> : null}
  </>);
};

/* ============ S13 33.4 – 35.4  later, she asks what they remember ============ */
const K13: Key[] = [{ t: 33.2, pos: [2.2, 2.2, 4.0], look: [-0.6, 1.5, -0.8], fov: 54 }, { t: 35.6, pos: [1.8, 2.1, 3.2], look: [-0.5, 1.6, -0.8], fov: 50 }];
const S13 = ({ t, f }: Ctx) => {
  const think = tf(t, 34.6, 34.9);
  return (<>
    <Cam t={t} keys={K13} />
    <Lab t={t} clockM={lerp(20, 95, seg(t, 33.4, 34.0, io))} />
    <LabDesk p={[0, 0, DZ]} /><CafeChair p={[0, 0, PZ - 0.34]} sy={SEAT} />
    <Person p={[0, 0, PZ]} h={HP} look={lab(0)} f={f} pose={{ sit: 1, mood: think > 0.5 ? "worry" : "smile", armR: [0.1, 0.62], armRK: think, lookX: 0.3 * think }} />
    <Blocks p={[0.4, 0.76, DZ - 0.15]} n={2} total={5} t={t} s={0.9} />
    <Person p={[-0.95, 0, 0.55]} h={HP} look={bluma} f={f} pose={{ mood: "smile", lookX: 0.5, arms: "hold", armK: 0.7 }} />
    <FaceGroup p={[-0.95, 0, 0.55]}><Clipboard p={[...hand(HP, [-0.15, 0.48]).slice(0, 2), 0.12] as V3} /></FaceGroup>
    <Bubble p={[0.9, 3.05, PZ]} s={0.75} o={tf(t, 34.77, 35.0)} draw={(c, W, H) => { for (let i = 0; i < 5; i++) { c.setLineDash(i < 2 ? [] : [8, 6]); c.globalAlpha = i < 2 ? 1 : 0.5; c.fillStyle = i < 2 ? ["#e0482a", "#2f7fd8"][i] : "rgba(0,0,0,0)"; c.strokeStyle = INK; c.lineWidth = 5; c.beginPath(); c.rect(W / 2 - 28, H * 0.72 - (i + 1) * 30, 56, 30); if (i < 2) c.fill(); c.stroke(); } c.setLineDash([]); c.globalAlpha = 1; }} />
  </>);
};

/* ============ S14 35.4 – 39.05  interrupted tasks stick nearly twice as well ============ */
const K14: Key[] = [{ t: 35.2, pos: [0.6, 2.3, 6.8], look: [0.6, 2.1, -2.9], fov: 52 }, { t: 39.2, pos: [0.5, 2.3, 5.8], look: [0.5, 2.1, -2.9], fov: 50 }];
const S14 = ({ t, f }: Ctx) => {
  const a = tf(t, 35.9, 36.8), b = tf(t, 38.1, 38.6), x2 = tf(t, 37.1, 37.4);
  return (<>
    <Cam t={t} keys={K14} fovKick={[37.17]} />
    <Lab t={t} chart={<ChalkChart p={[-0.1, 2.6, -2.93]} s={[3.4, 2.6]} a={a} b={b} x2={x2} />} />
    <Person p={[1.85, 0, -1.7]} h={HP} look={bluma} f={f} pose={{ mood: x2 > 0.5 ? "grin" : "smile", arms: "point", armK: tf(t, 35.6, 35.9), flip: true, lookX: -0.6 }} />
    <LabDesk p={[-3.6, 0, -0.6]} /><Blocks p={[-3.3, 0.76, -0.7]} n={2} total={5} t={t} s={0.9} /><Beads p={[-3.9, 0.76, -0.5]} k={1} />
  </>);
};

/* ============ S15 39.05 – 44.9  an unfinished task nags the mind ... until it's done. Then it falls silent ============ */
const K15: Key[] = [{ t: 38.9, pos: [0.6, 1.9, 2.6], look: [0.1, 1.5, -1.6], fov: 48 }, { t: 42.6, pos: [0.3, 1.85, 1.4], look: [0.1, 1.6, -1.6], fov: 44 }, { t: 43.6, pos: [0.3, 1.85, 1.4], look: [0.1, 1.5, -1.6], fov: 44 }, { t: 45.1, pos: [1.2, 3.4, 5.6], look: [0, 1.1, -1.4], fov: 52 }];
const S15 = ({ t, f }: Ctx) => {
  const done = t > 43.13, loud = tf(t, 41.4, 41.7) * (done ? 0 : 1), nag = done ? 0 : tf(t, 39.3, 39.9), calm = tf(t, 43.6, 44.4);
  const grab = tf(t, 42.6, 42.85), lift = tf(t, 42.85, 43.13);
  const TOP: V3 = [0.45, 0.76 + 2 * 0.18 * 0.9 + 0.08, -1.2], DESK: V3 = [0.5, 0.85, -0.85];
  const HAND: V3 = [0.2 * HP, 0.62 * HP, PZ + 0.08];
  const bp: V3 = t < 42.85 ? DESK : [lerp(DESK[0], TOP[0], lift), lerp(DESK[1], TOP[1], lift) + Math.sin(Math.PI * lift) * 0.35, lerp(DESK[2], TOP[2], lift)];
  const pingK = (period: number) => ((t - 39.3) % period) / period;
  return (<>
    <Cam t={t} keys={K15} fovKick={[41.51, 42.07, 43.13]} />
    <Lab t={t} dim={0.25 * calm} />
    <LabDesk p={[0, 0, DZ]} /><CafeChair p={[0, 0, PZ - 0.34]} sy={SEAT} />
    <Person p={[0, 0, PZ]} h={HP} look={lab(0)} f={f} pose={{ sit: 1, mood: done ? "smile" : loud > 0.5 ? "shock" : "worry", sweat: done ? 0 : 0.4 + loud * 0.4, nerv: done ? 0 : 0.3 + loud * 0.4, hunch: done ? -0.2 * calm : 0.3,
      armR: [0.25, lerp(0.42, 0.55, lift)], armRK: grab * (1 - tf(t, 43.15, 43.4)), lookX: done ? 0 : 0.3 + 0.2 * Math.sin(t * 7) * loud }} />
    <Blocks p={[TOP[0], 0.76, TOP[2]]} n={done ? 3 : 2} total={3} nag={nag} t={t} s={0.9} />
    {!done ? <Box p={bp} s={[0.27, 0.16, 0.27]} color={["#e0482a", "#2f7fd8", "#f2c02a"][2]} line={2} /> : null}
    {void HAND}
    {nag > 0 && !done ? <><Ping p={[0, 1.95, PZ + 0.1]} k={pingK(loud > 0.5 ? 0.45 : 0.9)} color="rgba(255,70,70,1)" /><Ping p={[0, 1.95, PZ + 0.1]} k={(pingK(0.9) + 0.5) % 1} color="rgba(255,70,70,1)" /></> : null}
    <Sparkle p={[TOP[0], TOP[1] + 0.2, TOP[2] + 0.1]} k={tf(t, 43.13, 43.3) * (1 - tf(t, 43.7, 44.1))} s={0.6} t={t} />
  </>);
};

/* ============ S16 44.9 – end  psychology calls it the Zeigarnik effect ============ */
const K16: Key[] = [{ t: 44.7, pos: [0.6, 2.7, -0.6], look: [0.6, 2.6, -5.9], fov: 44 }, { t: 47.6, pos: [1.6, 3.6, 3.4], look: [0.2, 1.8, -4.0], fov: 54 }];
const S16 = ({ t, f }: Ctx) => {
  const wx = lerp(4.6, 1.6, tf(t, 45.9, 47.4));
  return (<>
    <Cam t={t} keys={K16} />
    <Cafe t={t} f={f} board={["ZEIGARNIK", "EFFECT"]} boardK={tf(t, 45.5, 46.9)} />
    <Person p={[wx, 0, -1.25]} h={HW} look={waiter} f={f} pose={{ walk: -wx * WK, speed: t > 45.9 && t < 47.4 ? 0.8 : 0, flip: true, mood: "grin", arms: "up", armK: 0.55 }} />
    <FaceGroup p={[wx, 0, -1.25]}>{[0, 1, 2].map((i) => <Plate key={i} p={[(i - 1) * 0.55, 2.55 + (i === 1 ? 0.15 : 0), 0.05]} food={FOODS[i + 2]} />)}</FaceGroup>
  </>);
};

export const ZG_FRAMES = 1424;
const CUTS = [0, 3.75, 6.55, 10.55, 13.6, 14.95, 16.95, 19.45, 23.25, 26.0, 28.45, 30.95, 33.4, 35.4, 39.05, 44.9, ZG_FRAMES / 30];
const TINT = ["rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(255,170,90,.06)", "rgba(255,190,110,.05)", "rgba(255,210,150,.05)", "rgba(255,170,90,.06)", "rgba(255,150,70,.08)", "rgba(160,110,60,.14)", "rgba(40,60,160,.12)", "rgba(120,200,160,.05)", "rgba(120,200,160,.05)", "rgba(120,200,160,.05)", "rgba(90,160,140,.06)", "rgba(200,60,60,.06)", "rgba(255,190,110,.05)"];
export const Zeigarnik: React.FC<{ noCaps?: boolean; thumb?: boolean }> = ({ noCaps, thumb }) => {
  THUMB = !!thumb; void THUMB;
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16];
  const tr = ["ghost", "zoom", "whip", "ghost", "whip", "flash", "ghost", "zoom", "ghost", "flash", "whip", "ghost", "zoom", "ghost", "whip", "flash"] as const;
  const bg = ["#3a2418", "#3a2418", "#3a2418", "#3a2418", "#3a2418", "#3a2418", "#3a2418", "#3a2418", "#3a2418", "#0a0e2a", "#cfe0cf", "#cfe0cf", "#cfe0cf", "#cfe0cf", "#cfe0cf", "#3a2418"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
