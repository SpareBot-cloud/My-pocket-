// "Rudy Kurniawan's fake wine" (New York auction, Laurent Ponsot, Clos Saint-Denis 1945) — 9:16 720x1280 30fps, 17 scenes on Arghya's voiceover.
// No floating labels: text only in-world (WINE AUCTION / NEW YORK sign, LOT 12 card, bottle labels CLOS SAINT-DENIS 1945, cellar board, ARCADIA / CALIFORNIA sign, courtroom calendar 2014).
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Sign, Grade, Calendar, seg, lerp, V3, clamp } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Shaft, Dust, Frame, Plant } from "../style/props";
import { Cam, Key, FaceGroup, hand, HangLamp, SpotCone, Curtain } from "../style/extra";
import { Chalkboard } from "../style/blackjack";
import { CashBrick } from "../style/money";
import { Sparkle } from "../style/steel";
import { CafeChair, DoorLeaf, WallClock } from "../style/zeigarnik";
import { Bottle, WineGlass, Gavel, Paddle, DisplayTable, Rostrum, Barrel, Jug, Funnel, WorkTable, Printer, JudgeBench, Bars, Palm, House, GOLD, DRAPE } from "../style/wine";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const tf = (t: number, a: number, b: number) => seg(t, a, b, io);
const H = 2.3, WK = 4.2, SEAT = H * 0.154;
const auctioneer: Look = { skin: "#f6dcc4", body: "#1a1a24", outfit: "suit", tie: "#7a1424", shirt: "#ffffff", hair: "grey", shoe: INK };
const ponsot: Look = { skin: "#f3ddc6", body: "#2a3a5a", outfit: "blazer", shirt: "#f4efe6", hair: "grey", shoe: INK };
const rudy: Look = { skin: "#e8c8a0", body: "#1e1e26", outfit: "blazer", shirt: "#ffffff", hair: "swept", hairColor: "#141010", glasses: true, shoe: INK };
const judge: Look = { skin: "#f3ddc6", body: "#14141c", outfit: "shirt", shirt: "#ffffff", hair: "grey", glasses: true, shoe: INK };
const porter: Look = { skin: "#e8c8a8", body: "#5a1a24", outfit: "suit", tie: "#d4a83a", shirt: "#ffffff", hair: "short", hairColor: "#2a1a10", shoe: INK };
const bidder = (i: number): Look => ({ skin: ["#f3ddc6", "#fbe6d4", "#e8c8a8", "#c89a72"][i % 4], body: ["#2a4a6a", "#4a3a5a", "#3a3a44", "#6a2a2a", "#2a5a4a", "#7a5a3a"][i % 6], outfit: (["suit", "blazer", "suit", "blazer"] as const)[i % 4], tie: ["#d4a83a", "#2a2a3a", "#7a1424"][i % 3], shirt: "#f4efe6", hair: (["short", "bob", "grey", "swept", "bob", "short"] as const)[i % 6], hairColor: ["#3a2416", "#1a1410", "#8a5a2a", "#c89a4a"][i % 4], shoe: INK });

/* ================= auction room ================= */
const DOORX = 4.6, TABLE: V3 = [0.4, 0, -4.4], ROST: V3 = [-2.6, 0, -4.2], AUCZ = -5.0;
const SEATS: [number, number][] = [[-4.7, -1.4], [-3.5, -1.4], [2.9, -1.4], [4.1, -1.4], [-4.7, 0.0], [-3.5, 0.0], [2.9, 0.0], [4.1, 0.0]];
const BOTX = [-0.4, 0.0, 0.4, 0.8, 1.2];
type AOpts = { t: number; f: number; door?: number; clockM?: number; bottles?: boolean; mark?: number; cross?: number; bidPose?: (i: number) => object; auc?: object; bidders?: boolean };
const Auction: React.FC<AOpts> = ({ t, f, door = 0, clockM = 0, bottles = true, mark = 0, cross = 0, bidPose = () => ({}), auc = {}, bidders = true }) => (<>
  <ambientLight intensity={1.1} /><directionalLight position={[-4, 9, 7]} intensity={0.9} color="#fff0d8" /><directionalLight position={[6, 4, 4]} intensity={0.3} color="#ffd0a0" />
  <Floor kind="carpet" a="#5a1a24" b="#4a1420" w={18} d={18} unit={1.4} />
  <WallDoor z={-6} W={18} kind="wood" a="#e8dcc0" b="#dccfb0" base="#4a2414" door={{ x: DOORX, w: 1.0, h: 2.7 }} />
  <Box p={[DOORX, 1.5, -8.6]} s={[4, 3, 0.2]} color="#c8b890" line={2} /><Glow p={[DOORX, 2.4, -8]} r={1.4} color="rgba(255,230,170,1)" o={0.35} />
  <DoorLeaf p={[DOORX - 0.75, 0, -6]} w={1.5} h={3.0} open={door} />
  <SideWall x={-9} kind="wood" a="#e8dcc0" b="#dccfb0" /><SideWall x={9} kind="wood" a="#e8dcc0" b="#dccfb0" />
  <Curtain p={[-1.0, 2.6, -5.9]} s={[7.0, 5.2]} color={DRAPE} />
  <Sign p={[0.4, 3.9, -5.7]} s={[4.0, 1.1]} text={"WINE AUCTION\nNEW YORK"} bg="#1a1018" fg="#f2d27a" size={84} frame={GOLD} />
  <WallClock p={[6.6, 3.6, -5.9]} m={clockM} />
  <Frame p={[-6.4, 2.8, -5.9]} s={[1.6, 1.2]} art={1} /><Plant p={[-8.0, 0, -5.2]} s={1.2} /><Plant p={[7.8, 0, -5.2]} s={1.1} />
  <Rostrum p={ROST} />
  <Person p={[ROST[0], 0, AUCZ]} h={H} look={auctioneer} f={f} pose={{ mood: "smile", ...auc }} />
  <DisplayTable p={TABLE} />
  {bottles ? BOTX.map((x, i) => <Bottle key={i} p={[x, 0.92, TABLE[2] + 0.1]} s={1.4} mark={i === 2 ? mark : 0} cross={i === 2 ? cross : 0} />) : null}
  {[-5, 0.4, 5].map((x, i) => <HangLamp key={i} p={[x, 5.6, -2.5]} color={GOLD} />)}
  <SpotCone p={[0.4, 5.5, -4.4]} h={5.5} r={1.6} o={0.12} />
  {bidders ? SEATS.map(([x, z], i) => <group key={i}><CafeChair p={[x, 0, z - 0.34]} sy={SEAT} /><Person p={[x, 0, z]} h={H} look={bidder(i)} f={f + i * 7} pose={{ sit: 1, mood: "smile", lookX: x < 0 ? 0.4 : -0.4, ...bidPose(i) }} /></group>) : null}
  <Dust t={t} n={12} area={[7, 3, 4]} color="rgba(255,230,180,.5)" />
</>);

/* ============ S1 0 – 2.65  ten minutes after a New York wine auction began ============ */
const K1: Key[] = [{ t: 0, pos: [0.4, 6.0, 8.5], look: [0.0, 1.6, -4.0], fov: 56 }, { t: 2.8, pos: [0.4, 4.0, 5.6], look: [0.0, 1.8, -4.0], fov: 54 }];
const S1 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K1} />
  <Auction t={t} f={f} clockM={lerp(0, 10, tf(t, 0.2, 2.4))} auc={{ arms: "point", armK: 0.6 + 0.2 * Math.sin(t * 4), mood: "grin" }} bidPose={(i) => i === 2 || i === 5 ? { armR: [0.15, 0.62], armRK: tf(t, 1.0 + i * 0.1, 1.3 + i * 0.1) } : {}} />
  {[2, 5].map((i) => <FaceGroup key={i} p={[SEATS[i][0], 0, SEATS[i][1]]}><Paddle p={[...hand(H, [0.15, 0.62]).slice(0, 2), 0.1] as V3} n={String(i * 7 + 12)} rot={[0, 0, 0]} /></FaceGroup>).filter((_, j) => t > 1.2 + j * 0.1)}
</>);

/* ============ S2 2.65 – 5.85  Laurent Ponsot rushes in, flown in just to stop it ============ */
const p2 = (t: number): V3 => t < 4.1 ? [DOORX, 0, lerp(-7.6, -4.2, tf(t, 3.0, 4.1))] : [lerp(DOORX, 2.7, tf(t, 4.1, 5.3)), 0, lerp(-4.2, -3.2, tf(t, 4.1, 5.3))];
const K2: Key[] = [{ t: 2.5, pos: [0.6, 3.0, 3.2], look: [DOORX - 0.6, 1.4, -6.0], fov: 54 }, { t: 6.0, pos: [0.4, 2.8, 2.6], look: [2.6, 1.4, -3.6], fov: 54 }];
const S2 = ({ t, f }: Ctx) => {
  const p = p2(t), mv = (t > 3.0 && t < 5.3) ? 1 : 0, dist = t < 4.1 ? p[2] - -7.6 : 3.4 + Math.hypot(p[0] - DOORX, p[2] + 4.2);
  return (<>
    <Cam t={t} keys={K2} />
    <Auction t={t} f={f} clockM={10} door={tf(t, 2.75, 3.2)} bidPose={(i) => ({ lookX: 0.6, mood: t > 4.3 ? "shock" : "smile" })} />
    <Person p={p} h={H} look={ponsot} f={f} pose={{ walk: dist * WK, speed: mv, mood: "angry", flip: t > 4.1, hunch: 0.3, arms: t > 5.3 ? "up" : "down", armK: tf(t, 5.3, 5.6) * 0.7, sweat: 0.5 }} />
  </>);
};

/* ============ S3 5.85 – 11.85  bottles of his family's Burgundy, Clos Saint-Denis, vintage 1945 ============ */
const BTOP: V3 = [BOTX[2], 0.92, TABLE[2] + 0.1];
const K3: Key[] = [{ t: 5.7, pos: [0.4, 2.6, 0.2], look: [0.4, 1.2, -4.4], fov: 50 }, { t: 7.8, pos: [0.45, 1.6, -2.6], look: [0.4, 1.15, -4.4], fov: 46 }, { t: 9.6, pos: [BTOP[0], 1.24, -3.15], look: [BTOP[0], 1.21, BTOP[2]], fov: 40 }, { t: 12.0, pos: [BTOP[0], 1.23, -3.3], look: [BTOP[0], 1.21, BTOP[2]], fov: 40 }];
const S3 = ({ t, f }: Ctx) => (<><Cam t={t} keys={K3} fovKick={[10.45]} /><Auction t={t} f={f} clockM={10} bidders={false} mark={tf(t, 10.4, 10.9)} /><Glow p={[BTOP[0], 1.2, BTOP[2] + 0.3]} r={0.5} color="rgba(255,230,160,1)" o={0.3 * tf(t, 9.0, 9.6)} /></>);

/* ============ S4 11.85 – 14.55  Ponsot knew instantly something was wrong ============ */
const P4: V3 = [2.7, 0, -3.2];
const K4: Key[] = [{ t: 11.7, pos: [2.4, 2.0, 1.2], look: [2.7, 1.7, -3.2], fov: 48 }, { t: 14.7, pos: [2.6, 1.95, -0.6], look: [2.7, 1.8, -3.2], fov: 42 }];
const S4 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K4} fovKick={[13.97]} />
  <Auction t={t} f={f} clockM={11} />
  <Person p={P4} h={H} look={ponsot} f={f} pose={{ mood: t > 13.9 ? "shock" : "worry", lookX: -0.6, sweat: t > 13.9 ? 0.7 : 0.3, nerv: t > 13.9 ? 0.4 : 0, arms: t > 13.9 ? "head" : "chest", armK: tf(t, 12.5, 12.8) * 0.5 + tf(t, 13.9, 14.15) * 0.5 }} />
</>);

/* ============ S5 14.55 – 18.55  his winery hadn't made that wine until 1982 (Burgundy cellar) ============ */
const K5: Key[] = [{ t: 14.4, pos: [0.4, 2.2, 4.6], look: [0.2, 2.0, -3.5], fov: 56 }, { t: 18.7, pos: [0.3, 2.1, 3.6], look: [0.2, 2.1, -3.5], fov: 54 }];
const S5 = ({ t }: Ctx) => {
  const k82 = tf(t, 17.1, 17.6);
  return (<>
    <Cam t={t} keys={K5} fovKick={[17.18]} />
    <ambientLight intensity={0.8} /><directionalLight position={[-3, 8, 6]} intensity={0.7} color="#ffd8a0" />
    <Floor kind="tile" a="#8a7a60" b="#6a5a44" w={16} d={14} unit={1.0} />
    <WallDoor z={-4} W={16} kind="brick" a="#9a6a4a" b="#6a4a34" />
    <SideWall x={-6} kind="brick" a="#9a6a4a" b="#6a4a34" /><SideWall x={6} kind="brick" a="#9a6a4a" b="#6a4a34" />
    <Chalkboard p={[0.2, 2.75, -3.92]} s={[3.4, 1.8]} lines={["CLOS SAINT-DENIS", "FIRST VINTAGE:", "1982"]} k={tf(t, 15.0, 17.2)} />
    {[[-3.6, -3.0], [-2.4, -3.0], [2.8, -3.0], [4.0, -3.0], [-3.0, -1.6], [3.4, -1.6]].map(([x, z], i) => <Barrel key={i} p={[x, 0, z]} rot={[0, i, 0]} />)}
    <Barrel p={[0.2, 0, -1.6]} />
    <Bottle p={[0.2, 1.2, -1.45]} s={1.4} year="1982" />
    <Glow p={[0.2, 1.65, -1.2]} r={0.8} color="rgba(255,220,120,1)" o={0.5 * k82} /><Sparkle p={[0.35, 1.9, -1.2]} k={k82 * (1 - tf(t, 18.0, 18.4))} s={0.4} t={t} />
    {[-3.5, 3.5].map((x) => <HangLamp key={x} p={[x, 4.6, -1.5]} color="#3a3a44" />)}
    <Dust t={t} n={14} area={[6, 3, 3]} color="rgba(255,230,180,.5)" />
  </>);
};

/* ============ S6 18.55 – 20.0  the bottles couldn't exist (red X over 1945) ============ */
const K6: Key[] = [{ t: 18.4, pos: [BTOP[0], 1.23, -3.2], look: [BTOP[0], 1.21, BTOP[2]], fov: 40 }, { t: 20.2, pos: [BTOP[0] + 0.05, 1.22, -3.45], look: [BTOP[0], 1.2, BTOP[2]], fov: 42 }];
const S6 = ({ t, f }: Ctx) => (<><Cam t={t} keys={K6} fovKick={[19.36]} /><Auction t={t} f={f} clockM={11} bidders={false} mark={1} cross={tf(t, 19.1, 19.7)} /></>);

/* ============ S7 20.0 – 23.6  he demands the lots be pulled; the auction house withdraws them ============ */
const crateX = (t: number) => lerp(TABLE[0], -6.8, tf(t, 22.5, 23.7));
const K7: Key[] = [{ t: 19.9, pos: [1.2, 3.0, 4.6], look: [0.6, 1.4, -3.8], fov: 62 }, { t: 23.8, pos: [0.4, 3.0, 4.2], look: [-0.6, 1.4, -4.0], fov: 62 }];
const S7 = ({ t, f }: Ctx) => {
  const lifted = t > 22.0, pz = -5.35, px = t < 21.9 ? lerp(3.2, TABLE[0], tf(t, 20.6, 21.9)) : crateX(t);
  const walking = (t > 20.6 && t < 21.9) || t > 22.5;
  return (<>
    <Cam t={t} keys={K7} fovKick={[20.2]} />
    <Auction t={t} f={f} clockM={12} bottles={!lifted} bidPose={(i) => ({ mood: "shock", lookX: i % 4 < 2 ? 0.6 : -0.6 })} auc={{ mood: t > 21.3 ? "worry" : "shock", arms: t > 21.8 ? "shrug" : "down", armK: tf(t, 21.8, 22.1) * (1 - tf(t, 22.8, 23.1)), sweat: 0.4 }} />
    {!lifted ? <Box p={[TABLE[0], 1.12, TABLE[2] - 0.3]} s={[0.01, 0.01, 0.01]} color="#000" line={0} /> : null}
    <Person p={P4} h={H} look={ponsot} f={f} pose={{ mood: "angry", arms: "point", armK: tf(t, 20.1, 20.4), flip: true, lookX: -0.7 }} />
    <Person p={[px, 0, pz]} h={H} look={porter} f={f} pose={{ walk: px * WK, speed: walking ? 0.8 : 0, flip: t > 22.0 || t < 21.9, mood: "deadpan", arms: lifted ? "box" : "down", armK: tf(t, 21.9, 22.2) }} />
    {lifted ? <FaceGroup p={[px, 0, pz]}><group position={[0, 0.62 * H, 0.15]}><Box p={[0, 0, 0]} s={[1.0, 0.35, 0.4]} color="#a87a4a" line={2} />{[-0.3, -0.1, 0.1, 0.3].map((x) => <Cyl key={x} p={[x, 0.25, 0]} rt={0.03} h={0.2} color="#1f3a22" line={1} />)}</group></FaceGroup> : null}
  </>);
};

/* ============ lounge: a celebrated collector ============ */
const RUDY: V3 = [0.0, 0, -2.6];
const Lounge: React.FC<{ t: number; f: number; cash?: number; sip?: number }> = ({ t, f, cash = 0, sip = 0 }) => (<>
  <ambientLight intensity={0.95} /><directionalLight position={[-4, 9, 7]} intensity={0.8} color="#ffe6c0" />
  <Floor kind="marble" a="#efe6d6" b="#d8cbb4" w={16} d={14} unit={1.6} />
  <WallDoor z={-5} W={16} kind="plain" a="#2a1a2a" b="#2a1a2a" />
  <Curtain p={[-4.6, 2.6, -4.9]} s={[2.4, 5.2]} color={DRAPE} /><Curtain p={[4.6, 2.6, -4.9]} s={[2.4, 5.2]} color={DRAPE} />
  {[-2, 0, 2].map((x, i) => <Frame key={i} p={[x, 3.2, -4.92]} s={[1.2, 0.9]} art={i} />)}
  <DisplayTable p={[0, 0, -1.6]} w={3.0} d={0.9} drape="#f4efe6" />
  {[-1.3, -0.75, 0.75, 1.3].map((x, i) => <WineGlass key={i} p={[x, 0.92, -1.4]} fill={0.6} s={1.5} />)}
  {[-1.05, 1.05].map((x) => <Bottle key={x} p={[x, 0.92, -1.75]} s={1.1} />)}
  {cash > 0 ? Array.from({ length: Math.ceil(cash * 8) }, (_, i) => <CashBrick key={i} p={[0.75 - (i % 2) * 0.3, 0.95 + Math.floor(i / 2) * 0.11, -1.8]} s={0.9} />) : null}
  <SpotCone p={[RUDY[0], 5.8, RUDY[2]]} h={5.8} r={1.4} o={0.16} />
  {[-1.9, 1.9].map((x, i) => <Person key={i} p={[x, 0, -2.6]} h={H * (0.98 + i * 0.03)} look={bidder(i + 2)} f={f + i * 9} pose={{ mood: "grin", flip: x > 0, lookX: x < 0 ? 0.6 : -0.6, armR: [0.2, 0.55 + 0.02 * Math.sin(t * 3 + i)], armRK: 1 }} />)}
  {[-1.9, 1.9].map((x, i) => <FaceGroup key={"g" + i} p={[x, 0, -2.6]}><WineGlass p={[...hand(H, [0.2, 0.55], 0, x > 0).slice(0, 2), 0.1].map((v, j) => j === 1 ? (v as number) - 0.12 + sip * 0.2 : v) as V3} fill={0.6} s={1.4} /></FaceGroup>)}
  <Dust t={t} n={10} area={[6, 3, 3]} color="rgba(255,230,180,.5)" />
</>);

/* ============ S8 23.6 – 26.85  the trail led to Rudy Kurniawan, a celebrated collector ============ */
const K8: Key[] = [{ t: 23.5, pos: [0.6, 1.9, 3.6], look: [0.0, 1.8, -2.6], fov: 56 }, { t: 27.0, pos: [0.3, 1.9, 2.4], look: [0.0, 1.8, -2.6], fov: 52 }];
const S8 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K8} fovKick={[24.65]} />
  <Lounge t={t} f={f} />
  <Person p={RUDY} h={H} look={rudy} f={f} pose={{ mood: "grin", armR: [0.18, lerp(0.5, 0.78, tf(t, 26.0, 26.5))], armRK: 1 }} />
  <FaceGroup p={RUDY}><WineGlass p={[...hand(H, [0.18, lerp(0.5, 0.78, tf(t, 26.0, 26.5))]).slice(0, 2), 0.1].map((v, j) => j === 1 ? (v as number) - 0.12 : v) as V3} fill={0.6} s={1.4} /></FaceGroup>
  <Sparkle p={[0.5, 2.6, -2.4]} k={tf(t, 26.2, 26.5) * (1 - tf(t, 26.6, 26.85))} s={0.5} t={t} />
</>);

/* ============ S9 26.85 – 29.7  for years, in his home in Arcadia, California ============ */
const K9: Key[] = [{ t: 26.7, pos: [0.6, 3.4, 13.0], look: [1.2, 2.4, -2], fov: 58 }, { t: 29.9, pos: [1.0, 3.0, 11.0], look: [1.4, 2.3, -2], fov: 56 }];
const S9 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K9} />
  <ambientLight intensity={1.15} /><directionalLight position={[5, 10, 6]} intensity={1.0} color="#fff2d0" />
  <Box p={[0, 5, -20]} s={[80, 30, 0.2]} color="#8ad0ff" line={0} />
  <Box p={[0, -0.05, 0]} s={[40, 0.1, 40]} color="#6ab84a" line={0} /><Box p={[0, 0.0, 3.2]} s={[40, 0.04, 2.4]} color="#9a9aa4" line={0} /><Box p={[0, 0.01, 0.6]} s={[1.4, 0.04, 3]} color="#d8d0c0" line={0} />
  <House p={[0, 0, -3]} />
  <Palm p={[-5.2, 0, -1.5]} /><Palm p={[5.0, 0, -2.0]} h={5.2} /><Palm p={[9, 0, -6]} h={5.8} />
  <Plant p={[-1.6, 0, -0.7]} s={0.8} /><Plant p={[1.6, 0, -0.7]} s={0.8} />
  <group position={[3.4, 0, 1.6]}><Cyl p={[0, 1.0, 0]} rt={0.06} h={2.0} color="#6a6a74" line={2} /><Sign p={[0, 2.3, 0.05]} s={[2.0, 0.8]} text={"ARCADIA\nCALIFORNIA"} bg="#11804a" fg="#ffffff" size={60} frame="#f2f2f2" /></group>
  <Sparkle p={[4.0, 4.0, -1.2]} k={0.6} s={0.9} t={t} />
</>);

/* ============ lab (garage kitchen) ============ */
const RT: V3 = [0, 0, -2.0], RP: V3 = [0, 0, -2.95]; // table, Rudy behind it
const LAB_B = [-1.05, -0.75, -0.45, 0.45, 0.75];
const Lab: React.FC<{ t: number; corked?: number; labels?: number; printOut?: number; dec?: number }> = ({ t, corked = 0, labels = 0, printOut = 0, dec = 0.3 }) => (<>
  <ambientLight intensity={0.95} /><directionalLight position={[-3, 8, 6]} intensity={0.8} color="#fff0d8" />
  <Floor kind="tile" a="#d8d0c0" b="#b8b0a0" w={14} d={12} unit={0.9} />
  <WallDoor z={-4.2} W={14} kind="plain" a="#e8e0cc" b="#e8e0cc" base="#8a8a94" />
  <SideWall x={-6} kind="plain" a="#d8d0bc" b="#d8d0bc" /><SideWall x={6} kind="plain" a="#d8d0bc" b="#d8d0bc" />
  <Box p={[-3.6, 2.4, -4.1]} s={[2.6, 0.08, 0.5]} color="#8a6a40" line={2} />
  {[-4.5, -4.1, -3.7, -3.3, -2.9].map((x, i) => <Bottle key={i} p={[x, 2.44, -4.0]} s={1.1} noLabel cork={false} glass="#2a3a2a" />)}
  <Box p={[3.6, 2.4, -4.1]} s={[2.6, 0.08, 0.5]} color="#8a6a40" line={2} />
  {[2.7, 3.15, 3.6, 4.05, 4.5].map((x, i) => <Jug key={i} p={[x, 2.44, -4.0]} s={1.2} />)}
  <HangLamp p={[0, 5.0, -2.0]} color="#3a3a44" />
  <WorkTable p={RT} />
  {LAB_B.map((x, i) => <Bottle key={i} p={[x, 0.9, RT[2] + 0.3]} s={1.0} noLabel={labels <= i} cork={corked > i} glass="#2a3a2a" />)}
  <Printer p={[0.95, 0.9, RT[2] - 0.1]} out={printOut} />
  <Cyl p={[0, 1.06, RT[2] - 0.35]} rt={0.18} rb={0.22} h={0.32} color="#d8eef8" line={2} /><Cyl p={[0, 0.9 + 0.32 * dec / 2, RT[2] - 0.35]} rt={0.19} h={0.32 * dec} color="#8a1020" line={0} />
  <Dust t={t} n={8} area={[5, 3, 3]} color="rgba(255,240,210,.5)" />
</>);
const RudyLab: React.FC<{ f: number; pose: object }> = ({ f, pose }) => <Person p={RP} h={H} look={rudy} f={f} pose={{ mood: "smile", lookX: 0.2, ...pose }} />;
const stream = (a: V3, b: V3) => <Cyl p={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} rt={0.012} h={Math.max(0.01, a[1] - b[1])} color="#8a1020" line={0} />;

/* ============ S10 29.7 – 31.15  he blended cheap wines ============ */
const K10: Key[] = [{ t: 29.5, pos: [0.4, 2.6, 2.6], look: [0.0, 1.4, -2.4], fov: 52 }, { t: 31.3, pos: [0.3, 2.5, 2.0], look: [0.0, 1.4, -2.4], fov: 50 }];
const S10 = ({ t, f }: Ctx) => {
  const tilt = tf(t, 29.8, 30.1), jp = hand(H, [-0.3, 0.6]), pour = t > 30.1;
  return (<>
    <Cam t={t} keys={K10} />
    <Lab t={t} dec={lerp(0.3, 0.8, tf(t, 30.1, 31.1))} />
    <RudyLab f={f} pose={{ armL: [-0.3, 0.6], armLK: 1, armR: [0.3, 0.6], armRK: 1, mood: "grin" }} />
    <FaceGroup p={RP}><Jug p={[jp[0], jp[1] - 0.2, 0.15]} rot={[0, 0, -tilt * 1.4]} s={1.3} /><Jug p={[-jp[0], jp[1] - 0.2, 0.15]} rot={[0, 0, tilt * 1.4]} s={1.3} /></FaceGroup>
    {pour ? <>{stream([-0.14, 1.36, -2.4], [-0.1, 1.22, -2.4])}{stream([0.14, 1.36, -2.4], [0.1, 1.22, -2.4])}</> : null}
  </>);
};

/* ============ S11 31.15 – 34.0  poured them into empty bottles of legendary vintages ============ */
const K11: Key[] = [{ t: 31.0, pos: [-0.4, 2.4, 1.8], look: [-0.3, 1.3, -2.2], fov: 50 }, { t: 34.2, pos: [0.0, 2.4, 1.6], look: [0.0, 1.3, -2.2], fov: 50 }];
const S11 = ({ t, f }: Ctx) => {
  const k = clamp((t - 31.4) / 2.4), bi = Math.min(4, Math.floor(k * 5)), bx = LAB_B[bi];
  const top: V3 = [bx, 0.9 + 0.62 + 0.12, RT[2] + 0.3];
  return (<>
    <Cam t={t} keys={K11} />
    <Lab t={t} dec={0.8 - k * 0.6} />
    <Funnel p={top} />
    <RudyLab f={f} pose={{ armR: [(bx - RP[0]) / H + 0.05, 0.56], armRK: tf(t, 31.2, 31.5), mood: "grin" }} />
    <FaceGroup p={RP}><Jug p={[bx + 0.12, top[1] + 0.12, 0.2]} rot={[0, 0, 1.2]} s={1.1} /></FaceGroup>
    {t > 31.5 ? stream([bx + 0.02, top[1] + 0.13, top[2]], [bx, top[1] + 0.02, top[2]]) : null}
  </>);
};

/* ============ S12 34.0 – 37.05  corked them, glued on labels he printed himself ============ */
const K12: Key[] = [{ t: 33.9, pos: [0.3, 2.4, 1.9], look: [0.0, 1.3, -2.2], fov: 50 }, { t: 37.2, pos: [0.4, 2.4, 1.6], look: [0.2, 1.3, -2.2], fov: 50 }];
const S12 = ({ t, f }: Ctx) => {
  const corked = clamp((t - 34.0) / 0.8) * 5, out = tf(t, 35.0, 35.9), labels = t < 35.95 ? 0 : clamp((t - 35.95) / 1.0) * 5;
  const target = t < 34.9 ? LAB_B[Math.min(4, Math.floor(corked))] : t < 35.95 ? 0.95 : LAB_B[Math.min(4, Math.floor(labels))];
  return (<>
    <Cam t={t} keys={K12} fovKick={[34.1, 35.5, 36.1]} />
    <Lab t={t} corked={corked} labels={labels} printOut={t < 35.95 ? out : 0} dec={0.2} />
    <RudyLab f={f} pose={{ armR: [(target - RP[0]) / H, 0.5], armRK: 1, mood: t > 35.9 ? "grin" : "smile" }} />
  </>);
};

/* ============ S13 37.05 – 39.45  sold at auction and in private deals ============ */
const K13: Key[] = [{ t: 36.9, pos: [-0.4, 3.0, 4.6], look: [-1.0, 1.4, -3.8], fov: 56 }, { t: 39.6, pos: [-0.6, 2.8, 3.6], look: [-1.4, 1.6, -4.0], fov: 52 }];
const S13 = ({ t, f }: Ctx) => {
  const bang = t > 38.0 && t < 38.4 ? Math.sin((t - 38.0) / 0.4 * Math.PI) : 0;
  return (<>
    <Cam t={t} keys={K13} fovKick={[38.15]} />
    <Auction t={t} f={f} clockM={30} bidPose={(i) => i % 3 === 0 ? { armR: [0.15, 0.62], armRK: tf(t, 37.2 + i * 0.05, 37.5 + i * 0.05), mood: "grin" } : {}} auc={{ mood: "grin", armR: [0.25, lerp(0.75, 0.62, bang)], armRK: 1 }} />
    <FaceGroup p={[ROST[0], 0, AUCZ]}><Gavel p={[...hand(H, [0.25, lerp(0.75, 0.62, bang)]).slice(0, 2), 0.1] as V3} rot={[0, 0, -0.4 - bang * 0.6]} s={1.2} /></FaceGroup>
    {SEATS.map(([x, z], i) => i % 3 === 0 ? <FaceGroup key={i} p={[x, 0, z]}><Paddle p={[...hand(H, [0.15, 0.62]).slice(0, 2), 0.1] as V3} n={String(100 + i * 17)} /></FaceGroup> : null)}
    <Sparkle p={[ROST[0] + 0.4, 2.3, AUCZ + 0.5]} k={tf(t, 38.05, 38.2) * (1 - tf(t, 38.4, 38.7))} s={0.5} t={t} />
  </>);
};

/* ============ S14 39.45 – 42.4  wealthy collectors paid millions without noticing ============ */
const K14: Key[] = [{ t: 39.3, pos: [0.0, 2.2, 3.6], look: [0.0, 1.6, -2.2], fov: 54 }, { t: 42.6, pos: [0.4, 2.1, 2.6], look: [0.2, 1.6, -2.2], fov: 50 }];
const S14 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K14} fovKick={[40.86]} />
  <Lounge t={t} f={f} cash={tf(t, 40.5, 41.6)} sip={tf(t, 41.4, 41.9) * (1 - tf(t, 42.1, 42.4))} />
  <Person p={RUDY} h={H} look={rudy} f={f} pose={{ mood: "grin", arms: "chest", armK: 0.4 }} />
</>);

/* ============ S15 42.4 – 46.1  one fake gave him away: a vintage that had never been made ============ */
const K15: Key[] = [{ t: 42.3, pos: [BTOP[0] - 0.4, 1.5, -2.6], look: [BTOP[0], 1.2, BTOP[2]], fov: 46 }, { t: 44.0, pos: [BTOP[0], 1.24, -3.2], look: [BTOP[0], 1.21, BTOP[2]], fov: 40 }, { t: 46.3, pos: [BTOP[0], 1.22, -3.45], look: [BTOP[0], 1.21, BTOP[2]], fov: 38 }];
const S15 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K15} fovKick={[44.2]} />
  <Auction t={t} f={f} clockM={11} bidders={false} mark={tf(t, 44.2, 44.9)} />
  <Glow p={[BTOP[0], 1.2, BTOP[2] + 0.3]} r={0.6} color="rgba(255,60,60,1)" o={0.25 * tf(t, 44.9, 45.3)} />
</>);

/* ============ S16 46.1 – end  in 2014 a judge sentenced him to ten years in prison ============ */
const RD: V3 = [0.6, 0, -1.4];
const K16: Key[] = [{ t: 46.0, pos: [0.0, 2.6, 4.4], look: [-0.4, 2.2, -3.4], fov: 56 }, { t: 49.2, pos: [0.3, 2.3, 2.6], look: [0.2, 1.9, -2.4], fov: 52 }, { t: 50.8, pos: [0.5, 2.2, 1.8], look: [0.5, 1.7, -1.6], fov: 50 }];
const S16 = ({ t, f }: Ctx) => {
  const bang = t > 48.0 && t < 48.4 ? Math.sin((t - 48.0) / 0.4 * Math.PI) : 0, jp = [0.25, lerp(0.95, 0.82, bang)] as [number, number];
  return (<>
    <Cam t={t} keys={K16} fovKick={[48.15, 49.6]} impacts={[[49.85, 0.03]]} />
    <ambientLight intensity={0.95} /><directionalLight position={[-4, 9, 7]} intensity={0.85} color="#fff0d8" />
    <Floor kind="plank" a="#8a5a34" b="#7a4a28" w={16} d={14} unit={1.2} />
    <WallDoor z={-5} W={16} kind="wood" a="#6a4a2e" b="#5e4028" base="#2a1810" />
    <SideWall x={-7} kind="wood" a="#6a4a2e" b="#5e4028" /><SideWall x={7} kind="wood" a="#6a4a2e" b="#5e4028" />
    <Calendar p={[1.7, 3.1, -4.92]} month="YEAR" day="2014" s={0.95} />
    <Box p={[-0.6, 4.2, -4.95]} s={[2.4, 0.1, 0.05]} color={GOLD} line={1} />
    <JudgeBench p={[-0.6, 0, -3.4]} />
    <Person p={[-0.6, 0.55, -4.35]} h={H} look={judge} f={f} shadow={false} pose={{ mood: t > 48.1 ? "angry" : "deadpan", armR: jp, armRK: 1 }} />
    <FaceGroup p={[-0.6, 0.55, -4.35]}><Gavel p={[...hand(H, jp).slice(0, 2), 0.1] as V3} rot={[0, 0, -0.4 - bang * 0.6]} s={1.2} /></FaceGroup>
    <Box p={[-0.6, 0.27, -4.35]} s={[1.6, 0.55, 0.8]} color="#4a2414" line={2} />
    {[-4.6, 3.8].map((x, i) => <Plant key={i} p={[x, 0, -4.4]} s={1.0} />)}
    <Person p={RD} h={H} look={rudy} f={f} pose={{ mood: t > 48.5 ? "shock" : "worry", sweat: 0.5, nerv: t > 48.5 ? 0.6 : 0.2, hunch: 0.3 }} />
    <Bars p={[RD[0], 0, RD[2] + 0.55]} w={1.8} h={3.0} k={tf(t, 49.45, 49.85)} />
    <Sparkle p={[-0.2, 2.6, -4.0]} k={tf(t, 48.05, 48.2) * (1 - tf(t, 48.4, 48.7))} s={0.5} t={t} />
  </>);
};

export const KW_FRAMES = 1520;
const CUTS = [0, 2.65, 5.85, 11.85, 14.55, 18.55, 20.0, 23.6, 26.85, 29.7, 31.15, 34.0, 37.05, 39.45, 42.4, 46.1, KW_FRAMES / 30];
const TINT = ["rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(255,200,130,.06)", "rgba(255,150,90,.07)", "rgba(160,110,60,.12)", "rgba(200,40,40,.07)", "rgba(255,170,90,.06)", "rgba(255,210,150,.06)", "rgba(255,230,160,.05)", "rgba(120,180,200,.05)", "rgba(120,180,200,.05)", "rgba(120,180,200,.05)", "rgba(255,190,110,.05)", "rgba(255,210,150,.06)", "rgba(200,40,40,.07)", "rgba(80,90,140,.08)"];
export const FakeWine: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16];
  const tr = ["ghost", "whip", "zoom", "flash", "ghost", "flash", "whip", "zoom", "whip", "ghost", "zoom", "whip", "ghost", "zoom", "flash", "whip"] as const;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={i === 8 ? "#8ad0ff" : "#2a1418"} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
void Shaft;
