// "The Bar That Wouldn't Rust" (Harry Brearley, stainless steel, Sheffield 1913) — 9:16 720x1280 30fps, 10 scenes.
// S1 brick lab: Harry holds a worn rifle barrel, rust dust falls out.  S2 furnace: pinch of green chromium into the melt, failed bar thrown out the back door onto the heap.
// S3 night rain: calendar weeks flip, Harry walks past the heap under an umbrella.  S4 heap close-up: one bar glints, jump-back, he pulls it out.
// S5 sink: scrubs it, holds it up bright, REJECTED sign flips over the rifle rack, push-in on staring eyes.
// S6 acid rail: bar rides an overhead rail and dips into vinegar, lemon juice, acid; comes out clean; shrug.
// S7 micro-world: tiny Harry on the steel surface, chromium atoms form a film, a giant needle scratches it, it reseals.
// S8 cutlers' shop: two cutlers laugh at the idea.  S9 Harry grinds knives, lays them in water, clock races, they gleam.  S10 spotlit bar, STAINLESS STEEL sign lights up.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Clock, Sign, Calendar, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Shaft, Plant, Shelf, Frame, WindowCity, Lamp, Chair, Cabinet, Rug, Dust } from "../style/props";
import { Cam, Key, FaceGroup, hand, SpotCone, Building, StreetLamp, HangLamp, Mug, Stars, Curtain } from "../style/extra";
import { SteelBar, Knife, Rain, ScrapHeap, Beaker, Grinder, Sparkle } from "../style/steel";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";
import WORDS from "../../public/words.json";
import AI from "./stainless-ai-starts.json";
// Scenes are timed on the AI-voice word starts (AI); the recorded voiceover's time is warped onto them word by word.
const NS = (WORDS as { start: number }[]).map((w) => w.start), OS = AI as number[];
const warp = (tn: number) => { if (tn <= NS[0]) return tn; let i = 0; while (i < NS.length - 2 && tn >= NS[i + 1]) i++; const k = (tn - NS[i]) / Math.max(1e-3, NS[i + 1] - NS[i]); return i >= NS.length - 2 && tn >= NS[NS.length - 1] ? OS[OS.length - 1] + tn - NS[NS.length - 1] : OS[i] + k * (OS[i + 1] - OS[i]); };

const WALK = 3.4;
type Ctx = { t: number; f: number };
const harry: Look = { skin: "#fbf3ea", body: "#6b4a2e", outfit: "blazer", shirt: "#f4f0e6", tie: "#7a1f1f", hair: "short", hairColor: "#3a2416", hat: "#2b2b33", shoe: INK };
const cutA: Look = { skin: "#f3ddc6", body: "#5a3a24", outfit: "leather", shirt: "#e8dcc0", hair: "grey", hat: "#4a3a2a", shoe: INK };
const cutB: Look = { skin: "#fbe3c8", body: "#2f4a6a", outfit: "shirt", shirt: "#cfd8e6", hair: "swept", hairColor: "#20140c", shoe: INK };
const mixK = (a: [number, number], b: [number, number], k: number): [number, number] => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const io = Easing.inOut(Easing.sin);
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const Stack: React.FC<{ p: V3; h: number; t: number }> = ({ p, h, t }) => (<group position={p}><Cyl p={[0, h / 2, 0]} rt={0.5} rb={0.65} h={h} color="#6a3a2a" />{[0, 1, 2, 3].map((i) => { const k = ((t * 0.25 + i / 4) % 1); return <Ball key={i} p={[k * 1.6, h + 0.4 + k * 3, 0]} r={0.5 + k * 1.1} color="#8a8494" ink={0.02} />; })}</group>);

/* =================== S1 0 – 5.92  Sheffield 1913, worn rifle barrel =================== */
const K1: Key[] = [
  { t: 0, pos: [0.3, 6.4, 4.4], look: [0, 6.2, -3.9], fov: 50 },
  { t: 1.7, pos: [0.6, 4.2, 6.8], look: [0, 3.0, -1.5], fov: 56 },
  { t: 4.2, pos: [1.0, 3.0, 6.0], look: [0.2, 2.4, -0.8], fov: 52 },
  { t: 6.1, pos: [0.7, 2.8, 4.8], look: [0.3, 2.4, -0.8], fov: 46 },
];
const S1 = ({ t, f }: Ctx) => {
  const P: V3 = [-0.4, 0, -0.8], h = 3.4;
  const tip = seg(t, 4.6, 5.1, io); // tilts barrel, rust dust pours out
  const R: [number, number] = [0.26, lerp(0.5, 0.56, tip)], L: [number, number] = [-0.22, lerp(0.5, 0.44, tip)];
  const bc = hand(h, [0.02, (R[1] + L[1]) / 2], 0, false, 0.3);
  return (<>
    <Cam t={t} keys={K1} fovKick={[5.12]} />
    <Lights warm="#ffd9a0" />
    <Floor kind="plank" a="#6a4028" b="#5e3822" unit={2} />
    <WallDoor z={-4} W={22} kind="brick" a="#8a3a26" b="#7a3220" base="#3a1a10" />
    <Sign p={[0, 6.2, -3.85]} s={[4.6, 1.1]} text="SHEFFIELD · 1913" bg="#2a1a12" fg="#ffcf6a" size={70} frame="#c8902a" />
    <group position={[3.4, 3.6, -3.9]}><Box p={[0, 0, 0]} s={[2.6, 3.0, 0.1]} color="#2a1a12" /><Box p={[0, 0, 0.06]} s={[2.3, 2.7, 0.02]} color="#f4a052" line={0} />
      <group position={[0, -1.5, 0.1]} scale={0.3}><Stack p={[-2.4, 0, 0]} h={6} t={t} /><Stack p={[1.2, 0, 0]} h={8} t={t + 1.3} /><Box p={[0, 1.2, 0]} s={[8, 2.4, 0.2]} color="#4a2a2a" /></group></group>
    <Shelf p={[-5.2, 0, -3.4]} w={2} rows={4} seed={4} wood="#5a2e18" />
    {[-3.4, -3.0, -2.6].map((x) => <Cyl key={x} p={[x, 1.6, -3.5]} rt={0.07} h={3.2} color="#3a2a22" rot={[0.15, 0, 0]} />)}
    <Box p={[-3.0, 0.2, -3.4]} s={[1.4, 0.4, 0.4]} color="#5a2e18" />
    <HangLamp p={[0.6, 6.6, -1.2]} color="#c0643a" /><Glow p={[0.6, 5.2, -1.2]} r={1.8} color="rgba(255,210,140,1)" o={0.45} />
    <Shaft p={[3.2, 3.4, -2.4]} s={[1.6, 7]} rot={[0, 0, -0.45]} />
    <Clock p={[-1.8, 4.6, -3.9]} r={0.55} t={t + 20} />
    <Desk p={[2.6, 0, -1.4]} w={2.4} top="#5a2a16" leg="#3e1c0e" /><Mug p={[2.0, 1.1, -1.2]} color="#e0ad3a" />
    <Cyl p={[3.2, 1.2, -1.2]} rt={0.2} h={0.4} color="#8f8a80" /><Box p={[3.0, 1.12, -1.6]} s={[0.9, 0.08, 0.5]} color="#f4ead0" line={2} />
    <Cabinet p={[-4.6, 0, -1.6]} color="#7a5a3a" /><Plant p={[5.4, 0, -2.6]} />
    <Person p={P} h={h} look={harry} f={f} pose={{ mood: t < 4.4 ? "deadpan" : t < 5.1 ? "worry" : "gulp", armR: R, armL: L, lookX: t > 3.8 ? 0.6 : 0, tilt: tip * 0.04 }} />
    <FaceGroup p={P}>
      <group position={bc} rotation={[0, 0, Math.PI / 2 + tip * 0.35]}><Cyl p={[0, 0, 0]} rt={0.09} h={2.6} color="#5a5e6a" />{[-0.7, 0.1, 0.8].map((y) => <Cyl key={y} p={[0, y, 0]} rt={0.1} h={0.16} color="#b4521e" line={1} />)}</group>
      {tip > 0.3 ? [0, 1, 2, 3, 4].map((i) => { const k = clamp((t - 4.9 - i * 0.12) / 0.6); return k > 0 && k < 1 ? <Ball key={i} p={[bc[0] - 1.2 - i * 0.05, bc[1] - 0.4 - k * k * (bc[1] - 0.3), bc[2]]} r={0.06} color="#c8642a" ink={0} /> : null; }) : null}
    </FaceGroup>
    <Dust t={t} area={[6, 5, 3]} color="rgba(255,200,140,.8)" />
  </>);
};

/* =================== S2 5.92 – 11.59  pinch of chromium; failures to the heap =================== */
const K2: Key[] = [
  { t: 5.7, pos: [-1.6, 3.4, 6.8], look: [-0.7, 1.9, -0.3], fov: 56 },
  { t: 7.6, pos: [-1.2, 3.1, 5.8], look: [-0.6, 1.9, -0.3], fov: 52 },
  { t: 8.6, pos: [0.4, 3.4, 6.6], look: [0.8, 2.0, -1.5], fov: 56 },
  { t: 10.4, pos: [2.6, 3.4, 6.6], look: [3.0, 1.6, -4.5], fov: 56 },
  { t: 11.8, pos: [3.0, 3.2, 5.8], look: [3.4, 1.4, -5.5], fov: 52 },
];
const S2 = ({ t, f }: Ctx) => {
  const P: V3 = [0.2, 0, 0], h = 3.4;
  const pinch = seg(t, 6.6, 7.0, io) * (1 - seg(t, 7.6, 7.9, io));
  const wind = seg(t, 8.5, 8.9, io), rel = 9.22, fly = clamp((t - rel) / 0.75);
  const R: [number, number] = t < 8.2 ? mixK([0.18, 0.45], [-0.36, 0.5], pinch) : t < rel ? mixK([0.2, 0.45], [0.36, 0.7], wind) : mixK([0.36, 0.7], [0.4, 0.55], seg(t, rel, rel + 0.2));
  const start = add(P, hand(h, [0.36, 0.7], 0, false, 0.2)), heap: V3 = [3.4, 0.7, -6.2];
  const bar: V3 = t < rel ? add(P, hand(h, R, 0, false, 0.2)) : [lerp(start[0], heap[0], fly), lerp(start[1], heap[1], fly) + Math.sin(fly * Math.PI) * 1.6, lerp(start[2], heap[2], fly)];
  const flash = seg(t, 7.42, 7.6) * (1 - seg(t, 8.0, 8.5));
  return (<>
    <Cam t={t} keys={K2} impacts={[[9.97, 0.01]]} />
    <ambientLight intensity={1.2} /><directionalLight position={[3, 8, 5]} intensity={1.0} color="#ffb070" /><pointLight position={[-1.6, 2.4, 0.4]} intensity={6} distance={8} color="#ff7a2a" />
    <Floor kind="tile" a="#4a3a34" b="#3e302a" unit={1.4} />
    <WallDoor z={-4} W={22} kind="brick" a="#6a2a1e" b="#5e241a" base="#2a100a" door={{ x: 3.4, w: 2.6, h: 4.4 }} />
    <SideWall x={-7} kind="brick" a="#5e241a" b="#541f16" />
    {/* yard behind the back door: grey sky, the heap */}
    <Box p={[3.4, 3, -12]} s={[16, 8, 0.2]} color="#7a8494" line={0} />
    <Floor kind="tile" a="#5a5248" b="#524a40" w={12} d={8} unit={2} />
    <ScrapHeap p={[3.4, 0, -6.6]} n={18} s={0.8} />
    {/* furnace + crucible */}
    <group position={[-1.6, 0, -0.4]}><Box p={[0, 0.7, 0]} s={[1.8, 1.4, 1.6]} color="#3a3a42" /><Cyl p={[0, 1.6, 0]} rt={0.55} rb={0.42} h={0.5} color="#7a6a5a" />
      <Cyl p={[0, 1.86, 0]} rt={0.48} h={0.04} color={flash > 0.1 ? "#9effa0" : "#ffb21a"} line={0} /><Glow p={[0, 2.1, 0.2]} r={1.3 + flash} color={flash > 0.1 ? "rgba(120,255,140,1)" : "rgba(255,150,40,1)"} o={0.7} />
      <Cyl p={[0, 3.6, -1.2]} rt={0.4} h={3.4} color="#2a2a30" /></group>
    {pinch > 0.6 && t < 7.5 ? [0, 1, 2, 3, 4, 5].map((i) => { const k = ((t * 2.2 + i / 6) % 1); const hp = add(P, hand(h, R, 0, false, 0.2)); return <Ball key={i} p={[hp[0] + Math.sin(i) * 0.06, hp[1] - k * (hp[1] - 1.9), hp[2]]} r={0.04} color="#5aff7a" ink={0} />; }) : null}
    <Box p={[-1.0, 1.6, 1.0]} s={[0.4, 0.4, 0.4]} color="#2f8c5a" /><Sign p={[-1.0, 1.6, 1.21]} s={[0.36, 0.2]} text="Cr" bg="#2f8c5a" fg="#fff" size={60} frame="#1a4a2a" />
    <Desk p={[-4.4, 0, -1.6]} w={2.2} top="#4a3a30" leg="#2a2018" />
    {[0, 1, 2].map((i) => <SteelBar key={i} p={[-4.8 + i * 0.4, 1.2, -1.4]} rot={[0, 1.4, 0]} s={0.6} />)}
    <Shelf p={[-5.4, 0, -3.4]} w={2} rows={3} seed={6} wood="#3a2a22" />
    <Calendar p={[-2.6, 4.6, -3.9]} month="APR" day="1913" s={1.1} />
    <Lamp p={[5.6, 0, -2.4]} color="#ffb070" /><Cabinet p={[6.0, 0, -0.4]} color="#5a5048" />
    <Person p={P} h={h} look={harry} f={f} pose={{ mood: t < 8.2 ? "smile" : t < 8.9 ? "deadpan" : "angry", armR: R, armRK: 1, flip: t < 8.2, squash: t > rel - 0.1 && t < rel + 0.15 ? 0.06 : 0, lookX: t < 8.2 ? 0 : 1 }} />
    {fly < 1 ? <SteelBar p={bar} rot={[0, 0, fly * 8]} s={0.7} /> : <SteelBar p={[heap[0] + 0.3, 0.55, heap[2] + 0.6]} rot={[0, 0.4, 0.15]} s={0.7} />}
    <Dust t={t} area={[6, 5, 3]} color="rgba(255,190,120,.8)" />
  </>);
};

/* =================== S3 11.59 – 14.33  weeks later, rain, walking past the pile =================== */
const K3: Key[] = [
  { t: 11.4, pos: [-4.0, 3.0, 7.6], look: [-3.6, 2.2, 0], fov: 56 },
  { t: 14.5, pos: [0.6, 3.0, 7.6], look: [0.6, 2.2, 0], fov: 56 },
];
const S3 = ({ t, f }: Ctx) => {
  const x0 = -4.2, x = x0 + 4.4 * seg(t, 12.2, 14.4, Easing.linear), walking = t > 12.2;
  const wk = Math.min(6, 1 + Math.floor(seg(t, 11.6, 12.3, Easing.linear) * 6));
  return (<>
    <Cam t={t} keys={K3} />
    <ambientLight intensity={0.9} /><directionalLight position={[3, 7, 5]} intensity={0.7} color="#9ab8ff" /><directionalLight position={[-4, 3, 3]} intensity={0.4} color="#ffc37a" />
    <Stars p={[0, 7, -14]} s={[40, 16]} t={t} top="#0a1430" bottom="#2a3a6a" n={0} />
    <Floor kind="tile" a="#2a3448" b="#243042" unit={1.6} />
    {[-2.4, 1.8, 4.6].map((px, i) => <Cyl key={px} p={[px, 0.02, 1.2 - i * 0.6]} rt={0.7 + i * 0.2} h={0.02} color="#5a7ab0" line={0} />)}
    <Building p={[-5, 0, -5]} s={[6, 6, 2]} color="#6a2a1e" seed={2} lit={0.6} /><Building p={[4.8, 0, -6]} s={[5, 8, 2]} color="#4a3a5a" seed={5} lit={0.4} />
    <Sign p={[-5, 5.4, -3.9]} s={[2.6, 0.6]} text="BROWN FIRTH LAB" bg="#2a1a12" fg="#ffcf6a" size={44} />
    <Calendar p={[-3.2, 3.2, -3.85]} month="WEEK" day={String(wk)} s={1.0} />
    <ScrapHeap p={[1.6, 0, -1.6]} n={26} s={0.95} />
    <StreetLamp p={[-0.6, 0, -2.8]} /><Glow p={[-0.6, 4.8, -2.8]} r={1.8} color="rgba(255,220,140,1)" o={0.6} />
    <Box p={[5.6, 0.6, -2.4]} s={[1.2, 1.2, 1.2]} color="#5a3a24" /><Box p={[5.6, 1.5, -2.4]} s={[0.9, 0.6, 0.9]} color="#6a4a2a" />
    <Cyl p={[-6.2, 0.6, -1.2]} rt={0.5} h={1.2} color="#3a4a5a" />
    <Person p={[x, 0, 1.0]} h={3.4} look={harry} f={f} pose={{ mood: "deadpan", arms: "hold", armK: 0.6, walk: walking ? (x - x0) * WALK : undefined, speed: walking ? 0.8 : 0, hunch: 0.25, lookX: 0.4 }} />
    <group position={[x + 0.25, 0, 1.15]}><Cyl p={[0, 2.8, 0]} rt={0.025} h={1.6} color={INK} line={0} /><Ball p={[0, 3.75, 0]} r={0.8} s={[1, 0.36, 1]} color="#1d2238" /></group>
    <Rain t={t} c={[0, 0, 0]} area={[16, 8, 8]} n={90} />
  </>);
};

/* =================== S4 14.33 – 20.77  rust everywhere, one bar glints, he pulls it out =================== */
const K4: Key[] = [
  { t: 14.1, pos: [0.4, 7.4, 4.6], look: [0.2, 0.6, -0.6], fov: 58 },
  { t: 16.4, pos: [0.6, 5.6, 4.2], look: [0.2, 0.7, -0.4], fov: 54 },
  { t: 17.4, pos: [0.4, 2.6, 2.8], look: [0.1, 1.0, 0.0], fov: 44 },
  { t: 19.2, pos: [0.4, 2.4, 2.6], look: [0.1, 1.0, 0.0], fov: 42 },
  { t: 20.0, pos: [2.2, 3.2, 6.6], look: [1.6, 1.6, 0], fov: 54 },
  { t: 20.9, pos: [2.6, 3.2, 6.4], look: [2.0, 1.6, 0], fov: 54 },
];
const S4 = ({ t, f }: Ctx) => {
  const h = 3.4, P: V3 = [2.2, 0, 1.2];
  const J0 = 17.0, JD = 0.34, jt = clamp((t - J0) / JD), air = t > J0 && t < J0 + JD ? Math.sin(jt * Math.PI) * 0.5 : 0;
  const sq = t < 16.85 ? 0 : t < J0 ? -0.14 : t < J0 + JD ? 0.12 : -0.2 * Math.max(0, 1 - (t - J0 - JD) / 0.2);
  const reach = seg(t, 19.6, 20.0, io), pull = seg(t, 20.0, 20.55, Easing.out(Easing.quad));
  const gl = seg(t, 16.98, 17.3) ;
  const barRest: V3 = [0.1, 1.05, 0.3], held = add(P, hand(h, [-0.3, 0.42], 0, false, 0.2));
  const bar: V3 = [lerp(barRest[0], held[0], pull), lerp(barRest[1], held[1], pull) + Math.sin(pull * Math.PI) * 0.2, lerp(barRest[2], held[2], pull)];
  return (<>
    <Cam t={t} keys={K4} fovKick={[17.85]} />
    <ambientLight intensity={1.1} /><directionalLight position={[3, 8, 4]} intensity={0.9} color="#c8d8ff" /><pointLight position={[0, 3, 2]} intensity={2} distance={8} color="#ffe0a0" />
    <Floor kind="tile" a="#4a4a52" b="#42424a" unit={1.4} />
    <ScrapHeap p={[0, 0, -0.4]} n={40} s={1.1} />
    {[[-2.6, 0.04, 1.4], [2.8, 0.04, -1.8], [-3.0, 0.04, -2.2]].map((q, i) => <Cyl key={i} p={q as V3} rt={0.6} h={0.02} color="#6a7a9a" line={0} />)}
    {[-3.4, -2.2, 3.4].map((x, i) => <SteelBar key={x} p={[x, 0.1, 2.0 - i]} rot={[0, i, 0]} rust={1} s={0.8} />)}
    <Box p={[-4.4, 0.5, -2.6]} s={[1, 1, 1]} color="#5a3a24" /><Cyl p={[4.4, 0.7, -2.8]} rt={0.5} h={1.4} color="#7a3a1e" />
    <SteelBar p={bar} rot={[0, pull * 0.6, 0]} s={0.9} shine={Math.max(gl, 0.4 * pull)} />
    <Sparkle p={[bar[0] + 0.4, bar[1] + 0.25, bar[2] + 0.2]} k={gl * (0.7 + 0.3 * Math.sin(t * 9))} s={0.8} t={t} />
    <Person p={[P[0], air, P[2]]} sy={0} h={h} look={harry} f={f} pose={{ mood: t < 16.6 ? "deadpan" : t < 19.5 ? "shock" : "grin", lookX: -1, squash: sq, air: air > 0 ? 1 : 0, arms: t > 17.4 && t < 19.5 ? "head" : undefined, armK: seg(t, 17.4, 17.6) * (1 - seg(t, 19.2, 19.5)), armL: reach > 0 ? mixK([-0.5, 0.15], [-0.3, 0.42], pull) : undefined, armLK: reach, hunch: reach * (1 - pull) * 0.6 }} />
    <Rain t={t} c={[0, 0, 0]} area={[12, 9, 8]} n={50} color="#8fb0d8" />
  </>);
};

/* =================== S5 20.77 – 25.52  scrubbed; stays bright; useless for guns; staring =================== */
const K5: Key[] = [
  { t: 20.6, pos: [1.2, 2.6, 4.8], look: [0.4, 1.6, 0], fov: 50 },
  { t: 22.3, pos: [0.4, 3.0, 6.4], look: [0.2, 2.4, -0.5], fov: 54 },
  { t: 23.6, pos: [-1.6, 3.6, 6.8], look: [-2.2, 3.2, -2], fov: 54 },
  { t: 24.4, pos: [0.4, 2.9, 4.4], look: [0, 2.6, 0], fov: 46 },
  { t: 25.7, pos: [0.3, 2.9, 3.2], look: [0, 2.7, 0], fov: 38 },
];
const S5 = ({ t, f }: Ctx) => {
  const P: V3 = [0, 0, 0.2], h = 3.4;
  const scrub = t > 20.85 && t < 21.55, up = seg(t, 21.6, 22.0, Easing.out(Easing.back(1.6)));
  const R: [number, number] = scrub ? [0.12 + Math.sin(t * 22) * 0.08, 0.36] : mixK([0.2, 0.36], [0.18, 0.46], up);
  const L: [number, number] = mixK([-0.22, 0.34], [-0.16, 0.46], up);
  const rej = seg(t, 22.63, 23.0, Easing.out(Easing.bounce));
  const barP = up > 0.05 ? add(P, [0, lerp(0.34, 0.46, up) * h + 0.1, 0.45]) : [P[0], 1.2, P[2] + 0.4] as V3;
  return (<>
    <Cam t={t} keys={K5} fovKick={[22.14]} />
    <Lights warm="#fff0d0" />
    <Floor kind="tile" a="#e8e2cf" b="#d4cbb2" unit={1.2} />
    <WallDoor z={-4} W={22} kind="plain" a="#2f6b7a" b="#2a6070" base="#183a44" />
    <WindowCity p={[2.8, 4.6, -3.9]} s={[2.4, 2.6]} />
    {/* rifle rack + REJECTED sign */}
    <group position={[-2.6, 3.2, -3.85]}><Box p={[0, 0, 0]} s={[2.6, 2.6, 0.1]} color="#5a2e18" />{[-0.8, 0, 0.8].map((x) => <group key={x}><Cyl p={[x, 0, 0.12]} rt={0.06} h={2.2} color="#4a4e5a" /><Box p={[x, -0.9, 0.12]} s={[0.24, 0.6, 0.12]} color="#7a4a2a" /></group>)}
      <group position={[0, 1.4, 0.3]} rotation={[-(1 - rej) * Math.PI * 0.5, 0, 0]}><Sign p={[0, -0.7, 0]} s={[2.8, 0.8]} text="FOR GUNS: NO" bg="#c4182e" fg="#ffffff" size={64} /></group></group>
    <Box p={[0, 0.5, 0.6]} s={[3.4, 1.0, 1.0]} color="#c8d4dc" /><Box p={[0, 1.03, 0.6]} s={[3.6, 0.08, 1.2]} color="#f4f4f4" /><Box p={[-1.0, 1.0, 0.6]} s={[1.0, 0.06, 0.8]} color="#6aa8d8" line={0} />
    <Cyl p={[-1.0, 1.6, 0.2]} rt={0.04} h={1.0} color="#b8bcc8" /><Box p={[-1.0, 2.1, 0.45]} s={[0.08, 0.08, 0.5]} color="#b8bcc8" />
    <Box p={[1.2, 1.12, 0.7]} s={[0.4, 0.14, 0.24]} color="#e0c04a" /><Ball p={[1.5, 1.2, 0.5]} r={0.12} color="#ffffff" />
    <Shelf p={[4.8, 0, -3.4]} w={2} rows={3} seed={9} /><Plant p={[-5.0, 0, -3.0]} /><Cabinet p={[-4.6, 0, -1.4]} color="#9ab0b8" />
    <HangLamp p={[0, 6.4, 0]} color="#2f6b7a" /><Shaft p={[2.6, 3.4, -2.4]} s={[1.4, 6.6]} rot={[0, 0, -0.5]} />
    <Person p={P} h={h} look={harry} f={f} pose={{ mood: t < 21.6 ? "deadpan" : t < 22.6 ? "grin" : t < 23.6 ? "worry" : "smile", armR: R, armL: L, armRK: 1, armLK: 1, hunch: scrub ? 0.3 : 0, lookX: t > 22.7 && t < 23.7 ? -1 : 0 }} />
    <SteelBar p={barP} s={0.8} shine={up} />
    <Sparkle p={[barP[0] + 0.5, barP[1] + 0.2, barP[2] + 0.1]} k={seg(t, 22.1, 22.4) * (1 - seg(t, 22.7, 23.0)) + seg(t, 24.6, 25.0) * 0.8} s={0.6} t={t} />
    {scrub ? [0, 1, 2, 3].map((i) => { const k = ((t * 3 + i / 4) % 1); return <Ball key={i} p={[Math.sin(i * 3) * 0.6, 1.3 + k * 0.6, 0.7]} r={0.08 + k * 0.06} color="#ffffff" />; }) : null}
    <Dust t={t} area={[5, 5, 3]} />
  </>);
};

/* =================== S6 25.52 – 30.07  vinegar, lemon, acid; shrugs them off =================== */
const K6: Key[] = [
  { t: 25.3, pos: [-3.4, 3.0, 6.8], look: [-3.4, 2.0, 0], fov: 58 },
  { t: 26.6, pos: [-2.6, 3.0, 6.4], look: [-2.6, 2.0, 0], fov: 56 },
  { t: 27.4, pos: [-0.6, 3.0, 5.8], look: [-0.4, 2.0, 0], fov: 52 },
  { t: 28.3, pos: [1.8, 3.2, 5.6], look: [1.6, 2.0, 0], fov: 52 },
  { t: 29.4, pos: [0.4, 3.8, 8.6], look: [0.4, 2.2, 0], fov: 56 },
  { t: 30.3, pos: [0.4, 3.9, 8.8], look: [0.4, 2.2, 0], fov: 56 },
];
const XS = [-2.4, -0.4, 1.6];
const S6 = ({ t, f }: Ctx) => {
  // carriage on an overhead rail: travel, then dip at each beaker
  const dips = [26.15, 26.82, 28.2];
  let x = XS[0], d = 0;
  if (t < 26.0) x = lerp(-4.2, XS[0], seg(t, 25.5, 26.0, io));
  else if (t < 26.5) { x = XS[0]; d = Math.sin(clamp((t - 26.0) / 0.5) * Math.PI); }
  else if (t < 26.7) x = lerp(XS[0], XS[1], seg(t, 26.5, 26.7, io));
  else if (t < 27.3) { x = XS[1]; d = Math.sin(clamp((t - 26.7) / 0.6) * Math.PI); }
  else if (t < 27.9) x = lerp(XS[1], XS[2], seg(t, 27.3, 27.9, io));
  else if (t < 28.9) { x = XS[2]; d = Math.sin(clamp((t - 27.9) / 1.0) * Math.PI); }
  else x = lerp(XS[2], 3.6, seg(t, 28.9, 29.5, io));
  void dips;
  const barY = 3.0 - d * 1.55, shrug = seg(t, 29.26, 29.5, Easing.out(Easing.back(2))) * (1 - seg(t, 29.9, 30.1));
  const crank = (t - 25.5) * 3;
  return (<>
    <Cam t={t} keys={K6} />
    <Lights warm="#e8fff0" />
    <Floor kind="tile" a="#1f6b5e" b="#1a5e52" unit={1.2} />
    <WallDoor z={-4} W={22} kind="plain" a="#e8f0e4" b="#dde6d8" base="#2a4a40" />
    <Shelf p={[-4.8, 0, -3.4]} w={2.2} rows={4} seed={11} /><Shelf p={[4.8, 0, -3.4]} w={2.2} rows={4} seed={13} />
    {[-3, -1, 1, 3].map((xx, i) => <Frame key={xx} p={[xx, 5.4, -3.9]} s={[1.0, 0.8]} art={i} />)}
    <Box p={[-0.4, 0.55, 0]} s={[6.4, 1.1, 1.6]} color="#5a3a24" /><Box p={[-0.4, 1.14, 0]} s={[6.6, 0.08, 1.8]} color="#2a2a30" />
    <Box p={[-0.4, 4.0, 0]} s={[8, 0.12, 0.12]} color="#3a3d4a" />{[-4.2, 3.4].map((xx) => <Cyl key={xx} p={[xx, 2.6, -0.2]} rt={0.06} h={2.9} color="#3a3d4a" />)}
    <Box p={[x, 3.95, 0]} s={[0.4, 0.24, 0.3]} color="#e0ad3a" /><Cyl p={[x, 3.47 - d * 0.78, 0]} rt={0.015} h={0.95 + d * 1.55} color={INK} line={0} />
    <SteelBar p={[x, barY, 0]} rot={[0, 0, Math.PI / 2]} s={0.55} shine={t > 29.2 ? 0.8 : 0.2} />
    <Beaker p={[XS[0], 1.18, 0]} liquid="#e8c890" t={t} /><Sign p={[XS[0], 1.5, 0.42]} s={[1.1, 0.3]} text="VINEGAR" bg="#fffaf0" fg="#3a2a1a" size={40} />
    <Beaker p={[XS[1], 1.18, 0]} liquid="#ffe45a" t={t} /><Sign p={[XS[1], 1.5, 0.42]} s={[1.1, 0.3]} text="LEMON" bg="#fffaf0" fg="#3a2a1a" size={40} />
    {[[XS[1] + 0.7, 0.18], [XS[1] + 0.9, -0.3]].map(([lx, lz], i) => <Ball key={i} p={[lx, 1.32, lz]} r={0.17} s={[1.3, 1, 1]} color="#ffd21a" />)}
    <Beaker p={[XS[2], 1.18, 0]} liquid="#6aff4a" t={t} boil={1} /><Sign p={[XS[2], 1.5, 0.42]} s={[1.1, 0.3]} text="ACID" bg="#1a1a1a" fg="#6aff4a" size={44} />
    <Glow p={[XS[2], 2.2, 0.1]} r={1.0} color="rgba(120,255,90,1)" o={0.35} />
    {t > 28.4 ? [0, 1, 2].map((i) => { const k = ((t * 1.2 + i / 3) % 1); return <Ball key={i} p={[XS[2] + Math.sin(i * 2) * 0.3, 2.2 + k * 2, 0]} r={0.1 + k * 0.22} color="#c8f0b0" ink={0.02} />; }) : null}
    <group position={[-3.6, 1.4, 0.8]} rotation={[0, 0, crank]}><Box p={[0, 0.25, 0]} s={[0.08, 0.5, 0.08]} color="#3a3d4a" /><Ball p={[0, 0.5, 0.06]} r={0.08} color="#a0202e" /></group>
    <Person p={[-4.4, 0, 1.0]} h={3.4} look={harry} f={f} pose={{ mood: t < 28.2 ? "smile" : t < 29.2 ? "worry" : "grin", armR: [0.28, 0.42 + Math.sin(crank) * 0.04], armRK: t < 29.2 ? 1 : 0, arms: "shrug", armK: shrug, tilt: shrug * 0.06, lookX: 1 }} />
    <Dust t={t} area={[6, 5, 3]} color="rgba(200,255,220,.8)" />
  </>);
};

/* =================== S7 30.07 – 36.07  micro-world: the chromium film that reseals =================== */
const K7: Key[] = [
  { t: 29.9, pos: [0, 9, 9], look: [0, 0, 0], fov: 50 },
  { t: 31.4, pos: [2.4, 2.2, 6.6], look: [0, 0.8, 0], fov: 56 },
  { t: 33.4, pos: [-1.4, 1.6, 5.6], look: [0.2, 0.9, 0], fov: 54 },
  { t: 35.2, pos: [0.6, 1.4, 4.6], look: [0.6, 0.6, 0], fov: 48 },
  { t: 36.3, pos: [0.6, 1.4, 4.4], look: [0.6, 0.6, 0], fov: 46 },
];
const S7 = ({ t, f }: Ctx) => {
  const atoms = seg(t, 30.07, 31.4, Easing.linear), film = seg(t, 31.95, 32.6, io);
  const nx = lerp(-4, 4, seg(t, 33.4, 34.3, io)), needle = t > 33.3 && t < 34.5;
  const groove = (x: number) => x < nx && needle ? 1 - seg(t, 34.2, 34.8) : t > 34.4 ? 1 - seg(t, 34.2, 34.8) : 0;
  const n2 = seg(t, 35.2, 35.45, io), heal2 = seg(t, 35.45, 35.6);
  return (<>
    <Cam t={t} keys={K7} fovKick={[35.33]} />
    <ambientLight intensity={1.3} /><directionalLight position={[3, 8, 5]} intensity={1.2} color="#e0f0ff" /><directionalLight position={[-4, 3, 3]} intensity={0.6} color="#7affc0" />
    <Stars p={[0, 6, -10]} s={[40, 20]} t={t} top="#061a24" bottom="#0e3a48" n={60} />
    <Box p={[0, -0.25, 0]} s={[12, 0.5, 8]} color="#c8d0dc" />
    {Array.from({ length: 11 }, (_, i) => <Box key={i} p={[-5 + i, 0.005, 0]} s={[0.02, 0.01, 8]} color="#a0a8b8" line={0} />)}
    {Array.from({ length: 48 }, (_, i) => { const gx = -5.5 + (i % 12), gz = -3 + Math.floor(i / 12) * 1.6, on = atoms * 48 > i; return on ? <Ball key={i} p={[gx, 0.18, gz]} r={0.18} color="#3ad46a" /> : null; })}
    {film > 0.01 ? <Box p={[0, 0.2 + film * 0.12, 0]} s={[12, 0.06, 8]} color="#7affd0" line={0} /> : null}
    {film > 0.01 ? <Glow p={[0, 0.5, 1.5]} r={3 * film} color="rgba(120,255,210,1)" o={0.25} /> : null}
    {/* scratch groove + reseal */}
    <Box p={[(nx - 4) / 2 + 0, 0.36, 0.6]} s={[Math.max(0.01, nx + 4), 0.04, 0.22]} color="#2a2d38" line={0} opacity={groove(0)} />
    {needle || groove(0) > 0.05 ? <Box p={[lerp(-4, nx, 0.5), 0.37, 0.6]} s={[Math.max(0.01, nx + 4) * (needle ? 1 : 1 - seg(t, 34.2, 34.8)), 0.05, 0.24]} color="#1a1d28" line={0} /> : null}
    {needle ? <group position={[nx, 2.2, 0.6]} rotation={[0, 0, -0.35]}><Cyl p={[0, 0, 0]} rt={0.12} rb={0.01} h={4} color="#8a8e9a" /><Cyl p={[0, 2.4, 0]} rt={0.3} h={0.8} color="#a0202e" /></group> : null}
    {t > 34.2 && t < 34.9 ? <Glow p={[0, 0.5, 0.6]} r={2.5} color="rgba(120,255,160,1)" o={0.5} /> : null}
    {/* second, instant scratch */}
    {n2 > 0 && heal2 < 1 ? <Box p={[2.2 + n2 * 0.6, 0.37, -0.8]} s={[n2 * 1.2, 0.05, 0.2]} color="#1a1d28" line={0} /> : null}
    <Sparkle p={[2.8, 0.6, -0.8]} k={heal2 * (1 - seg(t, 35.8, 36.1))} s={0.8} t={t} />
    <Sign p={[-3.2, 3.4, -3.6]} s={[2.4, 0.8]} text="Cr FILM" bg="#0e3a48" fg="#7affd0" size={64} frame="#7affd0" />
    <Person p={[0.5, 0.4, 1.6]} sy={0.4} h={1.6} look={harry} f={f} pose={{ mood: t < 33.4 ? "smile" : t < 34.3 ? "shock" : "grin", arms: t < 32.4 ? "point" : t > 34.4 ? "up" : "chest", armK: 0.9, lookX: 1 }} />
    <Dust t={t} area={[8, 4, 4]} color="rgba(160,255,220,.8)" />
  </>);
};

/* =================== S8 36.07 – 39.64  the cutlers laugh =================== */
const K8: Key[] = [
  { t: 35.9, pos: [1.0, 1.6, 8.4], look: [1.4, 2.6, -1], fov: 60 },
  { t: 37.6, pos: [1.3, 2.0, 7.6], look: [1.5, 2.6, -1], fov: 58 },
  { t: 39.8, pos: [1.4, 2.4, 7.0], look: [1.3, 2.4, -1], fov: 56 },
];
const S8 = ({ t, f }: Ctx) => {
  const lg = t > 37.1 ? Math.abs(Math.sin((t - 37.1) * 9)) : 0;
  const bub = seg(t, 37.1, 37.4, Easing.out(Easing.back(2)));
  return (<>
    <Cam t={t} keys={K8} />
    <Lights warm="#ffcf8a" />
    <Floor kind="plank" a="#7a4a28" b="#6a3f22" unit={1.8} />
    <WallDoor z={-4} W={22} kind="wood" a="#a5653a" b="#985a30" base="#4a2414" />
    <Sign p={[0.6, 6.0, -3.85]} s={[4.4, 0.9]} text="SHEFFIELD CUTLERS" bg="#3a1a0c" fg="#ffd27a" size={56} frame="#c8902a" />
    <group position={[-3.2, 3.6, -3.85]}><Box p={[0, 0, 0]} s={[2.4, 1.6, 0.1]} color="#5a2e18" />{[-0.8, -0.4, 0, 0.4, 0.8].map((x, i) => <Knife key={x} p={[x, 0, 0.1]} rot={[0, 0, -Math.PI / 2]} s={0.8} rust={i % 2} />)}</group>
    <Grinder p={[4.4, 0, -2.4]} t={t} on={1} />
    <Desk p={[0.8, 0, -1.6]} w={3.6} top="#5a2a16" leg="#3e1c0e" />
    {[0, 1, 2].map((i) => <Knife key={i} p={[0.0 + i * 0.6, 1.12, -1.4]} rot={[-Math.PI / 2, 0, 0.2]} s={0.8} />)}
    <HangLamp p={[0.8, 6.8, -1.2]} color="#c0643a" /><Lamp p={[-5.4, 0, -2.6]} /><Shelf p={[-5.6, 0, -3.4]} w={1.6} rows={3} seed={2} wood="#5a2e18" />
    <Mug p={[1.9, 1.1, -1.3]} /><Box p={[-1.0, 0.4, -2.6]} s={[1.2, 0.8, 0.8]} color="#6a4a2a" />
    <Person p={[-0.4, 0, -0.55]} h={3.4} look={cutA} f={f} pose={{ mood: t < 37.0 ? "smile" : "laugh", arms: t > 37.1 ? "chest" : undefined, armK: 0.8, squash: lg * 0.05, tilt: lg * 0.05, lookX: 1 }} />
    <Person p={[1.8, 0, -0.55]} h={3.3} look={cutB} f={f + 11} pose={{ mood: t < 37.2 ? "deadpan" : "laugh", arms: t > 37.3 ? "point" : undefined, armK: 0.9, squash: lg * 0.04, flip: true, lookX: -1 }} />
    <group position={[0.7, 5.0, -0.6]} scale={bub}><Sign p={[0, 0, 0]} s={[2.4, 0.9]} text="HA! NO RUST?" bg="#ffffff" fg="#c4182e" size={64} rot={[0, 0, Math.sin(t * 6) * 0.04]} /></group>
    <Person p={[3.0, 0, 1.2]} h={3.4} look={harry} f={f + 5} pose={{ mood: t < 37.1 ? "smile" : "worry", armR: [-0.2, 0.55], armRK: 1, lookX: -1, flip: true, hunch: seg(t, 37.4, 38) * 0.3 }} />
    <FaceGroup p={[3.0, 0, 1.2]}><SteelBar p={hand(3.4, [0.2, 0.55], 0, false, 0.2)} s={0.6} shine={0.5} /></FaceGroup>
    <Dust t={t} area={[6, 5, 3]} />
  </>);
};

/* =================== S9 39.64 – 43.55  makes knives, leaves them wet: still clean =================== */
const K9: Key[] = [
  { t: 39.4, pos: [-1.6, 6.8, 4.2], look: [-1.2, 1.2, -0.2], fov: 58 },
  { t: 41.2, pos: [0.4, 5.4, 4.8], look: [0.4, 1.2, -0.2], fov: 54 },
  { t: 42.6, pos: [1.6, 3.2, 3.4], look: [1.4, 1.2, 0.2], fov: 46 },
  { t: 43.8, pos: [1.7, 3.0, 3.2], look: [1.4, 1.2, 0.2], fov: 44 },
];
const S9 = ({ t, f }: Ctx) => {
  const P: V3 = [-0.6, 0, 0.4], h = 3.4;
  const grind = t < 41.3, lay = seg(t, 41.3, 41.8, io);
  const R: [number, number] = grind ? [-0.38 + Math.sin(t * 8) * 0.02, 0.45] : mixK([-0.38, 0.45], [0.42, 0.34], lay);
  const kn = add(P, hand(h, R, 0, false, 0.25));
  const n = Math.min(2, Math.floor(seg(t, 40.4, 41.0, Easing.linear) * 3));
  const clk = 30 + 40 * seg(t, 41.9, 42.9, io), clean = seg(t, 42.9, 43.2);
  return (<>
    <Cam t={t} keys={K9} />
    <Lights warm="#ffe0b0" />
    <Floor kind="plank" a="#4a5a7a" b="#42506e" unit={1.8} />
    <WallDoor z={-4} W={22} kind="brick" a="#3a4a6a" b="#344260" base="#1a2234" />
    <WindowCity p={[3.2, 4.4, -3.9]} s={[2.2, 2.4]} dusk />
    <Clock p={[-1.0, 5.2, -3.9]} r={0.7} t={clk} speed={1} />
    <Grinder p={[-2.4, 0, 0.4]} t={t} on={grind ? 1 : 0} />
    <Box p={[1.4, 0.5, 0.4]} s={[2.0, 1.0, 1.2]} color="#5a3a24" /><Box p={[1.4, 1.04, 0.4]} s={[1.8, 0.1, 1.0]} color="#4a8ad8" line={2} />
    {[0, 1].map((i) => i < n ? <Knife key={i} p={[0.9 + i * 0.5, 1.1, 0.2 + i * 0.25]} rot={[-Math.PI / 2, 0, 0.3]} s={0.9} /> : null)}
    {lay >= 1 ? <Knife p={[1.9, 1.1, 0.45]} rot={[-Math.PI / 2, 0, -0.2]} s={0.9} /> : <FaceGroup p={[0, 0, 0]}><Knife p={kn} rot={[0, 0, 0]} s={0.9} /></FaceGroup>}
    {[0, 1, 2].map((i) => { const k = ((t * 1.5 + i / 3) % 1); return t > 41.8 && t < 42.9 ? <Ball key={i} p={[1.0 + i * 0.4, 1.1 + 0.1 * Math.sin(k * 6), 0.4]} r={0.06} color="#cfe8ff" ink={0} /> : null; })}
    <Sparkle p={[1.5, 1.5, 0.6]} k={clean * (0.7 + 0.3 * Math.sin(t * 10))} s={0.9} t={t} /><Glow p={[1.4, 1.3, 0.6]} r={1.4} color="rgba(220,240,255,1)" o={clean * 0.6} />
    <Shelf p={[-5.0, 0, -3.4]} w={2} rows={3} seed={5} /><Cabinet p={[5.0, 0, -2.6]} color="#7a8aa8" /><Plant p={[3.6, 0, -2.8]} />
    {[-4.2, -3.8].map((x) => <Cyl key={x} p={[x, 0.6, -1.0]} rt={0.3} h={1.2} color="#5a5e6a" />)}
    <Chair p={[4.4, 0, 0.8]} rotY={-0.6} color="#5a2a16" />
    <Person p={P} h={h} look={harry} f={f} pose={{ mood: t < 42.9 ? (grind ? "deadpan" : "smile") : "grin", armR: R, armRK: 1, flip: grind, lookX: grind ? 0 : 1, hunch: grind ? 0.25 : 0 }} />
    <Dust t={t} area={[6, 5, 3]} />
  </>);
};

/* =================== S10 43.55 – end  stainless steel =================== */
const K10: Key[] = [
  { t: 43.3, pos: [0.2, 2.4, 3.8], look: [0, 2.0, 0], fov: 46 },
  { t: 45.4, pos: [0.4, 2.8, 5.6], look: [0, 2.4, -1], fov: 52 },
  { t: 47.7, pos: [0.6, 5.0, 10.6], look: [0, 3.4, -1.5], fov: 56 },
];
const S10 = ({ t, f }: Ctx) => {
  const failed = seg(t, 44.28, 44.6, Easing.out(Easing.back(2))), lit = clamp((t - 46.4) / 0.6);
  return (<>
    <Cam t={t} keys={K10} />
    <Lights warm="#e0ecff" />
    <Floor kind="marble" a="#1d2440" b="#181e36" />
    <Curtain p={[0, 5, -5]} s={[20, 10]} color="#141a36" folds={12} />
    <SpotCone p={[0, 9, 0]} h={9} r={2.0} color="#e0f0ff" o={0.16} />
    <Box p={[0, 0.8, 0]} s={[1.6, 1.6, 1.6]} color="#e8e4dc" /><Box p={[0, 1.65, 0]} s={[1.8, 0.1, 1.8]} color="#c8c0b0" />
    <SteelBar p={[0, 2.0, 0.1]} rot={[0, -0.3, 0]} s={1.0} shine={1} />
    <Sparkle p={[0.5, 2.25, 0.4]} k={0.6 + 0.4 * Math.sin(t * 5)} s={0.7} t={t} />
    <Sign p={[0, 1.0, 0.82]} s={[1.4, 0.4]} text="SHEFFIELD 1913" bg="#141a36" fg="#e0e8ff" size={36} />
    {/* the rifle barrel it failed for */}
    <group position={[-3.4, 3.6, -3.2]}><Cyl p={[0, 0, 0]} rt={0.08} h={2.6} color="#5a5e6a" rot={[0, 0, 0.5]} />
      <group scale={failed}><Box p={[0, 0, 0.2]} s={[2.2, 0.16, 0.05]} color="#e0182d" rot={[0, 0, 0.8]} line={2} /><Box p={[0, 0, 0.2]} s={[2.2, 0.16, 0.05]} color="#e0182d" rot={[0, 0, -0.8]} line={2} /></group></group>
    <group position={[0, 5.8, -4.6]}><Box p={[0, 0, 0]} s={[7.2, 1.6, 0.2]} color="#2a2f48" />
      <Sign p={[0, 0, 0.12]} s={[6.8, 1.3]} text="STAINLESS STEEL" bg={lit > 0.5 ? "#e8f0ff" : "#3a405a"} fg={lit > 0.5 ? "#1a2a5a" : "#6a7090"} size={96} />
      {Array.from({ length: 14 }, (_, i) => <Ball key={i} p={[-3.4 + i * 0.52, 0.78 - (i % 2) * 1.56, 0.15]} r={0.07} color={lit * 14 > i ? "#fff2a0" : "#4a4e60"} ink={0} />)}
      {lit > 0.5 ? <Glow p={[0, 0, 0.4]} r={4} color="rgba(220,235,255,1)" o={0.35} /> : null}</group>
    {[-4.6, 4.6].map((x) => <Lamp key={x} p={[x, 0, -2.4]} color="#cfe0ff" />)}
    {[-1.6, 1.6].map((x) => <group key={x} position={[x, 0, 1.6]}><Cyl p={[0, 0.6, 0]} rt={0.06} h={1.2} color="#c8ccd8" line={2} /><Ball p={[0, 1.25, 0]} r={0.1} color="#c8ccd8" /></group>)}
    <Box p={[0, 1.1, 1.6]} s={[3.2, 0.07, 0.07]} color="#a0202e" line={1} />
    <Person p={[1.9, 0, 1.0]} h={3.4} look={harry} f={f} pose={{ mood: t < 46.4 ? "smile" : "grin", lookX: -1, arms: t > 46.4 ? "up" : "chest", armK: t > 46.4 ? seg(t, 46.4, 46.7, Easing.out(Easing.back(2))) : 0.5, squash: t > 46.4 && t < 46.7 ? 0.06 : 0 }} />
    <Dust t={t} area={[5, 5, 3]} color="rgba(220,235,255,.8)" />
  </>);
};

export const SS_FRAMES = 1373;
const CUTS = [0, ...[15, 35, 45, 64, 79, 95, 113, 122, 136].map((i) => NS[i]), SS_FRAMES / 30];
const TINT = ["rgba(255,140,60,.06)", "rgba(255,90,30,.08)", "rgba(40,70,180,.10)", "rgba(80,100,160,.06)", "rgba(0,140,160,.05)", "rgba(0,160,110,.05)", "rgba(0,200,180,.06)", "rgba(255,150,60,.07)", "rgba(40,60,160,.06)", "rgba(80,120,255,.06)"];
export const StainlessSteel: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10];
  const tr = ["ghost", "zoom", "ghost", "flash", "whip", "ghost", "zoom", "whip", "ghost", "flash"] as const;
  const bg = ["#3a1a10", "#2a100a", "#0a1430", "#2a2a32", "#183a44", "#1a5e52", "#061a24", "#4a2414", "#1a2234", "#141a36"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={warp(c.t)} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
