// "The Romanian Box" (Victor Lustig) — 9:16 720x1280 30fps, 10 scenes.
// S1 bank teller cage: bills held up to the hanging lamp, checked, "Both genuine."   S2 lobby: buyer's hands shake (push-in).
// S3 flashback hotel room: clock spins back, Lustig slides paper into the mahogany box, brass rollers glint, "wait".
// S4 street by the bank: Lustig shrugs, two bills, street clock races, a snail on the bench, taxi pulls up.
// S5 dark stage: tiny buyer under the giant box, cash towers rise, bank flips APPROVED, push-in to his eyes.
// S6 night street: cash tossed to Lustig, buyer lifts the box and walks home (follow cam).
// S7 kitchen night->dawn: paper fed in, clock races, sun rises, blank sheet out, jump-back.
// S8a dawn road: taxi shrinks to the horizon.  S8b blueprint x-ray: hidden compartment, Lustig closes it.  S9 museum: box prints TRUST.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, CanvasPlane, Surface, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Clock, Sign, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Shaft, Plant, Shelf, Frame, WindowCity, Lamp, Chair, Cabinet, Rug, Dust } from "../style/props";
import { Cam, Key, FaceGroup, hand, Curtain, SpotCone, Building, StreetLamp, StreetSign, Taxi, Hydrant, Bench, Bin, Barrier, HangLamp, Mug, Stars } from "../style/extra";
import { Bill, CashBrick, MoneyBox } from "../style/money";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";
import WORDS from "../../public/words.json";
import AI from "./romanianbox-ai-starts.json";
// Scenes were timed on the AI-voice word starts (AI); warp the real voiceover's time onto them word by word.
const NS = (WORDS as { start: number }[]).map((w) => w.start), OS = AI as number[];
const warp = (tn: number) => { if (tn <= NS[0]) return tn; let i = 0; while (i < NS.length - 2 && tn >= NS[i + 1]) i++; const k = (tn - NS[i]) / Math.max(1e-3, NS[i + 1] - NS[i]); return i >= NS.length - 2 && tn >= NS[NS.length - 1] ? OS[OS.length - 1] + tn - NS[NS.length - 1] : OS[i] + k * (OS[i + 1] - OS[i]); };

const WALK = 3.4;
type Ctx = { t: number; f: number };
const teller: Look = { skin: "#f7d4b5", body: "#2e7d6b", outfit: "blazer", shirt: "#ffffff", hair: "bob", hairColor: "#3a2214", glasses: true, badge: "#ffc23a", shoe: "#2a1a12" };
const buyer: Look = { skin: "#fbe3c8", body: "#5f78b0", outfit: "suit", tie: "#a8202e", shirt: "#ffffff", hair: "short", hairColor: "#5a3420", hat: "#3b2a1a", shoe: "#2a1a12" };
const lustig: Look = { skin: "#f1d0b0", body: "#1d1b2e", outfit: "suit", tie: "#e0ad3a", shirt: "#f4f4f4", hair: "swept", hairColor: "#151020", shoe: INK };
const extras: Look[] = [
  { skin: "#c98e62", body: "#8a5a32", outfit: "suit", tie: "#1d2f66", hair: "grey", hat: "#2a1a12" },
  { skin: "#fbe3c8", body: "#b33a5a", outfit: "blazer", shirt: "#fff", hair: "bob", hairColor: "#1a1010" },
];
const mixK = (a: [number, number], b: [number, number], k: number): [number, number] => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const io = Easing.inOut(Easing.sin);
const Pillar: React.FC<{ p: V3; h?: number; c?: string }> = ({ p, h = 9, c = "#efe6d2" }) => (<group position={p}><Box p={[0, 0.2, 0]} s={[1.2, 0.4, 1.2]} color={c} /><Cyl p={[0, h / 2, 0]} rt={0.42} h={h} color={c} /><Box p={[0, h - 0.2, 0]} s={[1.2, 0.4, 1.2]} color={c} /></group>);

/* =================== S1 0 – 5.70  teller checks the bills =================== */
const K1: Key[] = [
  { t: 0, pos: [0.2, 2.4, 6.4], look: [0, 3.6, -1.2], fov: 58 },
  { t: 2.7, pos: [0.5, 3.2, 5.8], look: [0, 3.4, -1.2], fov: 56 },
  { t: 4.1, pos: [0.9, 3.6, 6.6], look: [0, 2.9, -1.2], fov: 56 },
  { t: 5.8, pos: [0.3, 3.6, 5.6], look: [0, 2.9, -1.2], fov: 52 },
];
const S1 = ({ t, f }: Ctx) => {
  const P: V3 = [0, 0.7, -1.2], h = 3.4;
  const up = seg(t, 0.96, 1.7, io) * (1 - seg(t, 2.75, 3.2, io)), chk = seg(t, 2.75, 3.2, io) * (1 - seg(t, 4.14, 4.5, io)), give = seg(t, 4.69, 5.1, Easing.out(Easing.back(1.6)));
  let R: [number, number] = [0.14, 0.5];
  R = mixK(R, [0.2, 0.93], up); R = mixK(R, [0.2, 0.74], chk); R = mixK(R, [0.24, 0.58], give);
  const L: [number, number] = [-R[0], R[1]];
  const look = t > 2.8 && t < 4.1 ? Math.sin((t - 2.8) * 5) : 0;
  return (<>
    <Cam t={t} keys={K1} />
    <Lights warm="#ffe7b8" />
    <Floor kind="marble" a="#e7dcc8" b="#cdbf9f" />
    <WallDoor z={-4} W={22} kind="plain" a="#2e6f62" b="#2a6458" base="#1c3f37" />
    <WindowCity p={[-3.4, 5.2, -3.9]} s={[2.4, 3.2]} />
    <group position={[3.4, 3.4, -3.85]} rotation={[Math.PI / 2, 0, 0]}><Cyl p={[0, 0, 0]} rt={1.5} h={0.3} color="#b8bcc8" /><Cyl p={[0, 0.2, 0]} rt={1.0} h={0.2} color="#9aa0b4" /><Cyl p={[0, 0.35, 0]} rt={0.22} h={0.3} color="#e0ad3a" /></group>
    {[0, 1, 2].map((i) => <Box key={i} p={[3.4, 3.4, -3.4]} s={[1.9, 0.08, 0.08]} rot={[0, 0, i * 1.05]} color="#e0ad3a" line={2} />)}
    <Clock p={[0, 6.4, -3.9]} r={0.7} t={t + 30} />
    <Frame p={[-1.6, 4.2, -3.9]} s={[1.2, 1.5]} art={2} />
    <HangLamp p={[0, 5.6, -0.6]} color="#1d7a4a" />
    <Glow p={[0, 4.6, -0.8]} r={1.8 * (0.6 + up * 0.6)} color="rgba(255,236,160,1)" o={0.45 + up * 0.4} />
    <Shaft p={[-2.6, 3.4, -2.2]} s={[1.6, 7]} rot={[0, 0, 0.5]} />
    <Plant p={[-5, 0, -3]} s={1.2} /><Plant p={[5.2, 0, -2.6]} />
    <Cabinet p={[-3.6, 0, -3.3]} />
    {/* teller */}
    <Box p={[0, 0.35, -1.4]} s={[9, 0.7, 2.0]} color="#5a3a24" /><Person p={P} sy={0.7} h={h} look={teller} f={f} pose={{ mood: t < 4.14 ? (up > 0.5 ? "deadpan" : "smile") : t < 4.69 ? "smile" : "grin", armR: R, armL: L, lookX: look, tilt: up * -0.04 }} />
    <FaceGroup p={P}>
      <Bill p={hand(h, R, 0, false, 0.2).map((v, i) => (i === 1 ? v + 0.12 : v)) as V3} s={0.95} rot={[0, 0, 0.15]} />
      <Bill p={hand(h, L, 0, false, 0.22).map((v, i) => (i === 1 ? v + 0.12 : v)) as V3} s={0.95} rot={[0, 0, -0.15]} />
      {give > 0 ? <Glow p={[0, R[1] * h + 0.1, 0.3]} r={1.4 * give} color="rgba(120,255,150,1)" o={0.5 * give} /> : null}
    </FaceGroup>
    {/* counter + brass cage */}
    <Box p={[0, 0.8, 0.2]} s={[9, 1.6, 0.9]} color="#6b3a1e" /><Box p={[0, 1.65, 0.2]} s={[9.2, 0.12, 1.1]} color="#e8e0cc" />
    {[-4, -3.4, -2.8, -2.2, -1.6, 1.6, 2.2, 2.8, 3.4, 4].map((x) => <Cyl key={x} p={[x, 2.75, 0.5]} rt={0.04} h={2.2} color="#e0ad3a" line={2} />)}
    <Box p={[0, 3.9, 0.5]} s={[9, 0.12, 0.12]} color="#e0ad3a" line={2} />
    <Sign p={[2.6, 2.05, 0.66]} s={[1.3, 0.42]} text="TELLER 2" bg="#1d3b33" fg="#ffd76a" size={46} />
    <CashBrick p={[-2.8, 1.83, 0.1]} /><CashBrick p={[-2.7, 2.06, 0.1]} rot={[0, 0.2, 0]} /><CashBrick p={[-3.6, 1.83, 0.2]} rot={[0, -0.3, 0]} />
    <Cyl p={[1.6, 1.82, 0.2]} rt={0.12} h={0.22} color="#1b1b2a" /><Box p={[1.75, 2.1, 0.2]} s={[0.03, 0.45, 0.03]} rot={[0, 0, -0.3]} color="#f4f4f4" line={1} />
    <Pillar p={[-4.6, 0, 1.8]} /><Pillar p={[4.8, 0, 1.6]} />
    <Dust t={t} area={[6, 5, 3]} />
  </>);
};

/* =================== S2 5.70 – 7.64  the buyer's hands shake =================== */
const K2: Key[] = [
  { t: 5.5, pos: [0.9, 2.2, 7.2], look: [0, 1.5, 0], fov: 52 },
  { t: 7.8, pos: [0.3, 2.7, 4.6], look: [0, 1.9, 0], fov: 46 },
];
const S2 = ({ t, f }: Ctx) => {
  const sh = t > 6.6;
  return (<>
    <Cam t={t} keys={K2} fovKick={[6.99]} />
    <Lights warm="#ffe0a8" />
    <Floor kind="marble" a="#2b3f7a" b="#22346a" />
    <WallDoor z={-5} W={24} kind="plain" a="#24305e" b="#202a54" base="#141b3a" />
    <WindowCity p={[0, 5, -4.9]} s={[4.4, 4]} />
    <Pillar p={[-3.4, 0, -3.6]} c="#e9dfc6" /><Pillar p={[3.4, 0, -3.6]} c="#e9dfc6" /><Pillar p={[-6.2, 0, -1.2]} c="#e9dfc6" />
    <HangLamp p={[-2.6, 6.4, -2]} color="#e0ad3a" /><HangLamp p={[2.6, 6.4, -2]} color="#e0ad3a" />
    <Person p={[-2.2, 0, -3]} h={3.2} look={extras[0]} f={f + 20} pose={{ mood: "deadpan", lookX: 1 }} />
    <Person p={[2.4, 0, -3.2]} h={3.0} look={extras[1]} f={f + 50} pose={{ mood: "smile", lookX: -1 }} />
    <Barrier p={[-2.2, 0, -1.8]} /><Barrier p={[2.4, 0, -1.8]} />
    <Plant p={[-4.6, 0, -4]} s={1.3} /><Plant p={[4.6, 0, -4]} s={1.3} />
    <Clock p={[0, 7.4, -4.85]} r={0.6} t={t + 30} />
    <Person p={[0, 0, 0]} h={3.4} look={buyer} f={f} pose={{ mood: sh ? "grin" : "shock", nerv: sh ? 0.95 : 0.2, sweat: sh ? 1 : 0.3, armR: [0.1, 0.52], armL: [-0.1, 0.52], hunch: sh ? 0.3 : 0 }} />
    <Box p={[0, 0.8, 3.0]} s={[6, 1.6, 0.6]} color="#6b3a1e" /><Box p={[0, 1.65, 3.0]} s={[6.2, 0.12, 0.8]} color="#e8e0cc" />
    <Dust t={t} area={[6, 5, 3]} />
  </>);
};

/* =================== S3 7.64 – 14.40  flashback: paper into the box =================== */
const K3: Key[] = [
  { t: 7.4, pos: [0.0, 5.1, -1.0], look: [0, 5.2, -3.9], fov: 50 },
  { t: 8.4, pos: [0.2, 4.8, 0.6], look: [-0.2, 4.4, -3.9], fov: 52 },
  { t: 9.2, pos: [0.6, 3.2, 7.4], look: [0.2, 1.6, 0], fov: 56 },
  { t: 11.1, pos: [0.9, 2.3, 3.4], look: [0.1, 1.6, 0.2], fov: 50 },
  { t: 12.7, pos: [0.4, 2.0, 2.8], look: [0.1, 1.55, 0.3], fov: 46 },
  { t: 13.5, pos: [1.0, 3.4, 7.4], look: [0.6, 1.7, 0], fov: 56 },
  { t: 14.6, pos: [1.2, 3.4, 7.6], look: [0.6, 1.7, 0], fov: 56 },
];
const S3 = ({ t, f }: Ctx) => {
  const clockT = 60 - 70 * seg(t, 7.64, 8.7, io);
  const feed = seg(t, 9.65, 10.7, io), wait = seg(t, 13.41, 13.7, Easing.out(Easing.back(2)));
  const LP: V3 = [-0.9, 0, -1.6], h = 3.4;
  const push: [number, number] = feed > 0 && feed < 1 ? [lerp(0.3, 0.36, feed), 0.44] : [0.16, 0.4];
  return (<>
    <Cam t={t} keys={K3} />
    <Lights warm="#ffd59a" />
    <Floor kind="plank" a="#8a4a28" b="#7a3f22" unit={2} />
    <WallDoor z={-4} W={22} kind="wood" a="#b2713d" b="#a2662f" door={{ x: 5.2, w: 2.4, h: 4.2 }} base="#5a2e18" />
    <SideWall x={-7} kind="wood" a="#a5653a" b="#985a30" />
    <Clock p={[0, 5.2, -3.9]} r={0.8} t={clockT} speed={1} />
    <WindowCity p={[-3.4, 4.2, -3.9]} s={[2.6, 3]} dusk /><Curtain p={[-5.0, 4.2, -3.85]} s={[0.9, 3.6]} color="#7a1428" /><Curtain p={[-1.8, 4.2, -3.85]} s={[0.9, 3.6]} color="#7a1428" />
    <Frame p={[2.6, 4.6, -3.9]} s={[1.4, 1.1]} art={1} />
    <Shelf p={[-5.6, 0, -3.4]} w={2} rows={4} seed={3} />
    <Lamp p={[-3.6, 0, -2.8]} /><Plant p={[3.4, 0, -3.2]} />
    <Box p={[3.4, 0.4, -1.6]} s={[1.4, 0.8, 0.6]} color="#7a4a2a" /><Box p={[3.4, 0.85, -1.6]} s={[0.4, 0.1, 0.1]} color="#e0ad3a" line={2} />
    <group position={[-4.6, 0, -1.2]}><Cyl p={[0, 1.7, 0]} rt={0.05} h={3.4} color="#4e1a0c" /><Ball p={[0.22, 3.3, 0]} r={0.28} color="#3b2a1a" /></group>
    <Rug p={[0, 0.02, 0.2]} s={[5, 3.4]} a="#9a2b2b" b="#c8902a" />
    <Desk p={[0, 0, 0.1]} w={3} top="#5a2a16" leg="#3e1c0e" />
    <MoneyBox p={[0.2, 1.1, 0.0]} s={0.9} feed={Math.max(0.001, feed)} glint={seg(t, 12.26, 12.5) * (1 - seg(t, 12.9, 13.3))} spin={(t - 9.65) * 6 * (feed > 0 && feed < 1 ? 1 : 0.15)} />
    <Mug p={[-1.0, 1.1, 0.4]} />
    <Chair p={[2.0, 0, -0.9]} rotY={-0.4} color="#6b2a17" />
    <Person p={LP} h={h} look={lustig} f={f} pose={{ mood: t < 13.4 ? "smile" : "deadpan", armR: wait > 0 ? mixK(push, [0.3, 0.82], wait) : push, armL: [-0.14, 0.42], lookX: 1 }} />
    <Person p={[2.7, 0, 0.6]} h={3.4} look={buyer} f={f + 9} pose={{ mood: t < 11 ? "deadpan" : t < 13.5 ? "smile" : "worry", lookX: -1, arms: "chest", armK: 0.7 }} />
    <Dust t={t} area={[6, 5, 3]} />
  </>);
};

/* =================== S4 14.40 – 22.08  "too slow", needs cash fast =================== */
const K4: Key[] = [
  { t: 14.2, pos: [-1.6, 2.8, 6.6], look: [-0.4, 2.3, 0], fov: 56 },
  { t: 16.4, pos: [-1.0, 2.8, 6.0], look: [-0.6, 2.4, 0], fov: 54 },
  { t: 17.4, pos: [1.0, 3.4, 6.8], look: [1.6, 3.4, -1], fov: 54 },
  { t: 18.8, pos: [0.6, 1.9, 3.6], look: [0.4, 1.0, -0.8], fov: 50 },
  { t: 20.5, pos: [-1.0, 3.0, 7.4], look: [-2.0, 2.0, -2], fov: 56 },
  { t: 22.3, pos: [-1.2, 3.0, 6.8], look: [-2.0, 2.0, -2], fov: 54 },
];
const taxiX = (t: number) => lerp(-16, -3.2, Easing.out(Easing.cubic)(clamp((t - 19.9) / 1.2)));
const S4 = ({ t, f }: Ctx) => {
  const P: V3 = [-1.2, 0, 0.6], h = 3.4;
  const shrug = seg(t, 15.11, 15.4, Easing.out(Easing.back(2))) * (1 - seg(t, 16.3, 16.55));
  const two = seg(t, 16.55, 16.85, Easing.out(Easing.back(1.8))) * (1 - seg(t, 18.5, 18.75));
  const pt = seg(t, 20.74, 21.0, Easing.out(Easing.back(1.6)));
  const R: [number, number] = [0.26, 0.76];
  const snail = 0.2 + 0.35 * seg(t, 18.6, 22, Easing.linear);
  return (<>
    <Cam t={t} keys={K4} />
    <Lights warm="#fff4dc" />
    <Floor kind="tile" a="#c9cbd6" b="#b8bac8" unit={1.6} />
    <Box p={[0, 0.01, -3.4]} s={[44, 0.04, 3.2]} color="#3a3d4a" line={0} />
    {[-14, -10, -6, -2, 2, 6, 10].map((x) => <Box key={x} p={[x, 0.04, -3.4]} s={[1.8, 0.02, 0.14]} color="#ffd23a" line={0} />)}
    <Box p={[0, 0.1, -1.7]} s={[44, 0.2, 0.25]} color="#9a9cab" line={2} />
    <Building p={[-2.6, 0, -8]} s={[7, 8, 2]} color="#e8dcc0" seed={2} lit={0.1} />
    <Sign p={[-2.6, 6.6, -6.9]} s={[4.2, 0.8]} text="NATIONAL BANK" bg="#e8dcc0" fg="#2a3a6a" size={64} frame="#8a7a5a" />
    {[-5.2, -3.6, -1.6, 0].map((x) => <Pillar key={x} p={[x, 0, -6.8]} h={5.6} />)}
    <Building p={[5, 0, -8.5]} s={[5, 11, 2]} color="#c46a4a" seed={5} lit={0.2} /><Building p={[-10, 0, -8.5]} s={[5, 10, 2]} color="#6a8ac4" seed={7} lit={0.2} />
    <StreetLamp p={[-5, 0, -1.3]} on={0} /><StreetSign p={[-7.2, 0, -1.2]} a="WALL ST" b="BROAD ST" /><Hydrant p={[5.2, 0, 0.6]} /><Bin p={[-6, 0, 0]} />
    <Plant p={[4.2, 0, -1.0]} s={1.1} /><Plant p={[-3.4, 0, -1.0]} s={0.9} />
    <group position={[3.2, 0, -0.9]}><Cyl p={[0, 2.2, 0]} rt={0.1} h={4.4} color="#2b3350" /><Ball p={[0, 4.4, 0]} r={0.15} color="#e0ad3a" /><Clock p={[0, 5.0, 0.08]} r={0.75} t={60 + 22 * seg(t, 17.15, 18.1, io)} speed={1} /></group>
    <Bench p={[0.4, 0, -0.9]} />
    <MoneyBox p={[-0.3, 0.82, -0.9]} s={0.5} />
    <group position={[snail + 0.5, 0.82, -0.75]}><Ball p={[0, 0.16, 0]} r={0.16} color="#d28a3a" /><Box p={[0.05, 0.05, 0]} s={[0.46, 0.08, 0.12]} color="#a9c46a" line={2} /><Cyl p={[0.26, 0.14, 0]} rt={0.015} h={0.14} color={INK} line={0} /></group>
    <Taxi p={[taxiX(t), 0, -3.4]} />
    <Person p={P} h={h} look={lustig} f={f} pose={{ mood: t < 15.1 ? "deadpan" : t < 16.5 ? "worry" : t < 20.7 ? "deadpan" : "smile", arms: pt > 0 ? "point" : "shrug", armK: pt > 0 ? pt : shrug, armR: two > 0 ? R : undefined, armRK: two, tilt: shrug * 0.06, lookX: t > 18.6 && t < 20.5 ? 1 : t > 20.5 ? -1 : 0.4, flip: t > 20.6 }} />
    {two > 0.05 ? <FaceGroup p={P}><Bill p={hand(h, R, 0, false, 0.2).map((v, i) => (i === 1 ? v + 0.14 : v)) as V3} s={0.6} rot={[0, 0, 0.25]} /><Bill p={hand(h, R, 0, false, 0.22).map((v, i) => (i === 0 ? v + 0.1 : i === 1 ? v + 0.1 : v)) as V3} s={0.6} rot={[0, 0, -0.1]} /></FaceGroup> : null}
    <Person p={[1.8, 0, 0.8]} h={3.4} look={buyer} f={f + 13} pose={{ mood: t < 18.6 ? "smile" : t < 20.7 ? "worry" : "gulp", lookX: -1, arms: "chest", armK: 0.6, nerv: t > 20.8 ? 0.3 : 0 }} />
  </>);
};

/* =================== S5 22.08 – 27.91  the price; the bank approved it =================== */
const K5: Key[] = [
  { t: 21.9, pos: [0.4, 1.4, 10.4], look: [-0.2, 2.0, -1], fov: 62 },
  { t: 24.4, pos: [1.4, 2.2, 9.4], look: [1.0, 1.2, -1], fov: 58 },
  { t: 26.2, pos: [2.6, 2.6, 8.2], look: [2.8, 1.2, -1.6], fov: 56 },
  { t: 27.2, pos: [1.8, 2.2, 4.6], look: [1.7, 1.5, 1.2], fov: 46 },
  { t: 28.1, pos: [1.75, 2.15, 4.0], look: [1.7, 1.6, 1.2], fov: 40 },
];
const S5 = ({ t, f }: Ctx) => {
  const n = Math.floor(lerp(0, 9, seg(t, 22.4, 24.0, Easing.linear)));
  const appr = seg(t, 25.9, 26.3, Easing.out(Easing.bounce));
  const eyes = t > 26.99;
  return (<>
    <Cam t={t} keys={K5} fovKick={[22.73]} />
    <Lights warm="#ffd98a" />
    <Floor kind="marble" a="#3a2458" b="#2e1c48" />
    <Curtain p={[0, 5, -6]} s={[20, 10]} color="#4a1e7a" folds={14} />
    <SpotCone p={[-1.2, 9, -1.4]} h={9} r={3.2} color="#ffe6a0" o={0.14} />
    <Glow p={[-1.2, 2.4, -0.6]} r={3.2} color="rgba(255,210,120,1)" o={0.35} />
    <MoneyBox p={[-1.4, 0.25, -1.4]} s={3.3} glint={0.6} />
    <group position={[1.4, 4.0, 0.25]}><Box p={[0, 0.6, 0]} s={[0.02, 1.2, 0.02]} color="#e0ad3a" line={1} /><Sign p={[0, -0.1, 0]} s={[1.6, 0.8]} text="$$,$$$" bg="#fff3d0" fg="#b3122e" size={80} rot={[0, 0, Math.sin(t * 2) * 0.05]} /></group>
    {[0, 1, 2].map((c) => Array.from({ length: Math.max(0, Math.min(3, n - c * 3)) }, (_, i) => <CashBrick key={`${c}${i}`} p={[2.9 + c * 0.82, 0.12 + i * 0.24, 1.6]} rot={[0, (i % 2) * 0.15, 0]} s={1.1} />))}
    <group position={[4.2, 0, -3]}><Box p={[0, 1.2, 0]} s={[3, 2.4, 1.2]} color="#e8dcc0" /><Box p={[0, 2.7, 0]} s={[3.4, 0.5, 1.4]} color="#d8c8a0" />{[-1, -0.35, 0.35, 1].map((x) => <Cyl key={x} p={[x, 1.2, 0.7]} rt={0.14} h={2.3} color="#fffaf0" />)}
      <group position={[0, 3.0, 0.8]} rotation={[-(1 - appr) * Math.PI * 0.5, 0, 0]}><Sign p={[0, -0.55, 0]} s={[2.8, 1.0]} text="APPROVED" bg="#1f9a4a" fg="#ffffff" size={84} /></group></group>
    <SpotCone p={[4.2, 9, -2.6]} h={9} r={2.4} color="#b0ffd0" o={0.08 + 0.1 * appr} />
    <Barrier p={[-1.4, 0, 2.0]} w={4} />
    <Person p={[1.6, 0, 1.2]} h={2.7} look={buyer} f={f} pose={{ mood: t < 22.7 ? "worry" : t < 24.5 ? "gulp" : eyes ? "shock" : "deadpan", sweat: t > 22.7 && t < 24.5 ? 0.8 : 0, lookX: t > 24.6 ? 1 : -1, arms: "chest", armK: 0.5 }} />
    <Dust t={t} area={[7, 5, 3]} />
  </>);
};

/* =================== S6 27.91 – 30.18  pays, carries the box home =================== */
const K6: Key[] = [
  { t: 27.7, pos: [-0.9, 3.0, 9.6], look: [-0.9, 1.4, 0], fov: 58 },
  { t: 29.0, pos: [0.2, 3.0, 9.4], look: [0.3, 1.4, 0], fov: 58 },
  { t: 30.4, pos: [3.0, 3.0, 9.0], look: [3.2, 1.4, 0], fov: 58 },
];
const S6 = ({ t, f }: Ctx) => {
  const h = 3.4, x0 = 0.4, bx = x0 + 3.6 * seg(t, 29.0, 30.4, Easing.linear), walking = t > 29.0;
  const lift = seg(t, 28.6, 29.0, io), P: V3 = [bx, 0, 0.6];
  const throwK = seg(t, 27.92, 28.02, Easing.out(Easing.quad)), fly = clamp((t - 28.02) / 0.45);
  const LP: V3 = [-2.4, 0, 0.4], catchHand: V3 = [LP[0] + 0.28 * h * 0.667 * 0.5, 0.5 * h, LP[2] + 0.2];
  const start: V3 = [x0 - 0.35 * h * 0.5, 0.62 * h, 0.8];
  const cash: V3 = fly < 1 ? [lerp(start[0], catchHand[0], fly), lerp(start[1], catchHand[1], fly) + Math.sin(fly * Math.PI) * 0.9, lerp(start[2], catchHand[2], fly)] : catchHand;
  const bench: V3 = [x0 + 1.3, 0.82, 0.1], carry: V3 = [bx, 0.33 * h, 0.95];
  const boxP: V3 = [lerp(bench[0], carry[0], lift), lerp(bench[1], carry[1], lift) + Math.sin(lift * Math.PI) * 0.15, lerp(bench[2], carry[2], lift)];
  return (<>
    <Cam t={t} keys={K6} />
    <ambientLight intensity={1.0} /><directionalLight position={[3, 7, 5]} intensity={0.9} color="#9ab8ff" /><directionalLight position={[-4, 3, 3]} intensity={0.5} color="#ffc37a" />
    <Stars p={[0, 7, -14]} s={[40, 16]} t={t} top="#060a24" bottom="#1d2a6e" />
    <Ball p={[6, 10, -13.5]} r={0.9} color="#fff6d8" /><Glow p={[6, 10, -13.4]} r={2.6} color="rgba(255,246,200,1)" o={0.5} />
    <Floor kind="tile" a="#3a4270" b="#323a64" unit={1.6} />
    <Box p={[0, 0.01, -3.4]} s={[44, 0.04, 3.2]} color="#1c1e2c" line={0} />
    <Building p={[-6, 0, -8]} s={[5, 9, 2]} color="#3b3f6e" seed={3} lit={0.5} /><Building p={[0, 0, -8.5]} s={[5, 7, 2]} color="#5a3b6e" seed={4} lit={0.6} /><Building p={[7, 0, -8]} s={[6, 8, 2]} color="#6e4a3b" seed={6} lit={0.7} />
    <StreetLamp p={[-4.6, 0, -1.3]} /><StreetLamp p={[4.6, 0, -1.3]} /><Glow p={[-4.6, 4.8, -1.3]} r={1.6} color="rgba(255,220,140,1)" o={0.6} /><Glow p={[4.6, 4.8, -1.3]} r={1.6} color="rgba(255,220,140,1)" o={0.6} />
    <Bench p={[x0 + 1.3, 0, -0.1]} /><Hydrant p={[-5.6, 0, 0.4]} /><Bin p={[7.2, 0, -0.4]} /><Plant p={[2.6, 0, -1.2]} />
    <group position={[8.4, 0, -1.4]}><Box p={[0, 2.2, 0]} s={[2.4, 4.4, 0.2]} color="#7a4a2a" /><Glow p={[0, 2.2, 0.3]} r={1.4} color="rgba(255,200,110,1)" o={0.6} /></group>
    <Person p={LP} h={h} look={lustig} f={f} pose={{ mood: fly >= 1 ? "grin" : "smile", arms: "hold", armK: seg(t, 28.2, 28.45), lookX: 1 }} />
    <CashBrick p={cash} rot={[fly * 6, fly * 3, 0]} s={1.1} />
    <Person p={P} h={h} look={buyer} f={f + 7} pose={{ mood: t < 28.6 ? "smile" : "grin", flip: t < 28.6, armR: t < 28.6 ? mixK([0.2, 0.5], [0.35, 0.66], throwK) : undefined, armRK: t < 28.6 ? 1 : 0, arms: "box", armK: lift, hunch: Math.sin(lift * Math.PI) * 0.7, walk: walking ? (bx - x0) * WALK : undefined, speed: walking ? 0.8 : 0 }} />
    <MoneyBox p={boxP} s={0.5} rotY={walking ? -0.3 : 0} />
  </>);
};

/* =================== S7 30.18 – 34.09  fed paper; six hours later, blank =================== */
const K7: Key[] = [
  { t: 30.0, pos: [0.9, 2.5, 4.4], look: [0.1, 1.6, 0.2], fov: 52 },
  { t: 31.3, pos: [0.9, 3.0, 5.4], look: [0.0, 2.4, -1.5], fov: 54 },
  { t: 31.9, pos: [0.8, 3.8, 7.6], look: [-0.6, 3.8, -3.8], fov: 54 },
  { t: 32.7, pos: [0.8, 2.8, 6.4], look: [0.7, 1.5, 0], fov: 54 },
  { t: 34.3, pos: [1.0, 3.0, 7.2], look: [0.9, 1.6, 0], fov: 54 },
];
const S7 = ({ t, f }: Ctx) => {
  const dawn = seg(t, 31.54, 32.5, io), feed = seg(t, 30.29, 31.0, io), out = seg(t, 32.55, 33.0, Easing.out(Easing.quad));
  const J0 = 33.0, JD = 0.36, jt = clamp((t - J0) / JD), air = t > J0 && t < J0 + JD ? Math.sin(jt * Math.PI) * 0.6 : 0;
  const sq = t < 32.88 ? 0 : t < J0 ? -0.15 : t < J0 + JD ? 0.12 : -0.22 * Math.max(0, 1 - (t - J0 - JD) / 0.2);
  const bx = t < J0 ? 1.0 : lerp(1.0, 1.6, Easing.out(Easing.quad)(jt));
  const sky = (c: CanvasRenderingContext2D, W: number, H: number) => {
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, dawn > 0.5 ? "#4a7ad8" : "#0a1030"); g.addColorStop(1, dawn > 0.5 ? "#ffb070" : "#2a2a6a"); c.fillStyle = g; c.fillRect(0, 0, W, H);

    if (dawn < 0.5) for (let i = 0; i < 30; i++) { c.fillStyle = `rgba(255,255,240,${1 - dawn * 2})`; c.fillRect((i * 97) % W, (i * 53) % (H * 0.7), 3, 3); }
    c.fillStyle = "#ffd25a"; c.beginPath(); c.arc(W * 0.6, H * (1.1 - dawn * 0.7), W * 0.12, 0, 7); c.fill();
    c.fillStyle = "#1a2040"; for (let i = 0; i < 6; i++) c.fillRect(i * W / 6 + 6, H * (0.72 + (i % 3) * 0.06), W / 6 - 12, H);
  };
  return (<>
    <Cam t={t} keys={K7} />
    <ambientLight intensity={lerp(1.0, 1.5, dawn)} /><directionalLight position={[4, 8, 5]} intensity={lerp(0.7, 1.3, dawn)} color={dawn > 0.5 ? "#ffe2c0" : "#9ab8ff"} /><directionalLight position={[-3, 3, 3]} intensity={0.5} color="#ffc37a" />
    <Floor kind="tile" a="#e9e2cf" b="#d6cdb4" unit={1.4} />
    <WallDoor z={-4} W={22} kind="brick" a="#3f6f8a" b="#386480" base="#22303a" />
    <CanvasPlane p={[-0.6, 4.0, -3.92]} s={[3.2, 2.6]} px={[320, 260]} frame="#f4ead0" draw={sky} />
    <Box p={[-0.6, 4.0, -3.88]} s={[0.1, 2.6, 0.08]} color="#f4ead0" line={2} /><Box p={[-0.6, 4.0, -3.88]} s={[3.2, 0.1, 0.08]} color="#f4ead0" line={2} />
    <Clock p={[2.6, 5.2, -3.9]} r={0.6} t={60 + 22 * dawn} speed={1} />
    <Cabinet p={[-4.6, 0, -3.4]} color="#c8d4c0" /><Cabinet p={[-3.0, 0, -3.4]} color="#c8d4c0" /><Shelf p={[4.6, 0, -3.4]} w={2} rows={3} seed={8} />
    <HangLamp p={[0, 6.6, 0]} color="#c0643a" o={1 - dawn * 0.6} />
    <Plant p={[3.2, 0, -3.0]} /><Rug p={[0, 0.02, 0.4]} s={[5, 3]} a="#2f6b5e" b="#e0ad3a" />
    <Desk p={[0, 0, 0.1]} w={3} top="#8a5a32" leg="#5a3a20" />
    <MoneyBox p={[-0.1, 1.1, 0.0]} s={0.9} feed={Math.max(0.001, feed)} out={out} spin={(t - 30) * (feed < 1 ? 5 : out > 0 && out < 1 ? 5 : 0)} />
    <Mug p={[-1.1, 1.1, 0.5]} color="#e0ad3a" /><Box p={[1.0, 1.16, 0.4]} s={[0.7, 0.12, 0.5]} color="#fbfaf4" line={2} />
    <Chair p={[-2.2, 0, 0.6]} rotY={0.6} color="#2f6b5e" />
    <Person p={[bx, air, -1.25]} sy={0} h={3.4} look={buyer} f={f} pose={{ mood: t < 31.5 ? "grin" : t < 32.9 ? "smile" : "shock", armL: t < 31.1 ? [-0.3, 0.44] : undefined, armLK: t < 31.1 ? 1 : 0, arms: t > 33.3 ? "head" : "chest", armK: t > 33.3 ? seg(t, 33.3, 33.5) : 0.4, squash: sq, air: air > 0 ? 1 : 0, nerv: t > 33.4 ? 0.6 : 0, sweat: t > 33.3 ? 1 : 0, lookX: -1 }} />
    <Dust t={t} area={[5, 4, 3]} />
  </>);
};

/* =================== S8a 34.09 – 35.62  Lustig long gone =================== */
const K8a: Key[] = [{ t: 33.9, pos: [0.6, 1.4, 8], look: [0, 1.6, -20], fov: 50 }, { t: 35.8, pos: [0.3, 1.6, 6.6], look: [0, 1.6, -20], fov: 46 }];
const S8a = ({ t }: Ctx) => {
  const z = lerp(-1, -34, Easing.in(Easing.quad)(clamp((t - 34.0) / 1.4)) * 0.6 + clamp((t - 34.0) / 1.4) * 0.4);
  return (<>
    <Cam t={t} keys={K8a} />
    <Lights warm="#ffc59a" />
    <Stars p={[0, 10, -60]} s={[120, 30]} t={t} top="#3a2a6e" bottom="#ff9a6a" n={40} />
    <Glow p={[0, 1.5, -58]} r={14} color="rgba(255,190,120,1)" o={0.7} />
    <Floor kind="tile" a="#d0a890" b="#c49c84" w={80} d={80} />
    <Box p={[0, 0.02, -30]} s={[5, 0.04, 80]} color="#4a3a52" line={0} />
    {Array.from({ length: 14 }, (_, i) => <Box key={i} p={[0, 0.05, 4 - i * 5]} s={[0.16, 0.02, 2]} color="#ffe6a0" line={0} />)}
    {[-1, 1].flatMap((s) => [0, 1, 2, 3].map((i) => <Building key={`${s}${i}`} p={[s * (7 + (i % 2)), 0, -4 - i * 9]} s={[4, 6 + (i % 3) * 2, 6]} color={i % 2 ? "#a85a6a" : "#6a5aa8"} face={s < 0 ? "+x" : "-x"} seed={i + 1} lit={0.15} />))}
    {[-1, 1].flatMap((s) => [0, 1, 2].map((i) => <StreetLamp key={`l${s}${i}`} p={[s * 3.2, 0, -2 - i * 10]} on={0.3} flip={s > 0} />))}
    <Taxi p={[0.6, 0, z]} rotY={Math.PI / 2} />
    {[0, 1, 2, 3].map((i) => { const a = clamp((t - 34.1 - i * 0.2) / 0.8); return a > 0 && a < 1 ? <Ball key={i} p={[0.6 + Math.sin(i) * 0.4, 0.4 + a * 0.8, z + 2.4 + a * 1.5]} r={0.3 + a * 0.5} color="#e8d8d0" /> : null; })}
    <Hydrant p={[-3.4, 0, 2]} /><Bin p={[3.6, 0, 1.2]} />
    <Box p={[-2.0, 0.03, 3.2]} s={[0.06, 0.04, 0.06]} color={INK} line={0} />
    <group position={[-1.6, 0.06, 2.6]} rotation={[-Math.PI / 2, 0, 0.4]}><Bill p={[0, 0, 0]} s={0.6} /></group>
  </>);
};

/* =================== S8b 35.62 – 40.69  x-ray: the two hidden bills =================== */
const K8b: Key[] = [
  { t: 35.4, pos: [0, 3.6, 10.0], look: [0.6, 1.2, -0.5], fov: 56 },
  { t: 37.2, pos: [0.3, 3.2, 7.4], look: [0.2, 1.1, -0.3], fov: 52 },
  { t: 38.5, pos: [1.4, 3.2, 8.4], look: [1.2, 1.3, 0], fov: 56 },
  { t: 40.9, pos: [1.0, 3.8, 10.0], look: [0.8, 1.4, 0], fov: 56 },
];
const S8b = ({ t, f }: Ctx) => {
  const drawer = 0.55 * seg(t, 35.9, 36.5, io) * (1 - seg(t, 38.6, 39.3, io));
  const LP: V3 = [2.9, 0, 0.5], reach = seg(t, 38.3, 38.6, io) * (1 - seg(t, 39.4, 39.7, io));
  return (<>
    <Cam t={t} keys={K8b} />
    <Lights warm="#d8f0ff" />
    <Surface p={[0, 0, -2]} s={[30, 30]} rot={[-Math.PI / 2, 0, 0]} kind="tile" a="#0d3a7a" b="#0b336c" unit={1} />
    <Surface p={[0, 5, -5]} s={[30, 12]} kind="tile" a="#0e4288" b="#0c3a78" unit={1} />
    <Desk p={[0, 0, -0.5]} w={4.6} d={2.2} top="#1a5aa8" leg="#134a8c" />
    <MoneyBox p={[0, 1.1, -0.6]} s={2.4} cut drawer={drawer} />
    {[[-2.2, 3.6], [2.2, 3.6]].map(([x, y]) => <Box key={x} p={[x, y, -0.6]} s={[0.04, 0.6, 0.04]} color="#9fe8ff" line={0} />)}
    <Box p={[0, 3.6, -0.6]} s={[4.4, 0.04, 0.04]} color="#9fe8ff" line={0} />
    <Sign p={[-3.4, 4.2, -4.9]} s={[2.6, 1.0]} text={"FALSE\nFLOOR"} bg="#0e4288" fg="#9fe8ff" size={70} frame="#9fe8ff" />
    <Sign p={[3.4, 4.6, -4.9]} s={[2.2, 0.9]} text="x2 REAL" bg="#0e4288" fg="#7dffa0" size={76} frame="#9fe8ff" />
    {[-5, -3.5, 3.6, 5.2].map((x, i) => <Cyl key={x} p={[x, 2.2 + (i % 2) * 1.4, -4.8]} rt={0.5 + (i % 2) * 0.3} h={0.08} color="#2a6ac0" rot={[Math.PI / 2, 0, 0]} line={2} />)}
    <Glow p={[0.2, 1.7, 0.6]} r={1.6} color="rgba(120,255,160,1)" o={seg(t, 36.4, 36.9) * 0.5} />
    <Person p={LP} h={3.2} look={lustig} f={f} pose={{ mood: t < 39.4 ? "deadpan" : "grin", armL: [-0.34, 0.4], armLK: reach, lookX: -1, hunch: reach * 0.5 }} />
    <Dust t={t} area={[6, 5, 3]} color="rgba(160,230,255,.8)" />
  </>);
};

/* =================== S9 40.69 – end  it printed trust =================== */
const K9: Key[] = [
  { t: 40.5, pos: [0.3, 3.0, 5.2], look: [0, 1.1, -0.4], fov: 52 },
  { t: 43.0, pos: [0.4, 2.8, 4.4], look: [0, 1.2, -0.2], fov: 50 },
  { t: 44.4, pos: [0.9, 3.2, 6.6], look: [0.6, 1.4, 0], fov: 54 },
  { t: 46.4, pos: [1.6, 5.6, 10.0], look: [0.7, 1.2, 0], fov: 54 },
];
const S9 = ({ t, f }: Ctx) => {
  const out = seg(t, 43.3, 43.9, Easing.out(Easing.quad)), sad = seg(t, 44.4, 44.8, io);
  return (<>
    <Cam t={t} keys={K9} />
    <Lights warm="#ffe0b0" />
    <Floor kind="marble" a="#efe2c8" b="#d8c8a6" />
    <WallDoor z={-5} W={24} kind="plain" a="#6b1a24" b="#5e1620" base="#2e0a10" />
    {[-4.4, -2.0, 2.4, 4.8].map((x, i) => <Frame key={x} p={[x, 4.4, -4.9]} s={[1.5, 1.9]} art={i} />)}
    <SpotCone p={[0, 9, -0.4]} h={9} r={2.2} o={0.18} />
    <Box p={[0, 0.8, -0.4]} s={[2.2, 1.6, 1.6]} color="#f4efe4" /><Box p={[0, 1.65, -0.4]} s={[2.4, 0.1, 1.8]} color="#e0d6c0" />
    <MoneyBox p={[0, 1.7, -0.5]} s={1.1} out={out} outLabel="TRUST" spin={t > 42.0 && t < 42.9 ? (t - 42) * 8 : t > 43.3 && t < 43.9 ? (t - 43.3) * 8 : 0} />
    <Sign p={[0, 1.0, 0.42]} s={[1.8, 0.5]} text="THE ROMANIAN BOX" bg="#2e0a10" fg="#e0ad3a" size={38} />
    <Glow p={[0, 2.4, 0.2]} r={2} color="rgba(255,220,150,1)" o={0.35 + out * 0.3} />
    {[-1.8, 1.8].map((x) => <group key={x} position={[x, 0, 1.4]}><Cyl p={[0, 0.6, 0]} rt={0.06} h={1.2} color="#e0ad3a" line={2} /><Ball p={[0, 1.25, 0]} r={0.1} color="#e0ad3a" /></group>)}
    <Box p={[0, 1.1, 1.4]} s={[3.6, 0.07, 0.07]} color="#a0202e" line={1} />
    <Plant p={[-5.6, 0, -4]} s={1.3} /><Bench p={[-4, 0, -2.8]} />
    <Person p={[1.9, 0, 1.1]} h={3.2} look={buyer} f={f} pose={{ mood: t < 44.4 ? "deadpan" : "worry", lookX: -1, arms: "shrug", armK: sad, hunch: sad * 0.8, tilt: sad * -0.05 }} />
    <Dust t={t} area={[5, 5, 3]} />
  </>);
};

const CUTS = [0, ...[19, 24, 45, 68, 90, 99, 111, 115, 133].map((i) => NS[i]), 1382 / 30];
const TINT = ["rgba(0,160,140,.05)", "rgba(40,60,200,.06)", "rgba(255,150,60,.12)", "rgba(120,190,255,.04)", "rgba(140,40,200,.08)", "rgba(30,40,140,.10)", "rgba(255,170,100,.05)", "rgba(255,120,120,.06)", "rgba(0,120,255,.06)", "rgba(180,20,40,.05)"];
export const RomanianBox: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8a, S8b, S9];
  const tr = ["ghost", "zoom", "ghost", "whip", "zoom", "ghost", "zoom", "whip", "flash", "ghost"] as const;
  const bg = ["#1c3f37", "#141b3a", "#5a2e18", "#7fc4ff", "#1a0b2e", "#060a24", "#22303a", "#ff9a6a", "#0b336c", "#2e0a10"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={warp(c.t)} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
