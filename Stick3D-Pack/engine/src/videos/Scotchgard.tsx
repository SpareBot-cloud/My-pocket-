// "Scotchgard: the accident" (3M lab 1953, Patsy Sherman & Sam Smith, latex on a canvas tennis shoe) — 9:16 720x1280 30fps, 18 scenes on Arghya's voiceover.
// In-world text only: 3M LAB sign, calendar 1953-1956, name plates P. SHERMAN / S. SMITH, hangar board, dropper labels, store sign, can labels.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Sign, Grade, Calendar, seg, lerp, V3, clamp } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Dust, Shelf, Plant } from "../style/props";
import { Cam, Key, FaceGroup, hand, HangLamp, SpotCone } from "../style/extra";
import { Chalkboard } from "../style/blackjack";
import { Sparkle, Beaker, Rain } from "../style/steel";
import { Microscope, Flask, Dropper } from "../style/eagle";
import { WorkTable, DisplayTable } from "../style/wine";
import { TennisShoe, Bead, beadPos, Duck, Sink, SINK_SPOUT, Splash, Burst, RubberRing, Jet, FuelDrum, SprayCan, CanShelf, Swatch } from "../style/scotch";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const tf = (t: number, a: number, b: number) => seg(t, a, b, io);
const H = 2.3, WK = 4.2;
const sherman: Look = { skin: "#f6dcc4", body: "#f4f4f0", outfit: "blazer", shirt: "#3a6ad8", hair: "bob", hairColor: "#5a3a22", shoe: INK };
const smith: Look = { skin: "#f3ddc6", body: "#f4f4f0", outfit: "blazer", shirt: "#ffffff", tie: "#2a3a6a", hair: "short", hairColor: "#2a1a10", glasses: true, shoe: INK };
const assistant: Look = { skin: "#fbe6d4", body: "#e0607a", outfit: "shirt", shirt: "#ffffff", hair: "bob", hairColor: "#c8903a", shoe: "#f2efe4" };
const shopper: Look = { skin: "#e8c4a0", body: "#3aa8a0", outfit: "shirt", shirt: "#f4efe6", hair: "bob", hairColor: "#2a1a10", shoe: INK };
const hexMix = (a: string, b: string, k: number) => { const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16)); return "#" + pa.map((v, i) => Math.round(lerp(v, pb[i], k)).toString(16).padStart(2, "0")).join(""); };

/* ================= the 3M lab ================= */
const BENCH: V3 = [-1.2, 0, -3.4], SINKP: V3 = [3.0, 0, -3.4], SH: V3 = [-1.9, 0, -4.4], SM: V3 = [-0.5, 0, -4.4];
const A0: V3 = [4.6, 0, -1.6], A1: V3 = [1.0, 0, -1.6], PUD: V3 = [0.72, 0, -1.5];
type LOpts = { t: number; f: number; night?: number; year?: string; puddle?: number; sinkOn?: number; people?: boolean; shPose?: object; smPose?: object; benchShoe?: boolean };
const Lab: React.FC<LOpts> = ({ t, f, night = 0, year = "1953", puddle = 0, sinkOn = 0, people = true, shPose = {}, smPose = {}, benchShoe }) => (<>
  <ambientLight intensity={lerp(1.05, 0.7, night)} /><directionalLight position={[-4, 9, 7]} intensity={lerp(0.85, 0.45, night)} color="#fff4e0" /><directionalLight position={[6, 4, 4]} intensity={0.3} color="#cfe8ff" />
  <Floor kind="tile" a="#cfe0d8" b="#b4cac0" w={18} d={16} unit={0.9} />
  <WallDoor z={-5.5} W={18} kind="plain" a="#e4ece8" b="#e4ece8" base="#3a6a62" />
  <SideWall x={-7} kind="plain" a="#d8e4de" b="#d8e4de" /><SideWall x={7} kind="plain" a="#d8e4de" b="#d8e4de" />
  <Box p={[-1.2, 4.35, -5.42]} s={[3.0, 0.9, 0.1]} color="#1a2a3a" line={3} />
  <Sign p={[-1.2, 4.35, -5.35]} s={[2.8, 0.75]} text="3M LAB" bg="#c8202e" fg="#ffffff" size={110} frame="#1a2a3a" />
  <Calendar p={[1.4, 3.3, -5.42]} month="YEAR" day={year} s={0.9} />
  <Box p={[4.4, 2.9, -5.44]} s={[2.2, 1.8, 0.06]} color={hexMix("#9ad4ff", "#141c3a", night)} line={4} />
  <Box p={[4.4, 2.9, -5.4]} s={[0.08, 1.8, 0.05]} color="#e4ece8" line={2} /><Box p={[4.4, 2.9, -5.4]} s={[2.2, 0.08, 0.05]} color="#e4ece8" line={2} />
  {night > 0.5 ? <Ball p={[4.9, 3.4, -5.38]} r={0.16} color="#fff6c8" ink={0} /> : <Ball p={[3.9, 3.4, -5.38]} r={0.2} color="#ffe14a" ink={0} />}
  <Shelf p={[-5.4, 0, -5.1]} w={2.4} rows={4} seed={3} wood="#5a6a74" />
  <Sign p={[SH[0], 3.25, -5.42]} s={[1.3, 0.36]} text="P. SHERMAN" bg="#1a2a3a" fg="#f2f2f2" size={44} />
  <Sign p={[SM[0] + 0.3, 3.25, -5.42]} s={[1.3, 0.36]} text="S. SMITH" bg="#1a2a3a" fg="#f2f2f2" size={44} />
  <WorkTable p={BENCH} w={3.0} d={1.0} />
  <Microscope p={[BENCH[0] - 1.1, 0.9, BENCH[2] - 0.15]} s={0.6} />
  <Flask p={[BENCH[0] + 0.9, 0.9, BENCH[2] - 0.2]} s={0.5} liquid="#3a8ad8" />
  <Flask p={[BENCH[0] + 1.25, 0.9, BENCH[2] + 0.1]} s={0.4} liquid="#e0a030" />
  <group position={[BENCH[0] - 0.55, 0.9, BENCH[2] - 0.25]} scale={0.3}><Beaker p={[0, 0, 0]} liquid="#efe2b8" t={t} h={0.9} /></group>
  <RubberRing p={[BENCH[0] + 0.45, 0.93, BENCH[2] + 0.25]} r={0.12} />
  {benchShoe ? <TennisShoe p={[BENCH[0], 0.9, BENCH[2] + 0.15]} s={0.6} /> : null}
  <Sink p={SINKP} w={2.0} d={0.7} on={sinkOn} t={t} />
  <Plant p={[6.2, 0, -4.8]} s={1.1} />
  {[-2.0, 2.6].map((x) => <HangLamp key={x} p={[x, 5.4, -2.4]} color="#3a6a62" o={lerp(0.6, 1, night)} />)}
  <Splash p={PUD} k={puddle} s={0.8} />
  {people ? <>
    <Person p={SH} h={H} look={sherman} f={f} pose={{ mood: "smile", lookX: 0.3, ...shPose }} />
    <Person p={SM} h={H * 1.04} look={smith} f={f + 11} pose={{ mood: "deadpan", lookX: -0.3, ...smPose }} />
  </> : null}
  <Dust t={t} n={10} area={[7, 3, 4]} color="rgba(255,250,230,.5)" />
</>);
const BeakerProp: React.FC<{ p: V3; rot?: number }> = ({ p, rot = 0 }) => <group position={p} rotation={[0, 0, rot]} scale={0.26}><Beaker p={[0, 0, 0]} liquid="#efe2b8" t={0} h={0.9} /></group>;

/* ============ S1 0 – 2.36  in a 3M lab in the 1950s ============ */
const HB: [number, number] = [0.22, 0.46];
const K1: Key[] = [{ t: 0, pos: [0.0, 5.6, 7.5], look: [0.0, 2.6, -4.5], fov: 58 }, { t: 2.5, pos: [0.6, 3.6, 4.6], look: [0.4, 2.0, -3.8], fov: 56 }];
const S1 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K1} fovKick={[1.14]} />
  <Lab t={t} f={f} shPose={{ armR: [0.12, 0.5 + 0.03 * Math.sin(t * 5)], armRK: 1 }} smPose={{ armL: [-0.1, 0.48], armLK: 1, mood: "smile" }} />
  <Person p={A0} h={H} look={assistant} f={f} pose={{ mood: "smile", flip: true, armR: HB, armRK: 1 }} />
  <FaceGroup p={A0}><BeakerProp p={[...hand(H, HB, 0, true).slice(0, 2).map((v, i) => i === 1 ? (v as number) - 0.15 : v), 0.08] as V3} /></FaceGroup>
</>);

/* ============ S2 2.36 – 6.09  a beaker of synthetic latex slips from an assistant's hand ============ */
const beakerLocal = (t: number): { p: V3; rot: number } => {
  const h0 = hand(H, HB, 0, true), y0 = h0[1] - 0.15;
  if (t < 4.43) return { p: [h0[0], y0, 0.08], rot: 0 };
  if (t < 5.25) { const k = (t - 4.43) / 0.82; return { p: [lerp(h0[0], h0[0] - 0.05, k), y0 + 0.7 * Math.sin(Math.PI * k), 0.08], rot: (t - 4.43) * 3 }; }
  if (t < 5.63) { const k = (t - 5.25) / 0.38; return { p: [lerp(h0[0] - 0.05, h0[0] + 0.05, k), y0 + 0.3 * Math.sin(Math.PI * k), 0.08], rot: (t - 4.43) * 3 }; }
  const k = clamp((t - 5.63) / 0.63); return { p: [lerp(h0[0] + 0.05, h0[0] + 0.2, k), Math.max(0.02, lerp(y0, 0.02, k * k)), 0.08], rot: (t - 4.43) * 4 };
};
const K2: Key[] = [{ t: 2.3, pos: [3.8, 2.3, 3.0], look: [3.6, 1.3, -1.6], fov: 54 }, { t: 4.4, pos: [1.4, 2.0, 2.0], look: [1.0, 1.2, -1.6], fov: 52 }, { t: 6.2, pos: [1.0, 1.4, 1.0], look: [0.8, 0.6, -1.6], fov: 50 }];
const S2 = ({ t, f }: Ctx) => {
  const k = tf(t, 2.4, 4.4), p: V3 = [lerp(A0[0], A1[0], k), 0, A0[2]], mv = t > 2.4 && t < 4.4 ? 1 : 0;
  const b = beakerLocal(t), juggling = t >= 4.43 && t < 5.63;
  const arm: [number, number] = juggling ? [-b.p[0] / H, (b.p[1] + 0.15) / H] : HB;
  return (<>
    <Cam t={t} keys={K2} fovKick={[4.43]} />
    <Lab t={t} f={f} shPose={{ armR: [0.12, 0.5 + 0.03 * Math.sin(t * 5)], armRK: 1 }} />
    <Person p={p} h={H} look={assistant} f={f} pose={{ walk: (A0[0] - p[0]) * WK, speed: mv, flip: true, mood: t > 4.43 ? "shock" : "smile", tilt: juggling ? 0.08 * Math.sin((t - 4.43) * 9) : 0,
      ...(t < 5.63 ? { armR: arm, armRK: 1, armL: juggling ? [-arm[0] - 0.3, arm[1]] as [number, number] : undefined, armLK: juggling ? 1 : 0 } : { arms: "head", armK: tf(t, 5.63, 5.85) }), sweat: t > 4.43 ? 0.6 : 0 }} />
    <FaceGroup p={p}><BeakerProp p={b.p} rot={b.rot} /></FaceGroup>
  </>);
};

/* ============ shoe macro (S3 and the S16 replay) ============ */
const ShoeMacro: React.FC<{ tt: number; f: number; sepia?: boolean }> = ({ tt }) => {
  const hit = 6.26, by = tt < hit ? Math.max(0.05, 2.6 - 2.55 * clamp((tt - 6.05) / 0.21) ** 2) : 0;
  return (<>
    <ambientLight intensity={1.05} /><directionalLight position={[-3, 6, 5]} intensity={0.8} color="#fff4e0" />
    <Floor kind="tile" a="#cfe0d8" b="#b4cac0" w={14} d={14} unit={0.9} />
    <Box p={[0, 2, -4]} s={[14, 4, 0.2]} color="#e4ece8" line={0} />
    <Box p={[-1.6, 0.45, -2.6]} s={[0.12, 0.9, 0.12]} color="#6a6a74" line={2} /><Box p={[1.8, 0.45, -2.8]} s={[0.12, 0.9, 0.12]} color="#6a6a74" line={2} />
    <Box p={[2.8, 0.45, -3.2]} s={[1.6, 0.9, 0.7]} color="#5a7a8a" line={3} />
    <TennisShoe p={[0, 0, 0]} wet={tf(tt, 6.32, 6.7)} />
    <Cyl p={[-0.3, 1.9, 0]} rt={0.06} h={3.0} color={INK} line={0} />
    <TennisShoe p={[-0.5, 0, -0.9]} />
    <Cyl p={[-0.8, 1.9, -0.9]} rt={0.06} h={3.0} color={INK} line={0} />
    {tt < hit ? <BeakerProp p={[0.95, by, 0.35]} rot={tt * 4} /> : null}
    <Splash p={[0.85, 0, 0.35]} k={tf(tt, hit, hit + 0.5)} s={1.2} />
    <Burst p={[0.85, 0.02, 0.35]} k={clamp((tt - hit) / 0.7)} n={16} reach={1.1} />
    <Dust t={tt} n={8} area={[4, 2, 2]} color="rgba(255,250,230,.5)" />
  </>);
};
const K3: Key[] = [{ t: 6.0, pos: [0.9, 1.3, 5.0], look: [0.3, 0.45, 0], fov: 46 }, { t: 8.7, pos: [0.35, 1.0, 3.6], look: [0.15, 0.4, 0], fov: 42 }];
const S3 = ({ t, f }: Ctx) => (<><Cam t={t} keys={K3} fovKick={[7.29]} impacts={[[6.26, 0.03]]} /><ShoeMacro tt={t} f={f} /></>);

/* ============ S4 8.58 – 11.86  meant to become a rubber that could survive jet fuel ============ */
const TRAY: V3 = [2.2, 0.9, -1.6];
const K4: Key[] = [{ t: 8.5, pos: [-1.6, 2.6, 4.2], look: [-0.4, 2.0, -4.0], fov: 56 }, { t: 10.2, pos: [1.6, 2.2, 1.2], look: [2.2, 1.2, -1.6], fov: 50 }, { t: 12.0, pos: [2.2, 2.0, 1.0], look: [2.4, 1.4, -2.4], fov: 48 }];
const S4 = ({ t }: Ctx) => {
  const lift = tf(t, 10.2, 10.6) * (1 - tf(t, 11.3, 11.7));
  return (<>
    <Cam t={t} keys={K4} fovKick={[10.43, 11.0]} />
    <ambientLight intensity={0.9} /><directionalLight position={[-4, 9, 6]} intensity={0.8} color="#e0ecff" />
    <Floor kind="tile" a="#8a8e96" b="#7a7e86" w={20} d={16} unit={2.0} />
    <WallDoor z={-6} W={20} kind="plain" a="#2a3a5a" b="#2a3a5a" base="#1a2438" />
    <SideWall x={-8} kind="plain" a="#33456a" b="#33456a" /><SideWall x={8} kind="plain" a="#33456a" b="#33456a" />
    <Jet p={[-1.2, 0, -4.0]} s={1.5} />
    <FuelDrum p={[-5.2, 0, -3.0]} /><FuelDrum p={[-4.3, 0, -3.4]} /><FuelDrum p={[3.6, 0, -4.4]} />
    <Chalkboard p={[4.2, 3.3, -5.92]} s={[3.2, 1.7]} lines={["GOAL:", "RUBBER THAT", "SURVIVES JET FUEL"]} k={tf(t, 8.8, 11.4)} />
    <WorkTable p={[TRAY[0], 0, TRAY[2]]} w={1.8} d={0.9} />
    <Box p={[TRAY[0], TRAY[1] + 0.04, TRAY[2]]} s={[0.9, 0.08, 0.6]} color="#c0c8d4" line={2} />
    <Box p={[TRAY[0], TRAY[1] + 0.085, TRAY[2]]} s={[0.8, 0.01, 0.5]} color="#e0a030" line={0} />
    <RubberRing p={[TRAY[0], TRAY[1] + 0.1 + lift * 0.4, TRAY[2]]} r={0.16} rot={[Math.PI / 2 - lift * 1.1, 0, 0]} />
    <Sparkle p={[TRAY[0] + 0.2, TRAY[1] + 0.7, TRAY[2] + 0.1]} k={tf(t, 10.45, 10.7) * (1 - tf(t, 11.2, 11.5))} s={0.4} t={t} />
    {[-3, 2].map((x) => <HangLamp key={x} p={[x, 5.8, -2.5]} color="#4a5a7a" />)}
    <SpotCone p={[-1.2, 5.8, -4.0]} h={5.8} r={2.4} o={0.1} />
  </>);
};

/* ============ S5 11.86 – 15.63  the project chemists Patsy Sherman and Sam Smith had been given ============ */
const K5: Key[] = [{ t: 11.7, pos: [-1.2, 2.6, 2.6], look: [-1.2, 1.7, -4.4], fov: 54 }, { t: 13.3, pos: [-1.6, 2.2, 0.2], look: [-1.8, 1.8, -4.4], fov: 50 }, { t: 15.8, pos: [-0.8, 2.2, 0.2], look: [-0.6, 1.8, -4.4], fov: 50 }];
const S5 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K5} fovKick={[12.94, 14.03]} />
  <Lab t={t} f={f} shPose={{ mood: t > 12.9 ? "grin" : "smile", armR: [0.28, lerp(0.5, 0.9, tf(t, 12.9, 13.2) * (1 - tf(t, 14.0, 14.3)))], armRK: 1 }} smPose={{ mood: t > 14.0 ? "smile" : "deadpan", armL: [-0.28, lerp(0.5, 0.88, tf(t, 14.0, 14.3) * (1 - tf(t, 15.1, 15.4)))], armLK: 1 }} />
  <Jet p={[BENCH[0] + 0.15, 0.9, BENCH[2] + 0.2]} s={0.15} />
  <Glow p={[SH[0], 2.0, SH[2] + 0.3]} r={1.2} color="rgba(255,240,180,1)" o={0.3 * tf(t, 12.9, 13.2) * (1 - tf(t, 13.9, 14.2))} />
  <Glow p={[SM[0], 2.0, SM[2] + 0.3]} r={1.2} color="rgba(255,240,180,1)" o={0.3 * tf(t, 14.0, 14.3)} />
</>);

/* ============ S6 15.63 – 18.31  now it's ruined, and it's early in Sherman's career ============ */
const SH6: V3 = [-0.5, 0, -1.8], AS6: V3 = [2.0, 0, -1.7];
const K6: Key[] = [{ t: 15.5, pos: [0.8, 5.6, 2.0], look: [0.7, 0.4, -1.6], fov: 54 }, { t: 16.6, pos: [0.7, 5.0, 1.4], look: [0.6, 0.6, -1.7], fov: 54 }, { t: 18.5, pos: [-0.3, 2.0, 0.9], look: [-0.5, 1.8, -1.8], fov: 46 }];
const S6 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K6} fovKick={[15.92]} />
  <Lab t={t} f={f} puddle={1} people={false} />
  <Person p={SH6} h={H} look={sherman} f={f} pose={{ mood: t > 15.9 ? "worry" : "shock", lookX: 0.6, arms: "head", armK: tf(t, 15.9, 16.2), sweat: 0.6, nerv: t > 17.6 ? 0.55 : 0, hunch: 0.3 }} />
  <Person p={AS6} h={H} look={assistant} f={f + 5} pose={{ mood: "gulp", lookX: -0.6, flip: true, arms: "chest", armK: 0.6, sweat: 0.5, hunch: 0.4 }} />
  <Person p={SM} h={H * 1.04} look={smith} f={f + 11} pose={{ mood: "worry", lookX: 0.4 }} />
</>);

/* ============ S7 18.31 – 20.71  the assistant tries to wash the shoe clean ============ */
const AS7: V3 = [SINKP[0], 0, -4.15], SP = SINK_SPOUT(SINKP, 2.0);
const K7: Key[] = [{ t: 18.2, pos: [3.4, 2.2, 0.8], look: [3.0, 1.4, -3.8], fov: 50 }, { t: 20.8, pos: [3.0, 2.0, -0.4], look: [2.9, 1.35, -3.8], fov: 48 }];
const S7 = ({ t, f }: Ctx) => {
  const sx = Math.sin(t * 16) * 0.05, SW: V3 = [SP[0] + 0.15, 1.2, -3.55], lh: [number, number] = [(SW[0] - 0.25 - AS7[0]) / H, (SW[1] + 0.1) / H], brush: [number, number] = [(SW[0] + 0.05 - AS7[0]) / H + sx, 0.6];
  const bh = hand(H, brush, 0, false, 0.5);
  return (<>
    <Cam t={t} keys={K7} fovKick={[19.3]} />
    <Lab t={t} f={f} sinkOn={1} people={false} puddle={1} />
    <Person p={AS7} h={H} look={assistant} f={f} pose={{ mood: t > 19.9 ? "angry" : "worry", armL: lh, armLK: 1, armR: brush, armRK: 1, sweat: 0.4, lookX: -0.2 }} />
    <FaceGroup p={AS7}>
      <group position={[bh[0], bh[1] - 0.02, bh[2]]}><Box p={[0, 0, 0]} s={[0.26, 0.06, 0.1]} color="#8a5a32" line={2} /><Box p={[0, -0.06, 0]} s={[0.26, 0.06, 0.1]} color="#f2d27a" line={1} /></group>
    </FaceGroup>
    <TennisShoe p={[SW[0] - 0.1, SW[1] - 0.1, SW[2]]} s={0.55} />
    {[0, 1, 2, 3].map((i) => { const k = (t * 2.5 + i / 4) % 1; return <Bead key={i} p={[SW[0] + k * 0.45 * (i % 2 ? 1 : -1), SW[1] + 0.1 - k * k * 0.25, SW[2] + 0.1]} r={0.035} />; })}
  </>);
};

/* ============ S8 20.71 – 21.86  nothing works ============ */
const K8: Key[] = [{ t: 20.6, pos: [3.1, 2.0, -1.2], look: [3.0, 1.75, -4.15], fov: 46 }, { t: 22.0, pos: [3.05, 2.0, -1.6], look: [3.0, 1.8, -4.15], fov: 44 }];
const S8 = ({ t, f }: Ctx) => {
  const up: [number, number] = [-0.25, lerp(0.5, 0.82, tf(t, 20.72, 21.0))], sh = hand(H, up, 0, false, 0.1);
  return (<>
    <Cam t={t} keys={K8} fovKick={[21.06]} />
    <Lab t={t} f={f} sinkOn={1} people={false} />
    <Person p={AS7} h={H} look={assistant} f={f} pose={{ mood: "angry", armL: up, armLK: 1, arms: "shrug", armK: tf(t, 21.0, 21.25), lookX: Math.sin(t * 9) * 0.5 * tf(t, 21.06, 21.2), sweat: 0.5 }} />
    <FaceGroup p={AS7}><TennisShoe p={[sh[0] - 0.12, sh[1] - 0.1, sh[2]]} s={0.5} /></FaceGroup>
    <Sparkle p={[AS7[0] - 0.7, 2.2, AS7[2] + 0.4]} k={tf(t, 21.06, 21.25) * (1 - tf(t, 21.5, 21.8))} s={0.3} t={t} />
  </>);
};

/* ============ S9 21.86 – 23.55  water beads up and runs off (shoe macro in the basin) ============ */
const K9: Key[] = [{ t: 21.8, pos: [0.5, 1.6, 3.4], look: [0.05, 0.35, 0], fov: 42 }, { t: 23.7, pos: [0.3, 1.25, 2.7], look: [0.05, 0.35, 0], fov: 40 }];
const DRIPS = [[21.9, 0.1, 0.05, 1], [22.15, -0.1, -0.05, -1], [22.4, 0.25, 0.0, 1], [22.65, 0.0, 0.05, -1], [22.85, -0.2, 0.0, 1], [23.05, 0.15, -0.05, -1], [23.25, 0.05, 0.0, 1]];
const S9 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K9} fovKick={[22.15]} />
  <ambientLight intensity={1.0} /><directionalLight position={[-3, 6, 5]} intensity={0.85} color="#f0f8ff" />
  <Box p={[0, -0.03, 0]} s={[4, 0.06, 3]} color="#c8d4dc" line={2} />
  <Box p={[0, 0.4, -1.5]} s={[4, 0.9, 0.08]} color="#b8c4cc" line={2} /><Box p={[-2, 0.4, 0]} s={[0.08, 0.9, 3]} color="#b8c4cc" line={2} /><Box p={[2, 0.4, 0]} s={[0.08, 0.9, 3]} color="#b8c4cc" line={2} />
  <Cyl p={[0.9, 0.01, 0.4]} rt={0.12} h={0.02} color="#5a6270" line={1} />
  <TennisShoe p={[0, 0, 0]} rot={[0, 0.25, 0]} />
  {DRIPS.map(([t0, x, z, side], i) => { const bp = beadPos(t, t0, [x, 0.44 - Math.max(0, x) * 0.2, z], [x + 0.05, 0.2, side * 0.25], 0.02); return bp ? <Bead key={i} p={bp} r={0.045} /> : null; })}
  {DRIPS.map(([t0, x, , side], i) => t > t0 + 1.0 ? <Bead key={"p" + i} p={[x + 0.3, 0.01, side * 0.42]} r={0.04} flat={1} /> : null)}
</>);

/* ============ S10 23.55 – 25.3  like water off a duck's back ============ */
const K10: Key[] = [{ t: 23.4, pos: [0.5, 1.5, 5.6], look: [0.1, 0.7, 0], fov: 46 }, { t: 25.5, pos: [0.3, 1.3, 4.2], look: [0.1, 0.7, 0], fov: 42 }];
const S10 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K10} fovKick={[24.72]} />
  <ambientLight intensity={1.05} /><directionalLight position={[4, 8, 5]} intensity={0.9} color="#fff2d0" />
  <Box p={[0, 6, -14]} s={[60, 20, 0.2]} color="#8ad0ff" line={0} />
  <Box p={[0, -0.02, 0]} s={[40, 0.04, 30]} color="#3a88b8" line={0} />
  <Box p={[0, 0.1, -5]} s={[40, 0.3, 4]} color="#5aa84a" line={0} />
  {Array.from({ length: 14 }, (_, i) => <Cyl key={i} p={[-5 + i * 0.75 + Math.sin(i) * 0.2, 0.7, -3.4 - (i % 3) * 0.3]} rt={0.03} h={1.3 + (i % 3) * 0.3} color="#2e7a3a" line={1} />)}
  <Rain t={t} c={[0, 0, 0]} area={[6, 4, 3]} n={50} />
  {[0, 1, 2, 3].map((i) => <Cyl key={i} p={[Math.sin(i * 2) * 1.4, 0.005, Math.cos(i * 3) * 0.8]} rt={0.1 + ((t * 0.8 + i / 4) % 1) * 0.5} h={0.005} color="#6ab0dc" line={1} />)}
  <Duck p={[0, 0, 0]} s={1.3} t={t} />
  {[0, 1, 2, 3, 4, 5].map((i) => { const t0 = 23.6 + i * 0.27, bp = beadPos(t, t0, [-0.15 + (i % 3) * 0.12, 0.6, 0], [-0.1 + (i % 3) * 0.15, 0.3, i % 2 ? 0.45 : -0.45], 0.0); return bp ? <Bead key={i} p={bp} r={0.05} /> : null; })}
</>);

/* ============ S11 25.3 – 27.34  solvents bead up and run off ============ */
const SH11: V3 = [-3.35, 0, -3.3], SHOE_B: V3 = [-2.05, 0.9, -3.05], dropHand: [number, number] = [0.3, 0.64];
const K11: Key[] = [{ t: 25.2, pos: [-2.2, 1.9, 0.4], look: [-2.6, 1.3, -3.3], fov: 46 }, { t: 27.5, pos: [-2.4, 1.7, -0.4], look: [-2.5, 1.2, -3.3], fov: 42 }];
const S11 = ({ t, f }: Ctx) => {
  const dh = hand(H, dropHand);
  return (<>
    <Cam t={t} keys={K11} fovKick={[25.77]} />
    <Lab t={t} f={f} people={false} />
    <TennisShoe p={SHOE_B} s={0.6} />
    <Person p={SH11} h={H} look={sherman} f={f} pose={{ mood: t > 26.4 ? "shock" : "smile", armR: dropHand, armRK: 1, lookX: 0.5 }} />
    <Person p={SM} h={H * 1.04} look={smith} f={f + 11} pose={{ mood: "worry", lookX: -0.6, arms: "chest", armK: 0.5 }} />
    <FaceGroup p={SH11}><Dropper p={[dh[0], dh[1] - 0.12, dh[2]]} rot={[0, 0, -2.0 * tf(t, 25.35, 25.6)]} s={0.7} label="SOLVENT" /></FaceGroup>
    {[0, 1, 2, 3, 4, 5].map((i) => { const t0 = 25.65 + i * 0.22, bp = beadPos(t, t0, [SHOE_B[0] - 0.05 + 0.05 * (i % 3), SHOE_B[1] + 0.22, SHOE_B[2]], [SHOE_B[0] + 0.05, SHOE_B[1] + 0.1, SHOE_B[2] + (i % 2 ? 0.16 : -0.16)], SHOE_B[1] + 0.02); return bp ? <Bead key={i} p={bp} r={0.035} color={i % 2 ? "#ff9a2a" : "#5ad06a"} /> : null; })}
  </>);
};

/* ============ S12 27.34 – 30.89  the canvas looks exactly the same, yet no liquid will soak in ============ */
const K12: Key[] = [{ t: 27.2, pos: [0.1, 2.6, 4.0], look: [0.1, 0.3, 0], fov: 44 }, { t: 31.0, pos: [0.15, 2.2, 3.3], look: [0.1, 0.3, 0], fov: 42 }];
const S12 = ({ t }: Ctx) => {
  const mg = lerp(-0.5, 0.5, tf(t, 27.5, 28.9)), drop = (x: number, t0: number) => t < t0 ? null : t < t0 + 0.25 ? <Bead p={[x, lerp(1.3, 0.3, (t - t0) / 0.25), 0.05]} r={0.06} /> : null;
  return (<>
    <Cam t={t} keys={K12} fovKick={[28.07, 29.44]} />
    <ambientLight intensity={1.0} /><directionalLight position={[-3, 6, 5]} intensity={0.85} color="#fff4e0" />
    <Box p={[0, -0.05, 0]} s={[5, 0.1, 3]} color="#d8d0c0" line={2} />
    <Box p={[0, 1.2, -1.6]} s={[5, 2.6, 0.1]} color="#e4ece8" line={0} />
    <TennisShoe p={[-0.5, 0, 0]} />
    <Swatch p={[0.75, 0, 0.05]} s={[0.7, 0.7]} soak={tf(t, 29.85, 30.6)} />
    {t < 29.3 ? <group position={[mg - 0.2, 0.85, 0.25]} rotation={[0.9, 0, 0]}><Cyl p={[0, 0, 0]} rt={0.24} h={0.04} color="#d8f2ff" line={3} /><Box p={[0.32, 0, 0.12]} s={[0.36, 0.06, 0.06]} color="#5a2e18" line={2} /></group> : null}
    {drop(-0.4, 29.6)}{drop(0.75, 29.6)}
    {t > 29.85 ? <Bead p={[-0.4, 0.47, 0.05]} r={0.06} /> : null}
    <Plant p={[2.0, 0, -1.0]} s={0.6} /><Flask p={[-1.8, 0, -0.9]} s={0.6} liquid="#3a8ad8" />
  </>);
};

/* ============ S13 30.89 – 35.42  they realize it's far more valuable than rubber ============ */
const RING: V3 = [-0.45, 0.93, -3.2];
const K13: Key[] = [{ t: 30.8, pos: [-1.2, 2.2, 0.6], look: [-1.2, 1.9, -4.4], fov: 50 }, { t: 33.0, pos: [-1.2, 2.1, 0.2], look: [-1.2, 1.7, -4.2], fov: 48 }, { t: 35.5, pos: [-1.0, 1.8, -1.2], look: [-1.0, 1.05, -3.4], fov: 46 }];
const S13 = ({ t, f }: Ctx) => {
  const jump = t > 31.78 && t < 32.2 ? Math.sin((t - 31.78) / 0.42 * Math.PI) : 0, rx = lerp(RING[0], 0.7, tf(t, 34.81, 35.2));
  const push: [number, number] = [(rx - SM[0] - 0.12) / (H * 1.04), 0.4];
  return (<>
    <Cam t={t} keys={K13} fovKick={[31.78, 34.0]} />
    <Lab t={t} f={f} people={false} benchShoe />
    <Person p={[SH[0], 0, SH[2]]} h={H} look={sherman} f={f} pose={{ mood: t > 32.2 ? "grin" : t > 31.78 ? "shock" : "deadpan", air: jump, squash: t > 31.6 && t < 31.78 ? 0.1 : 0, arms: t > 32.2 ? "up" : "head", armK: tf(t, 31.78, 32.0), lookX: 0.4 }} />
    <Person p={SM} h={H * 1.04} look={smith} f={f + 11} pose={{ mood: t > 32.3 ? "grin" : t > 31.9 ? "shock" : "deadpan", air: t > 31.9 && t < 32.3 ? Math.sin((t - 31.9) / 0.4 * Math.PI) : 0, lookX: -0.4, ...(t > 34.5 ? { armR: push, armRK: tf(t, 34.5, 34.8) } : { arms: "chest", armK: 0.4 }) }} />
    {t > 34.5 ? null : <RubberRing p={RING} r={0.12} />}
    {t > 34.5 ? <RubberRing p={[rx, RING[1], RING[2]]} r={0.12} /> : null}
    <Glow p={[BENCH[0], 1.2, BENCH[2] + 0.4]} r={0.5 + 0.5 * tf(t, 33.4, 34.2)} color="rgba(255,215,90,1)" o={0.7 * tf(t, 33.4, 34.2)} />
    <Sparkle p={[BENCH[0] + 0.2, 1.5, BENCH[2] + 0.4]} k={tf(t, 34.0, 34.3)} s={0.4} t={t} />
    <Sparkle p={[-1.2, 3.3, -4.0]} k={tf(t, 31.8, 32.0) * (1 - tf(t, 32.4, 32.7))} s={0.6} t={t} />
  </>);
};

/* ============ S14 35.42 – 39.39  a coating that makes fabric repel oil, water and other liquids ============ */
const LIQ: [number, string, string][] = [[37.39, "#e0a020", "OIL"], [37.83, "#8ccfff", "WATER"], [38.69, "#6a3a18", "COFFEE"]];
const K14: Key[] = [{ t: 35.3, pos: [0.7, 1.7, 5.2], look: [0, 0.85, 0], fov: 46 }, { t: 39.5, pos: [-0.5, 1.5, 4.4], look: [0, 0.8, 0], fov: 44 }];
const S14 = ({ t }: Ctx) => {
  const sweep = tf(t, 35.5, 36.6), sheen = tf(t, 36.3, 36.9);
  return (<>
    <Cam t={t} keys={K14} fovKick={[36.32, 37.39, 37.83, 38.69]} />
    <ambientLight intensity={0.95} /><directionalLight position={[-3, 6, 5]} intensity={0.9} color="#f4f8ff" />
    <Box p={[0, 3, -2.2]} s={[10, 7, 0.1]} color="#24344e" line={0} />
    <Box p={[0, -0.05, 0]} s={[4.4, 0.1, 2.2]} color="#d8d0c0" line={2} />
    <Box p={[0, 0.12, 0.1]} s={[2.0, 0.24, 1.1]} color="#3a6ab8" line={3} />
    {[-0.6, 0, 0.6].map((x) => <Box key={x} p={[x, 0.245, 0.1]} s={[0.02, 0.01, 1.0]} color="#2a4a88" line={0} />)}
    <Glow p={[lerp(-1.1, 1.1, sweep), 0.35, 0.3]} r={0.5} color="rgba(200,240,255,1)" o={0.8 * sweep * (1 - sheen)} />
    {sheen > 0 ? <Box p={[0, 0.255, 0.1]} s={[2.0 * sheen, 0.005, 1.1]} color="#cfeaff" line={0} /> : null}
    {[-1.6, 1.6].map((x) => <Box key={x} p={[x, 0.9, -0.6]} s={[0.08, 1.8, 0.08]} color="#5a6270" line={2} />)}
    <Box p={[0, 1.8, -0.6]} s={[3.3, 0.08, 0.08]} color="#5a6270" line={2} />
    {LIQ.map(([t0, c, name], i) => { const x = -0.6 + i * 0.6; return (<group key={i}>
      <Box p={[x, 1.55, -0.6]} s={[0.04, 0.5, 0.04]} color="#5a6270" line={1} />
      <Cyl p={[x, 1.2, -0.2]} rt={0.12} h={0.36} color={c} line={2} /><Cyl p={[x, 0.98, -0.2]} rt={0.01} rb={0.05} h={0.08} color="#c0c8d4" line={1} />
      <Box p={[x, 1.2, -0.6 + 0.07]} s={[0.04, 0.04, 0.4]} color="#5a6270" line={1} />
      <Sign p={[x, 1.2, -0.06]} s={[0.5, 0.15]} text={name} bg="#f4ecd8" fg={INK} size={26} />
      {(() => { const bp = beadPos(t, t0, [x, 0.33, 0.0], [x + 0.05, 0.3, 0.68], -0.02); return bp ? <Bead p={[bp[0], bp[1], bp[2] + (bp[1] > 0.33 ? -0.2 * clamp((bp[1] - 0.33) / 0.6) : 0)]} r={0.06} color={c} /> : null; })()}
      <Sparkle p={[x, 0.45, 0.2]} k={tf(t, t0 + 0.2, t0 + 0.3) * (1 - tf(t, t0 + 0.4, t0 + 0.6))} s={0.25} t={t} />
    </group>); })}
  </>);
};

/* ============ S15 39.39 – 41.35  three years of refining followed ============ */
const K15: Key[] = [{ t: 39.3, pos: [0.4, 3.0, 2.4], look: [0.6, 2.4, -4.6], fov: 54 }, { t: 41.5, pos: [0.4, 3.6, 4.4], look: [0.4, 2.4, -4.6], fov: 56 }];
const S15 = ({ t, f }: Ctx) => {
  const ph = clamp((t - 39.5) / 1.6) * 3, night = (1 - Math.cos(ph * Math.PI * 2)) / 2, yr = String(1953 + Math.min(3, Math.floor(ph + 0.5)));
  return (<>
    <Cam t={t} keys={K15} fovKick={[39.66]} />
    <Lab t={t} f={f} night={night} year={yr} benchShoe shPose={{ armR: [0.15 + 0.06 * Math.sin(t * 14), 0.5], armRK: 1, mood: "smile" }} smPose={{ armL: [-0.15 + 0.06 * Math.sin(t * 13), 0.48], armLK: 1, mood: "smile" }} />
    <Flask p={[BENCH[0] - 0.6, 0.9, BENCH[2] + 0.3]} s={0.4} liquid="#5ad06a" glow={0} t={t} />
  </>);
};

/* ============ S16 41.35 – 44.1  then the accident that ruined a batch of jet-fuel rubber (replay) ============ */
const K16: Key[] = [{ t: 41.2, pos: [-1.6, 1.6, 4.6], look: [0.4, 0.45, 0], fov: 44 }, { t: 44.2, pos: [-0.6, 1.2, 3.4], look: [0.4, 0.4, 0.1], fov: 42 }];
const S16 = ({ t, f }: Ctx) => (<><Cam t={t} keys={K16} fovKick={[41.65, 42.33]} /><ShoeMacro tt={t - 41.65 + 6.1} f={f} sepia /></>);

/* ============ store (S17, S18) ============ */
const Store: React.FC<{ t: number; hero?: number }> = ({ t, hero = 0 }) => (<>
  <ambientLight intensity={1.05} /><directionalLight position={[-4, 9, 7]} intensity={0.85} color="#fff4e0" />
  <Floor kind="tile" a="#f2e6c8" b="#e0c8a0" w={20} d={16} unit={1.0} />
  <WallDoor z={-6} W={20} kind="plain" a="#f4d8a0" b="#f4d8a0" base="#a8402a" />
  <SideWall x={-8} kind="plain" a="#f0d098" b="#f0d098" /><SideWall x={8} kind="plain" a="#f0d098" b="#f0d098" />
  <Sign p={[0, 4.6, -5.9]} s={[4.4, 1.0]} text="GENERAL STORE" bg="#a8202e" fg="#ffffff" size={90} frame="#3a1a10" />
  <CanShelf p={[-3.0, 0, -5.2]} w={3.2} hero={0} /><CanShelf p={[0.6, 0, -5.2]} w={3.2} hero={hero} /><CanShelf p={[4.2, 0, -5.2]} w={3.2} />
  {[-3, 1, 5].map((x) => <HangLamp key={x} p={[x, 5.8, -3.0]} color="#a8402a" />)}
  <Plant p={[-6.8, 0, -4.6]} s={1.0} />
  <Dust t={t} n={10} area={[7, 3, 4]} color="rgba(255,240,200,.5)" />
</>);

/* ============ S17 44.1 – 45.3  reached store shelves ============ */
const K17: Key[] = [{ t: 44.0, pos: [-3.2, 2.6, 1.6], look: [-2.6, 1.6, -5.2], fov: 52 }, { t: 45.5, pos: [0.4, 2.2, 0.4], look: [0.6, 1.4, -5.2], fov: 50 }];
const S17 = ({ t, f }: Ctx) => {
  const x = lerp(-3.4, -0.9, tf(t, 44.1, 45.1));
  return (<>
    <Cam t={t} keys={K17} fovKick={[44.53]} />
    <Store t={t} hero={tf(t, 44.84, 45.1)} />
    <Person p={[x, 0, -3.6]} h={H} look={shopper} f={f} pose={{ walk: x * WK, speed: t < 45.1 ? 1 : 0, mood: "grin", lookX: 0.5, arms: t > 44.9 ? "point" : "down", armK: tf(t, 44.9, 45.15) }} />
  </>);
};

/* ============ S18 45.3 – end  as Scotchgard, a fabric protector ============ */
const DT: V3 = [0, 0, -2.6], SH18: V3 = [0.75, 0, -3.6], CANH: [number, number] = [-0.2, 0.62];
const K18: Key[] = [{ t: 45.2, pos: [0.2, 2.2, 3.4], look: [0.1, 1.5, -2.8], fov: 50 }, { t: 46.4, pos: [0.1, 1.9, 1.6], look: [0.05, 1.4, -2.8], fov: 48 }, { t: 48.1, pos: [0.15, 1.9, 1.3], look: [0.1, 1.4, -2.8], fov: 48 }];
const S18 = ({ t, f }: Ctx) => {
  const ch = hand(H, CANH, 0, false, 1.0), spray = t > 46.4 && t < 46.95 ? 1 : 0;
  const bp = beadPos(t, 47.05, [0.12, 0.92 + 0.27, DT[2] + 0.1], [0.2, 0.92 + 0.1, DT[2] + 0.3], 0.93);
  return (<>
    <Cam t={t} keys={K18} fovKick={[45.37, 46.37]} />
    <Store t={t} />
    <DisplayTable p={DT} w={2.2} d={0.9} drape="#2a4a88" />
    <SprayCan p={[-0.45, 0.92, DT[2]]} s={1.0} />
    <Glow p={[-0.45, 1.4, DT[2] + 0.3]} r={0.7} color="rgba(255,230,150,1)" o={0.5 * tf(t, 45.37, 45.7)} />
    <Sparkle p={[-0.25, 1.9, DT[2] + 0.3]} k={tf(t, 45.4, 45.6) * (1 - tf(t, 45.9, 46.2))} s={0.4} t={t} />
    <TennisShoe p={[0.15, 0.92, DT[2] + 0.1]} s={0.6} />
    <SpotCone p={[0, 5.6, DT[2]]} h={5.6} r={1.5} o={0.12} />
    <Person p={SH18} h={H} look={sherman} f={f} pose={{ mood: "grin", armR: CANH, armRK: tf(t, 46.0, 46.35), lookX: -0.4 }} />
    {t > 46.0 ? <FaceGroup p={SH18}><SprayCan p={[ch[0] - 0.05, ch[1] - 0.35, ch[2]]} rot={[0, 0, 0.6]} s={0.6} spray={spray} t={t} /></FaceGroup> : null}
    {bp ? <Bead p={bp} r={0.05} /> : null}
  </>);
};

export const SG_FRAMES = 1440;
const CUTS = [0, 2.36, 6.09, 8.58, 11.86, 15.63, 18.31, 20.71, 21.86, 23.55, 25.3, 27.34, 30.89, 35.42, 39.39, 41.35, 44.1, 45.3, SG_FRAMES / 30];
const TINT = ["rgba(120,200,190,.05)", "rgba(120,200,190,.05)", "rgba(255,220,150,.05)", "rgba(80,120,200,.08)", "rgba(255,220,150,.05)", "rgba(200,60,60,.07)", "rgba(100,170,220,.06)", "rgba(200,60,60,.06)", "rgba(100,170,220,.07)", "rgba(120,200,120,.05)", "rgba(255,160,80,.06)", "rgba(255,220,150,.05)", "rgba(255,210,90,.07)", "rgba(80,120,200,.07)", "rgba(120,200,190,.05)", "rgba(170,120,60,.18)", "rgba(255,190,110,.06)", "rgba(255,190,110,.07)"];
export const Scotchgard: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18];
  const tr = ["ghost", "whip", "zoom", "ghost", "whip", "flash", "zoom", "ghost", "zoom", "whip", "ghost", "zoom", "flash", "whip", "ghost", "flash", "whip", "zoom"] as const;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={i === 9 ? "#8ad0ff" : "#1a2a2a"} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
