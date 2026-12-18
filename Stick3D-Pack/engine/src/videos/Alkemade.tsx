// "Nick Alkemade: the fall from 18,000 ft" (March 1944, burning Lancaster, pines + snow, Gestapo, harness) — 9:16 720x1280 30fps, 13 scenes on Arghya's voiceover.
// Non-graphic: fire is stylised toon flames, nobody is shown burning; he only pats small flames on his sleeve. In-world text: calendar MARCH 1944.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, Shadow, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Calendar, Grade, seg, lerp, V3, clamp } from "../style/kit";
import { Floor, Glow, Dust, Cabinet } from "../style/props";
import { Cam, Key, FaceGroup, hand, HangLamp, SpotCone } from "../style/extra";
import { Burst } from "../style/scotch";
import { CafeChair } from "../style/zeigarnik";
import { Flame, Smoke, Glass, Lancaster, ChutePack, Harness, NightSky, Moon, Puff, SnowPine, SnowField, SnowRim, IronDesk } from "../style/alkemade";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const tf = (t: number, a: number, b: number) => seg(t, a, b, io);
const H = 2.3, SEAT = H * 0.154;
const nick: Look = { skin: "#f6dcc4", body: "#4a5e86", outfit: "leather", shirt: "#d8cfb8", hair: "none", hat: "#6a4626", shoe: INK };
const nickBare: Look = { ...nick, hair: "short", hairColor: "#3a2616", hat: undefined };
const officer: Look = { skin: "#f0d8c0", body: "#4e5446", outfit: "suit", shirt: "#e8e8e0", tie: INK, hair: "short", hairColor: "#1a1a1a", hat: "#26282a", shoe: INK };
const soldier: Look = { skin: "#f2dac4", body: "#5a604c", outfit: "shirt", shirt: "#5a604c", hair: "short", hairColor: "#2a1a10", hat: "#4a5040", shoe: INK };
const R = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/* person rotated in the picture plane around its middle (for tumbling / lying). p is the world foot point, so solid checks stay correct */
const Spin: React.FC<{ p: V3; h?: number; ang: number; look: Look; f: number; pose: object }> = ({ p, h = H, ang, look, f, pose }) => {
  const pv: V3 = [p[0], p[1] + h * 0.45, p[2]];
  return <group position={pv} rotation={[0, 0, ang]}><group position={[-pv[0], -pv[1], -pv[2]]}><Person p={p} h={h} look={look} f={f} shadow={false} pose={pose} /></group></group>;
};

/* ================= rear turret + tail fuselage, side cutaway ================= */
const NK: V3 = [-2.2, 0, 0], PACK: V3 = [0.9, 1.7, -1.22];
const Turret: React.FC<{ t: number; fire: number; packFire?: number }> = ({ t, fire, packFire = 1 }) => (<>
  <ambientLight intensity={0.75} /><directionalLight position={[-3, 6, 6]} intensity={0.5} color="#bcd0ff" />
  <pointLight position={[2.6, 1.6, 0.6]} intensity={2.2 * fire + 0.6 * Math.sin(t * 19) * fire} distance={9} color="#ff8a3a" />
  <NightSky p={[-4.5, 1.8, -3.2]} s={[7, 7]} t={t} />
  <Moon p={[-5.0, 3.4, -3.1]} r={0.45} />
  <Box p={[1.0, -0.06, -0.2]} s={[12, 0.12, 2.8]} color="#34362e" line={2} />
  <Box p={[2.3, 1.6, -1.4]} s={[6.4, 3.6, 0.1]} color="#4a5240" line={3} />
  <Box p={[2.3, 3.3, -0.3]} s={[6.4, 0.12, 2.3]} color="#3a4232" line={2} />
  {[-0.7, 0.4, 1.5, 2.6, 3.7, 4.8].map((x) => <Box key={x} p={[x, 1.6, -1.3]} s={[0.12, 3.4, 0.14]} color="#2e3428" line={2} />)}
  {[0.6, 2.2].map((y) => <Box key={y} p={[2.3, y, -1.32]} s={[6.2, 0.05, 0.05]} color="#d8b040" line={1} />)}
  <Glass p={[-2.5, 1.35, -0.25]} r={1.65} ring={false} />
  <Box p={[-2.2, 0.17, -0.34]} s={[0.55, 0.34, 0.45]} color="#3a2a1e" line={2} /><Box p={[-2.2, 0.75, -0.6]} s={[0.55, 0.9, 0.08]} color="#3a2a1e" line={2} />
  {[-0.12, 0.12].map((z) => <Cyl key={z} p={[-4.4, 1.45, -0.25 + z]} rt={0.035} h={2.2} rot={[0, 0, Math.PI / 2]} color={INK} line={0} />)}
  <Box p={[-3.25, 1.45, -0.25]} s={[0.4, 0.35, 0.5]} color="#2a2e26" line={2} />
  <Box p={[1.9, 0.3, -1.0]} s={[0.8, 0.6, 0.5]} color="#5a5a3a" line={2} /><Box p={[2.75, 0.22, -1.0]} s={[0.6, 0.44, 0.45]} color="#5a5a3a" line={2} />
  <Cyl p={[3.7, 0.55, -1.05]} rt={0.18} h={1.1} color="#e0b830" line={2} />
  <Cyl p={[0.9, 2.15, -1.28]} rt={0.03} h={0.3} color="#888" line={1} />
  <ChutePack p={PACK} s={1.1} burnt={0.6 * packFire} />
  <Flame p={[PACK[0], PACK[1] - 0.05, PACK[2] + 0.2]} t={t} k={packFire} s={0.8} seed={2} />
  <Calendar p={[2.8, 2.35, -1.33]} month="MARCH" day="1944" s={0.7} />
  {[1.8, 2.9, 3.9, 4.6].map((x, i) => <Flame key={x} p={[x, 0, -0.3 + (i % 2) * 0.6]} t={t} k={clamp(fire * 1.6 - i * 0.25)} s={1.1} seed={i * 3} />)}
  {[3.0, 4.3].map((x, i) => <Flame key={x} p={[x, 1.3, -1.25]} t={t} k={clamp(fire * 1.5 - 0.3 - i * 0.3)} s={0.9} seed={i * 5 + 1} />)}
  <Smoke p={[3.4, 2.4, -0.6]} t={t} dir={[-2.4, 0.8, 0]} s={0.9 * fire} n={7} rate={0.5} color="#2c2c34" />
  <Dust t={t} n={12} area={[6, 3, 2]} color="rgba(255,170,90,.6)" />
</>);
const NickSeat: React.FC<{ f: number; pose: object; look?: Look }> = ({ f, pose, look = nick }) => <Person p={NK} h={H} look={look} f={f} pose={{ sit: 1, mood: "worry", ...pose }} />;

/* ============ S1 0 – 2.64  His parachute is on fire. He jumps anyway. ============ */
const K1: Key[] = [{ t: 0, pos: [1.0, 1.8, 3.4], look: [0.9, 1.6, -1.2], fov: 50 }, { t: 1.3, pos: [-0.6, 1.7, 4.4], look: [-0.8, 1.3, -0.6], fov: 54 }, { t: 2.8, pos: [-1.6, 1.4, 3.6], look: [-2.0, 1.15, -0.3], fov: 50 }];
const S1 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K1} fovKick={[0.97, 1.65]} />
  <Turret t={t} fire={0.35} />
  <NickSeat f={f} pose={{ mood: t < 0.97 ? "worry" : t < 1.56 ? "shock" : "angry", lookX: t < 1.56 ? 0.9 : 0, sweat: t > 0.97 ? 0.6 : 0, nerv: t > 0.97 && t < 1.56 ? 0.6 : 0, ...(t > 1.56 ? { armR: [0.2, 0.5] as [number, number], armRK: tf(t, 1.56, 1.8) } : {}) }} />
</>);

/* ============ S2 2.64 – 4.88  March 1944, over Germany. ============ */
const planeX2 = (t: number) => -5 + (t - 2.64) * 2.2;
const K2: Key[] = [{ t: 2.5, pos: [4.0, 1.4, 9.0], look: [-3.5, 0, 0], fov: 54 }, { t: 5.0, pos: [6.5, 1.0, 7.5], look: [0.2, 0, 0], fov: 52 }];
const S2 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K2} fovKick={[2.88]} />
  <ambientLight intensity={1.2} /><directionalLight position={[-6, 8, 6]} intensity={1.0} color="#d8e4ff" />
  <NightSky p={[0, 6, -60]} s={[140, 90]} t={t} />
  <Moon p={[-14, 14, -50]} r={2.6} />
  <Box p={[0, -24, -30]} s={[260, 1, 120]} color="#8e9cc0" line={0} />
  {Array.from({ length: 40 }, (_, i) => <Cyl key={i} p={[(R(i) - 0.5) * 90, -22.6, -6 - R(i + 40) * 70]} rt={0.05} rb={1.0 + R(i + 9)} h={2.6} color="#1e3a30" line={1} />)}
  {[-18, -6, 9, 21].map((x, i) => <SpotCone key={x} p={[x, -23.5, -28 - i * 4]} h={40} r={2.2} o={0.1} rot={[0, 0, Math.PI + 0.35 * Math.sin(t * 0.8 + i * 1.7)]} color="#e8f0ff" />)}
  {[[-6, 2.5, -9, 2.9], [4, -1.5, -12, 3.4], [-1, 4, -14, 4.0], [7, 3, -10, 4.4]].map(([x, y, z, t0], i) => t > t0 ? <Smoke key={i} p={[x, y, z]} t={t - t0} n={4} dir={[0, 0.6, 0]} s={1.4} rate={0.3} color="#2a2a30" /> : null)}
  {[-10, 8, 18].map((x, i) => <Puff key={x} p={[x - (t - 2.6) * 1.2, -6 - i * 2, -16 - i * 6]} s={2.2} seed={i * 7} color="#7a88b0" />)}
  <Lancaster p={[planeX2(t), 0, 0]} t={t} s={1.3} fire={0.3} rot={[0.05, -0.25, 0.04 * Math.sin(t * 1.3)]} />
</>);

/* ============ S3 4.88 – 7.88  Rear gunner Nick Alkemade is trapped in a burning Lancaster ============ */
const K3: Key[] = [{ t: 4.8, pos: [4.6, 1.5, 2.4], look: [-1.5, 1.2, -0.4], fov: 54 }, { t: 7.9, pos: [0.4, 1.5, 2.8], look: [-2.1, 1.15, -0.3], fov: 50 }];
const S3 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K3} fovKick={[5.47, 6.4]} />
  <Turret t={t} fire={lerp(0.55, 1, tf(t, 4.9, 7.4))} />
  <NickSeat f={f} pose={{ mood: "worry", lookX: 0.9, nerv: 0.55, sweat: 0.7, hunch: 0.4, arms: "chest", armK: tf(t, 6.3, 6.7) }} />
</>);

/* ============ S4 7.88 – 9.79  flames already in his clothes ============ */
const K4: Key[] = [{ t: 7.8, pos: [-2.0, 1.4, 3.0], look: [-2.2, 1.05, 0], fov: 46 }, { t: 9.9, pos: [-2.15, 1.25, 2.3], look: [-2.2, 1.0, 0], fov: 44 }];
const S4 = ({ t, f }: Ctx) => {
  const pat = Math.sin((t - 8.4) * 14) * 0.5 + 0.5, k = tf(t, 7.9, 8.4) * (1 - 0.5 * tf(t, 9.2, 9.7));
  return (<>
    <Cam t={t} keys={K4} fovKick={[7.88]} />
    <Turret t={t} fire={1} />
    <NickSeat f={f} pose={{ mood: "shock", sweat: 0.9, nerv: 0.7, lookX: 0.5, armL: [lerp(0.05, 0.16, pat), lerp(0.42, 0.34, pat)] as [number, number], armLK: tf(t, 8.3, 8.5) }} />
    <FaceGroup p={NK}>
      <Flame p={[0.34, 0.62, 0.12]} t={t} k={k} s={0.32} seed={4} glow={0.3} />
      <Flame p={[0.18, 0.2, 0.14]} t={t} k={k * 0.8} s={0.26} seed={8} glow={0.25} />
    </FaceGroup>
  </>);
};

/* ============ S5 9.79 – 11.62  Staying means burning alive. ============ */
const K5: Key[] = [{ t: 9.7, pos: [-17, 5, 6.5], look: [-5, 0.5, 0], fov: 50 }, { t: 11.7, pos: [-13, 2.6, 4.2], look: [-6.5, 0.2, 0], fov: 46 }];
const S5 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K5} fovKick={[10.59]} />
  <ambientLight intensity={0.8} /><directionalLight position={[-6, 8, 6]} intensity={0.6} color="#c8d8ff" />
  <pointLight position={[0, 2, 2]} intensity={3} distance={18} color="#ff7a2a" />
  <Moon p={[18, 12, -40]} r={2.2} />
  <Box p={[0, -30, 0]} s={[400, 1, 400]} color="#7e8cb2" line={0} />
  {[0, 1, 2, 3, 4].map((i) => <Puff key={i} p={[((40 - (t * 9 + i * 13)) % 60 + 60) % 60 - 30, -4 - i * 1.5, -6 - i * 3 + (i % 2) * 14]} s={2.5} seed={i * 5} color="#6a78a0" />)}
  <Lancaster p={[0, 0, 0]} t={t} s={2.2} fire={1} rot={[0.03 * Math.sin(t * 1.4), 0, 0.03 * Math.sin(t)]}>
    <Flame p={[0.2, 0.3, -1.6]} t={t} k={1} s={0.9} lean={1.2} seed={6} />
    <Flame p={[-2.8, 0.3, 0]} t={t} k={tf(t, 10.2, 11.0)} s={0.6} lean={1.25} seed={9} />
    <Smoke p={[-1, 0.6, 0]} t={t} dir={[-7, 1.2, 0]} s={0.4} n={9} rate={1.2} color="#7a7a8a" />
  </Lancaster>
</>);

/* ============ S6 11.62 – 13.37  So he falls backward out of the turret ============ */
const TUR: V3 = [-1.3, -1.05, 0.45];
const S6 = ({ t, f }: Ctx) => {
  const yaw = -Math.PI / 2 * tf(t, 11.7, 12.1), tip = tf(t, 12.0, 12.5, ) * 1.1, dt = Math.max(0, t - 12.45);
  const p: V3 = [TUR[0] - 2.2 * dt - 1.6 * dt * dt, TUR[1] - 4.6 * dt * dt, TUR[2] + 0.4 * dt];
  const K6: Key[] = [{ t: 11.5, pos: [-3.5, 1.2, 12.5], look: [-1.4, -0.3, 0], fov: 40 }, { t: 12.5, pos: [-4.5, 0.2, 12.5], look: [-2.2, -1.0, 0], fov: 42 }, { t: 13.5, pos: [-6.0, -2.6, 13], look: [-4.0, -3.6, 0], fov: 46 }];
  return (<>
    <Cam t={t} keys={K6} fovKick={[11.8, 12.52]} />
    <ambientLight intensity={0.85} /><directionalLight position={[-4, 6, 8]} intensity={0.6} color="#c8d8ff" />
    <pointLight position={[3, 1.5, 2]} intensity={2.5} distance={12} color="#ff7a2a" />
    <NightSky p={[0, -2, -30]} s={[80, 80]} t={t} />
    {[0, 1, 2, 3].map((i) => <Puff key={i} p={[((20 - (t * 16 + i * 11)) % 44 + 44) % 44 - 22, -3 - i * 2.2, -9 - i * 2]} s={1.6} seed={i * 3 + 1} color="#8a98c0" />)}
    <Lancaster p={[14, 0, 0]} t={t} s={4} fire={0.9} turretYaw={yaw} />
    <Flame p={[2.6, 1.3, 0.8]} t={t} k={1} s={1.2} lean={1.2} seed={2} />
    <Smoke p={[2.4, 1.6, 0.6]} t={t} dir={[-12, 1.2, 0]} s={0.5} n={8} rate={1.3} color="#7a7a8a" />
    {t < 12.45 ? <Box p={[TUR[0], TUR[1] - 0.12, TUR[2] - 0.2]} s={[0.5, 0.22, 0.4]} color="#3a2a1e" line={2} /> : null}
    <Spin p={p} h={1.9} ang={tip + dt * 2.2} look={nick} f={f} pose={{ sit: t < 12.6 ? 1 : 0, mood: t < 12.0 ? "angry" : "shock", air: t > 12.5 ? 1 : 0, arms: t > 12.45 ? "up" : "down", armK: tf(t, 12.4, 12.7), lookX: -0.5 }} />
  </>);
};

/* ============ S7 13.37 – 17.66  eighteen thousand feet, about 120 miles an hour, and blacks out ============ */
const K7: Key[] = [{ t: 13.3, pos: [1.6, 2.2, 6.2], look: [0, 1.0, 0], fov: 54 }, { t: 15.5, pos: [-1.2, 1.6, 5.6], look: [0, 1.0, 0], fov: 50 }, { t: 17.7, pos: [-0.6, 1.3, 4.2], look: [0, 1.0, 0], fov: 46 }];
const S7 = ({ t, f }: Ctx) => {
  const dt = t - 13.37, out = t > 16.9;
  return (<>
    <Cam t={t} keys={K7} fovKick={[13.37, 14.97]} />
    <ambientLight intensity={0.9} /><directionalLight position={[-4, 6, 8]} intensity={0.6} color="#c8d8ff" />
    <NightSky p={[0, 2, -40]} s={[90, 120]} t={t} top="#04081a" bottom="#1a2a50" />
    <Moon p={[-9, 12, -36]} r={2} />
    {Array.from({ length: 9 }, (_, i) => <Puff key={i} p={[(R(i) - 0.5) * 14, ((dt * 11 + R(i + 3) * 46) % 46) - 26, -4 - R(i + 6) * 12]} s={1.4 + R(i + 2)} seed={i * 4} color={i % 2 ? "#9aa8cc" : "#7a88b0"} />)}
    {Array.from({ length: 16 }, (_, i) => <Box key={i} p={[(R(i + 20) - 0.5) * 8, ((dt * 26 + R(i + 30) * 16) % 16) - 7, -1 - R(i + 40) * 3]} s={[0.025, 1.4, 0.025]} color="#e8f0ff" line={0} />)}
    <Lancaster p={[3, 6 + dt * 2.2, -14]} t={t} s={0.8} fire={1} rot={[0, -0.4, 0.1]} />
    <Spin p={[0, 0.1, 0]} ang={2.8 + dt * 0.9} look={nick} f={f} pose={{ mood: out ? "out" : "shock", air: 1, arms: "up", armK: out ? 0.5 : 0.85 + 0.15 * Math.sin(t * 9), sweat: out ? 0 : 0.8, lookX: 0 }} />
  </>);
};

/* ============ S8 17.66 – 19.58  Then pine branches slow him down ============ */
const PX = 2.6, fallY8 = (t: number) => lerp(12.5, 1.6, Easing.out(Easing.quad)(clamp((t - 17.66) / 1.92)));
const TIERS = [0, 1, 2, 3].map((i) => (1.4 + i * 0.95 + 0.5) * 2.2);
const S8 = ({ t, f }: Ctx) => {
  const y = fallY8(t), hitT = TIERS.map((ty) => { let a = 17.66; for (let k = 0; k < 40; k++) { const m = a + (19.58 - a) / 2; if (fallY8(m) > ty) a = m; } return a; });
  const bend = hitT.map((ti) => t > ti ? 0.45 * Math.exp(-3 * (t - ti)) * Math.cos(9 * (t - ti)) : 0);
  const K8: Key[] = [{ t: 17.5, pos: [7.5, 11.5, 6.0], look: [2.6, 10, 0], fov: 50 }, { t: 19.7, pos: [7.0, 2.8, 5.6], look: [2.6, 1.8, 0], fov: 52 }];
  return (<>
    <Cam t={t} keys={K8} fovKick={hitT} />
    <ambientLight intensity={0.95} /><directionalLight position={[-6, 10, 6]} intensity={0.6} color="#c8d8ff" />
    <NightSky p={[0, 8, -30]} s={[70, 60]} t={t} top="#0a1230" bottom="#3a4c7a" />
    <Moon p={[-8, 14, -26]} r={1.6} />
    <SnowField />
    <SnowPine p={[0, 0, 0]} s={2.2} bend={bend} side={1} />
    {[[-5, -5, 2.0], [6, -7, 2.4], [-9, -12, 2.6], [10, -14, 2.2], [-3, -16, 2.8], [3, -20, 2.4]].map(([x, z, s], i) => <SnowPine key={i} p={[x, 0, z]} s={s} />)}
    {hitT.map((ti, i) => <Burst key={i} p={[PX + 0.4, TIERS[i] - 0.4, 0.2]} k={clamp((t - ti) / 0.8)} n={14} color="#f4f8ff" reach={1.2} />)}
    <Spin p={[PX, y, 0.9]} ang={lerp(1.9, 1.45, clamp((t - 17.66) / 1.9))} look={nick} f={f} pose={{ mood: "out", air: 1, arms: "up", armK: 0.5 }} />
    <Dust t={t} n={14} area={[8, 10, 4]} color="rgba(240,248,255,.8)" fall />
  </>);
};

/* ============ S9 19.58 – 21.88  and eighteen inches of snow catches him ============ */
const LAND = 20.85;
const S9 = ({ t, f }: Ctx) => {
  const py = t < LAND ? lerp(9, 0.3, clamp((t - 20.15) / 0.7) ** 2) : lerp(0.3, 0.14, tf(t, LAND, 21.2));
  const K9: Key[] = [{ t: 19.5, pos: [3.6, 1.6, 6.4], look: [0, 1.6, 0], fov: 56 }, { t: 21.9, pos: [2.4, 1.0, 4.6], look: [0, 0.4, 0], fov: 52 }];
  return (<>
    <Cam t={t} keys={K9} fovKick={[20.66]} impacts={[[LAND, 0.04]]} />
    <ambientLight intensity={0.95} /><directionalLight position={[-6, 10, 6]} intensity={0.6} color="#c8d8ff" />
    <NightSky p={[0, 6, -26]} s={[60, 40]} t={t} top="#0a1230" bottom="#3a4c7a" />
    <Moon p={[7, 9, -24]} r={1.4} />
    <SnowField />
    {[[-4, -3, 1.6], [4.5, -4, 1.9], [-7, -9, 2.2], [8, -10, 2.0], [-1.5, -12, 2.4], [2.5, -7, 1.4]].map(([x, z, s], i) => <SnowPine key={i} p={[x, 0, z]} s={s} />)}
    {[[-2.5, 1.5], [2.8, 1.2], [-1.2, -1.8]].map(([x, z], i) => <Ball key={i} p={[x, 0, z]} r={0.6} s={[1.6, 0.45, 1]} color="#f2f6ff" ink={0.03} />)}
    <Shadow p={[0, 0.01, 0]} r={0.9} o={0.2 + 0.25 * clamp((t - 20.3) / 0.55)} />
    <SnowRim p={[0, 0, 0]} r={1.0} k={tf(t, LAND, LAND + 0.25)} />
    <Burst p={[0, 0.05, 0]} k={clamp((t - LAND) / 0.9)} n={22} color="#f4f8ff" reach={2.0} />
    {t > 19.9 ? <Spin p={[0, py - H * 0.45 + 0.0, 0]} ang={Math.PI / 2} look={nick} f={f} pose={{ mood: "out", air: t < LAND ? 1 : 0, arms: "up", armK: 0.5, squash: t > LAND && t < LAND + 0.25 ? 0.12 : 0 }} /> : null}
    <Dust t={t} n={12} area={[8, 5, 4]} color="rgba(240,248,255,.8)" fall />
  </>);
};

/* ============ S10 21.88 – 23.16  No broken bones. ============ */
const S10 = ({ t, f }: Ctx) => {
  const up = tf(t, 21.9, 22.3), py = 0.14;
  const K10: Key[] = [{ t: 21.8, pos: [1.0, 1.3, 3.8], look: [0, 0.6, 0], fov: 50 }, { t: 23.2, pos: [0.5, 1.1, 3.0], look: [0, 0.7, 0], fov: 48 }];
  const patK = tf(t, 22.1, 22.25) * (1 - tf(t, 22.4, 22.5)), flex = tf(t, 22.48, 22.7);
  return (<>
    <Cam t={t} keys={K10} fovKick={[22.48]} />
    <ambientLight intensity={1.0} /><directionalLight position={[-6, 10, 6]} intensity={0.6} color="#c8d8ff" />
    <NightSky p={[0, 4, -20]} s={[40, 30]} t={t} top="#0a1230" bottom="#3a4c7a" />
    <Moon p={[-4, 6, -18]} r={1.0} />
    <SnowField />
    {[[-3, -3, 1.6], [3.2, -4, 1.8], [-1.0, -8, 2.2], [5, -9, 2.0]].map(([x, z, s], i) => <SnowPine key={i} p={[x, 0, z]} s={s} />)}
    <Shadow p={[0, 0.01, 0]} r={0.9} o={0.35} />
    <Spin p={[0, lerp(py - H * 0.45, -0.32, up), 0]} ang={lerp(Math.PI / 2, 0, up)} look={nick} f={f} pose={{ sit: 1, mood: t < 22.48 ? (up < 1 ? "worry" : "shock") : "grin", lookX: patK > 0 ? -0.6 : 0,
      ...(flex > 0 ? { arms: "up", armK: flex } : { armR: [-0.12, 0.42] as [number, number], armRK: patK }) }} />
    <SnowRim p={[0, 0, 0.1]} r={0.95} />
    <Dust t={t} n={10} area={[5, 4, 3]} color="rgba(240,248,255,.8)" fall />
  </>);
};

/* ============ Gestapo office (S11, S12) ============ */
const DK: V3 = [0.2, 0, -1.1], OF: V3 = [0.5, 0, -2.25], NS: V3 = [-0.7, 0, 0.8];
const Office: React.FC<{ t: number }> = ({ t }) => (<>
  <ambientLight intensity={0.8} /><directionalLight position={[-3, 7, 5]} intensity={0.55} color="#fff0d0" />
  <Floor kind="plank" a="#5a5248" b="#4a443c" w={14} d={12} />
  <Box p={[0, 3, -3.2]} s={[14, 6, 0.2]} color="#6a7276" line={2} />
  <Box p={[-5, 3, 0]} s={[0.2, 6, 12]} color="#5e666a" line={2} />
  <Box p={[-2.6, 3.0, -3.08]} s={[1.6, 1.7, 0.06]} color="#1a2444" line={4} />
  <Box p={[-2.6, 2.75, -3.04]} s={[1.5, 0.5, 0.03]} color="#d8e0ee" line={0} />
  {[-3.1, -2.6, -2.1].map((x) => <Cyl key={x} p={[x, 3.0, -3.02]} rt={0.03} h={1.7} color="#2a2a2a" line={1} />)}
  <Moon p={[-2.25, 3.5, -3.05]} r={0.14} />
  <Cabinet p={[3.6, 0, -2.7]} w={1.3} h={2.2} color="#5a5e4e" />
  <Box p={[2.0, 0.9, -2.95]} s={[0.9, 1.8, 0.3]} color="#4a3c30" line={2} />
  <IronDesk p={DK} />
  <Box p={[-0.3, 1.04, -1.0]} s={[0.6, 0.04, 0.8]} color="#f0ead8" line={1} />
  <Box p={[0.55, 1.12, -1.25]} s={[0.55, 0.2, 0.45]} color="#2a2a2e" line={2} />
  <Cyl p={[0.95, 1.08, -0.85]} rt={0.12} h={0.12} color={INK} line={1} />
  <Box p={[-0.6, 1.25, -1.4]} s={[0.04, 0.4, 0.04]} color="#3a3a3a" line={1} /><Ball p={[-0.6, 1.45, -1.32]} r={0.1} color="#ffe9a8" ink={0.02} />
  <HangLamp p={[0.2, 4.2, -0.9]} color="#3a4030" o={0.9 + 0.05 * Math.sin(t * 3)} />
  <CafeChair p={[OF[0], 0, OF[2] - 0.34]} sy={SEAT} />
  <Dust t={t} n={10} area={[6, 3, 3]} color="rgba(255,240,200,.5)" />
</>);

/* ============ S11 23.16 – 24.84  The Gestapo calls him a spy. ============ */
const K11: Key[] = [{ t: 23.1, pos: [0.8, 2.0, 4.8], look: [-0.2, 1.4, -1.4], fov: 54 }, { t: 24.9, pos: [0.6, 1.8, 4.0], look: [-0.1, 1.5, -1.6], fov: 50 }];
const S11 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K11} fovKick={[24.26]} />
  <Office t={t} />
  <CafeChair p={[NS[0], 0, NS[2] - 0.34]} sy={SEAT} />
  <Person p={NS} h={H} look={nickBare} f={f} pose={{ sit: 1, mood: t > 24.26 ? "shock" : "worry", lookX: 0.6, sweat: 0.4 }} />
  <Person p={OF} h={2.4} look={officer} f={f + 9} pose={{ mood: "angry", flip: true, arms: "point", armK: tf(t, 24.0, 24.3), lookX: -0.6 }} />
</>);

/* ============ S12 24.84 – 26.57  He tells them to search for his harness. ============ */
const K12: Key[] = [{ t: 24.8, pos: [-4.0, 1.6, 2.6], look: [-0.4, 1.3, -0.6], fov: 52 }, { t: 26.6, pos: [-3.2, 1.4, 2.0], look: [-0.6, 1.2, -0.4], fov: 48 }];
const S12 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K12} fovKick={[24.93, 26.03]} />
  <Office t={t} />
  <CafeChair p={[NS[0], 0, NS[2] - 0.34]} sy={SEAT} />
  <Person p={NS} h={H} look={nickBare} f={f} pose={{ sit: 1, mood: "angry", lookX: 0.5, ...(t < 26.03 ? { arms: "shrug", armK: tf(t, 24.95, 25.2) * (0.8 + 0.2 * Math.sin(t * 6)) } : { arms: "chest", armK: tf(t, 26.0, 26.2) }) }} />
  <Person p={OF} h={2.4} look={officer} f={f + 9} pose={{ mood: "deadpan", arms: "chest", armK: 1, lookX: -0.5 }} />
</>);

/* ============ S13 26.57 – end  They find it. ============ */
const OF13: V3 = [0.4, 0, 0], SO: V3 = [-0.9, 0, -0.9], RAISE: [number, number] = [0.24, 0.8];
const S13 = ({ t, f }: Ctx) => {
  const k = tf(t, 26.6, 26.85), hp = hand(2.4, RAISE, 0, false, 0.08);
  const K13: Key[] = [{ t: 26.5, pos: [1.4, 1.6, 4.6], look: [0.2, 1.7, 0], fov: 52 }, { t: 27.4, pos: [1.0, 1.7, 3.9], look: [0.2, 1.9, 0], fov: 50 }];
  return (<>
    <Cam t={t} keys={K13} fovKick={[26.71]} />
    <ambientLight intensity={0.9} /><directionalLight position={[-6, 10, 6]} intensity={0.55} color="#c8d8ff" />
    <NightSky p={[0, 6, -24]} s={[50, 36]} t={t} top="#0a1230" bottom="#3a4c7a" />
    <SnowField />
    {[[-3.5, -2.5, 1.8], [3.4, -3.5, 2.0], [-6, -8, 2.4], [6, -9, 2.2], [0.5, -10, 2.6]].map(([x, z, s], i) => <SnowPine key={i} p={[x, 0, z]} s={s} />)}
    <ChutePack p={[1.6, 0.12, 0.5]} s={0.9} burnt={1} rot={[-1.4, 0, 0.3]} />
    <Smoke p={[1.6, 0.2, 0.5]} t={t} n={4} dir={[0.2, 1.2, 0]} s={0.4} rate={0.4} color="#4a4a52" />
    <Person p={SO} h={2.3} look={soldier} f={f} pose={{ mood: "shock", armR: [0.24, 0.55], armRK: 1, lookX: 0.6 }} />
    <SpotCone p={[SO[0] + 0.6, 1.3, SO[2] + 0.1]} h={3} r={0.9} o={0.16} rot={[0, 0, 2.0]} />
    <Person p={OF13} h={2.4} look={officer} f={f + 9} pose={{ mood: t > 26.71 ? "shock" : "deadpan", armR: RAISE, armRK: k, lookX: 0.4 }} />
    <FaceGroup p={OF13}><Harness p={[lerp(0.3, hp[0], k), lerp(0.25, hp[1] - 0.55, k), 0.1]} s={1.25} /></FaceGroup>
    <Glow p={[0.5, 1.8, 0.3]} r={1.6} color="rgba(255,240,190,1)" o={0.25} />
    <Dust t={t} n={10} area={[6, 4, 3]} color="rgba(240,248,255,.8)" fall />
  </>);
};

export const NA_FRAMES = 819;
const CUTS = [0, 2.64, 4.88, 7.88, 9.79, 11.62, 13.37, 17.66, 19.58, 21.88, 23.16, 24.84, 26.57, NA_FRAMES / 30];
const TINT = ["rgba(255,120,40,.07)", "rgba(60,90,200,.08)", "rgba(255,120,40,.08)", "rgba(255,90,30,.09)", "rgba(255,110,40,.07)", "rgba(60,90,200,.07)", "rgba(40,60,160,.08)", "rgba(80,120,220,.06)", "rgba(80,120,220,.06)", "rgba(80,120,220,.05)", "rgba(200,170,90,.07)", "rgba(200,170,90,.06)", "rgba(80,120,220,.06)"];
export const Alkemade: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13];
  const tr = ["ghost", "whip", "ghost", "zoom", "whip", "flash", "zoom", "ghost", "flash", "zoom", "whip", "ghost", "zoom"] as const;
  const black = seg(t, 16.95, 17.55) * (1 - seg(t, 17.7, 18.2));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={i >= 1 && i <= 9 || i === 12 ? "#0e1838" : "#14161c"} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {black > 0 ? <AbsoluteFill style={{ background: "#000", opacity: black * 0.92 }} /> : null}
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
