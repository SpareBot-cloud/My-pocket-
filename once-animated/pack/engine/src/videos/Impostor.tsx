// THE GREAT IMPOSTOR — 9:16 720x1280 30fps, 44.97 s. Built on the v4 patterns (Cam spline, FaceGroup/hand, toWorld held props).
// S1 sickbay: captain's molar throbs on the X-ray, new surgeon shrugs.   S2 cabin (ceiling view): walks in, picks up "BASIC TEETH", speed-reads.
// S3 sickbay low angle: walks back with pliers, yank, tooth arcs into the tray. S4 destroyer HMCS Cayuga 218, crane reveal, crew waves.
// S5 dusk deck in rain: commandos carry a stretcher aboard. S6 operating room: low-angle hero, "DR. JOSEPH CYR" sign lights.
// S7 mess deck party: caps tossed, officer brings the medal. S8 New Brunswick living room: real Dr Cyr reads the paper, shock.
// S9 radio room: signal rings, teleprinter, REVERSED stamp. S10 cabin high angle: locks the door, 3 days pass. S11 museum of disguises.
import React from "react";
import { AbsoluteFill, Sequence, useCurrentFrame, Easing, Audio, staticFile, getInputProps } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { Box, Cyl, Ball, CanvasPlane, Surface, INK } from "../style/toon";
import { Look, drawPuppet } from "../style/puppet";
import { Person, Lights, Desk, Sign, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Shaft, Plant, Shelf, Frame, Lamp, Chair, Cooler, Cabinet, Rug, Dust } from "../style/props";
import { Cam, Key, camAt, FaceGroup, hand, Extrude, SpotCone, Stars, Mug, Curtain } from "../style/extra";
import { Door } from "../style/kit";
import { Porthole, Pipe, Lantern, LifeRing, Tooth, Pliers, Tray, Lightbox, ExamChair, Bunk, Book, WallClock, Ocean, Foam, Destroyer, Gull, OpTable, SurgLamp, HeartMonitor, Stretcher, LyingPerson, Armchair, Fireplace, SnowWindow, drawPaper, RadioSet, Certificate, RubberStamp, Medal, Portrait, Crate, Barrel, RopeCoil, Bunting, Ring } from "../style/sea";
import { Captions } from "../Main";

const FPS = 30, LEAD = 6, TAIL = 8, WALK = 3.4;
type Ctx = { t: number; f: number };
type Trans = "ghost" | "zoom" | "flash" | "whip";

const capt: Look = { skin: "#f1d0b0", body: "#1d2b5a", outfit: "suit", shirt: "#ffffff", tie: "#0b0d1a", hair: "grey", cap: "#0b0d1a", shoe: "#0b0d1a" };
const surg: Look = { skin: "#fbe3c8", body: "#f4f6fb", outfit: "suit", shirt: "#9fd0ff", tie: "#1d2b5a", hair: "short", hairColor: "#2a1a12", badge: "#2fb3a0", shoe: "#1b1b2a" };
const officer: Look = { skin: "#f6d6bd", body: "#1d2b5a", outfit: "blazer", shirt: "#ffffff", hair: "swept", hairColor: "#5a3420", cap: "#0b0d1a", shoe: "#0b0d1a" };
const cyr: Look = { skin: "#f6d6bd", body: "#7a4a2a", outfit: "blazer", shirt: "#f0e6d0", hair: "grey", glasses: true, shoe: "#2a1a12" };
const sailor = (body: string, skin = "#fbe3c8", hairColor = "#1b1b2a"): Look => ({ skin, body, outfit: "shirt", hair: "short", hairColor, sailor: true, shoe: "#0b0d1a" });
const sailors: Look[] = [sailor("#2f4fa8"), sailor("#f2f4fa", "#c98e62"), sailor("#2f4fa8", "#8d5a3a"), sailor("#f2f4fa", "#fbe3c8", "#5a3420"), sailor("#2f4fa8", "#e0b48c"), sailor("#f2f4fa", "#a86b45")];
const commando = (skin: string, bandage = false): Look => ({ skin, body: "#4f6a2a", outfit: "hoodie", hair: bandage ? "short" : "none", hairColor: "#111", bandage, hat: bandage ? undefined : "#3a4f1e", shoe: "#1b1b2a" });

/* ---------- scene wrapper (4 transition kinds) ---------- */
const Scene: React.FC<{ start: number; end: number; first?: boolean; trans?: Trans; bg: string; children: (c: Ctx) => React.ReactNode }> = ({ start, end, first, trans = "ghost", bg, children }) => {
  const from = Math.round(start * FPS) - (first ? 0 : LEAD), dur = Math.round(end * FPS) - from + TAIL;
  return <Sequence from={from} durationInFrames={dur} layout="none"><Inner from={from} first={first} trans={trans} bg={bg} children={children} /></Sequence>;
};
const Inner: React.FC<{ from: number; first?: boolean; trans: Trans; bg: string; children: (c: Ctx) => React.ReactNode }> = ({ from, first, trans, bg, children }) => {
  const f = useCurrentFrame(), t = (f + from) / FPS;
  const k = first ? 1 : clamp(f / (LEAD + 2)), ke = Easing.out(Easing.cubic)(k);
  const sc = !first && trans === "zoom" ? lerp(1.35, 1, ke) : 1;
  const tx = !first && trans === "whip" ? (1 - ke) * 720 : 0, blur = !first && trans === "whip" ? (1 - ke) * 14 : 0;
  return (
    <AbsoluteFill style={{ opacity: first || trans === "flash" || trans === "whip" ? 1 : k, transform: `translateX(${tx}px) scale(${sc})`, background: bg, filter: `saturate(1.32) contrast(1.07) brightness(1.02)${blur > 0.2 ? ` blur(${blur.toFixed(1)}px)` : ""}` }}>
      <ThreeCanvas width={720} height={1280} camera={{ fov: 60, position: [0, 2, 8], near: 0.1, far: 400 }} gl={{ antialias: true }}>
        <color attach="background" args={[bg]} />{children({ t, f })}
      </ThreeCanvas>
      {!first && trans === "flash" ? <AbsoluteFill style={{ background: "#fff", opacity: 1 - clamp(f / 7) }} /> : null}
    </AbsoluteFill>
  );
};
const yawTo = (cam: V3, p: V3) => Math.atan2(cam[0] - p[0], cam[2] - p[2]);
const toWorld = (p: V3, loc: V3, cam: V3): V3 => { const y = yawTo(cam, p); return [p[0] + loc[0] * Math.cos(y) + loc[2] * Math.sin(y), p[1] + loc[1], p[2] - loc[0] * Math.sin(y) + loc[2] * Math.cos(y)]; };
const roll = (t: number) => Math.sin(t * 0.9) * 0.012; // ship roll (interiors)

/* =================== shared sickbay set (S1 + S3) =================== */
const Sickbay = ({ t, f, lbOn, throb }: Ctx & { lbOn: number; throb: number }) => (<>
  <Floor kind="tile" a="#e6f2ee" b="#bfe0d6" unit={1.4} w={26} d={26} />
  <WallDoor z={-5} W={26} kind="plain" a="#7fd0c0" b="#7fd0c0" base="#2b6f66" />
  <Surface p={[0, 0.8, -4.97]} s={[26, 1.6]} kind="wood" a="#8a5a32" b="#7a4a2a" unit={1.2} />
  <SideWall x={-8} kind="plain" a="#6cc2b2" b="#6cc2b2" /><SideWall x={8} kind="plain" a="#6cc2b2" b="#6cc2b2" />
  <Lightbox p={[0.4, 4.3, -4.92]} s={[3.0, 2.0]} on={lbOn} throb={throb} />
  <Porthole p={[-4.6, 4.2, -4.94]} t={t} /><Porthole p={[4.6, 4.2, -4.94]} t={t} />
  <Sign p={[-2.4, 4.6, -4.93]} s={[1.0, 1.4]} text={"E\nF P\nT O Z"} size={48} bg="#ffffff" fg="#111" />
  <Shelf p={[6.2, 0, -4.6]} w={2.4} rows={3} seed={5} wood="#e8eef4" /><Cabinet p={[-6.4, 0, -4.4]} color="#e8eef4" />
  <Box p={[3.2, 1.0, -4.3]} s={[1.6, 0.2, 1.0]} color="#e8eef4" /><Cyl p={[3.2, 1.2, -4.3]} rt={0.45} h={0.2} color="#c9d3e0" line={2} /><Cyl p={[3.2, 1.7, -4.75]} rt={0.05} h={0.8} color="#b8c4cc" line={2} />
  <Box p={[3.2, 0.5, -4.3]} s={[0.3, 1.0, 0.3]} color="#c9d3e0" line={2} />
  <ExamChair p={[-3.6, 0, -2.4]} rotY={0.5} />
  <Box p={[-3.4, 0.7, -0.8]} s={[0.1, 1.4, 0.1]} color="#8c92a8" line={2} /><Tray p={[-3.4, 1.4, -0.8]} />
  <Pliers p={[-3.25, 1.5, -0.7]} s={0.5} rot={[Math.PI / 2, 0, 0.4]} />
  <LifeRing p={[-7.95, 3.4, -2]} rot={[0, Math.PI / 2, 0]} s={1.1} /><WallClock p={[1.9, 6.4, -4.93]} t={t} r={0.45} />
  <Pipe a={[-9, 8.2, -4.6]} b={[9, 8.2, -4.6]} /><Pipe a={[-9, 7.8, -4.7]} b={[9, 7.8, -4.7]} color="#d9a441" /><Pipe a={[6.9, 0, -4.7]} b={[6.9, 8.2, -4.7]} />
  <Lantern p={[-1.6, 8.6, -1.5]} swing={-roll(t) * 3 + Math.sin(t * 0.9 + 0.6) * 0.05} /><Lantern p={[2.6, 8.6, -1.0]} swing={-roll(t) * 3 + Math.sin(t * 0.9 + 0.6) * 0.05} />
  <Cooler p={[7.0, 0, -2.6]} /><Plant p={[-7.0, 0, -3.6]} s={0.9} /><Rug p={[0, 0, 0.4]} s={[6, 3]} a="#2fb3a0" b="#ffffff" />
  <Shaft p={[-4.6, 3.2, -3.6]} s={[1.8, 6]} rot={[0, 0, 0.5]} color="255,250,220" o={0.18} /><Dust t={t} area={[6, 6, 3]} />
  {void f}
</>);

/* =================== S1 0 – 5.62  "The captain's molar is throbbing, and the ship's new surgeon admits he knows almost nothing about teeth." =================== */
const K1: Key[] = [
  { t: 0, pos: [0.5, 4.1, 0.6], look: [0.4, 4.0, -4.9], fov: 52 },
  { t: 1.25, pos: [-1.0, 3.2, 5.4], look: [-1.5, 2.1, -0.4], fov: 54 },
  { t: 2.5, pos: [0.0, 3.3, 8.8], look: [0.0, 1.8, -0.6], fov: 56 },
  { t: 3.8, pos: [1.2, 2.9, 7.6], look: [1.4, 1.9, 0], fov: 54 },
  { t: 5.85, pos: [1.6, 2.8, 6.6], look: [1.6, 2.0, 0], fov: 50 },
];
const CAP: V3 = [-1.6, 0, 0], SURG1: V3 = [1.6, 0, 0.2], CH = 3.4;
const throbK = (t: number) => t < 1.1 ? 0 : 0.5 + 0.5 * Math.sin((t - 1.1) * Math.PI * 2 * 1.8);
const S1 = ({ t, f }: Ctx) => {
  const lb = t > 0.1 ? (t < 0.3 ? (Math.sin(f * 2.5) > 0 ? 1 : 0) : 1) : 0, th = throbK(t);
  const cam = camAt(t, K1).pos, cheek = toWorld(CAP, [-0.09 * CH, 0.64 * CH, 0.15], cam);
  const shrug = seg(t, 3.6, 3.85) * (1 - seg(t, 4.7, 4.95));
  return (<>
    <Cam t={t} keys={K1} fovKick={[1.22]} />
    <Lights warm="#fff2d8" />
    <group rotation={[0, 0, roll(t)]}>
      <Sickbay t={t} f={f} lbOn={lb} throb={th} />
      <Person p={CAP} h={CH} look={capt} f={f} pose={{ mood: "worry", nerv: t > 1.1 ? 0.35 + 0.35 * th : 0.2, armL: [-0.11, 0.64], armLK: seg(t, 0.3, 0.6), squash: 0.02 * th, tilt: -0.05 - 0.02 * th, lookX: t > 2.4 ? 1 : 0 }} />
      <Glow p={cheek} r={0.55 + 0.25 * th} color="rgba(255,40,40,1)" o={t > 1.1 ? 0.25 + 0.5 * th : 0} />
      <Person p={SURG1} h={CH} look={surg} f={f} pose={{ mood: t < 3.06 ? "grin" : t < 4.39 ? "worry" : "gulp", arms: t < 3.06 ? "chest" : "shrug", armK: t < 3.06 ? seg(t, 1.9, 2.3) * (1 - seg(t, 2.9, 3.06)) : shrug, nerv: t > 3.06 ? 0.45 : 0, sweat: t > 3.8 ? 1 : 0, lookX: t > 4.8 ? -1 : 0, hunch: t > 4.8 ? 0.5 * seg(t, 4.8, 5.1) : 0, squash: t > 5.05 && t < 5.35 ? -0.05 * Math.sin((t - 5.05) / 0.3 * Math.PI) : 0 }} />
    </group>
  </>);
};

/* =================== S2 5.62 – 7.84  "He retires to his cabin for a little reading," =================== */
const DOORX = -2.6, CABZ = -5;
const CabinSet = ({ t, f, dark = 0, doorOpen = 1, sky }: Ctx & { dark?: number; doorOpen?: number; sky?: (c: CanvasRenderingContext2D, W: number, H: number) => void }) => (<>
  <Floor kind="plank" a="#9a6232" b="#8a5428" unit={1.8} w={20} d={20} />
  <WallDoor z={CABZ} W={20} kind="wood" a="#2a4a8a" b="#26437e" door={{ x: DOORX, w: 2.2, h: 4.1 }} base="#5a3420" />
  <SideWall x={-6.5} kind="wood" a="#2a4a8a" b="#26437e" /><SideWall x={6.5} kind="wood" a="#2a4a8a" b="#26437e" />
  {/* corridor behind the doorway */}
  <Surface p={[DOORX, 0.01, CABZ - 2.5]} s={[4, 5]} rot={[-Math.PI / 2, 0, 0]} kind="tile" a="#c9b48a" b="#b9a47a" unit={1} />
  <Box p={[DOORX, 4.5, CABZ - 4.8]} s={[6, 9, 0.2]} color="#e8d8a8" line={2} /><Glow p={[DOORX, 3.5, CABZ - 3.5]} r={2.2} color="rgba(255,230,150,1)" o={0.5} />
  <Door p={[DOORX, 0, CABZ]} color="#7a4a2a" open={doorOpen} w={2.2} h={4.1} label="CABIN 3" />
  <Bunk p={[-4.6, 0, -2.6]} rotY={Math.PI / 2} />
  <Desk p={[1.9, 0, -2.3]} w={2.4} d={1.3} top="#a0683a" leg="#7a4a2a" />
  <Lamp p={[2.7, 1.1, -2.6]} h={0.9} color="#ffd36a" /><Glow p={[2.7, 2.2, -2.4]} r={1.8} color="rgba(255,210,120,1)" o={0.55} />
  <Shelf p={[4.8, 0, -4.6]} w={2.2} rows={4} seed={2} wood="#6a3e22" />
  <Porthole p={[1.6, 4.6, CABZ + 0.06]} t={t} night={1} draw={sky} r={0.65} />
  <Frame p={[4.0, 5.0, CABZ + 0.05]} s={[1.0, 0.8]} art={1} />
  <Box p={[4.2, 0.45, 0.6]} s={[1.3, 0.9, 0.7]} color="#a0683a" /><Box p={[4.2, 1.0, 0.6]} s={[1.0, 0.2, 0.5]} color="#5a3420" line={2} />
  <Cyl p={[5.8, 4.2, -1]} rt={0.06} h={0.5} color="#5a3420" rot={[0, 0, Math.PI / 2]} line={2} /><Box p={[5.9, 3.4, -1]} s={[0.15, 1.6, 0.9]} color="#1d2b5a" line={2} />
  <Rug p={[0.4, 0, -0.6]} s={[4, 2.6]} a="#b8262e" b="#ffc23a" />
  <Pipe a={[-7, 8.0, -4.8]} b={[7, 8.0, -4.8]} color="#b8c4cc" />
  <Lantern p={[0, 8.6, -1.6]} swing={-roll(t) * 3 + Math.sin(t * 0.9 + 0.6) * 0.05} on={1 - dark * 0.5} />
  <Dust t={t} area={[5, 6, 3]} />
  {void f}
</>);
const K2: Key[] = [
  { t: 5.45, pos: [0.2, 10.4, 2.8], look: [-0.6, 0, -2.4], fov: 56 },
  { t: 6.6, pos: [1.4, 6.6, 5.0], look: [0.2, 1.4, -1.8], fov: 56 },
  { t: 7.35, pos: [2.0, 3.6, 4.6], look: [0.8, 2.4, -1.2], fov: 52 },
  { t: 8.05, pos: [1.6, 3.2, 3.4], look: [0.8, 2.5, -1.2], fov: 48 },
];
const P2a: V3 = [DOORX, 0, CABZ - 1.0], P2b: V3 = [0.7, 0, -1.2], SH = 3.4;
const BOOK0: V3 = [1.55, 1.12, -2.1];
const S2 = ({ t, f }: Ctx) => {
  const wk = seg(t, 5.66, 6.9, Easing.inOut(Easing.sin)), moving = t > 5.66 && t < 6.9;
  const P: V3 = [lerp(P2a[0], P2b[0], wk), 0, lerp(P2a[2], P2b[2], wk)];
  const dist = Math.hypot(P[0] - P2a[0], P[2] - P2a[2]);
  const cam = camAt(t, K2).pos;
  const reach = seg(t, 6.9, 7.05, Easing.inOut(Easing.sin)), lift = seg(t, 7.05, 7.3, Easing.inOut(Easing.sin)), open = seg(t, 7.25, 7.45);
  const handLoc = hand(SH, [0, 0.3], 0, false, 0.32);
  const bw = toWorld(P, handLoc, cam), bp: V3 = lift > 0 ? [lerp(BOOK0[0], bw[0], lift), lerp(BOOK0[1], bw[1], lift) + Math.sin(lift * Math.PI) * 0.2, lerp(BOOK0[2], bw[2], lift)] : BOOK0;
  const yaw = yawTo(cam, P);
  const flip = t > 7.45 ? ((t - 7.45) * 3.2) % 1 : 0;
  return (<>
    <Cam t={t} keys={K2} />
    <Lights warm="#ffd9a0" />
    <group rotation={[0, 0, roll(t)]}>
      <CabinSet t={t} f={f} />
      <WallClock p={[-1.0, 5.6, CABZ + 0.06]} t={t} speed={t > 7.3 ? 60 : 1} r={0.5} />
      <Person p={P} h={SH} look={surg} f={f} pose={{ mood: t < 7.3 ? "deadpan" : "worry", walk: moving ? dist * WALK : undefined, speed: moving ? 0.8 : 0, flip: false,
        armR: t < 7.05 ? [lerp(0.2, 0.3, reach), lerp(0.3, 0.33, reach)] : [0.15, 0.3], armRK: t < 7.05 ? reach : 1, armL: [-0.15, 0.3], armLK: seg(t, 7.1, 7.3), lookX: t > 7.3 ? 0 : 0.6, nerv: t > 7.3 ? 0.3 : 0, sweat: t > 7.5 ? 0.5 : 0 }} />
      <Book p={bp} s={1.0} rot={lift > 0 ? [lerp(-Math.PI / 2, 0, lift), lift * (yaw + Math.PI), 0] : [-Math.PI / 2, 0, 0.3]} open={open} flip={flip} title="TEETH" />
    </group>
  </>);
};

/* =================== S3 7.84 – 9.47  "then he comes back and pulls it out." =================== */
const K3: Key[] = [
  { t: 7.7, pos: [4.6, 2.2, 8.8], look: [0.4, 1.9, 0], fov: 56 },
  { t: 8.7, pos: [2.0, 2.3, 7.2], look: [-0.6, 2.1, 0], fov: 52 },
  { t: 9.0, pos: [1.6, 2.3, 6.8], look: [-0.9, 2.1, 0], fov: 50 },
  { t: 9.65, pos: [0.8, 2.6, 7.2], look: [-2.0, 1.8, -0.4], fov: 54 },
];
const POP = 8.98, TT = 0.4, TRAY: V3 = [-3.4, 1.5, -0.8];
const S3 = ({ t, f }: Ctx) => {
  const wk = seg(t, 7.9, 8.6, Easing.out(Easing.sin)), moving = t > 7.9 && t < 8.6;
  const sx = lerp(5.5, -0.1, wk), lean = t > 8.74 && t < POP ? seg(t, 8.74, POP, Easing.in(Easing.quad)) : t >= POP ? 1 - seg(t, POP, POP + 0.25) : 0;
  const S: V3 = [sx + 0.12 * lean, 0, 0.2], cam = camAt(t, K3).pos;
  const raise = seg(t, 8.45, 8.72, Easing.inOut(Easing.sin));
  const tgt: [number, number] = [lerp(-0.12, -0.31, raise) + 0.04 * lean, lerp(0.36, 0.62, raise)];
  const hw = toWorld(S, hand(CH, tgt, 0, false, 0.12), cam), yaw = yawTo(cam, S);
  const plW: V3 = [hw[0] - 0.3 * Math.cos(yaw), hw[1] + 0.02, hw[2] + 0.3 * Math.sin(yaw)];
  const jaw: V3 = [hw[0] - 0.62 * Math.cos(yaw), hw[1] + 0.02, hw[2] + 0.62 * Math.sin(yaw)];
  const air = t > POP && t < POP + 0.34 ? Math.sin((t - POP) / 0.34 * Math.PI) * 0.45 : 0;
  const capSq = t > 8.74 && t < POP ? 0.06 * lean : t > POP && t < POP + 0.34 ? 0.12 : t > POP + 0.34 && t < POP + 0.5 ? -0.16 * (1 - (t - POP - 0.34) / 0.16) : 0;
  // tooth: ballistic arc from the pliers' jaw at POP into the tray
  const p0 = jaw, dt = clamp(t - POP, 0, TT), g = 20, vx = (TRAY[0] - p0[0]) / TT, vz = (TRAY[2] - p0[2]) / TT, vy = (TRAY[1] + 0.12 - p0[1] + 0.5 * g * TT * TT) / TT;
  const tooth: V3 = t < POP ? jaw : [p0[0] + vx * dt, p0[1] + vy * dt - 0.5 * g * dt * dt, p0[2] + vz * dt];
  const landed = t >= POP + TT, settle = landed ? 0.06 * Math.exp(-(t - POP - TT) * 12) * Math.abs(Math.sin((t - POP - TT) * 30)) : 0;
  return (<>
    <Cam t={t} keys={K3} impacts={[[POP, 0.02]]} fovKick={[POP]} />
    <Lights warm="#fff2d8" />
    <group rotation={[0, 0, roll(t)]}>
      <Sickbay t={t} f={f} lbOn={1} throb={t < POP ? throbK(t) : 0} />
      <Person p={[CAP[0], air, CAP[2]]} sy={0} h={CH} look={capt} f={f} pose={{ mood: t < POP ? "worry" : t < POP + 0.5 ? "shock" : "grin", nerv: t < POP ? 0.6 : 0, sweat: t < POP + 0.4 ? 0.8 : 0, armL: t < 8.6 ? [-0.11, 0.64] : undefined, armLK: 1 - seg(t, 8.45, 8.6),
        arms: t > POP ? "up" : "down", armK: seg(t, POP, POP + 0.12), squash: capSq, air: air > 0 ? 1 : 0, tilt: 0.12 * (t < POP ? lean : 0) }} />
      <Person p={S} sy={0} h={CH} look={surg} f={f} pose={{ mood: t < 8.6 ? "deadpan" : t < POP ? "angry" : "grin", walk: moving ? (5.5 - sx) * WALK : undefined, speed: moving ? 0.85 : 0, flip: false,
        armL: tgt, armLK: 1, tilt: 0.16 * lean, squash: -0.06 * lean, nerv: t > 8.6 && t < POP ? 0.4 : 0, sweat: t > 8.6 && t < POP + 0.3 ? 0.7 : 0, lookX: -1 }} />
      <Pliers p={plW} s={0.62} rot={[0, yaw, Math.PI]} open={t < 8.74 ? 0.8 : t < POP ? 0 : 0.6} />
      {t > 8.74 ? <Tooth p={[tooth[0], tooth[1] + settle, tooth[2]]} s={0.42} rot={[0, 0, t < POP ? Math.PI : Math.PI + (t - POP) * 16 * (landed ? 0 : 1) + (landed ? TT * 16 : 0)]} /> : null}
      {landed ? <Glow p={[TRAY[0], TRAY[1] + 0.3, TRAY[2] + 0.2]} r={0.9} color="rgba(255,255,220,1)" o={0.6 * Math.exp(-(t - POP - TT) * 6)} /> : null}
    </group>
  </>);
};

/* =================== S4 9.47 – 13.38  "Aboard the destroyer HMCS Cayuga, nobody suspects a thing." =================== */
const K4: Key[] = [
  { t: 9.27, pos: [14.5, 1.1, 7.0], look: [9.4, 1.5, 1.6], fov: 50 },
  { t: 10.4, pos: [4.0, 1.5, 9.5], look: [-2.0, 1.9, 1.6], fov: 52 },
  { t: 11.4, pos: [-5.0, 2.1, 8.6], look: [-7.2, 1.8, 1.6], fov: 48 },
  { t: 12.4, pos: [-1.0, 6.4, 15.0], look: [0.6, 3.0, 0], fov: 54 },
  { t: 13.6, pos: [4.5, 9.0, 21.0], look: [1.0, 3.0, 0], fov: 56 },
];
const S4 = ({ t, f }: Ctx) => {
  const bob = Math.sin(t * 1.2) * 0.08, sroll = Math.sin(t * 0.9) * 0.012;
  const wave = (i: number) => t > 11.88 + i * 0.12;
  const sail: [number, number][] = [[-3.8, 1.0], [-6.8, -0.7], [3.0, -0.9], [-1.0, 1.05]];
  const patrolX = lerp(-1.0, 1.8, seg(t, 9.6, 12.0, Easing.inOut(Easing.sin))), pm = t > 9.6 && t < 12.0;
  return (<>
    <Cam t={t} keys={K4} />
    <Lights warm="#fff4dc" />
    <Stars p={[0, 30, -150]} s={[500, 120]} t={t} top="#2a7de0" bottom="#cdeaff" n={0} />
    <Ocean t={t} size={420} />
    {/* sun, clouds, Korean coast hills */}
    <Glow p={[-40, 34, -140]} r={22} color="rgba(255,240,180,1)" o={0.9} /><Ball p={[-40, 34, -146]} r={6} color="#fff2b0" ink={0} />
    {[[-60, 26], [-20, 30], [25, 24], [70, 32]].map(([x, y], i) => <group key={i} position={[x, y, -130]}><Ball p={[0, 0, 0]} r={5} color="#ffffff" ink={0.3} /><Ball p={[5, -1, 1]} r={4} color="#f4f8ff" ink={0.3} /><Ball p={[-5, -1.5, 1]} r={3.5} color="#f4f8ff" ink={0.3} /></group>)}
    <Extrude p={[-20, 0, -110]} depth={2} color="#4f7a8a" line={3} pts={[[-80, 0], [-60, 14], [-40, 8], [-20, 18], [0, 10], [20, 22], [40, 9], [60, 16], [90, 0]]} />
    {[0, 1, 2].map((i) => { const a = t * 0.6 + i * 2.1; return <Gull key={i} t={t + i} p={[Math.cos(a) * 9 + 1, 9 + i * 1.2 + Math.sin(t * 1.3 + i) * 0.4, Math.sin(a) * 4 - 1]} s={1.2} />; })}
    <group position={[0, bob, 0]} rotation={[sroll, 0, sroll * 0.5]}>
      <Destroyer p={[0, 0, 0]} />
      <Foam p={[10.6, 0, 0]} L={4} W={4.2} t={t} /><Foam p={[0, 0, 1.9]} L={22} W={0.7} t={t} /><Foam p={[0, 0, -1.9]} L={22} W={0.7} t={t} />
      {/* crew on deck */}
      {sail.map(([x, z], i) => <Person key={i} p={[x, 2.3, z]} sy={2.3} h={1.7} look={sailors[i]} f={f + i * 7} pose={{ mood: wave(i) ? "grin" : "smile", armR: wave(i) ? [0.24 + Math.sin(f * 0.6 + i) * 0.03, 0.78] : i === 0 ? [0.18, 0.4 + Math.sin(f * 0.3) * 0.05] : undefined, armRK: 1, lookX: 0.6 }} />)}
      <Cyl p={[-3.8 + 0.31 * 1.7, 2.3 + 0.35, 1.25]} rt={0.03} h={1.3} color="#c9a46a" line={1} rot={[0, 0, 0.4]} />
      <Person p={[patrolX, 2.3, 1.05]} sy={2.3} h={1.7} look={sailors[4]} f={f} pose={{ mood: "smile", walk: pm ? (patrolX + 1) * WALK * 2 : undefined, speed: pm ? 0.7 : 0, armR: wave(4) ? [0.24, 0.78] : undefined, armRK: seg(t, 12.0, 12.2) }} />
      <Person p={[5.0, 2.3, 0.9]} sy={2.3} h={1.75} look={surg} f={f} pose={{ mood: t > 11.88 ? "grin" : "smile", armR: t > 11.7 ? [0.25 + Math.sin(f * 0.55) * 0.04, 0.8] : undefined, armRK: seg(t, 11.7, 11.9), lookX: -0.4 }} />
    </group>
  </>);
};

/* =================== S5 13.38 – 17.3  "Then Korean commandos return from a raid, some of them badly wounded," =================== */
const K5: Key[] = [
  { t: 13.2, pos: [-9.6, 2.6, 9.4], look: [-10.0, 1.2, 0], fov: 56 },
  { t: 14.6, pos: [-6.4, 2.6, 9.4], look: [-6.9, 1.2, 0], fov: 56 },
  { t: 15.6, pos: [-1.6, 2.6, 9.2], look: [-2.0, 1.2, 0], fov: 56 },
  { t: 16.5, pos: [0.2, 2.6, 8.6], look: [-1.0, 1.3, 0.4], fov: 56 },
  { t: 17.5, pos: [-1.8, 2.5, 7.6], look: [-3.6, 1.4, 0.8], fov: 54 },
];
const S5 = ({ t, f }: Ctx) => {
  const wk = seg(t, 13.4, 16.6, Easing.inOut(Easing.sin)), sx = lerp(-10.5, 0.8, wk), moving = t > 13.4 && t < 16.6;
  const H5 = 3.2, hy = 0.42 * H5, bob = moving ? Math.abs(Math.sin((sx + 10.5) * WALK)) * 0.04 : 0;
  const limpX = lerp(-12.8, -4.4, seg(t, 14.4, 17.3, Easing.out(Easing.sin))), lm = t > 14.4 && t < 17.2;
  const flick = 0.5 + 0.5 * Math.sin(f * 0.9);
  return (<>
    <Cam t={t} keys={K5} />
    <Lights warm="#ffb08a" />
    <Stars p={[0, 18, -90]} s={[260, 60]} t={t} top="#1a1450" bottom="#ff7a3a" n={60} />
    <Ocean t={t} y={-2.2} size={300} night />
    {/* burning coast: the raid behind them */}
    <Extrude p={[0, -2.2, -70]} depth={2} color="#1a1030" line={2} pts={[[-90, 0], [-60, 8], [-30, 5], [-10, 11], [15, 6], [40, 10], [90, 0]]} />
    {[-30, -12, 6, 22].map((x, i) => <Glow key={x} p={[x, 2 + i % 2, -68]} r={6 + 2 * Math.sin(f * 0.3 + i)} color="rgba(255,120,40,1)" o={0.55 + 0.2 * Math.sin(f * 0.5 + i)} />)}
    {/* deck */}
    <Surface p={[0, 0, -0.5]} s={[34, 8]} rot={[-Math.PI / 2, 0, 0]} kind="plank" a="#6d7380" b="#646a77" unit={1.6} />
    <Box p={[0, -1.1, -0.5]} s={[34, 2.2, 8]} color="#7d8a9b" line={3} />
    <Box p={[0, 1.1, -3.6]} s={[34, 0.08, 0.08]} color="#e8eef4" line={1} /><Box p={[0, 0.6, -3.6]} s={[34, 0.06, 0.06]} color="#e8eef4" line={1} />
    {Array.from({ length: 17 }, (_, i) => -16 + i * 2).filter((x) => Math.abs(x + 11) > 1.5).map((x) => <Box key={x} p={[x, 0.55, -3.6]} s={[0.08, 1.1, 0.08]} color="#e8eef4" line={1} />)}
    {/* superstructure right, lit hatch */}
    <Box p={[9.5, 3.0, -0.6]} s={[7, 6, 6]} color="#8d9aab" />
    <Box p={[6.0, 2.0, 0.6]} s={[0.1, 3.4, 1.8]} color="#ffd36a" line={3} /><Glow p={[5.8, 2.0, 0.8]} r={2.2} color="rgba(255,210,120,1)" o={0.55} />
    {[1.2, 4.6].map((y) => <Porthole key={y} p={[5.98, y + 0.6, -2.2]} rot={[0, -Math.PI / 2, 0]} r={0.4} t={t} draw={(c, W, H) => { c.fillStyle = "#ffd36a"; c.fillRect(0, 0, W, H); }} />)}
    <Box p={[6.3, 7.2, -1]} s={[0.6, 0.6, 0.6]} color="#2b3350" />
    <SpotCone p={[6.3, 7.2, -0.6]} h={9} r={2.4} rot={[0, 0, 0.6 + Math.sin(t * 0.8) * 0.25]} color="#dff0ff" o={0.12} />
    <Crate p={[3.0, 0, -2.4]} label="AMMO" /><Crate p={[4.1, 0, -2.6]} s={0.8} rotY={0.3} /><Barrel p={[-14.0, 0, -2.4]} /><RopeCoil p={[1.4, 0, 2.6]} /><LifeRing p={[-6.0, 0.9, -3.5]} />
    <Box p={[-2.6, 0.4, -2.6]} s={[1.6, 0.8, 1.0]} color="#3a4f1e" /><Box p={[-2.6, 0.95, -2.6]} s={[1.2, 0.3, 0.8]} color="#2b3a14" line={2} />
    {/* rubber boat alongside, below the rail gap */}
    <group position={[-11, -1.7, -5.2]}><Cyl p={[0, 0, 0]} rt={0.5} h={5} color="#2b2b30" rot={[0, 0, Math.PI / 2]} /><Box p={[0, 0, 0.9]} s={[5, 0.6, 0.7]} color="#2b2b30" /></group>
    {/* the stretcher team */}
    <Person p={[sx + 1.7, 0, 0.3]} sy={0} h={H5} look={commando("#c98e62")} f={f} pose={{ mood: "worry", walk: moving ? (sx + 10.5) * WALK : undefined, speed: moving ? 0.6 : 0, armL: [-0.16, 0.42], armLK: 1, hunch: 0.3, sweat: 0.6 }} />
    <Person p={[sx - 1.7, 0, 0.3]} sy={0} h={H5} look={commando("#8d5a3a")} f={f + 9} pose={{ mood: "worry", walk: moving ? (sx + 10.5) * WALK + 1.6 : undefined, speed: moving ? 0.6 : 0, armR: [0.16, 0.42], armRK: 1, hunch: 0.3 }} />
    <Stretcher p={[sx, hy + bob, 0.55]} />
    <LyingPerson p={[sx + 0.1, hy + bob - 0.38, 0.62]} h={2.8} look={commando("#e0b48c", true)} f={f} pose={{ mood: "worry", nerv: 0.4, arms: "chest", armK: 1 }} />
    <Box p={[sx + 0.6, hy + bob + 0.25, 0.75]} s={[1.5, 0.35, 0.7]} color="#6a7a4a" line={3} />
    {/* walking wounded */}
    <Person p={[limpX, 0, 1.6]} sy={0} h={H5} look={commando("#fbe3c8", true)} f={f} pose={{ mood: "worry", walk: lm ? (limpX + 12.8) * WALK : undefined, speed: lm ? 0.45 : 0, tilt: lm ? Math.sin((limpX + 12.8) * WALK) * 0.08 : 0, arms: "chest", armK: 1, hunch: 0.6, nerv: 0.55, sweat: 1 }} />
    <Glow p={[-11, 1.6, -3.4]} r={1.6} color="rgba(255,60,60,1)" o={0.4 * flick} />
    <Dust t={t} n={40} fall area={[10, 7, 4]} color="rgba(200,220,255,.9)" />
  </>);
};

/* =================== S6 17.3 – 21.33  "and the man everyone calls Dr. Joseph Cyr performs chest surgery." =================== */
const K6: Key[] = [
  { t: 17.1, pos: [-3.8, 4.4, 8.6], look: [-0.6, 3.6, -4.0], fov: 56 },
  { t: 18.5, pos: [-1.4, 3.8, 8.0], look: [0.0, 3.4, -3.0], fov: 54 },
  { t: 19.7, pos: [0.5, 3.6, 7.2], look: [0.0, 2.2, 0], fov: 56 },
  { t: 21.6, pos: [0.3, 3.5, 5.8], look: [0.0, 2.5, 0], fov: 50 },
];
const S6 = ({ t, f }: Ctx) => {
  const sign = t > 18.59 ? (t < 18.75 ? (Math.sin(f * 3) > 0 ? 1 : 0.2) : 1) : 0.15;
  const peek = seg(t, 17.6, 18.2), work = t > 20.39;
  const sc = work ? Math.sin(f * 0.9) * 0.02 : 0;
  const face = (look: Look, k: number) => (c: CanvasRenderingContext2D, W: number, H: number) => { c.fillStyle = "#cfe8ff"; c.fillRect(0, 0, W, H); if (k <= 0) return; const off = document.createElement("canvas"); off.width = 256; off.height = 384; drawPuppet(off.getContext("2d")!, 256, 384, look, { t: f, mood: "shock", lookX: 1 }); c.drawImage(off, W / 2 - 150, H * (1.2 - 0.95 * k) - 40, 300, 450); };
  return (<>
    <Cam t={t} keys={K6} fovKick={[18.59]} />
    <Lights warm="#e8fff4" />
    <Floor kind="tile" a="#2f7f6a" b="#28705e" unit={1.4} w={24} d={24} />
    <WallDoor z={-4.6} W={24} kind="brick" a="#6fd0a8" b="#62c39a" unit={1.2} base="#1f5a4a" />
    <SideWall x={-7} kind="brick" a="#62c39a" b="#5ab890" unit={1.2} /><SideWall x={7} kind="brick" a="#62c39a" b="#5ab890" unit={1.2} />
    {/* double door with round windows: the crew peeks in */}
    {[-1, 1].map((s) => <React.Fragment key={s}><Box p={[s * 0.95 - 3.4, 2.2, -4.5]} s={[1.85, 4.4, 0.12]} color="#d8e4ea" /><Porthole p={[s * 0.95 - 3.4, 3.1, -4.4]} r={0.42} t={t} draw={face(sailors[s > 0 ? 3 : 0], peek)} /></React.Fragment>)}
    <Box p={[-3.4, 4.6, -4.45]} s={[4.2, 0.25, 0.2]} color="#a8b4c0" line={2} />
    {/* name sign lights up on "Dr." */}
    <CanvasPlane p={[3.4, 6.3, -4.4]} s={[4.6, 1.2]} px={[460, 120]} frame="#1b1b2a" draw={(c, W, H) => { c.fillStyle = "#101a1a"; c.fillRect(0, 0, W, H); c.fillStyle = `rgba(255,240,170,${sign})`; c.font = "900 30px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("SHIP'S SURGEON", W / 2, 32); c.font = "900 52px Inter, Arial"; c.fillText("DR. JOSEPH CYR", W / 2, 82); }} />
    <Glow p={[3.4, 6.3, -3.9]} r={2.8} color="rgba(255,230,140,1)" o={0.4 * sign} />
    {/* OR kit */}
    <OpTable p={[0, 0, 0.6]} />
    <LyingPerson p={[-0.2, 0.86, 0.9]} h={2.4} look={commando("#e0b48c", true)} f={f} pose={{ mood: "deadpan", arms: "down" }} />
    <Box p={[0.75, 1.55, 0.95]} s={[1.8, 0.35, 1.05]} color="#5fb08a" line={3} />
    <SurgLamp p={[0, 5.4, 1.0]} /><SpotCone p={[0, 5.0, 1.0]} h={4} r={1.8} color="#fffbe0" o={0.12} />
    <HeartMonitor p={[3.4, 3.2, -0.6]} rot={[0, -0.4, 0]} t={t} bpm={work ? 118 : 84} />
    <Box p={[3.4, 1.3, -0.6]} s={[0.1, 2.6, 0.1]} color="#8c92a8" line={2} />
    <group position={[-2.8, 0, 0.4]}><Cyl p={[0, 1.6, 0]} rt={0.04} h={3.2} color="#8c92a8" line={1} /><Box p={[0, 3.0, 0.1]} s={[0.4, 0.6, 0.12]} color="#cfe8ff" line={2} /><Pipe a={[0, 2.7, 0.1]} b={[1.8, 1.4, 0.6]} r={0.02} color="#e8eef4" /></group>
    <Box p={[2.4, 1.0, 1.6]} s={[1.2, 0.12, 0.8]} color="#c9d3e0" line={2} /><Box p={[2.4, 0.5, 1.6]} s={[0.1, 1.0, 0.1]} color="#8c92a8" line={1} /><Tray p={[2.4, 1.06, 1.6]} />
    <Cyl p={[-5.6, 1.0, -3.6]} rt={0.3} h={2.0} color="#2f9e6a" /><Cyl p={[-5.0, 0.9, -3.8]} rt={0.3} h={1.8} color="#e8eef4" />
    <Shelf p={[5.4, 0, -4.2]} w={2.2} rows={3} seed={7} wood="#e8eef4" /><Cabinet p={[-6.2, 0, -1.6]} color="#e8eef4" />
    <WallClock p={[4.4, 6.6, -4.5]} t={t} r={0.45} />
    <Pipe a={[-8, 8.0, -4.3]} b={[8, 8.0, -4.3]} /><Box p={[-1.5, 0.3, 2.8]} s={[0.6, 0.6, 0.6]} color="#a8b4c0" />
    {/* the "surgeon" — low-angle hero */}
    <Box p={[0, 0.2, -0.4]} s={[1.6, 0.4, 1.0]} color="#8c92a8" line={3} />
    <Person p={[0, 0.4, -0.4]} sy={0.4} h={3.5} look={{ ...surg, cap: undefined }} f={f} pose={{ mood: t < 19.8 ? "deadpan" : "angry", nerv: 0.45, sweat: t > 19.0 ? 1 : 0.3,
      armR: t > 19.81 ? [0.2 + sc, lerp(0.75, 0.48, seg(t, 20.3, 20.5))] : [0.2, 0.33], armRK: 1, armL: t > 19.81 ? [-0.16 - sc, 0.47] : [-0.2, 0.33], armLK: 1, lookX: t > 20.3 ? 0.2 * Math.sin(f * 0.4) : 0 }} />
    <FaceGroup p={[0, 0.4, -0.4]}><Box p={hand(3.5, t > 19.81 ? [0.2 + sc, lerp(0.75, 0.48, seg(t, 20.3, 20.5))] : [0.2, 0.33], 0, false, 0.15).map((v, i) => i === 1 ? v + 0.18 : v) as V3} s={[0.05, 0.36, 0.05]} color="#e8eef4" line={2} /></FaceGroup>
    <Glow p={[0.3, 1.7, 1.2]} r={0.6} color="rgba(255,255,255,1)" o={work ? 0.4 + 0.3 * Math.sin(f * 0.9) : 0} />
    <Dust t={t} area={[4, 6, 3]} color="rgba(230,255,240,.9)" />
  </>);
};

/* =================== S7 21.33 – 25.7  "The crew treats him like a hero. An officer even recommends him for a commendation." =================== */
const K7: Key[] = [
  { t: 21.15, pos: [-4.6, 3.6, 8.6], look: [0, 1.9, -0.6], fov: 56 },
  { t: 22.6, pos: [-1.2, 3.2, 9.0], look: [0.2, 2.1, -0.6], fov: 56 },
  { t: 23.9, pos: [2.0, 3.2, 9.0], look: [1.4, 1.9, -0.4], fov: 56 },
  { t: 25.9, pos: [1.0, 3.0, 7.4], look: [1.0, 2.1, 0], fov: 52 },
];
const S7 = ({ t, f }: Ctx) => {
  const crew: [number, number][] = [[-3.4, -1.4], [-2.0, -2.6], [-4.6, -3.0], [3.4, -2.8], [4.8, -1.6], [2.2, -3.6]];
  const cheer = t > 21.5;
  const toss = (i: number) => { const t0 = 22.38 + i * 0.1, d = t - t0; const P = crew[i]; const h0 = 0.86 * 3.0; if (d < 0) return null; const tt = Math.min(d, 0.9); return [P[0] + 0.6 * tt * (i ? -1 : 1), Math.max(0.15, h0 + 7 * tt - 0.5 * 16 * tt * tt), P[1] + 0.3] as V3; };
  const ox = lerp(7.5, 2.4, seg(t, 23.05, 24.3, Easing.inOut(Easing.sin))), om = t > 23.05 && t < 24.3;
  const offer = seg(t, 24.55, 24.85, Easing.out(Easing.back(1.6)));
  const mt: [number, number] = [lerp(0.16, -0.3, offer), lerp(0.44, 0.62, offer)];
  return (<>
    <Cam t={t} keys={K7} />
    <Lights warm="#ffe0a0" />
    <Floor kind="tile" a="#c84a2a" b="#b8402a" unit={1.6} w={26} d={26} />
    <WallDoor z={-5.2} W={26} kind="wood" a="#e8b45a" b="#dca650" base="#7a4a2a" />
    <SideWall x={-8} kind="wood" a="#dca650" b="#d09a48" /><SideWall x={8} kind="wood" a="#dca650" b="#d09a48" />
    {[-5, 0, 5].map((x) => <Porthole key={x} p={[x, 5.0, -5.14]} t={t} r={0.6} />)}
    <Bunting a={[-8, 7.4, -3]} b={[8, 7.4, -3]} t={t} n={16} /><Bunting a={[-8, 7.0, -0.5]} b={[8, 7.0, -0.5]} t={t + 1} n={16} />
    <Sign p={[2.5, 6.4, -5.1]} s={[3.4, 0.9]} text="WELL DONE DOC!" size={64} bg="#ffffff" fg="#b8262e" />
    {/* mess tables */}
    {[-4.2, 4.2].map((x) => <React.Fragment key={x}><Box p={[x, 1.0, -4.0]} s={[3.6, 0.16, 1.2]} color="#a0683a" /><Box p={[x, 0.5, -4.0]} s={[3.0, 1.0, 0.16]} color="#7a4a2a" /><Box p={[x, 0.45, -3.1]} s={[3.6, 0.12, 0.5]} color="#7a4a2a" />
      <Mug p={[x - 1, 1.26, -4]} color="#ffffff" /><Mug p={[x + 0.6, 1.26, -4.2]} color="#2f6bff" /><Cyl p={[x, 1.1, -3.9]} rt={0.35} h={0.04} color="#f4f4f0" line={1} /><Cyl p={[x + 1.2, 1.1, -3.8]} rt={0.35} h={0.04} color="#f4f4f0" line={1} /></React.Fragment>)}
    <Box p={[0, 1.6, -4.7]} s={[2.0, 3.2, 0.8]} color="#c9d3e0" /><Cyl p={[0, 2.3, -4.2]} rt={0.3} h={0.6} color="#8c92a8" line={2} />
    <Lantern p={[-2.6, 8.6, -1.6]} swing={Math.sin(t * 0.9) * 0.05} /><Lantern p={[2.6, 8.6, -1.6]} swing={Math.sin(t * 0.9 + 1) * 0.05} />
    <LifeRing p={[-7.9, 3.4, -2]} rot={[0, Math.PI / 2, 0]} /><Barrel p={[6.8, 0, -4.0]} /><Crate p={[-6.8, 0, -4.2]} label="RUM" />
    <Shaft p={[0, 4.6, -3.2]} s={[2.6, 9]} rot={[0, 0, 0.3]} color="255,236,160" o={0.2} /><Dust t={t} area={[6, 6, 3]} />
    {/* crew */}
    {crew.map(([x, z], i) => { const hop = cheer ? Math.abs(Math.sin(f * 0.35 + i)) * 0.25 : 0; const tossing = i < 2 && t > 22.0 && t < 22.38 + i * 0.1;
      return <Person key={i} p={[x, hop, z]} sy={0} h={3.0} look={{ ...sailors[i], sailor: i >= 2 }} f={f + i * 7} pose={{ mood: cheer ? (i % 2 ? "laugh" : "grin") : "smile", arms: cheer ? "up" : "down", armK: seg(t, 21.5 + i * 0.05, 21.75 + i * 0.05), lookX: x < 0 ? 1 : -1, air: hop > 0.05 ? 1 : 0, squash: tossing ? -0.06 : 0 }} />; })}
    {[0, 1].map((i) => { const p = toss(i); const P = crew[i]; return p ? <Cyl key={i} p={p} rt={0.32} rb={0.26} h={0.22} color="#fbfbf6" rot={[(t - 22.38) * 9, 0, (t - 22.38) * 6]} /> : <Cyl key={i} p={[P[0] + 0.18 * 3, 0.95 * 3 + (cheer ? Math.abs(Math.sin(f * 0.35 + i)) * 0.25 : 0), P[1] + 0.3]} rt={0.32} rb={0.26} h={0.22} color="#fbfbf6" />; })}
    {/* the hero */}
    <Person p={[-0.4, 0, 0]} h={3.4} look={surg} f={f} pose={{ mood: t < 23.0 ? "laugh" : t < 24.6 ? "grin" : "smile", arms: t < 23.0 ? "up" : "chest", armK: t < 23.0 ? seg(t, 21.6, 21.9) : seg(t, 24.5, 24.8), squash: t < 23 ? 0.03 * Math.sin(f * 0.7) : 0, lookX: t > 23.2 ? 1 : 0, nerv: t > 24.6 ? 0.25 : 0 }} />
    {/* officer brings the medal */}
    <Person p={[ox, 0, 0.3]} h={3.4} look={officer} f={f} pose={{ mood: "smile", walk: om ? (7.5 - ox) * WALK : undefined, speed: om ? 0.8 : 0, flip: false, armL: mt, armLK: 1, lookX: -1 }} />
    <FaceGroup p={[ox, 0, 0.3]}><Medal p={hand(3.4, mt, 0, false, 0.2).map((v, i) => i === 1 ? v - 0.1 : v) as V3} s={1.2} /></FaceGroup>
    <Glow p={toWorld([ox, 0, 0.3], hand(3.4, mt, 0, false, 0.4), camAt(t, K7).pos)} r={0.9} color="rgba(255,230,120,1)" o={offer * (0.5 + 0.3 * Math.sin(f * 0.5))} />
  </>);
};

/* =================== S8 25.7 – 34.18  "But back in New Brunswick, a real doctor named Joseph Cyr opens a newspaper and reads the story about his own heroics on a ship he has never seen." =================== */
const K8: Key[] = [
  { t: 25.5, pos: [0.2, 3.7, -2.4], look: [0.1, 3.6, -5.4], fov: 52 },
  { t: 26.8, pos: [0.3, 3.5, 1.0], look: [0.2, 3.2, -5.0], fov: 54 },
  { t: 28.0, pos: [0.8, 3.2, 7.2], look: [0.8, 2.5, -2.0], fov: 56 },
  { t: 29.6, pos: [1.0, 2.9, 6.4], look: [1.0, 1.6, -1.4], fov: 54 },
  { t: 31.0, pos: [1.2, 1.4, 2.6], look: [1.2, 1.0, -1.2], fov: 52 },
  { t: 32.4, pos: [1.2, 1.35, 2.3], look: [1.2, 0.95, -1.2], fov: 50 },
  { t: 33.2, pos: [1.0, 3.0, 7.0], look: [1.0, 1.7, -1.2], fov: 56 },
  { t: 34.4, pos: [0.9, 3.0, 6.4], look: [1.0, 1.8, -1.2], fov: 54 },
];
const CP: V3 = [1.2, 0, -1.0], CYH = 3.4, PAPER0: V3 = [2.75, 1.32, -1.5];
const S8 = ({ t, f }: Ctx) => {
  const cam = camAt(t, K8).pos;
  const reach = seg(t, 28.7, 28.95, Easing.inOut(Easing.sin)), lift = seg(t, 28.95, 29.2, Easing.inOut(Easing.sin)), unfold = seg(t, 29.15, 29.5, Easing.out(Easing.back(1.4)));
  const J0 = 33.15, JD = 0.36, jt = clamp((t - J0) / JD), air = t > J0 && t < J0 + JD ? Math.sin(jt * Math.PI) * 0.5 : 0;
  const sq = t > 32.95 && t < J0 ? -0.12 * seg(t, 32.95, J0, Easing.linear) : t > J0 && t < J0 + JD ? 0.14 : t >= J0 + JD && t < J0 + JD + 0.18 ? -0.2 * (1 - (t - J0 - JD) / 0.18) : 0;
  const P: V3 = [CP[0] - 0.4 * Easing.out(Easing.quad)(jt), air, CP[2] - 0.2 * jt];
  const shake = t > J0 ? Math.sin(f * 2.2) * 0.02 * Math.exp(-(t - J0) * 2) : 0;
  const paperLoc = hand(CYH, [0 + shake, 0.29], sq, false, 0.3);
  const pw = toWorld(P, paperLoc, cam), yaw = yawTo(cam, P);
  const held = lift > 0;
  const pp: V3 = held ? [lerp(PAPER0[0], pw[0], lift), lerp(PAPER0[1], pw[1], lift), lerp(PAPER0[2], pw[2], lift)] : PAPER0;
  const pScale = held ? lerp(0.5, 1, unfold) : 0.5;
  return (<>
    <Cam t={t} keys={K8} />
    <Lights warm="#ffd8a8" />
    <Floor kind="plank" a="#8a4a28" b="#7a3f22" unit={1.8} w={20} d={20} />
    <WallDoor z={-5.4} W={20} kind="wood" a="#2f7a5a" b="#2a6e50" base="#3a1a10" />
    <SideWall x={-6.5} kind="wood" a="#2a6e50" b="#26644a" /><SideWall x={6.5} kind="wood" a="#2a6e50" b="#26644a" />
    <SnowWindow p={[0, 3.6, -5.32]} s={[3.6, 3.0]} t={t} />
    <Box p={[0, 1.95, -5.15]} s={[4.0, 0.15, 0.45]} color="#f4f0e6" line={2} />
    <Curtain p={[-2.4, 3.8, -5.2]} s={[1.0, 4.2]} color="#a0202e" folds={3} /><Curtain p={[2.4, 3.8, -5.2]} s={[1.0, 4.2]} color="#a0202e" folds={3} />
    <Fireplace p={[-4.5, 0, -4.9]} t={t} />
    <Frame p={[-4.5, 4.6, -5.3]} s={[1.6, 1.1]} art={0} />
    <CanvasPlane p={[4.4, 4.2, -5.3]} s={[1.6, 1.2]} px={[240, 180]} frame="#c8952e" draw={(c, W, H) => { c.fillStyle = "#fffaf0"; c.fillRect(0, 0, W, H); c.fillStyle = "#1d2b5a"; c.font = "900 34px Georgia, serif"; c.textAlign = "center"; c.fillText("DIPLOMA", W / 2, 50); c.font = "700 24px Inter, Arial"; c.fillText("Joseph C. Cyr", W / 2, 100); c.fillText("M.D.", W / 2, 135); c.fillStyle = "#b8262e"; c.beginPath(); c.arc(W * 0.8, H * 0.78, 18, 0, 7); c.fill(); }} />
    <Armchair p={[3.6, 0, -2.6]} rotY={-0.5} />
    <Box p={[2.75, 0.6, -1.5]} s={[0.9, 0.12, 0.9]} color="#5a3420" /><Cyl p={[2.75, 0.3, -1.5]} rt={0.08} h={0.6} color="#5a3420" line={2} />
    <Box p={[2.75, 1.24, -1.5]} s={[0.9, 0.12, 0.9]} color="#7a4a2a" /><Box p={[2.75, 0.92, -1.5]} s={[0.1, 0.65, 0.1]} color="#5a3420" line={1} />
    <Mug p={[3.05, 1.48, -1.35]} color="#e8eef4" />
    <Shelf p={[-1.6, 0, -5.0]} w={1.6} rows={3} seed={4} wood="#5a3420" />
    <Box p={[-2.4, 0.4, -0.4]} s={[0.9, 0.6, 0.5]} color="#1b1b2a" /><Box p={[-2.4, 0.78, -0.4]} s={[0.5, 0.1, 0.12]} color="#c8952e" line={1} />
    <Lamp p={[5.2, 0, -3.8]} h={2.8} color="#ffd36a" /><Glow p={[5.2, 3.1, -3.6]} r={1.8} color="rgba(255,210,120,1)" o={0.5} />
    <Plant p={[-5.6, 0, -1.6]} s={1.0} /><Rug p={[1.0, 0, -0.8]} s={[5, 3]} a="#7a1a2a" b="#e8b45a" />
    <WallClock p={[-1.6, 6.3, -5.3]} t={t} r={0.5} />
    <group position={[-5.6, 0, -4.0]}><Cyl p={[0, 1.6, 0]} rt={0.05} h={3.2} color="#5a3420" line={2} /><Box p={[0.15, 2.6, 0.1]} s={[0.5, 1.2, 0.3]} color="#2a2a3a" line={2} /></group>
    <Dust t={t} area={[5, 6, 3]} color="rgba(255,230,190,.9)" />
    {/* the real Dr Cyr */}
    <Person p={P} sy={0} h={CYH} look={cyr} f={f} pose={{ mood: t < 30.3 ? "smile" : t < 32.0 ? "deadpan" : t < 32.95 ? "worry" : "shock", squash: sq, air: air > 0 ? 1 : 0,
      armR: t < 28.95 ? [lerp(0.18, 0.4, reach), lerp(0.32, 0.36, reach)] : [lerp(0.4, 0.23, lift) + shake, 0.31], armRK: t < 28.95 ? reach : 1,
      armL: [-0.23 + shake, 0.31], armLK: seg(t, 29.0, 29.25), lookX: t < 28.6 ? 0.4 : 0, nerv: t > 32.0 ? 0.55 : 0, sweat: t > 32.6 ? 1 : 0, tilt: t > J0 && t < J0 + JD ? -0.1 : 0 }} />
    <group position={pp} rotation={held ? [lerp(-Math.PI / 2, 0, lift), lift * yaw, 0] : [-Math.PI / 2, 0, 0.4]} scale={[pScale, held ? 1 : 0.5, 1]}>
      <CanvasPlane p={[0, 0, 0]} s={[1.75, 1.15]} px={[700, 460]} draw={(c, W, H) => drawPaper(c, W, H, "NAVY HERO\nDR. JOSEPH CYR", "Ship's surgeon saves Korean commandos aboard HMCS Cayuga")} />
      <Box p={[0, 0, -0.012]} s={[1.75, 1.15, 0.01]} color="#e8e2d0" line={2} />
    </group>
  </>);
};

/* =================== S9 34.18 – 37.62  "A signal goes out to the Cayuga. The commendation is reversed." =================== */
const K9: Key[] = [
  { t: 34.0, pos: [-2.6, 3.0, 7.8], look: [-3.0, 2.2, -2.0], fov: 58 },
  { t: 35.4, pos: [-0.4, 3.2, 7.0], look: [0.0, 1.8, -1.0], fov: 56 },
  { t: 36.5, pos: [1.9, 4.6, 3.0], look: [1.9, 1.1, -0.2], fov: 52 },
  { t: 37.8, pos: [1.9, 4.3, 2.8], look: [1.9, 1.15, -0.2], fov: 50 },
];
const STAMP = 36.97;
const S9 = ({ t, f }: Ctx) => {
  const OP: V3 = [1.9, 0, -1.25], OH = 3.4, cam = camAt(t, K9).pos;
  const up = seg(t, 36.3, 36.7, Easing.out(Easing.quad)), down = seg(t, 36.75, STAMP, Easing.in(Easing.cubic)), back = seg(t, STAMP + 0.12, STAMP + 0.45, Easing.inOut(Easing.sin));
  const tape = seg(t, 34.6, 35.9, Easing.linear);
  // stamp world height (handle top in officer's hand); face lands on the certificate at desk top
  const deskY = 1.12, sY = t < 36.3 ? deskY + 0.02 : lerp(lerp(deskY + 0.02, deskY + 1.6, up), deskY + 0.02, down) + 0.9 * back;
  const sx = t < 36.3 ? 2.9 : lerp(2.9, 1.9, seg(t, 36.3, 36.6)), sz = t < 36.3 ? -0.2 : lerp(-0.2, 0.05, seg(t, 36.3, 36.6));
  const hw = toWorld(OP, [0, 0, 0], cam); void hw;
  return (<>
    <Cam t={t} keys={K9} impacts={[[STAMP, 0.035]]} />
    <Lights warm="#ffb070" />
    <Floor kind="tile" a="#4a4a52" b="#3e3e46" unit={1.2} w={20} d={20} />
    <WallDoor z={-3.6} W={20} kind="plain" a="#5a6a4a" b="#5a6a4a" base="#2b3350" />
    <SideWall x={-6} kind="plain" a="#4f5f40" b="#4f5f40" /><SideWall x={6} kind="plain" a="#4f5f40" b="#4f5f40" />
    {Array.from({ length: 10 }, (_, i) => <Ball key={i} p={[-5 + i * 1.1, 7.2, -3.55]} r={0.06} color="#8c92a8" ink={0.02} />)}
    <RadioSet p={[-2.6, 0, -2.8]} t={t} />
    <Cyl p={[-2.6, 4.4, -2.8]} rt={0.04} h={1.6} color="#8c92a8" line={1} />
    {/* signal rings leave the antenna on "signal" */}
    {[0, 1, 2, 3].map((i) => { const u = (t - 34.27 - i * 0.28); if (u < 0) return null; const k = (u % 1.1) / 1.1; return <Ring key={i} p={[-2.6, 5.2, -2.8 + k * 3]} r={0.3 + k * 2.6} tube={0.04} color="#ffcf4a" rot={[0, 0, 0]} />; })}
    <Glow p={[-2.6, 5.2, -2.4]} r={1.2} color="rgba(255,210,90,1)" o={t > 34.27 ? 0.6 + 0.3 * Math.sin(f * 0.8) : 0.2} />
    {/* operator with headphones */}
    <Person p={[-4.5, 0, -1.6]} h={3.3} look={sailors[2]} f={f} pose={{ mood: t > 35.3 ? "shock" : "deadpan", armL: [-0.16, 0.68], armLK: 1, armR: [0.24, 0.4 + (t > 34.6 && t < 35.9 ? Math.abs(Math.sin(f * 0.9)) * 0.03 : 0)], armRK: 1, lookX: 1 }} />
    <FaceGroup p={[-4.5, 0, -1.6]}><Ring p={[0, 0.68 * 3.3, 0.02]} r={0.45} tube={0.05} color="#2b3350" /></FaceGroup>
    {/* teleprinter + tape */}
    <Box p={[-0.4, 1.35, -2.6]} s={[1.4, 0.7, 0.9]} color="#8a96a8" /><Box p={[-0.4, 0.5, -2.6]} s={[1.2, 1.0, 0.8]} color="#5d6a7c" />
    <CanvasPlane p={[-0.4, 1.75 + tape * 0.9, -2.15]} s={[0.5, 0.05 + tape * 1.8]} px={[100, 360]} draw={(c, W, H) => { c.fillStyle = "#fff8e0"; c.fillRect(0, 0, W, H); c.save(); c.translate(W / 2, H / 2); c.rotate(-Math.PI / 2); c.fillStyle = "#1b1b2a"; c.font = "900 30px Courier New, monospace"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("TO CAYUGA: CYR IS NOT CYR. STOP", 0, 0); c.restore(); }} />
    {/* desk with the commendation, lamp */}
    <Desk p={[1.9, 0, 0]} w={3.0} d={1.5} top="#6a4a2a" leg="#4a3018" />
    <Certificate p={[1.9, deskY + 0.01, 0.05]} rot={[-Math.PI / 2, 0, 0]} s={0.85} stamp={t >= STAMP ? 1 : 0} />
    <RubberStamp p={[sx, sY, sz]} s={0.5} />
    <Lamp p={[3.0, 1.1, -0.4]} h={0.8} color="#ffd36a" /><Glow p={[3.0, 2.1, -0.2]} r={1.6} color="rgba(255,200,110,1)" o={0.5} />
    <Glow p={[1.9, deskY + 0.2, 0.1]} r={1.6} color="rgba(255,60,60,1)" o={t > STAMP ? 0.6 * Math.exp(-(t - STAMP) * 5) : 0} />
    <Cabinet p={[4.6, 0, -3.0]} color="#5d6a7c" /><Porthole p={[3.8, 5.0, -3.55]} t={t} night={1} r={0.55} />
    <Sign p={[-0.4, 5.6, -3.55]} s={[2.6, 0.7]} text="RADIO ROOM" size={60} bg="#1b1b2a" fg="#ffcf4a" />
    <Pipe a={[-7, 8, -3.4]} b={[7, 8, -3.4]} color="#d9a441" />
    {/* the officer */}
    <Person p={OP} h={OH} look={officer} f={f} pose={{ mood: t < 35.8 ? "deadpan" : "angry", armR: t < 36.3 ? [0.22, 0.34] : [lerp(0.3, 0, seg(t, 36.3, 36.6)), (sY + 0.55 - 0) / OH], armRK: 1, nerv: 0, lookX: t < 35.4 ? -1 : 0, squash: t > STAMP - 0.05 && t < STAMP + 0.15 ? -0.05 : 0 }} />
    <Dust t={t} area={[5, 6, 3]} color="rgba(255,210,150,.9)" />
  </>);
};

/* =================== S10 37.62 – 40.42  "The hero locks himself in his cabin for three days." =================== */
const K10: Key[] = [
  { t: 37.45, pos: [3.8, 7.6, 5.2], look: [-1.8, 1.8, -4.0], fov: 56 },
  { t: 40.6, pos: [2.2, 6.2, 3.0], look: [-2.0, 1.6, -4.2], fov: 52 },
];
const S10 = ({ t, f }: Ctx) => {
  const close = seg(t, 37.65, 38.05, Easing.in(Easing.quad)), key = seg(t, 38.12, 38.4);
  const dayPhase = clamp((t - 38.85) / 1.3) * 3; // 3 day/night cycles
  const night = t < 38.85 ? 1 : 0.5 + 0.5 * Math.cos(dayPhase * Math.PI * 2);
  const day = Math.min(3, Math.floor(dayPhase + 1.0001)), slump = seg(t, 38.5, 38.9);
  const sky = (c: CanvasRenderingContext2D, W: number, H: number) => { const g = c.createLinearGradient(0, 0, 0, H); const n = night; g.addColorStop(0, `rgb(${lerp(90, 10, n)},${lerp(180, 16, n)},${lerp(255, 64, n)})`); g.addColorStop(1, `rgb(${lerp(255, 40, n)},${lerp(210, 50, n)},${lerp(150, 120, n)})`); c.fillStyle = g; c.fillRect(0, 0, W, H); const a = dayPhase * Math.PI * 2; c.fillStyle = n > 0.5 ? "#fff8d0" : "#ffd23a"; c.beginPath(); c.arc(W / 2 + Math.sin(a) * W * 0.3, H * 0.55 - Math.cos(a) * H * 0.35, W * 0.1, 0, 7); c.fill(); c.fillStyle = "#1f74d0"; c.fillRect(0, H * 0.7, W, H); };
  const P: V3 = [-1.0, 0, -4.1];
  return (<>
    <Cam t={t} keys={K10} />
    <ambientLight intensity={lerp(1.6, 0.9, night)} /><directionalLight position={[4, 8, 5]} intensity={lerp(1.3, 0.5, night)} color={night > 0.5 ? "#9ab8ff" : "#fff2d8"} />
    <group rotation={[0, 0, roll(t)]}>
      <CabinSet t={t} f={f} doorOpen={0.55 * (1 - close)} dark={night} sky={sky} />
      <CanvasPlane p={[-0.6, 5.6, CABZ + 0.06]} s={[1.1, 1.3]} px={[220, 260]} frame={INK} draw={(c, W, H) => { c.fillStyle = "#fffaf0"; c.fillRect(0, 0, W, H); c.fillStyle = "#e23b3b"; c.fillRect(0, 0, W, 70); c.fillStyle = "#fff"; c.font = "900 44px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("DAY", W / 2, 38); c.fillStyle = INK; c.font = "900 150px Inter, Arial"; c.fillText(String(t < 38.85 ? 1 : day), W / 2, 170); }} />
      <Box p={[DOORX + 0.85, 2.0, CABZ + 0.25]} s={[0.12, 0.12, 0.2]} rot={[0, 0, key * Math.PI / 2]} color="#d9a441" line={2} />
      <Person p={P} h={SH} look={surg} f={f} pose={{ mood: t < 38.4 ? "worry" : "gulp", armL: t < 38.45 ? [-0.38, lerp(0.5, 0.5, close)] : undefined, armLK: t < 38.45 ? seg(t, 37.62, 37.75) : 0, hunch: slump, squash: -0.08 * slump, nerv: 0.5, sweat: 0.8, lookX: t < 38.4 ? -1 : 0.3 * Math.sin(f * 0.1), arms: t > 38.6 ? "head" : "down", armK: seg(t, 38.6, 38.9) }} />
      <Glow p={[1.6, 4.6, CABZ + 0.6]} r={1.6} color={night > 0.5 ? "rgba(140,170,255,1)" : "rgba(255,230,150,1)"} o={0.5} />
    </group>
  </>);
};

/* =================== S11 40.42 – 44.97  "His name was Ferdinand Demara, and history remembers him as the great impostor." =================== */
const K11: Key[] = [
  { t: 40.2, pos: [0.0, 1.0, 3.4], look: [0, 0.9, 0], fov: 50 },
  { t: 41.8, pos: [0.0, 1.4, 4.4], look: [0, 1.2, 0], fov: 52 },
  { t: 42.9, pos: [0.0, 3.4, 6.4], look: [0, 3.6, -0.5], fov: 54 },
  { t: 45.2, pos: [0.0, 4.8, 15.5], look: [0, 4.8, -4], fov: 58 },
];
const S11 = ({ t, f }: Ctx) => {
  const plaque = seg(t, 41.1, 41.4), marquee = clamp((t - 43.8) / 0.5);
  const disguises: { look: Look; label: string; bg: string }[] = [
    { look: { ...surg, body: "#6a4a2a", outfit: "hoodie", hair: "none", hat: undefined, badge: undefined, sailor: false }, label: "MONK", bg: "#c9a46a" },
    { look: { ...surg, body: "#3a6fd8", outfit: "blazer", shirt: "#fff", glasses: true, badge: undefined }, label: "TEACHER", bg: "#9ad0ff" },
    { look: { ...surg, body: "#5d6a7c", outfit: "suit", tie: "#111", cap: "#2b3350", badge: "#ffc23a" }, label: "WARDEN", bg: "#c9d3e0" },
    { look: { ...surg, cap: "#0b0d1a" }, label: "SURGEON", bg: "#7fd0c0" },
    { look: { ...surg, body: "#7a54d6", outfit: "suit", tie: "#ffc23a", glasses: true, badge: undefined }, label: "PSYCHOLOGIST", bg: "#e8c0ff" },
    { look: { ...surg, body: "#16171f", outfit: "suit", tie: "#b8262e", badge: undefined }, label: "LAWYER", bg: "#ffd36a" },
  ];
  return (<>
    <Cam t={t} keys={K11} />
    <Lights warm="#ffe0b0" />
    <Floor kind="marble" a="#e8dcc4" b="#d8c8ac" unit={2.2} w={40} d={40} />
    <WallDoor z={-5} W={40} kind="plain" a="#8a1a2a" b="#8a1a2a" base="#3a0a12" />
    <SideWall x={-12} kind="plain" a="#7a1626" b="#7a1626" /><SideWall x={12} kind="plain" a="#7a1626" b="#7a1626" />
    <Box p={[0, 0.25, -4.9]} s={[40, 0.5, 0.2]} color="#c8952e" line={2} /><Box p={[0, 8.6, -4.9]} s={[40, 0.4, 0.2]} color="#c8952e" line={2} />
    {disguises.map((d, i) => { const x = (i - 2.5) * 2.9; return <React.Fragment key={i}><Portrait p={[x, 4.4, -4.85]} s={[2.2, 2.9]} look={d.look} label={d.label} bg={d.bg} f={f + i * 13} /><SpotCone p={[x, 8.2, -4.3]} h={4.4} r={1.2} color="#fff2c0" o={0.08} /></React.Fragment>; })}
    {/* marquee lights up on "great impostor" */}
    <CanvasPlane p={[0, 7.35, -4.7]} s={[9, 1.3]} px={[900, 130]} frame="#1b1b2a" draw={(c, W, H) => { c.fillStyle = "#1a0a10"; c.fillRect(0, 0, W, H); for (let i = 0; i < 30; i++) { const on = marquee > i / 30 && ((i + Math.floor(f / 3)) % 3 !== 0 || marquee < 1); c.fillStyle = on ? "#ffe39a" : "#4a3a20"; c.beginPath(); c.arc(15 + i * 30, 10, 6, 0, 7); c.fill(); c.beginPath(); c.arc(15 + i * 30, H - 10, 6, 0, 7); c.fill(); } c.fillStyle = marquee > 0 ? `rgba(255,214,90,${0.3 + 0.7 * marquee})` : "#4a3a20"; c.font = "900 78px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("THE GREAT IMPOSTOR", W / 2, H / 2 + 3); }} />
    <Glow p={[0, 7.3, -4.2]} r={5} color="rgba(255,210,90,1)" o={0.45 * marquee} />
    {/* pedestal + plaque */}
    <Box p={[0, 0.6, 0]} s={[2.4, 1.2, 1.8]} color="#f2ead8" /><Box p={[0, 1.25, 0]} s={[2.7, 0.12, 2.0]} color="#c8952e" line={3} />
    <CanvasPlane p={[0, 0.62, 0.91]} s={[2.0, 0.75]} px={[400, 150]} frame="#7a5a1a" draw={(c, W, H) => { c.fillStyle = "#d9a441"; c.fillRect(0, 0, W, H); c.fillStyle = "#2a1a08"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "900 40px Georgia, serif"; c.fillText("FERDINAND", W / 2, 38); c.fillText("WALDO DEMARA", W / 2, 84); c.font = "700 26px Inter, Arial"; c.fillText("1921 – 1982", W / 2, 128); }} />
    <Glow p={[0, 0.7, 1.3]} r={1.6} color="rgba(255,236,170,1)" o={0.6 * plaque} />
    <SpotCone p={[0, 9, 0]} h={7.7} r={1.9} color="#fff2c0" o={0.13} /><Glow p={[0, 1.35, 0.2]} r={1.8} color="rgba(255,240,200,1)" o={0.35} />
    <Person p={[0, 1.31, 0]} sy={1.31} h={3.2} look={surg} f={f} pose={{ mood: t < 43.8 ? "smile" : "grin", arms: t > 43.9 ? "shrug" : "chest", armK: t > 43.9 ? seg(t, 43.9, 44.2, Easing.out(Easing.back(2))) : seg(t, 41.8, 42.1), lookX: t > 43.9 ? 0.5 : 0, tilt: t > 43.9 ? 0.06 * seg(t, 43.9, 44.2) : 0 }} />
    {/* velvet rope + visitors */}
    {[-2.2, 2.2].map((x) => <React.Fragment key={x}><Cyl p={[x, 0.55, 2.0]} rt={0.07} h={1.1} color="#c8952e" line={2} /><Ball p={[x, 1.15, 2.0]} r={0.12} color="#c8952e" ink={0.03} /></React.Fragment>)}
    <Cyl p={[0, 0.95, 2.0]} rt={0.05} h={4.4} color="#b3122e" rot={[0, 0, Math.PI / 2]} line={2} />
    {[[-6.2, 1.6, 1], [-4.4, 3.0, 1], [5.0, 1.8, -1], [6.8, 3.2, -1]].map(([x, z, s], i) => <Person key={i} p={[x, 0, z]} h={3.1} look={{ ...sailors[(i + 1) % 6], sailor: false, hair: i % 2 ? "bob" : "swept", body: ["#2f8c5a", "#e5483f", "#3a6fd8", "#f0b429"][i] }} f={f + i * 11} pose={{ mood: t > 43.9 ? "shock" : i % 2 ? "smile" : "deadpan", lookX: -s * 0.8, arms: i === 1 ? "chest" : "down", armK: 1 }} />)}
    <Plant p={[-10, 0, -3.6]} s={1.3} pot="#c8952e" /><Plant p={[10, 0, -3.6]} s={1.3} pot="#c8952e" />
    <Dust t={t} area={[6, 7, 3]} color="rgba(255,235,190,.9)" />
  </>);
};

const CUTS = [0, 5.62, 7.84, 9.47, 13.38, 17.3, 21.33, 25.7, 34.18, 37.62, 40.42, 44.97];
const TINT = ["rgba(40,200,180,.05)", "rgba(40,60,200,.09)", "rgba(40,200,180,.05)", "rgba(80,170,255,.05)", "rgba(255,90,40,.08)", "rgba(40,220,140,.06)", "rgba(255,180,60,.07)", "rgba(255,140,60,.06)", "rgba(255,120,40,.08)", "rgba(40,50,160,.12)", "rgba(200,40,60,.07)"];
export const Impostor: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < (CUTS[i + 1] ?? 99)));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      <Scene first start={CUTS[0]} end={CUTS[1]} bg="#6cc2b2">{(c) => <S1 {...c} />}</Scene>
      <Scene start={CUTS[1]} end={CUTS[2]} bg="#1a2a5a">{(c) => <S2 {...c} />}</Scene>
      <Scene start={CUTS[2]} end={CUTS[3]} bg="#6cc2b2" trans="zoom">{(c) => <S3 {...c} />}</Scene>
      <Scene start={CUTS[3]} end={CUTS[4]} bg="#5ab4ff" trans="whip">{(c) => <S4 {...c} />}</Scene>
      <Scene start={CUTS[4]} end={CUTS[5]} bg="#1a1450">{(c) => <S5 {...c} />}</Scene>
      <Scene start={CUTS[5]} end={CUTS[6]} bg="#2f7f6a" trans="zoom">{(c) => <S6 {...c} />}</Scene>
      <Scene start={CUTS[6]} end={CUTS[7]} bg="#dca650" trans="flash">{(c) => <S7 {...c} />}</Scene>
      <Scene start={CUTS[7]} end={CUTS[8]} bg="#2a6e50" trans="whip">{(c) => <S8 {...c} />}</Scene>
      <Scene start={CUTS[8]} end={CUTS[9]} bg="#3e3e46" trans="zoom">{(c) => <S9 {...c} />}</Scene>
      <Scene start={CUTS[9]} end={CUTS[10]} bg="#1a2a5a">{(c) => <S10 {...c} />}</Scene>
      <Scene start={CUTS[10]} end={CUTS[11]} bg="#7a1626" trans="flash">{(c) => <S11 {...c} />}</Scene>
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {(getInputProps() as { nocap?: boolean }).nocap ? null : <Captions />}
    </AbsoluteFill>
  );
};
void Chair; void Cyl; void Plant; void Lamp;
