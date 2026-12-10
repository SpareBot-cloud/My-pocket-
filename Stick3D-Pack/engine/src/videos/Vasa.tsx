// "The Vasa" (Stockholm, 10 Aug 1628) — 9:16 720x1280 30fps, 17 scenes on Arghya's voiceover (words.json). No floating labels:
// text only in-world (gun-deck slate, calendar on a quay post, the letter "TO THE KING"). The sinking is shown without harm on screen.
// S1 sailors sprint across the deck (horizon tilts).  S2 outside: the warship rolls.  S3 they sprint back, she rolls harder.
// S4 third run: the admiral raises his arm and stops the test.  S5 hero reveal: the Vasa, gilded stern + crown.  S6 gun deck: 64 bronze cannons.
// S7 at the quay the builders look up: dangerously top-heavy, she sways.  S8 the king in his war tent: wants his ship NOW.
// S9 officers around a blank letter: nobody dares, say nothing.  S10 Stockholm, calendar AUG 1628 / 10.  S11 crowds cheer, sails set.
// S12 a gentle breeze hits her sails, she leans.  S13 water pours in through the open gunports.  S14 leans further, never comes back up.
// S15 from shore: she sinks in minutes, rowboats rush out.  S16 on the seabed for 333 years: weed grows, light cycles.  S17 the blank letter, model ship tips.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, CanvasPlane, Surface, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Desk, Sign, Calendar, Grade, seg, lerp, V3, clamp } from "../style/kit";
import { Floor, WallDoor, Glow, Shaft, Dust, Shelf, Frame, Plant } from "../style/props";
import { Cam, Key, Crown, Curtain, Building } from "../style/extra";
import { Ship, Sea, DeckGun, Crate, Barrel, Mast, Rowboat, Weed, Fish, Letter, Quill, Candle, Flag, WOOD, GOLD, RED } from "../style/vasa";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
let THUMB = false; // thumbnail still: wider S14 framing
const io = Easing.inOut(Easing.sin);
const sailor = (i: number): Look => ({ skin: ["#f3ddc6", "#e8c8a8", "#fbe6d4", "#f6dcc4"][i % 4], body: ["#3a4a7a", "#7a3a2a", "#4a5a3a", "#5a4a6a", "#8a6a3a"][i % 5], outfit: "shirt", shirt: ["#f4efe6", "#e8dcc0", "#d8e0f0"][i % 3], hair: (["short", "swept", "grey", "short"] as const)[i % 4], hairColor: ["#3a2416", "#6a4a2a", "#1a1410"][i % 3], hat: i % 3 === 0 ? "#2b2b3a" : undefined, shoe: INK });
const admiral: Look = { skin: "#f6dcc4", body: "#1f3a7a", outfit: "blazer", tie: GOLD, shirt: "#f4f2ec", hair: "grey", hat: "#1a1a2a", shoe: INK };
const builder: Look = { skin: "#f3ddc6", body: "#6a4a2a", outfit: "suit", tie: "#3a2410", shirt: "#f4efe6", hair: "swept", hairColor: "#5a3a1a", shoe: INK };
const officer: Look = { skin: "#fbe6d4", body: "#2a2a3a", outfit: "suit", tie: RED, shirt: "#f4f2ec", hair: "short", hairColor: "#2a1a10", shoe: INK };
const king: Look = { skin: "#f6dcc4", body: "#1f5aa8", outfit: "blazer", tie: GOLD, shirt: "#f4f2ec", hair: "short", hairColor: "#8a5a2a", shoe: INK };
const crowd = [0, 1, 2, 3, 4, 5, 6, 7].map((i): Look => ({ skin: ["#f3ddc6", "#fbe6d4", "#e8c8a8"][i % 3], body: ["#a8202a", "#1f5aa8", "#4a6a3a", "#8a5a2a", "#5a3a6a", "#c8862a"][i % 6], outfit: (["blazer", "shirt", "suit"] as const)[i % 3], shirt: "#f4efe6", hair: (["bob", "short", "grey", "swept"] as const)[i % 4], hairColor: ["#3a2416", "#1a1410", "#8a5a2a"][i % 3], hat: i % 4 === 1 ? "#2b2b3a" : undefined, shoe: INK }));

/* ---- the stability test: one roll curve shared by S1–S4 (radians, + = heel to the right/+z) ---- */
const RK: [number, number][] = [[0, 0], [2.3, 0], [4.3, 0.13], [5.0, 0.08], [6.6, -0.21], [7.6, -0.12], [9.9, 0.3], [10.7, 0.25], [11.4, 0.06]];
const rollT = (t: number) => { if (t <= RK[0][0]) return RK[0][1]; for (let i = 1; i < RK.length; i++) if (t < RK[i][0]) return lerp(RK[i - 1][1], RK[i][1], io((t - RK[i - 1][0]) / (RK[i][0] - RK[i - 1][0]))); return RK[RK.length - 1][1]; };
const KEEL = -0.95; // keel depth: lower gunports sit only ~0.5 above the waterline

/* ---- upper deck set (long axis -z), horizon tilts opposite to the ship's roll ---- */
const ROWS: [number, number][] = [[1.2, 0.0], [0.0, 0.35], [-1.2, -0.25], [-2.4, 0.2]];
const Deck: React.FC<{ t: number; roll: number }> = ({ t, roll }) => (<>
  <ambientLight intensity={1.3} /><directionalLight position={[-4, 9, 6]} intensity={1.1} color="#fff0d0" />
  <group rotation={[0, 0, -roll]}>
    <Sea t={t} y={-2.6} />
    {[[-30, 6, -60], [12, 9, -70], [40, 5, -55]].map(([x, y, z], i) => <Ball key={i} p={[x, y, z]} r={5} s={[2.2, 0.6, 1]} color="#f4f8ff" ink={0} />)}
    <Box p={[22, -1.5, -58]} s={[30, 3, 4]} color="#4a7a4a" line={0} /><Box p={[-30, -1.8, -62]} s={[26, 2.2, 4]} color="#5a8a52" line={0} />
  </group>
  <Surface p={[0, 0.01, -4]} s={[7.4, 24]} rot={[-Math.PI / 2, 0, 0]} kind="plank" a="#c89a62" b="#b88a52" unit={1.4} />
  <Box p={[0, -0.6, -4]} s={[7.6, 1.2, 24]} color={WOOD} line={2} />
  {[-1, 1].map((sd) => <group key={sd}><Box p={[sd * 3.75, 0.55, -4]} s={[0.3, 1.1, 24]} color={RED} line={3} /><Box p={[sd * 3.75, 1.14, -4]} s={[0.42, 0.1, 24]} color={GOLD} line={2} />
    {[-14, -11, -8, -5, -2].map((z) => <Box key={z} p={[sd * 3.3, 5, z]} s={[0.03, 9.5, 0.03]} rot={[0, 0, sd * 0.32]} color={INK} line={0} />)}</group>)}
  <Mast p={[0, 0, -4.6]} /><Mast p={[0, 0, -13]} h={12} />
  {[[-1, 3.0], [-1, -1.6], [-1, -8], [1, 3.0], [1, -1.6], [1, -8]].map(([sd, z], i) => <DeckGun key={i} p={[sd * 3.0, 0, z]} side={sd as 1 | -1} />)}
  <Barrel p={[-2.9, 0, 5.2]} /><Barrel p={[2.9, 0, -5.8]} /><Crate p={[2.8, 0, 5.4]} /><Crate p={[-2.8, 0, -6.0]} s={0.7} />
  <Cyl p={[1.2, 0.1, -6.2]} rt={0.4} h={0.2} color="#c8a870" line={2} /><Cyl p={[-1.1, 0.1, -9.5]} rt={0.4} h={0.2} color="#c8a870" line={2} />
</>);
const Sailors: React.FC<{ t: number; f: number; x: number; v: number; roll: number; stop?: number }> = ({ t, f, x, v, roll, stop = 0 }) => (<>
  {ROWS.flatMap(([z, dx], r) => [-0.75, 0, 0.75].map((o, j) => { const i = r * 3 + j, px = clamp(x + o * 0.9 + dx, -2.05, 2.05);
    return <Person key={i} p={[px, 0, z - j * 0.15]} h={2.1} look={sailor(i)} f={f + i * 5} pose={{ walk: px * 4.6, speed: Math.abs(v), flip: v < 0, mood: stop > 0.5 ? "gulp" : Math.abs(roll) > 0.18 ? "shock" : "worry", tilt: -roll * 0.6, arms: Math.abs(v) > 0.1 ? "chest" : "down", armK: 0.5, sweat: Math.abs(roll) > 0.18 ? 0.6 : 0 }} />; }))}
</>);
const runX = (t: number, a: number, b: number, x0: number, x1: number) => lerp(x0, x1, seg(t, a, b, io));
const runV = (t: number, a: number, b: number, dir: number) => (t > a && t < b ? Math.sin(Math.PI * (t - a) / (b - a)) * 1.0 * dir : 0);

/* =================== S1 0 – 3.0  thirty sailors sprint from one side of the deck to the other =================== */
const K1: Key[] = [{ t: 0, pos: [0.4, 4.6, 9.6], look: [0, 1.2, -2.0], fov: 54 }, { t: 3.2, pos: [-0.6, 4.0, 8.0], look: [0, 1.2, -1.4], fov: 52 }];
const S1 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K1} />
  <Deck t={t} roll={rollT(t)} />
  <Sailors t={t} f={f} x={runX(t, 0.72, 2.4, -1.25, 1.25)} v={runV(t, 0.72, 2.4, 1)} roll={rollT(t)} />
</>);

/* =================== S2 3.0 – 4.74  the giant warship rolls =================== */
const K2: Key[] = [{ t: 2.8, pos: [10.5, 2.6, 15], look: [0, 3.4, -2], fov: 50 }, { t: 4.9, pos: [8.0, 2.2, 13], look: [0, 3.6, -2], fov: 50 }];
const Harbour: React.FC<{ t: number; city?: boolean }> = ({ t, city = true }) => (<>
  <ambientLight intensity={1.3} /><directionalLight position={[-6, 10, 8]} intensity={1.15} color="#fff0d0" /><directionalLight position={[6, 4, 3]} intensity={0.35} color="#9ab8ff" />
  <Sea t={t} />
  {city ? <>{Array.from({ length: 10 }, (_, i) => <Building key={i} p={[-38 + i * 8, 0, -60 - (i % 3) * 3]} s={[6, 5 + ((i * 7) % 6), 4]} color={["#e8c890", "#d89870", "#f0e0c0", "#c8786a"][i % 4]} seed={i + 2} lit={0.05} trim="#7a3a2a" />)}
    {[-24, -4, 18].map((x, i) => <group key={x}><Box p={[x, 6, -64]} s={[2.2, 12, 2.2]} color="#e8dcc0" /><Cyl p={[x, 14, -64]} rt={0} rb={1.5} h={4.4} color="#2b6a5a" line={3} />{i === 1 ? <Crown p={[x, 16.2, -64]} s={1.2} /> : null}</group>)}</> : null}
  {[[-40, 22, -90], [10, 26, -95], [45, 20, -85]].map(([x, y, z], i) => <Ball key={i} p={[x, y, z]} r={7} s={[2.4, 0.55, 1]} color="#f4f8ff" ink={0} />)}
</>);
const S2 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K2} />
  <Harbour t={t} />
  <Ship p={[0, KEEL, -2]} t={t} roll={rollT(t) * 1.4} sail={0} />
</>);

/* =================== S3 4.74 – 7.24  they sprint back; it rolls harder =================== */
const K3: Key[] = [{ t: 4.6, pos: [4.2, 8.6, 6.0], look: [0, 0.4, -1.0], fov: 52 }, { t: 7.4, pos: [2.8, 8.0, 5.0], look: [0, 0.4, -1.0], fov: 54 }];
const S3 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K3} fovKick={[6.04]} />
  <Deck t={t} roll={rollT(t)} />
  <Sailors t={t} f={f} x={runX(t, 4.85, 6.3, 1.25, -1.25)} v={runV(t, 4.85, 6.3, -1)} roll={rollT(t)} />
</>);

/* =================== S4 7.24 – 11.28  third run: the admiral stops the test before she tips over =================== */
const K4: Key[] = [{ t: 7.1, pos: [-2.6, 1.7, 8.4], look: [0, 2.3, -0.6], fov: 54 }, { t: 9.0, pos: [-2.2, 1.5, 7.6], look: [-0.4, 2.5, 0.6], fov: 50 }, { t: 11.4, pos: [-1.6, 1.8, 8.4], look: [0, 2.2, -0.6], fov: 54 }];
const S4 = ({ t, f }: Ctx) => {
  const stop = seg(t, 8.73, 9.0), x = -1.25 + 1.6 * seg(t, 7.42, 9.2, Easing.out(Easing.quad)), v = t > 7.42 && t < 9.2 ? (1 - seg(t, 8.73, 9.2)) * Math.min(1, (t - 7.42) * 3) : 0;
  return (<>
    <Cam t={t} keys={K4} fovKick={[8.73]} />
    <Deck t={t} roll={rollT(t)} />
    <Sailors t={t} f={f} x={x} v={v} roll={rollT(t)} stop={stop} />
    <Person p={[-1.3, 0, 3.6]} h={2.6} look={admiral} f={f} pose={{ mood: t > 8.6 ? "angry" : "worry", arms: "up", armK: stop, tilt: -rollT(t) * 0.5, lookX: 0.3, squash: t > 8.73 && t < 8.95 ? 0.05 : 0 }} />
  </>);
};

/* =================== S5 11.28 – 15.0  this is the Vasa, pride of King Gustavus Adolphus of Sweden =================== */
const K5: Key[] = [{ t: 11.1, pos: [14, 1.4, 12], look: [2, 4.4, -1], fov: 52 }, { t: 13.0, pos: [-3, 2.6, 13], look: [-4, 4.2, -1], fov: 48 }, { t: 15.2, pos: [-12, 3.6, 8], look: [-5.6, 4.2, -1], fov: 44 }];
const S5 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K5} />
  <Harbour t={t} />
  <Ship p={[0, KEEL, -1]} t={t} sail={0} roll={0.02 * Math.sin(t * 1.4)} />
  <Crown p={[-5.4, 4.79 + KEEL, -1]} s={0.6} />
  <Glow p={[-7.0, 4.0 + KEEL, -0.2]} r={2.2} color="rgba(255,210,90,1)" o={0.35 * seg(t, 12.8, 13.4)} />
</>);

/* =================== S6 15.0 – 17.5  packed with 64 bronze cannons (gun deck) =================== */
const K6: Key[] = [{ t: 14.8, pos: [0.4, 2.0, 7.5], look: [0, 1.2, -6], fov: 56 }, { t: 17.7, pos: [-0.2, 1.8, 3.2], look: [0.6, 1.2, -8], fov: 52 }];
const S6 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K6} fovKick={[16.25]} />
  <ambientLight intensity={0.9} /><directionalLight position={[4, 6, 4]} intensity={0.9} color="#ffd8a0" />
  <Surface p={[0, 0.01, -6]} s={[6.6, 30]} rot={[-Math.PI / 2, 0, 0]} kind="plank" a="#9a6a3a" b="#8a5a2a" unit={1.2} />
  <Box p={[0, 3.3, -6]} s={[6.8, 0.2, 30]} color="#4a2a14" line={2} />
  {Array.from({ length: 12 }, (_, i) => <Box key={i} p={[0, 3.12, 6 - i * 2.4]} s={[6.8, 0.22, 0.3]} color="#3a2010" line={2} />)}
  {[-1, 1].map((sd) => <group key={sd}><Box p={[sd * 3.3, 1.6, -6]} s={[0.2, 3.4, 30]} color="#6a3a1a" line={2} />
    {Array.from({ length: 8 }, (_, i) => { const z = 4.4 - i * 2.4; return <group key={i}><Box p={[sd * 3.19, 1.0, z]} s={[0.04, 0.6, 0.6]} color="#bfe4ff" line={2} /><Shaft p={[sd * 2.4, 1.0, z]} s={[0.6, 2.0]} rot={[0, sd * Math.PI / 2, sd * 1.2]} o={0.22} /><DeckGun p={[sd * 2.4, 0, z]} side={sd as 1 | -1} /></group>; })}</group>)}
  {[-4.2, -11.4].map((z) => <group key={z} name="pillar" userData={{ solid: { kind: "round", r: 0.25, top: 3.2 } }} position={[0, 0, z]}><Cyl p={[0, 1.6, 0]} rt={0.18} h={3.2} color="#5a3418" line={3} /></group>)}
  <Sign p={[0, 2.25, -4.0]} s={[0.9, 0.6]} text="64" bg="#2a2a2e" fg="#f4f2ec" size={90} frame="#8a5a2a" />
  <Person p={[-0.2, 0, -1.6]} h={2.2} look={sailor(5)} f={f} pose={{ mood: "grin", arms: "chest", armK: 0.6, lookX: 0.3 }} />
  <Dust t={t} area={[2.4, 2.6, 4]} color="rgba(255,230,170,.8)" />
</>);

/* =================== S7 17.5 – 20.5  everyone can see she's dangerously top-heavy =================== */
const K7: Key[] = [{ t: 17.3, pos: [7, 1.0, 11], look: [0, 4.6, -1], fov: 58 }, { t: 20.7, pos: [5, 0.9, 9.6], look: [0, 6.2, -1], fov: 56 }];
const S7 = ({ t, f }: Ctx) => {
  const sway = (0.05 + 0.08 * seg(t, 19.6, 20.2)) * Math.sin((t - 17.5) * 2.4);
  return (<>
    <Cam t={t} keys={K7} />
    <Harbour t={t} />
    <Box p={[0, 0.25, 6.5]} s={[40, 0.5, 8]} color="#9a8a6a" line={2} /><Box p={[0, 0.51, 6.5]} s={[40, 0.02, 8]} color="#a89878" line={0} />
    {[-6, -2, 2, 6].map((x) => <Cyl key={x} p={[x, 0.85, 2.8]} rt={0.18} h={0.7} color="#3a3a42" line={2} />)}
    <Ship p={[0, KEEL, -1.2]} t={t} sail={0} roll={sway} />
    <Barrel p={[-4.2, 0.5, 4.2]} /><Crate p={[4.6, 0.5, 4.4]} /><Crate p={[5.3, 0.5, 5.2]} s={0.6} />
    {[[-1.6, 4.6, builder], [0.4, 4.9, sailor(2)], [2.4, 4.5, officer], [-3.4, 5.4, sailor(7)]].map(([x, z, lk], i) =>
      <Person key={i} p={[x as number, 0.5, z as number]} h={2.3} look={lk as Look} f={f + i * 9} pose={{ mood: t > 18.9 ? (i % 2 ? "gulp" : "shock") : "worry", lookX: (i - 1.5) * 0.2, arms: t > 19.83 && i === 0 ? "head" : t > 18.2 && i === 2 ? "point" : "down", armK: seg(t, 18.2, 18.5), sweat: t > 18.9 ? 0.5 : 0 }} />)}
  </>);
};

/* =================== S8 20.5 – 23.4  the king is away at war, and he wants his ship now =================== */
const K8: Key[] = [{ t: 20.3, pos: [1.6, 3.6, 7.4], look: [0, 2.2, -1.2], fov: 52 }, { t: 23.6, pos: [0.4, 2.6, 5.2], look: [0, 2.2, -1.4], fov: 48 }];
const S8 = ({ t, f }: Ctx) => {
  const now = t > 22.91, h = 2.6, KP: V3 = [0, 0, -1.6];
  return (<>
    <Cam t={t} keys={K8} fovKick={[22.91]} impacts={[[22.91, 0.02]]} />
    <ambientLight intensity={1.05} /><directionalLight position={[3, 8, 5]} intensity={0.9} color="#ffd8a0" />
    <Box p={[0, -0.05, 0]} s={[30, 0.1, 30]} color="#7a6a4a" line={0} />
    <Curtain p={[0, 3.5, -4]} s={[14, 7]} color="#d8c8a0" folds={9} />
    <Curtain p={[-5.5, 3.5, 0]} s={[8, 7]} rot={[0, Math.PI / 2, 0]} color="#c8b890" folds={6} />
    <Curtain p={[5.5, 3.5, 0]} s={[8, 7]} rot={[0, -Math.PI / 2, 0]} color="#c8b890" folds={6} />
    <Flag p={[-3.4, 5.0, -3.6]} s={1.6} t={t} /><Cyl p={[-3.4, 1.9, -3.6]} rt={0.05} h={3.8} color="#d8c8a0" line={2} />
    <Box p={[3.6, 1.6, -3.4]} s={[0.8, 1.2, 0.5]} color="#9aa0b8" line={3} /><Ball p={[3.6, 2.5, -3.4]} r={0.32} color="#9aa0b8" /><Cyl p={[3.6, 0.5, -3.4]} rt={0.08} h={1.0} color="#5a3418" line={2} />
    <Desk p={[0, 0, 0]} w={3.2} d={1.5} top="#7a4a2a" leg="#4a2414" />
    <CanvasPlane p={[0, 1.115, 0.05]} s={[2.4, 1.1]} rot={[-Math.PI / 2, 0, 0]} px={[480, 220]} draw={(c, W, H) => { c.fillStyle = "#e8d8b0"; c.fillRect(0, 0, W, H); c.fillStyle = "#8ac0e0"; c.beginPath(); c.ellipse(W * 0.45, H * 0.55, W * 0.25, H * 0.35, 0.4, 0, 7); c.fill(); c.strokeStyle = "#8a5a2a"; c.lineWidth = 6; c.strokeRect(3, 3, W - 6, H - 6); c.fillStyle = "#c8202e"; [[0.62, 0.3], [0.7, 0.45], [0.66, 0.6]].forEach(([x, y]) => { c.beginPath(); c.arc(W * x, H * y, 9, 0, 7); c.fill(); }); }} />
    <Candle p={[-1.3, 1.1, -0.3]} t={t} /><Candle p={[1.3, 1.1, -0.3]} t={t} />
    <Person p={KP} h={h} look={king} f={f} pose={{ mood: now ? "angry" : t > 21.5 ? "angry" : "deadpan", arms: now ? "up" : "point", armK: now ? seg(t, 22.91, 23.1) : seg(t, 21.4, 21.7), squash: now && t < 23.1 ? 0.05 : 0, lookX: 0.1 }} />
    <Crown p={[KP[0], h * 0.79 + (now && t < 23.1 ? 0.12 : 0), KP[2] + 0.05]} s={0.42} />
    <Person p={[2.6, 0, -0.9]} h={2.4} look={{ ...officer, body: "#4a5a3a" }} f={f} pose={{ mood: now ? "gulp" : "worry", lookX: -0.5, flip: true }} />
    <Glow p={[-1.3, 1.8, -0.2]} r={1.0} color="rgba(255,200,90,1)" o={0.4} /><Glow p={[1.3, 1.8, -0.2]} r={1.0} color="rgba(255,200,90,1)" o={0.4} />
  </>);
};

/* ---- shipyard office: table, blank letter to the king, model of the Vasa ---- */
const Office: React.FC<{ t: number; f: number; dim?: number; tip?: number; away?: number; worry?: boolean }> = ({ t, f, dim = 0, tip = 0, away = 0, worry = true }) => (<>
  <ambientLight intensity={1.2 - dim * 0.5} /><directionalLight position={[3, 8, 5]} intensity={1.0 - dim * 0.4} color="#ffe0b0" />
  <Floor kind="plank" a="#7a4a2a" b="#704426" unit={1.0} />
  <WallDoor z={-3.6} W={22} kind="wood" a="#8a5a32" b="#82522c" base="#3a1a10" />
  <CanvasPlane p={[-2.6, 3.6, -3.5]} s={[2.2, 1.6]} px={[330, 240]} frame="#4a2a14" draw={(c, W, H) => { c.fillStyle = "#9fd0f0"; c.fillRect(0, 0, W, H * 0.6); c.fillStyle = "#2f6fa8"; c.fillRect(0, H * 0.6, W, H * 0.4); c.fillStyle = "#5a3418"; c.fillRect(W * 0.25, H * 0.48, W * 0.5, H * 0.14); [0.38, 0.5, 0.62].forEach((x, i) => { c.fillRect(W * x - 3, H * (0.12 + (i % 2) * 0.06), 6, H * 0.38); }); c.strokeStyle = "#4a2a14"; c.lineWidth = 8; c.beginPath(); c.moveTo(W / 2, 0); c.lineTo(W / 2, H); c.moveTo(0, H / 2); c.lineTo(W, H / 2); c.stroke(); }} />
  <Frame p={[2.4, 3.8, -3.5]} s={[1.4, 1.0]} art={1} /><Shelf p={[5.2, 0, -3.1]} w={1.8} rows={4} seed={3} wood="#4a2a1a" /><Plant p={[-5.2, 0, -3.0]} />
  <Desk p={[0, 0, 0]} w={3.4} d={1.6} top="#6a3a1a" leg="#3a2010" />
  <Letter p={[0.35, 1.106, 0.25]} rot={[-Math.PI / 2, 0, 0.12]} />
  <Quill p={[1.1, 1.1, -0.1]} /><Candle p={[1.35, 1.1, 0.45]} t={t} on={dim > 0.5 ? 0 : 1} />
  <group position={[-0.95, 1.1 + tip * 0.06, -0.15]} rotation={[0, 0.5, 0]}><Ship p={[0, 0, 0]} s={0.11} t={t} roll={tip * 1.35} sail={0} flags /></group>
  {[[-0.9, -1.7, admiral, 0.4], [0.9, -1.7, builder, -0.3], [2.6, 0.1, officer, -0.6]].map(([x, z, lk, lx], i) =>
    <Person key={i} p={[x as number, 0, z as number]} h={2.5} look={lk as Look} f={f + i * 11} pose={{ mood: away > 0.5 ? "deadpan" : worry ? (i === 1 ? "gulp" : "worry") : "deadpan", lookX: away > 0.5 ? -(lx as number) * 1.5 : (lx as number), arms: away > 0.5 ? "chest" : "down", armK: away, flip: i === 2, hunch: away * 0.4, sweat: worry && away < 0.5 && i === 1 ? 0.6 : 0 }} />)}
  {dim < 0.5 ? <Glow p={[1.35, 1.8, 0.45]} r={1.0} color="rgba(255,200,90,1)" o={0.4} /> : null}
</>);

/* =================== S9 23.4 – 27.4  nobody dares to tell him. One small decision: say nothing =================== */
const K9: Key[] = [{ t: 23.2, pos: [0.6, 4.8, 6.6], look: [0, 1.6, -0.6], fov: 52 }, { t: 25.5, pos: [0.2, 5.2, 5.0], look: [0.2, 1.3, -0.2], fov: 50 }, { t: 27.6, pos: [0.3, 4.4, 3.6], look: [0.3, 1.1, 0.2], fov: 48 }];
const S9 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K9} fovKick={[26.49]} />
  <Office t={t} f={f} away={seg(t, 26.49, 26.8)} />
</>);

/* =================== S10 27.4 – 31.0  Stockholm, August 10, 1628 =================== */
const K10: Key[] = [{ t: 27.2, pos: [-1.2, 3.0, 9.0], look: [-1.6, 2.9, 1.0], fov: 46 }, { t: 29.4, pos: [-0.4, 3.6, 11.5], look: [-0.6, 3.2, -4], fov: 50 }, { t: 31.2, pos: [1.2, 4.6, 15], look: [0, 3.6, -8], fov: 54 }];
const S10 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K10} />
  <Harbour t={t} />
  <Box p={[0, 0.25, 6.5]} s={[40, 0.5, 8]} color="#9a8a6a" line={2} />
  <Ship p={[3, KEEL, -9]} t={t} sail={0} roll={0.015 * Math.sin(t * 1.3)} />
  <group><Box p={[-1.6, 1.8, 3.4]} s={[0.25, 2.6, 0.25]} color={WOOD} line={3} /><Calendar p={[-1.6, 3.4, 3.55]} month="AUG 1628" day="10" s={1.3} mark="" markK={0} /></group>
  {[[3.2, 4.6], [4.6, 5.2], [-4.6, 4.8]].map(([x, z], i) => <Person key={i} p={[x, 0.5, z]} h={2.3} look={crowd[i]} f={f + i * 7} pose={{ mood: "smile", lookX: -0.3 }} />)}
  <Barrel p={[-4.0, 0.5, 3.6]} /><Crate p={[5.8, 0.5, 3.8]} />
</>);

/* =================== S11 31.0 – 34.2  crowds cheer as the Vasa sets sail on her maiden voyage =================== */
const K11: Key[] = [{ t: 30.8, pos: [0.0, 2.6, 10.5], look: [-1, 3.6, -10], fov: 54 }, { t: 34.4, pos: [-1.4, 3.0, 11.5], look: [-3.5, 4.0, -12], fov: 52 }];
const S11 = ({ t, f }: Ctx) => {
  const x = lerp(4, -2.5, seg(t, 31.0, 34.4, Easing.linear)), sail = seg(t, 32.29, 33.4, io);
  return (<>
    <Cam t={t} keys={K11} fovKick={[31.09]} />
    <Harbour t={t} />
    <Box p={[0, 0.25, 7.5]} s={[40, 0.5, 8]} color="#9a8a6a" line={2} />
    <Ship p={[x, KEEL, -12]} t={t} sail={sail} billow={0.3 * sail} />
    {crowd.map((lk, i) => <Person key={i} p={[-4.4 + i * 1.25, 0.5, 4.6 + (i % 2) * 0.7]} h={2.2} look={lk} f={f + i * 6} pose={{ mood: t > 31.09 ? (i % 2 ? "laugh" : "grin") : "smile", arms: t > 31.09 ? "up" : "down", armK: seg(t, 31.09 + i * 0.05, 31.4 + i * 0.05), air: t > 31.3 ? Math.max(0, Math.sin((t - 31.3) * 7 + i)) * 0.3 : 0 }} />)}
    <Flag p={[5.4, 2.4, 4.0]} s={1.4} t={t} /><Cyl p={[5.4, 1.3, 4.0]} rt={0.05} h={2.0} color="#d8c8a0" line={2} />
  </>);
};

/* ---- the sinking: one heel curve for S12–S15 ---- */
const heel = (t: number) => t < 36.4 ? 0.05 * seg(t, 34.8, 36.4, io) : t < 37.4 ? lerp(0.05, 0.3, seg(t, 36.4, 37.2, io)) : t < 39.6 ? 0.3 + 0.03 * Math.sin((t - 37.4) * 2) : lerp(0.3, 1.05, seg(t, 39.6, 42.3, Easing.in(Easing.quad)));
const Wind: React.FC<{ t: number; k: number }> = ({ t, k }) => k <= 0 ? null : (<>{Array.from({ length: 12 }, (_, i) => { const u = ((t * 0.9 + i * 0.29) % 1); return <Box key={i} p={[-6 + (i * 2.3) % 12, 3 + (i * 1.7) % 8, -12 + u * 20]} s={[0.04, 0.04, 2.4]} color="#ffffff" line={0} />; })}</>);

/* =================== S12 34.2 – 37.3  a gentle breeze hits her sails. She leans =================== */
const K12: Key[] = [{ t: 34.0, pos: [12, 3.4, 13], look: [0, 5, -2], fov: 54 }, { t: 37.5, pos: [9, 2.6, 11], look: [0, 4.2, -2], fov: 50 }];
const S12 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K12} fovKick={[36.56]} />
  <Harbour t={t} />
  <Ship p={[0, KEEL, -2]} t={t} sail={1} billow={lerp(0.3, 1.2, seg(t, 34.76, 35.6))} roll={heel(t)} />
  <Wind t={t} k={seg(t, 34.36, 34.8)} />
</>);

/* =================== S13 37.3 – 39.6  water pours through the open gunports =================== */
const K13: Key[] = [{ t: 37.1, pos: [3.6, 1.4, 6.6], look: [0.4, 0.6, 1.2], fov: 48 }, { t: 39.8, pos: [1.4, 1.1, 5.2], look: [-0.6, 0.6, 1.4], fov: 44 }];
const S13 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K13} />
  <Harbour t={t} city={false} />
  <Ship p={[0, KEEL, -0.5]} t={t} sail={1} billow={1.1} roll={heel(t)} pour={seg(t, 37.41, 38.62)} />
  {Array.from({ length: 10 }, (_, i) => <Ball key={i} p={[-3.4 + i * 0.8, 0.08 + Math.abs(Math.sin(t * 5 + i)) * 0.15, 1.7 + (i % 2) * 0.2]} r={0.16} color="#e4f6ff" ink={0.02} />)}
</>);

/* =================== S14 39.6 – 42.5  she leans further, and she never comes back up =================== */
const K14: Key[] = [{ t: 39.4, pos: [3, 2.6, 13], look: [-1, 3.6, -8], fov: 52 }, { t: 42.7, pos: [1.6, 2.2, 11.6], look: [-1, 2.6, -8], fov: 50 }];
const KT: Key[] = [{ t: 0, pos: [26, 2.6, -3.5], look: [-1, 3.8, -6.2], fov: 50 }]; // thumbnail: from the bow side so the heel reads, no onlookers
const S14 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={THUMB ? KT : K14} fovKick={THUMB ? [] : [41.53]} />
  <Harbour t={t} />
  <Box p={[0, 0.25, 7.5]} s={[40, 0.5, 8]} color="#9a8a6a" line={2} />
  <Ship p={[-1, KEEL - 0.4 * seg(t, 40.5, 42.5), -9]} t={t} sail={1} billow={1.0} roll={heel(t)} pour={1} />
  {crowd.slice(0, 6).map((lk, i) => THUMB ? null : <Person key={i} p={[-3.6 + i * 1.45, 0.5, 4.4 + (i % 2) * 0.7]} h={2.2} look={lk} f={f + i * 6} pose={{ mood: t > 40.39 ? "shock" : "worry", arms: t > 40.39 ? "head" : "down", armK: seg(t, 40.39 + i * 0.06, 40.7 + i * 0.06), lookX: -0.2 }} />)}
</>);

/* =================== S15 42.5 – 48.6  less than a mile from shore she sinks in minutes; around 30 people with her =================== */
const K15: Key[] = [{ t: 42.3, pos: [0, 3.4, 12], look: [0, 2.4, -26], fov: 46 }, { t: 45.5, pos: [0.4, 3.0, 10.5], look: [0, 1.8, -26], fov: 40 }, { t: 48.8, pos: [-0.6, 3.6, 12], look: [0, 1.6, -26], fov: 44 }];
const S15 = ({ t, f }: Ctx) => {
  const sink = seg(t, 44.4, 47.6, Easing.in(Easing.quad)), gone = t > 47.6;
  return (<>
    <Cam t={t} keys={K15} />
    <Harbour t={t} />
    <Box p={[0, 0.25, 7.5]} s={[40, 0.5, 8]} color="#9a8a6a" line={2} />
    {!gone ? <Ship p={[0, KEEL - 0.4 - sink * 12, -28]} t={t} sail={1} billow={0.6} roll={1.05 + sink * 0.25} pitch={sink * 0.15} /> : null}
    {t > 46.6 ? Array.from({ length: 8 }, (_, i) => { const u = ((t - 46.6) * 0.8 + i * 0.13) % 1; return <Ball key={i} p={[Math.sin(i * 2.4) * 2.6, 0.05 + u * 0.2, -28 + Math.cos(i * 1.7) * 1.4]} r={0.3 * (1 - u) + 0.1} color="#e4f6ff" ink={0.02} />; }) : null}
    {t > 45.6 ? <Box p={[0, 0.02, -28]} s={[7 * seg(t, 45.6, 48.5), 0.02, 2.4 * seg(t, 45.6, 48.5)]} color="#cfeeff" line={0} /> : null}
    {[[-9, -18, 0.6], [8, -16, -0.7], [-4, -12, 0.3]].map(([x, z, y], i) => { const k = seg(t, 43.0 + i * 0.4, 48.6, Easing.linear); return <Rowboat key={i} p={[lerp(x, x * 0.35, k), 0, lerp(z, -24, k)]} yaw={y + Math.PI / 2} s={1.2} oar={t * 6 + i} />; })}
    {crowd.slice(1, 7).map((lk, i) => <Person key={i} p={[-3.8 + i * 1.5, 0.5, 4.3 + (i % 2) * 0.7]} h={2.2} look={lk} f={f + i * 6} pose={{ mood: t > 45.57 ? (i % 2 ? "gulp" : "shock") : "worry", arms: t > 45.57 && i % 2 ? "head" : i === 2 ? "point" : "down", armK: i === 2 ? 1 : seg(t, 45.57, 45.9) }} />)}
  </>);
};

/* =================== S16 48.6 – 51.8  she sat on the seabed for 333 years =================== */
const K16: Key[] = [{ t: 48.4, pos: [9, 3.2, 10], look: [-1, 1.6, -3], fov: 50 }, { t: 52.0, pos: [5, 2.6, 8.6], look: [-1.6, 1.8, -3], fov: 46 }];
const S16 = ({ t }: Ctx) => {
  const g = seg(t, 48.74, 51.5, Easing.linear), cyc = 0.5 + 0.5 * Math.cos((t - 48.6) * 6.3);
  return (<>
    <Cam t={t} keys={K16} />
    <ambientLight intensity={0.75 + cyc * 0.35} /><directionalLight position={[0, 12, 4]} intensity={0.5 + cyc * 0.4} color="#9fd8ff" />
    <Box p={[0, -0.1, -4]} s={[60, 0.2, 40]} color="#b8a878" line={0} />
    {Array.from({ length: 14 }, (_, i) => <Ball key={i} p={[-14 + (i * 3.7) % 28, 0.05, -14 + (i * 5.3) % 18]} r={0.4 + (i % 3) * 0.2} s={[1.4, 0.5, 1]} color="#8a8a7a" ink={0.03} />)}
    <Ship p={[-1, -0.6 - g * 0.3, -3]} yaw={0.35} t={t} roll={0.16} pitch={0.03} sail={0} mast={0.45} flags={false} />
    {Array.from({ length: 9 }, (_, i) => <Weed key={i} p={[-6 + i * 1.5, 0, 0.5 + (i % 3) * 0.6]} h={(0.3 + (i % 3) * 0.25) * (0.3 + g * 1.4)} t={t + i} />)}
    {[0, 1, 2, 3].map((i) => <Fish key={i} p={[-8 + ((t * (1 + i * 0.3) * 1.6 + i * 4) % 16), 2.2 + i * 0.9, -1 + i * 0.6]} color={["#ffb030", "#ff7a4a", "#ffd24a", "#7ad4ff"][i]} />)}
    {[-4, 0.5, 5].map((x, i) => <Shaft key={i} p={[x, 6, -2]} s={[1.6, 12]} rot={[0, 0, 0.2]} color="180,230,255" o={0.18 + cyc * 0.12} />)}
    <Dust t={t} n={18} area={[8, 7, 4]} color="rgba(210,240,255,.7)" fall />
  </>);
};

/* =================== S17 51.8 – end  all because nobody wanted to give the king bad news =================== */
const K17: Key[] = [{ t: 51.6, pos: [0.8, 5.6, 6.2], look: [0, 1.4, -0.4], fov: 52 }, { t: 54.6, pos: [0.0, 3.6, 3.0], look: [-0.2, 1.1, -0.1], fov: 46 }];
const S17 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K17} fovKick={[53.67]} />
  <Office t={t} f={f} dim={0.6} away={1} worry={false} tip={seg(t, 53.5, 54.0, Easing.in(Easing.quad))} />
</>);

export const VA_FRAMES = 1635;
const CUTS = [0, 3.0, 4.74, 7.24, 11.28, 15.0, 17.5, 20.5, 23.4, 27.4, 31.0, 34.2, 37.3, 39.6, 42.5, 48.6, 51.8, VA_FRAMES / 30];
const TINT = ["rgba(255,200,120,.04)", "rgba(80,140,220,.05)", "rgba(255,200,120,.04)", "rgba(255,170,80,.05)", "rgba(255,200,80,.06)", "rgba(255,150,60,.08)", "rgba(80,120,220,.05)", "rgba(255,170,80,.08)", "rgba(120,90,60,.1)", "rgba(255,200,120,.05)", "rgba(255,210,120,.05)", "rgba(80,160,255,.05)", "rgba(40,120,220,.07)", "rgba(60,80,160,.08)", "rgba(40,60,120,.12)", "rgba(10,60,120,.18)", "rgba(20,20,60,.2)"];
export const Vasa: React.FC<{ noCaps?: boolean; thumb?: boolean }> = ({ noCaps, thumb }) => {
  THUMB = !!thumb;
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17];
  const tr = ["ghost", "whip", "zoom", "ghost", "flash", "whip", "ghost", "zoom", "ghost", "flash", "ghost", "whip", "zoom", "ghost", "ghost", "flash", "ghost"] as const;
  const bg = ["#8ec8f0", "#8ec8f0", "#8ec8f0", "#8ec8f0", "#8ec8f0", "#2a1a10", "#8ec8f0", "#3a2a1a", "#3a2a1a", "#8ec8f0", "#8ec8f0", "#9ed0f4", "#9ed0f4", "#8ab8dc", "#7aa8cc", "#0e3a5a", "#1a120c"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
