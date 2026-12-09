// "The MIT Blackjack Team" — 9:16 720x1280 30fps, 10 scenes, timed on Arghya's voiceover (words.json).
// S1 casino floor: the loud "drunk" stumbles past slot machines, drink in hand, LAS VEGAS.  S2 blackjack table: he aims for it; the quiet player touches his ear.
// S3 table close-up: SIGNAL; tens and aces fly out of the shoe; the HOUSE/PLAYER balance flips.  S4 the drunk is the BIG PLAYER: slams chip towers down, hand after hand.
// S5 the spotter: an hour on the clock, a lone minimum chip, running count bubbles.  S6 deck turns cold (frost); the spotter folds his arms; the big player wanders off.
// S7 MIT classroom: MIT BLACKJACK TEAM drops; chalkboard card-counting values; OPERATION.  S8 dorm: SPOTTERS / SIGNALS tags, cash pooled into a briefcase, MILLIONS.
// S9 security room: guard scans the CCTV wall for a LONE GENIUS; nobody looks like a counter.  S10 one tiny edge vs a team: chips pooled into a glowing FORTUNE.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Clock, Sign, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Plant, Shelf, Lamp, Chair, Rug, Frame, WindowCity, Dust, Monitor } from "../style/props";
import { Cam, Key, FaceGroup, hand, HangLamp, ChipStack, Card, Bin, SpotCone, Curtain, Building, Mug } from "../style/extra";
import { CashBrick } from "../style/money";
import { BJTable, StandCard, Cocktail, Slot, CountBubble, OddsScale, CctvWall, Chalkboard, Briefcase, Ping } from "../style/blackjack";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin), pop = (t: number, a: number) => seg(t, a, a + 0.3, Easing.out(Easing.back(2.2)));
const W = 3.4; // walk phase per unit distance
const big: Look = { skin: "#f3ddc6", body: "#c8202e", outfit: "shirt", shirt: "#ffe14a", hair: "swept", hairColor: "#3a2416", shoe: INK }; // loud Hawaiian-ish "drunk"
const spot: Look = { skin: "#f3ddc6", body: "#3a4a6a", outfit: "blazer", shirt: "#e8eef8", hair: "short", hairColor: "#1a1010", glasses: true, shoe: INK }; // quiet spotter
const dealer: Look = { skin: "#fbe6d4", body: "#1a1a22", outfit: "suit", tie: "#c8202e", shirt: "#ffffff", hair: "bob", hairColor: "#2a1a10", shoe: INK };
const guard: Look = { skin: "#f3ddc6", body: "#1a2a4a", outfit: "suit", tie: "#0a1020", shirt: "#dfe8f6", hair: "short", hairColor: "#2a1a10", hat: "#1a2a4a", badge: "#ffc23a", shoe: INK };
const stu: Look[] = [
  spot,
  { skin: "#fbe6d4", body: "#e07a20", outfit: "shirt", shirt: "#fff6e0", hair: "bob", hairColor: "#5a3418", shoe: INK },
  { skin: "#e8c8a8", body: "#2a8a5a", outfit: "shirt", shirt: "#f4efe6", hair: "short", hairColor: "#1a1010", glasses: true, shoe: INK },
  big,
];
const drunkTilt = (t: number) => Math.sin(t * 3.1) * 0.12 + Math.sin(t * 5.3) * 0.04;

/* casino hall shared by S1 / S2 / S4 / S6 */
const Hall: React.FC<{ t: number; cold?: number }> = ({ t, cold = 0 }) => (<>
  <Floor kind="carpet" a={cold > 0 ? "#3a3a6a" : "#7a1a2a"} b={cold > 0 ? "#343460" : "#6e1626"} unit={0.9} />
  <Box p={[0, 4.5, -7]} s={[30, 9, 0.2]} color="#2a1430" line={0} />
  {[-7.5, -6, -4.5, 4.5, 6, 7.5].map((x, i) => <Slot key={x} p={[x, 0, -6.2]} t={t} seed={i} color={i % 2 ? "#c8202e" : "#2f6bff"} />)}
  {[-4, 0, 4].map((x) => <HangLamp key={x} p={[x, 6.2, -1.5]} color="#c8a040" />)}
  {[-6, -2, 2, 6].map((x) => <Cyl key={x} p={[x, 4.5, -6.6]} rt={0.35} h={9} color="#c8a040" line={2} />)}
  <Plant p={[-8.5, 0, -4.5]} /><Plant p={[8.5, 0, -4.5]} />
</>);

/* =================== S1 0 – 4.25  the loud "drunk" stumbles across a Las Vegas casino floor =================== */
const K1: Key[] = [
  { t: 0, pos: [-3.4, 3.0, 8.2], look: [-3.4, 2.2, -1], fov: 54 },
  { t: 2.4, pos: [-0.8, 3.8, 8.6], look: [-0.6, 3.0, -2], fov: 56 },
  { t: 4.4, pos: [1.8, 3.0, 7.6], look: [1.6, 1.9, -1], fov: 50 },
];
const S1 = ({ t, f }: Ctx) => {
  const h = 2.7, wk = seg(t, 0, 4.4, Easing.linear), x = lerp(-4.2, 2.0, wk), z = 0.8 + Math.sin(t * 2.2) * 0.35, P: V3 = [x, 0, z];
  const R: [number, number] = [0.3, 0.62 + Math.sin(t * 6) * 0.03], lv = pop(t, 2.49), ld = pop(t, 0.52);
  return (<>
    <Cam t={t} keys={K1} fovKick={[1.06]} />
    <Lights warm="#ffe0b0" />
    <Hall t={t} />
    {/* a gaming table in the background + a few gamblers */}
    <BJTable p={[-4.5, 0, -3.4]} s={0.8} />
    <Person p={[-5.4, 0, -1.0]} h={2.5} look={stu[1]} f={f} pose={{ mood: "smile", lookX: 0.2 }} />
    <Person p={[5.0, 0, -4.95]} h={2.5} look={stu[2]} f={f} pose={{ mood: "deadpan", lookX: -0.4, arms: "point", armK: 0.4 }} />
    <BJTable p={[4.6, 0, -2.6]} s={0.8} rotY={-0.3} />
    {lv > 0 ? <group scale={lv} position={[0, 6.0, -6.6]}><Sign p={[0, 0, 0]} s={[4.6, 1.0]} text="LAS VEGAS" bg="#1a0a2a" fg="#ff3aa8" size={110} frame="#ffc23a" /><Glow p={[0, 0, 0.3]} r={3} color="rgba(255,60,170,1)" o={0.35} /></group> : null}
    {ld > 0 && t < 2.4 ? <group scale={ld} position={[x - 0.6, 4.0, z]}><Sign p={[0, 0, 0]} s={[1.8, 0.6]} text="HIC!" bg="#ffe14a" fg="#1a1a22" size={70} frame={INK} face /></group> : null}
    <Person p={P} h={h} look={big} f={f} pose={{ mood: t < 2.4 ? "laugh" : "grin", walk: x * W, speed: 0.75, tilt: drunkTilt(t), armR: R, armRK: 1, armL: [-0.3, 0.55 + Math.sin(t * 4) * 0.08], lookX: 0.5 }} />
    <FaceGroup p={P}><Cocktail p={hand(h, R, 0, false, 0.1)} s={0.9} slosh={Math.sin(t * 6)} /></FaceGroup>
    <Dust t={t} area={[10, 5, 4]} color="rgba(255,220,160,.8)" />
  </>);
};

/* =================== S2 4.25 – 9.25  aiming for the table where a quiet player touches his ear =================== */
const K2: Key[] = [
  { t: 4.0, pos: [-3.5, 4.6, 10], look: [-0.5, 1.6, -1], fov: 54 },
  { t: 6.6, pos: [0.4, 3.4, 7.6], look: [0.6, 1.8, -1], fov: 52 },
  { t: 8.2, pos: [2.4, 3.6, 9.8], look: [1.2, 2.0, 1.4], fov: 44 },
  { t: 9.4, pos: [2.4, 3.6, 9.4], look: [1.3, 2.1, 1.6], fov: 42 },
];
const S2 = ({ t, f }: Ctx) => {
  const h = 2.7, wk = seg(t, 4.25, 8.2, Easing.linear), A: V3 = [-5.5, 0, 2.6], B: V3 = [-2.0, 0, 1.6];
  const P: V3 = [lerp(A[0], B[0], wk), 0, lerp(A[2], B[2], wk)], moving = wk > 0 && wk < 1, dist = Math.hypot(B[0] - A[0], B[2] - A[2]) * wk;
  const R: [number, number] = [0.3, 0.62], ear = seg(t, 8.3, 8.6, io) * (1 - seg(t, 9.0, 9.2, io)), SP: V3 = [1.4, 0, 2.5];
  const aim = seg(t, 5.33, 5.9, Easing.out(Easing.cubic));
  return (<>
    <Cam t={t} keys={K2} fovKick={[8.79]} />
    <Lights warm="#ffe0b0" />
    <Hall t={t} />
    <BJTable p={[0.6, 0, -0.2]} />
    <Person p={[0.6, 0, -2.95]} h={2.6} look={dealer} f={f} pose={{ mood: "deadpan", arms: "hold", armK: 0.5, lookX: 0.2 }} />
    <Person p={SP} h={2.6} look={spot} f={f} pose={{ mood: "deadpan", lookX: -0.5, armR: [lerp(0.2, 0.2, ear), lerp(0.42, 0.75, ear)], armRK: ear, armL: [-0.2, 0.42], armLK: 0.6 }} />
    <Ping p={[SP[0] + 0.52, 1.95, SP[2] + 0.35]} k={seg(t, 8.55, 9.2)} />
    <ChipStack p={[1.4, 1.12, 0.9]} n={1} color="#e5233a" r={0.14} /><Card p={[1.2, 1.12, 0.6]} label="7" s={0.22} /><Card p={[1.5, 1.12, 0.6]} label="4" red s={0.22} />
    <Person p={[-0.6, 0, 2.4]} h={2.5} look={stu[1]} f={f} pose={{ mood: "smile", lookX: 0.3 }} />
    {aim > 0 && t < 8.0 ? <group position={[lerp(P[0], 0.4, aim * 0.6), 0.25, 2.4]}>{[0, 1, 2].map((i) => <Box key={i} p={[i * 0.6, 0, 0]} s={[0.36, 0.04, 0.16]} color="#ffe14a" line={1} rot={[0, 0, 0]} />)}</group> : null}
    <Person p={P} h={h} look={big} f={f} pose={{ mood: "laugh", walk: moving ? dist * W : undefined, speed: moving ? 0.75 : 0, tilt: drunkTilt(t), armR: R, armRK: 1, armL: [-0.3, 0.6], lookX: 0.6 }} />
    <FaceGroup p={P}><Cocktail p={hand(h, R, 0, false, 0.1)} s={0.9} slosh={Math.sin(t * 6)} /></FaceGroup>
    <Dust t={t} area={[10, 5, 4]} color="rgba(255,220,160,.8)" />
  </>);
};

/* =================== S3 9.25 – 14.55  the signal: deck rich with tens and aces, odds flip =================== */
const K3: Key[] = [
  { t: 9.0, pos: [0, 4.6, 6.2], look: [0, 2.2, -1], fov: 52 },
  { t: 11.6, pos: [-0.6, 4.4, 6.6], look: [-0.2, 2.8, -1.4], fov: 54 },
  { t: 13.2, pos: [1.2, 4.2, 7.4], look: [1.6, 3.0, -2], fov: 52 },
  { t: 14.7, pos: [1.6, 4.0, 7.0], look: [2.0, 3.0, -2], fov: 48 },
];
const CARDS = [["10", 0], ["A", 1], ["K", 0], ["A", 0], ["10", 1], ["Q", 1], ["A", 1], ["J", 0]] as const;
const S3 = ({ t, f }: Ctx) => {
  const sig = pop(t, 10.07), tip = lerp(-1, 1, seg(t, 13.9, 14.4, Easing.out(Easing.back(1.6)))), od = pop(t, 13.02);
  const shoe: V3 = [1.6, 1.35, -1.4];
  return (<>
    <Cam t={t} keys={K3} fovKick={[10.07, 14.0]} />
    <ambientLight intensity={1.3} /><directionalLight position={[3, 8, 5]} intensity={1.2} color="#ffe0b0" />
    <Floor kind="carpet" a="#7a1a2a" b="#6e1626" unit={0.9} />
    <Box p={[0, 4.5, -6]} s={[30, 9, 0.2]} color="#2a1430" line={0} />
    <Curtain p={[-4.5, 3.5, -5.8]} s={[3, 7]} /><Curtain p={[6.5, 3.5, -5.8]} s={[3, 7]} />
    <BJTable p={[0, 0, 0]} />
    <HangLamp p={[0, 6.0, 0]} color="#1d7a4a" />
    <Person p={[0, 0, -2.75]} h={2.6} look={dealer} f={f} pose={{ mood: "deadpan", arms: "hold", armK: 0.4, lookX: 0.2 }} />
    <Person p={[-2.3, 0, 1.75]} h={2.6} look={spot} f={f} shadow pose={{ mood: t < 10.6 ? "deadpan" : "smile", lookX: 0.6, arms: "chest", armK: 0.5 }} />
    {sig > 0 ? <group scale={sig} position={[-1.0, 3.9, 1.8]}><Sign p={[0, 0, 0]} s={[1.9, 0.6]} text="SIGNAL" bg="#ffe14a" fg="#1a1a22" size={70} frame={INK} face /></group> : null}
    {CARDS.map(([lb, red], i) => { const a = 10.75 + i * 0.2, k = seg(t, a, a + 0.5, Easing.out(Easing.cubic)); if (k <= 0) return null;
      const tx = -2.6 + i * 0.72, ty = 3.4 + (i % 2) * 0.5; const p: V3 = [lerp(shoe[0], tx, k), lerp(shoe[1], ty, k) + Math.sin(k * Math.PI) * 0.6, lerp(shoe[2], -1.6, k)];
      return <StandCard key={i} p={p} rot={[0, 0, (1 - k) * 3 + (i - 3.5) * 0.06]} label={lb} red={!!red} s={0.9} />; })}
    {pop(t, 11.56) > 0 ? <group scale={pop(t, 11.56)} position={[0.9, 5.3, -1.6]}><Sign p={[0, 0, 0]} s={[2.6, 0.6]} text="TENS + ACES" bg="#1d7a4a" fg="#ffffff" size={60} frame={INK} /></group> : null}
    {od > 0 ? <group scale={od} position={[3.2, 0, -3.2]}><OddsScale p={[0, 0, 0]} tip={tip} s={0.9} /></group> : null}
    {t > 14.1 ? <Glow p={[4.6, 1.6, -3.0]} r={1.4} color="rgba(47,212,106,1)" o={0.5 * seg(t, 14.1, 14.4)} /> : null}
    <Dust t={t} area={[8, 5, 3]} color="rgba(255,220,160,.8)" />
  </>);
};

/* =================== S4 14.55 – 18.75  the drunk is the big player: thousands on every hand =================== */
const K4: Key[] = [
  { t: 14.3, pos: [-1.2, 2.0, 8.6], look: [-1.2, 2.6, 0], fov: 56 },
  { t: 16.4, pos: [-0.8, 2.4, 8.0], look: [-0.6, 2.2, 0], fov: 52 },
  { t: 17.8, pos: [0.2, 4.6, 6.4], look: [0, 1.4, 0], fov: 52 },
  { t: 18.9, pos: [0.4, 5.0, 6.0], look: [0, 1.3, 0], fov: 50 },
];
const S4 = ({ t, f }: Ctx) => {
  const h = 2.7, P: V3 = [-1.6, 0, 2.3], throwK = seg(t, 16.6, 16.95, Easing.in(Easing.quad)), bp = seg(t, 15.37, 15.8, Easing.bounce);
  const R: [number, number] = t < 16.6 ? [lerp(0.2, 0.32, seg(t, 16.2, 16.6, io)), lerp(0.5, 0.82, seg(t, 16.2, 16.6, io))] : [lerp(0.32, 0.38, throwK), lerp(0.82, 0.44, throwK)];
  const hands = [16.95, 17.74, 18.12], landed = (i: number) => seg(t, hands[i], hands[i] + 0.2, Easing.out(Easing.back(2)));
  return (<>
    <Cam t={t} keys={K4} impacts={[[16.95, 0.03]]} fovKick={[16.95]} />
    <Lights warm="#ffe0b0" />
    <Hall t={t} />
    <BJTable p={[0.6, 0, -0.2]} />
    <Person p={[0.6, 0, -2.95]} h={2.6} look={dealer} f={f} pose={{ mood: t < 17 ? "deadpan" : "shock", arms: "hold", armK: 0.5, lookX: -0.2, sweat: t > 17.5 ? 0.5 : 0 }} />
    <Person p={[1.7, 0, 2.5]} h={2.6} look={spot} f={f} pose={{ mood: "deadpan", lookX: -0.7, arms: "chest", armK: 0.3 }} />
    <ChipStack p={[1.6, 1.12, 0.9]} n={1} color="#e5233a" r={0.14} />
    <Person p={P} h={h} look={big} f={f} pose={{ mood: t < 16.8 ? "grin" : "laugh", tilt: drunkTilt(t) * 0.5, armR: R, armRK: 1, armL: [-0.26, 0.5], lookX: 0.6 }} />
    {t < 16.95 ? <FaceGroup p={P}><ChipStack p={hand(h, R, 0, false, 0.15)} n={6} color="#111" r={0.14} /></FaceGroup> : null}
    {[0, 1, 2].map((i) => landed(i) > 0 ? <group key={i} position={[-0.6 + i * 0.5, 1.12, 0.9 - i * 0.1]} scale={[1, landed(i), 1]}><ChipStack p={[0, 0, 0]} n={6 + i * 3} color={["#111", "#7c4dff", "#ffc23a"][i]} r={0.15} /></group> : null)}
    {[0, 1, 2].map((i) => t > hands[i] + 0.1 ? <group key={"c" + i}><Card p={[-0.75 + i * 0.5, 1.13, 0.4]} label={["A", "10", "K"][i]} red={i === 1} s={0.24} rotY={0.1} /><Card p={[-0.55 + i * 0.5, 1.14, 0.45]} label={["K", "A", "A"][i]} s={0.24} rotY={-0.1} /></group> : null)}
    {bp > 0 ? <group position={[-0.3, lerp(7, 4.0, bp), P[2]]}><Sign p={[0, 0, 0]} s={[2.2, 0.6]} text="BIG PLAYER" bg="#e0182d" fg="#ffffff" size={70} frame={INK} face /></group> : null}
    {pop(t, 17.17) > 0 ? <group scale={pop(t, 17.17)} position={[2.6, 4.6, -1.0]}><Sign p={[0, 0, 0]} s={[2.2, 0.7]} text="$5,000" bg="#ffc23a" fg="#1a1a22" size={78} frame={INK} face /></group> : null}
    {t > 16.95 ? <Glow p={[0, 1.4, 0.8]} r={1.6} color="rgba(255,200,80,1)" o={0.35 * (1 - seg(t, 16.95, 17.5))} /> : null}
  </>);
};

/* =================== S5 18.75 – 24.8  the spotter: an hour at the table minimum, silently counting =================== */
const K5: Key[] = [
  { t: 18.5, pos: [3.4, 3.4, 7.8], look: [1.4, 2.0, 0.6], fov: 52 },
  { t: 21.0, pos: [0.6, 3.8, 9.2], look: [-0.6, 2.8, -1], fov: 54 },
  { t: 22.6, pos: [0.6, 4.4, 8.8], look: [0.0, 1.8, 0.4], fov: 54 },
  { t: 25.0, pos: [0.6, 4.4, 9.2], look: [0.0, 2.3, 0.4], fov: 56 },
];
const COUNT = [["+1", 22.89], ["+1", 23.25], ["-1", 23.45], ["+1", 23.93], ["+1", 24.2]] as const;
const S5 = ({ t, f }: Ctx) => {
  const SP: V3 = [0.8, 0, 2.65], tg = pop(t, 19.65), clk = seg(t, 20.35, 21.4, io), mn = pop(t, 22.24);
  let run = 0; for (const [v, a] of COUNT) if (t > a) run += v === "+1" ? 1 : -1;
  return (<>
    <Cam t={t} keys={K5} fovKick={[22.24]} />
    <ambientLight intensity={1.3} /><directionalLight position={[3, 8, 5]} intensity={1.2} color="#ffe0b0" />
    <Floor kind="carpet" a="#7a1a2a" b="#6e1626" unit={0.9} />
    <Box p={[0, 4.5, -4.6]} s={[30, 9, 0.2]} color="#3a1838" line={0} />
    {[-5.6, 5.0].map((x, i) => <Slot key={x} p={[x, 0, -3.8]} t={t} seed={i + 2} />)}
    <Clock p={[-1.6, 4.6, -4.4]} r={0.75} t={20.35 + (t - 20.35) * (clk > 0 && clk < 1 ? 50 : 1)} speed={clk > 0 && clk < 1 ? 20 : 1} />
    {pop(t, 21.06) > 0 ? <group scale={pop(t, 21.06)} position={[-1.6, 3.4, -4.3]}><Sign p={[0, 0, 0]} s={[1.8, 0.5]} text="1 HOUR" bg="#1a1a22" fg="#ffd24a" size={56} frame={INK} /></group> : null}
    <BJTable p={[0, 0, 0]} />
    <HangLamp p={[0, 6.0, 0]} color="#1d7a4a" />
    <Person p={[0, 0, -2.75]} h={2.6} look={dealer} f={f} pose={{ mood: "deadpan", arms: "hold", armK: 0.5, lookX: 0.2 }} />
    <Person p={SP} h={2.6} look={spot} f={f} pose={{ mood: "deadpan", lookX: -0.3 + Math.sin(t * 2.5) * 0.25, arms: "hold", armK: 0.3 }} />
    <ChipStack p={[0.8, 1.12, 0.95]} n={1} color="#e5233a" r={0.15} />
    {mn > 0 ? <group scale={mn} position={[0.8, 1.7, 1.1]}><Sign p={[0, 0, 0]} s={[1.2, 0.36]} text="MIN $10" bg="#ffffff" fg="#e0182d" size={46} frame={INK} face /></group> : null}
    {Array.from({ length: 6 }, (_, i) => t > 22.6 + i * 0.3 ? <Card key={i} p={[-1.4 + i * 0.5, 1.13, 0.2 + (i % 2) * 0.2]} label={["5", "3", "K", "6", "2", "4"][i]} red={i % 2 === 1} s={0.24} rotY={(i - 2.5) * 0.08} /> : null)}
    {COUNT.map(([v, a], i) => { const k = seg(t, a, a + 0.6); return k > 0 && k < 1 ? <CountBubble key={i} p={[SP[0] + 0.9, 2.9 + k * 0.6, SP[2]]} text={v} color={v === "+1" ? "#2fd46a" : "#e0182d"} s={0.8 * (1 - k * 0.3)} /> : null; })}
    {tg > 0 ? <group scale={tg} position={[0.2, 4.2, SP[2] - 0.6]}><Sign p={[0, 0, 0]} s={[2.0, 0.6]} text="SPOTTER" bg="#2f6bff" fg="#ffffff" size={66} frame={INK} face /></group> : null}
    {t > 22.89 ? <group position={[-1.4, 3.4, -0.6]}><Sign p={[0, 0, 0]} s={[1.9, 0.6]} text={`COUNT ${run > 0 ? "+" : ""}${run}`} bg="#1a1a22" fg="#2fd46a" size={56} frame={INK} face /></group> : null}
    <Dust t={t} area={[8, 5, 3]} color="rgba(255,220,160,.8)" />
  </>);
};

/* =================== S6 24.8 – 29.0  the deck turns cold; another signal; the big player wanders off =================== */
const K6: Key[] = [
  { t: 24.6, pos: [0, 5.6, 8.8], look: [0, 1.4, 0], fov: 54 },
  { t: 26.6, pos: [1.6, 3.6, 8.0], look: [1.4, 2.2, 1.0], fov: 50 },
  { t: 27.6, pos: [-1.0, 3.6, 8.6], look: [0.2, 2.0, 0], fov: 54 },
  { t: 29.2, pos: [1.6, 3.6, 9.4], look: [2.6, 2.0, 0.5], fov: 54 },
];
const S6 = ({ t, f }: Ctx) => {
  const cold = seg(t, 25.4, 26.0, io), sig = seg(t, 26.45, 26.8, io), wk = seg(t, 27.8, 29.3, Easing.linear);
  const BP: V3 = [lerp(-1.6, 5.4, wk), 0, lerp(2.3, 3.4, wk)], moving = wk > 0 && wk < 1, R: [number, number] = [0.3, 0.62];
  return (<>
    <Cam t={t} keys={K6} />
    <ambientLight intensity={1.3 - cold * 0.2} /><directionalLight position={[3, 8, 5]} intensity={1.2} color={cold > 0.5 ? "#b8d0ff" : "#ffe0b0"} />
    <Hall t={t} cold={cold > 0.5 ? 1 : 0} />
    <BJTable p={[0.6, 0, -0.2]} frost={cold} />
    <Person p={[0.6, 0, -2.95]} h={2.6} look={dealer} f={f} pose={{ mood: "smile", arms: "hold", armK: 0.5, lookX: 0.2 }} />
    <Person p={[1.7, 0, 2.5]} h={2.6} look={spot} f={f} pose={{ mood: cold > 0.5 ? "worry" : "deadpan", lookX: -0.7, arms: "chest", armK: sig }} />
    <Ping p={[1.7, 1.5, 2.8]} k={seg(t, 26.6, 27.3)} color="rgba(120,200,255,1)" />
    {cold > 0 ? <><Dust t={t} area={[6, 4, 3]} color="rgba(220,240,255,1)" fall n={20} /><Glow p={[0.6, 1.4, 0]} r={2.4} color="rgba(140,200,255,1)" o={0.3 * cold} /></> : null}
    {pop(t, 25.55) > 0 ? <group scale={pop(t, 25.55)} position={[0.6, 4.6, -1.6]}><Sign p={[0, 0, 0]} s={[2.4, 0.7]} text="COLD DECK" bg="#1b5fae" fg="#e8f4ff" size={66} frame={INK} /></group> : null}
    {Array.from({ length: 4 }, (_, i) => <Card key={i} p={[-0.4 + i * 0.4, 1.13, 0.3]} label={["4", "2", "6", "3"][i]} red={i % 2 === 0} s={0.24} />)}
    <Person p={BP} h={2.7} look={big} f={f} pose={{ mood: t < 27.5 ? "grin" : "laugh", walk: moving ? (BP[0] + 1.6) * W : undefined, speed: moving ? 0.7 : 0, tilt: drunkTilt(t), armR: R, armRK: 1, armL: [-0.3, 0.58], lookX: moving ? 0.6 : -0.3 }} />
    <FaceGroup p={BP}><Cocktail p={hand(2.7, R, 0, false, 0.1)} s={0.9} slosh={Math.sin(t * 6)} /></FaceGroup>
    {pop(t, 28.05) > 0 && t < 28.9 ? <group scale={pop(t, 28.05)} position={[BP[0], 4.0, BP[2]]}><Sign p={[0, 0, 0]} s={[1.6, 0.5]} text="BYE!" bg="#ffe14a" fg="#1a1a22" size={60} frame={INK} face /></group> : null}
  </>);
};

/* =================== S7 29.0 – 34.5  this was the MIT Blackjack Team: students, card counting, an operation =================== */
const K7: Key[] = [
  { t: 28.8, pos: [0, 5.2, 11.0], look: [0, 3.8, -3], fov: 58 },
  { t: 31.4, pos: [-0.4, 4.2, 9.6], look: [0, 2.8, -2], fov: 56 },
  { t: 33.0, pos: [-1.2, 5.0, 7.4], look: [-1.2, 3.4, -3.4], fov: 52 },
  { t: 34.7, pos: [0.4, 5.0, 8.8], look: [0.4, 3.4, -3.4], fov: 56 },
];
const S7 = ({ t, f }: Ctx) => {
  const drop = seg(t, 29.55, 30.0, Easing.bounce), chalk = seg(t, 32.12, 33.6, Easing.linear), op = pop(t, 33.9);
  return (<>
    <Cam t={t} keys={K7} impacts={[[29.95, 0.03]]} />
    <ambientLight intensity={1.35} /><directionalLight position={[-4, 8, 6]} intensity={1.2} color="#fff0d0" />
    <Floor kind="plank" a="#8a5a32" b="#7e522e" unit={1.0} />
    <WallDoor z={-3.6} W={22} kind="brick" a="#9a3a2a" b="#8e3426" base="#3a1a10" />
    <Chalkboard p={[-1.4, 3.4, -3.45]} s={[4.6, 2.4]} lines={["2 - 6  =  +1", "7 - 9  =   0", "10 - A = -1"]} k={chalk} />
    <WindowCity p={[4.2, 3.6, -3.5]} s={[2.4, 2.4]} />
    <Shelf p={[-5.6, 0, -2.8]} w={2.0} rows={5} seed={4} />
    <Frame p={[4.2, 6.0, -3.5]} s={[1.4, 0.7]} art={2} />
    <Clock p={[1.6, 5.6, -3.5]} r={0.4} t={t} />
    {[-2.4, 0.2, 2.8].map((x, i) => <group key={x}><Desk p={[x, 0, 0.6]} w={2.0} top="#c89a62" leg="#6a3a1e" d={1.0} /><Box p={[x - 0.3, 1.16, 0.6]} s={[0.7, 0.06, 0.5]} color="#f4efe6" line={1} /><Card p={[x + 0.4, 1.16, 0.6]} label={["A", "10", "5"][i]} red={i === 1} s={0.24} /></group>)}
    {stu.map((lk, i) => <Person key={i} p={[-3.4 + i * 2.1, 0, 1.9]} h={2.55} look={lk} f={f} shadow pose={{ mood: t > 30.74 ? "grin" : "smile", lookX: i < 2 ? 0.4 : -0.4, arms: t > 30.74 && t < 31.6 ? "up" : "down", armK: seg(t, 30.74, 31.0) * (1 - seg(t, 31.3, 31.6)) }} />)}
    <group position={[-0.7, lerp(9, 5.4, drop), -2.6]}><Sign p={[0, 0, 0]} s={[3.8, 1.2]} text={"MIT\nBLACKJACK TEAM"} bg="#8a1a2a" fg="#ffffff" size={70} frame={INK} /></group>
    {pop(t, 31.3) > 0 && t < 33.0 ? <group scale={pop(t, 31.3)} position={[3.6, 4.6, -1.0]}><Sign p={[0, 0, 0]} s={[2.2, 0.6]} text="STUDENTS" bg="#ffe14a" fg="#1a1a22" size={62} frame={INK} face /></group> : null}
    {op > 0 ? <group scale={op} position={[2.6, 4.2, -1.2]}><Sign p={[0, 0, 0]} s={[2.6, 0.6]} text="OPERATION" bg="#1a1a22" fg="#2fd46a" size={62} frame={INK} face /></group> : null}
    <Dust t={t} area={[8, 5, 3]} color="rgba(255,230,190,.8)" />
  </>);
};

/* =================== S8 34.5 – 39.0  spotters, signals, pooled bankrolls, millions from casinos =================== */
const K8: Key[] = [
  { t: 34.3, pos: [0, 5.6, 7.8], look: [0, 1.6, 0], fov: 54 },
  { t: 36.6, pos: [0.6, 4.4, 5.6], look: [0, 1.4, 0], fov: 50 },
  { t: 37.8, pos: [0, 3.8, 7.6], look: [0, 2.4, 0], fov: 54 },
  { t: 39.2, pos: [0, 4.6, 9.6], look: [0, 3.4, -3], fov: 56 },
];
const S8 = ({ t, f }: Ctx) => {
  const open = seg(t, 35.9, 36.2, io), pool = seg(t, 36.17, 37.1, Easing.linear), mil = seg(t, 37.59, 38.1, Easing.out(Easing.back(1.6)));
  const seats: V3[] = [[-2.4, 0, 0.6], [-0.8, 0, 1.8], [0.8, 0, 1.8], [2.4, 0, 0.6]];
  return (<>
    <Cam t={t} keys={K8} fovKick={[37.59]} />
    <ambientLight intensity={1.3} /><directionalLight position={[3, 8, 5]} intensity={1.2} color="#ffe8c8" />
    <Floor kind="plank" a="#6a4a32" b="#5e422c" unit={1.0} />
    <WallDoor z={-3.4} W={22} kind="wood" a="#c8a878" b="#bc9c6c" base="#4a2a1a" />
    <WindowCity p={[0, 3.8, -3.3]} s={[4.4, 2.6]} dusk />
    {mil > 0 ? <group position={[0, 2.4 + mil * 0.2, -3.25]} scale={mil}><Building p={[-1.4, 0, 0]} s={[1.0, 2.4, 0.2]} color="#c8202e" seed={2} lit={0.8} /><Building p={[0, 0.3, 0]} s={[1.1, 3.0, 0.2]} color="#ffc23a" seed={4} lit={0.8} /><Building p={[1.4, 0, 0]} s={[1.0, 2.2, 0.2]} color="#7c4dff" seed={6} lit={0.8} /></group> : null}
    <Shelf p={[-5.2, 0, -2.6]} w={2.0} rows={4} seed={9} /><Lamp p={[5.2, 0, -2.4]} /><Plant p={[4.2, 0, -2.6]} /><Rug p={[0, 0.02, 0.6]} s={[6, 3.6]} a="#2a4a7a" b="#26446e" />
    <Desk p={[0, 0, 0]} w={3.2} top="#8a5a32" leg="#5a3418" d={1.4} />
    <Briefcase p={[0, 1.1, -0.1]} s={1.1} open={open} cash={pool} />
    {stu.map((lk, i) => { const give = seg(t, 36.17 + i * 0.22, 36.6 + i * 0.22, io), back = seg(t, 36.6 + i * 0.22, 36.9 + i * 0.22, io), k = give * (1 - back);
      const s = seats[i], side = s[0] < 0 ? 1 : -1, tgt: [number, number] = [side * lerp(0.2, 0.34, k), lerp(0.42, 0.46, k)];
      return <group key={i}><Person p={s} h={2.55} look={lk} f={f} pose={{ mood: t > 37.6 ? "grin" : "smile", flip: side < 0, armR: tgt, armRK: k, lookX: side * 0.5, arms: t > 37.7 ? "up" : undefined, armK: seg(t, 37.7, 38.0) }} />
        {k > 0.05 ? <FaceGroup p={s}><CashBrick p={hand(2.55, [Math.abs(tgt[0]), tgt[1]], 0, false, 0.1)} s={0.5} /></FaceGroup> : null}</group>; })}
    {[["SPOTTERS", 34.68, "#2f6bff"], ["SIGNALS", 35.48, "#ffe14a"], ["POOLED $", 36.17, "#2fd46a"]].map(([s, a, c], i) => { const k = pop(t, a as number); return k > 0 && t < 37.5 ? <group key={i} scale={k} position={[-2.6 + i * 2.6, 4.6 - (i % 2) * 0.6, -0.6]}><Sign p={[0, 0, 0]} s={[2.2, 0.6]} text={s as string} bg={c as string} fg={i === 1 ? "#1a1a22" : "#ffffff"} size={58} frame={INK} face /></group> : null; })}
    {mil > 0 ? <group scale={mil} position={[0, 5.6, -1.0]}><Sign p={[0, 0, 0]} s={[3.6, 0.9]} text="$ MILLIONS" bg="#ffc23a" fg="#1a1a22" size={96} frame={INK} face /><Glow p={[0, 0, 0.3]} r={2.4} color="rgba(255,200,80,1)" o={0.35} /></group> : null}
    {pop(t, 38.22) > 0 ? <group scale={pop(t, 38.22)} position={[0, 2.0, -3.1]}><Sign p={[0, 0, 0]} s={[2.4, 0.5]} text="FROM CASINOS" bg="#1a0a2a" fg="#ff3aa8" size={50} frame={INK} /></group> : null}
  </>);
};

/* =================== S9 39.0 – 43.85  security watched for a lone genius; no one looked like a counter =================== */
const K9: Key[] = [
  { t: 38.8, pos: [2.6, 3.2, 6.6], look: [0.4, 2.8, -2], fov: 54 },
  { t: 40.9, pos: [0.6, 3.6, 5.8], look: [0, 3.4, -2.6], fov: 50 },
  { t: 42.4, pos: [-0.6, 3.4, 7.4], look: [0, 3.0, -2.6], fov: 54 },
  { t: 44.0, pos: [0.2, 3.2, 5.6], look: [0.2, 2.6, -1.6], fov: 50 },
];
const S9 = ({ t, f }: Ctx) => {
  const lg = pop(t, 40.19), xk = seg(t, 41.33, 41.6, Easing.out(Easing.cubic)), cnt = pop(t, 43.2), sh = seg(t, 42.6, 42.9, io);
  const hi = t < 41.3 ? Math.floor(t * 2.5) % 6 : -1;
  return (<>
    <Cam t={t} keys={K9} fovKick={[41.33]} />
    <ambientLight intensity={1.25} /><directionalLight position={[2, 8, 6]} intensity={1.1} color="#c8dcff" />
    <Floor kind="tile" a="#2a2e3a" b="#262a36" unit={1.0} />
    <Box p={[0, 4.5, -3.4]} s={[30, 9, 0.2]} color="#1a1e28" line={0} />
    <CctvWall p={[0, 3.4, -3.2]} t={t} hi={hi} scan={1} cols={3} rows={2} />
    <Glow p={[0, 3.4, -2.6]} r={3.2} color="rgba(120,255,170,1)" o={0.18} />
    <Desk p={[0, 0, -1.4]} w={4.4} top="#3a3e48" leg="#2a2e38" d={1.2} />
    <Monitor p={[-1.4, 1.1, -1.6]} s={0.7} /><Monitor p={[1.4, 1.1, -1.6]} s={0.7} /><Mug p={[0.6, 1.3, -1.2]} color="#e8e4dc" />
    <Chair p={[2.8, 0, 0.6]} rotY={0.4} color="#2a2e38" /><Bin p={[-3.6, 0, -1.8]} color="#3a3e48" /><Lamp p={[-4.6, 0, -2.6]} color="#b8d0ff" />
    <Person p={[0.2, 0, 0.6]} h={2.7} look={guard} f={f} pose={{ mood: t < 41.3 ? "deadpan" : t < 42.6 ? "worry" : "deadpan", flip: true, lookX: Math.sin(t * 2.2) * 0.6, arms: t > 42.6 ? "shrug" : "chest", armK: t > 42.6 ? sh : 0.6, sweat: t > 41.5 ? 0.4 : 0 }} />
    {lg > 0 ? <group scale={lg} position={[0, 5.6, -2.8]}><Sign p={[0, 0, 0]} s={[3.4, 0.7]} text="LONE GENIUS?" bg="#1a1a22" fg="#ffd24a" size={72} frame={INK} />
      {xk > 0 ? [0.3, -0.3].map((a) => <Box key={a} p={[0, 0, 0.08]} s={[3.6 * xk, 0.14, 0.05]} rot={[0, 0, a]} color="#e0182d" line={0} />) : null}</group> : null}
    {Array.from({ length: 6 }, (_, i) => { const k = pop(t, 41.54 + i * 0.12); return k > 0 && t < 43.1 ? <group key={i} scale={k} position={[(i % 3 - 1) * 1.5 + 0.5, 3.9 - Math.floor(i / 3), -3.0]}><Sign p={[0, 0, 0]} s={[0.4, 0.4]} text="?" bg="#2fd46a" fg="#1a1a22" size={70} frame={INK} /></group> : null; })}
    {cnt > 0 ? <group scale={cnt} position={[-1.8, 4.0, 0.4]}><Sign p={[0, 0, 0]} s={[2.4, 0.6]} text="COUNTER? NO" bg="#e0182d" fg="#ffffff" size={56} frame={INK} face /></group> : null}
  </>);
};

/* =================== S10 43.85 – end  a tiny edge, shared by a team, becomes a fortune =================== */
const K10: Key[] = [
  { t: 43.6, pos: [-1.4, 2.6, 5.6], look: [-1.0, 1.6, 0], fov: 48 },
  { t: 45.2, pos: [-0.8, 3.2, 6.6], look: [-0.4, 1.8, 0], fov: 52 },
  { t: 46.3, pos: [0, 4.2, 8.6], look: [0, 2.4, 0], fov: 56 },
  { t: 47.7, pos: [0, 4.6, 9.6], look: [0, 2.8, 0], fov: 56 },
];
const S10 = ({ t, f }: Ctx) => {
  const join = seg(t, 45.2, 45.95, Easing.out(Easing.quad)), grow = seg(t, 46.08, 46.6, Easing.out(Easing.back(1.4))), cheer = seg(t, 46.74, 47.0, Easing.out(Easing.back(2)));
  const edge = pop(t, 44.02), small = pop(t, 44.48);
  const pos: V3[] = [[-0.9, 0, 2.2], [-3.0, 0, 1.0], [3.0, 0, 1.0], [0.9, 0, 2.2]];
  const from: V3[] = [[-0.9, 0, 2.2], [-7.5, 0, 1.0], [7.5, 0, 1.0], [6.5, 0, 2.6]];
  return (<>
    <Cam t={t} keys={K10} impacts={[[46.1, 0.03]]} />
    <ambientLight intensity={1.0} /><directionalLight position={[2, 9, 5]} intensity={1.2} color="#ffe0b0" />
    <Box p={[0, -0.05, 0]} s={[30, 0.1, 20]} color="#2a1430" line={0} />
    <Box p={[0, 5, -4.6]} s={[30, 10, 0.2]} color="#1a0a24" line={0} />
    <Curtain p={[-5.2, 3.5, -4.4]} s={[3, 7]} /><Curtain p={[5.2, 3.5, -4.4]} s={[3, 7]} />
    <SpotCone p={[0, 7, 0]} h={7} r={2.4} color="#ffe0a0" o={0.22} />
    <BJTable p={[0, 0, -0.6]} />
    <ChipStack p={[-0.4, 1.12, 0.3]} n={1} color="#e5233a" r={0.13} />
    {grow > 0 ? <group position={[0.2, 1.12, -0.2]} scale={[1, grow, 1]}>{[[-0.5, 0], [0, -0.1], [0.5, 0], [-0.25, 0.35], [0.25, 0.35]].map(([x, z], i) => <ChipStack key={i} p={[x, 0, z]} n={7 + i} color={["#ffc23a", "#111", "#7c4dff", "#e5233a", "#2f6bff"][i]} r={0.2} />)}</group> : null}
    {grow > 0 ? <Glow p={[0.2, 2.6, 0]} r={2.6 * grow} color="rgba(255,200,80,1)" o={0.45} /> : null}
    {edge > 0 && t < 45.6 ? <group scale={edge} position={[-0.4, 2.8, 0.4]}><Sign p={[0, 0, 0]} s={[1.8, 0.5]} text={small > 0 ? "EDGE: 1%" : "EDGE"} bg="#ffffff" fg="#1a1a22" size={54} frame={INK} face /></group> : null}
    {stu.map((lk, i) => { const k = i === 0 ? 1 : join, P: V3 = [lerp(from[i][0], pos[i][0], k), 0, lerp(from[i][2], pos[i][2], k)], moving = k > 0 && k < 1;
      if (t < 45.2 && i > 0) return null;
      return <Person key={i} p={P} h={2.55} look={lk} f={f} pose={{ mood: t > 46.6 ? "laugh" : t < 45.2 ? "worry" : "smile", flip: P[0] > 0, walk: moving ? Math.abs(P[0] - from[i][0]) * W : undefined, speed: moving ? 0.6 : 0, lookX: P[0] > 0 ? -0.5 : 0.5, arms: cheer > 0 ? "up" : "down", armK: cheer }} />; })}
    {pop(t, 45.25) > 0 && t < 46.1 ? <group scale={pop(t, 45.25)} position={[0, 4.4, -0.6]}><Sign p={[0, 0, 0]} s={[2.6, 0.6]} text="ONE PLAYER" bg="#1a1a22" fg="#ffffff" size={60} frame={INK} face /></group> : null}
    {pop(t, 46.08) > 0 ? <group scale={pop(t, 46.08)} position={[0, 4.9, -0.6]}><Sign p={[0, 0, 0]} s={[3.2, 0.9]} text="FORTUNE" bg="#ffc23a" fg="#1a1a22" size={100} frame={INK} face /></group> : null}
    {pop(t, 46.74) > 0 ? <group scale={pop(t, 46.74)} position={[0, 3.7, 1.4]}><Sign p={[0, 0, 0]} s={[2.0, 0.5]} text="TEAM" bg="#8a1a2a" fg="#ffffff" size={60} frame={INK} face /></group> : null}
    <Dust t={t} area={[8, 5, 3]} color="rgba(255,220,160,.9)" />
  </>);
};

export const MB_FRAMES = 1431;
const CUTS = [0, 4.25, 9.25, 14.55, 18.75, 24.8, 29.0, 34.5, 39.0, 43.85, MB_FRAMES / 30];
const TINT = ["rgba(255,60,140,.05)", "rgba(255,190,90,.05)", "rgba(40,160,90,.06)", "rgba(255,200,80,.06)", "rgba(60,100,200,.05)", "rgba(80,150,255,.09)", "rgba(160,60,40,.05)", "rgba(255,190,90,.06)", "rgba(60,200,120,.06)", "rgba(255,190,60,.07)"];
export const MitBlackjack: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10];
  const tr = ["ghost", "whip", "zoom", "flash", "ghost", "zoom", "flash", "whip", "ghost", "zoom"] as const;
  const bg = ["#2a1430", "#2a1430", "#2a1430", "#2a1430", "#3a1838", "#2a1430", "#9a3a2a", "#c8a878", "#1a1e28", "#1a0a24"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
