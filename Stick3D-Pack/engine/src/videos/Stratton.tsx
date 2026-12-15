// "Stratton's upside-down goggles" (1890s perceptual adaptation) — 9:16 720x1280 30fps, 17 scenes on Arghya's voiceover (words.json).
// No floating labels: text only in-world (wall calendar DAY n, sign PSYCHOLOGY LAB, nameplate G. M. STRATTON, chalkboard PERCEPTUAL / ADAPTATION).
// The upside-down world is shown by rolling the camera 180° (his view); it rolls back upright at the end.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Sign, Grade, Calendar, seg, lerp, V3, clamp } from "../style/kit";
import { Floor, WallDoor, SideWall, Glow, Shaft, Dust, Frame, Plant, Rug } from "../style/props";
import { Cam, Key, FaceGroup, hand, HangLamp, Building, StreetLamp, Stars } from "../style/extra";
import { Chalkboard } from "../style/blackjack";
import { Sparkle } from "../style/steel";
import { Bubble, CafeChair } from "../style/zeigarnik";
import { Bed, LyingMan, Nightstand, TableLamp } from "../style/insomnia";
import { StudyDoor, SkyWindow, WritingDesk, OilLamp, Inkwell, Paper, Teacup, Goggle, Bookcase, drawHands, drawTouch, drawHouse, BRASS, WOOD } from "../style/stratton";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const tf = (t: number, a: number, b: number) => seg(t, a, b, io);
const H = 2.3, WK = 4.2, PI = Math.PI;
const base: Look = { skin: "#f6dcc4", body: "#3a3a48", outfit: "suit", tie: "#7a2a2a", shirt: "#f4f0e6", hair: "short", hairColor: "#2a1a10", mustache: "#2a1a10", shoe: INK };
const gog: Look = { ...base, goggle: true };
const colleague = (i: number): Look => ({ skin: ["#f3ddc6", "#e8c8a8"][i], body: ["#5a4a3a", "#2a3a5a"][i], outfit: "suit", tie: ["#2a4a2a", "#8a6a2a"][i], shirt: "#f4efe6", hair: (["grey", "swept"] as const)[i], hairColor: "#5a3a1a", mustache: i ? undefined : "#8a8a94", shoe: INK });

/* ================= the study ================= */
const DOOR = { x: 2.8, w: 1.2, h: 2.8 }, HINGE: V3 = [2.2, 0, -4.96], KNOB: V3 = [3.24, 1.26, -4.85];
const DESK: V3 = [-1.6, 0, -1.6], SEATZ = -2.5, CUP: V3 = [-1.0, 0.81, -1.95];
type StudyOpts = { t: number; day?: string; door?: number; d?: number; sun?: number; dim?: number; lamp?: number; board?: [string[], number]; cup?: boolean; papers?: boolean; plate?: boolean };
const Study: React.FC<StudyOpts> = ({ t, day = "1", door = 0, d = 0.9, sun = 0.5, dim = 0, lamp = 1, board, cup = true, papers = true, plate }) => (<>
  <ambientLight intensity={1.1 - dim * 0.55} /><directionalLight position={[-4, 9, 7]} intensity={0.9 - dim * 0.5} color="#ffe6c0" /><directionalLight position={[6, 4, 4]} intensity={0.3} color="#ffd0a0" />
  <Floor kind="plank" a="#9a5e34" b="#7a4424" w={18} d={18} unit={1.2} />
  <Rug p={[0.6, 0, -1.0]} s={[5.4, 3.4]} a="#8a1f2a" b="#e0b860" />
  <WallDoor z={-5} W={16} kind="wood" a="#6a4a2e" b="#5e4028" base="#2a1810" door={DOOR} />
  <Box p={[0, 1.1, -4.96]} s={[16, 0.07, 0.07]} color={BRASS} line={1} />
  {/* hallway behind the door */}
  <Box p={[2.8, 2.0, -9.2]} s={[6, 4, 0.2]} color="#d8c8a0" line={2} /><Frame p={[2.8, 2.2, -9.05]} s={[1.0, 0.8]} art={0} /><Glow p={[2.8, 3.4, -8.5]} r={1.6} color="rgba(255,220,150,1)" o={0.4} />
  <StudyDoor p={HINGE} w={DOOR.w} h={DOOR.h} open={door} />
  <SideWall x={-8} kind="wood" a="#6a4a2e" b="#5e4028" /><SideWall x={8} kind="wood" a="#6a4a2e" b="#5e4028" />
  <Bookcase p={[-5.4, 0, -4.7]} w={2.4} />
  {board ? <Chalkboard p={[-0.4, 2.7, -4.92]} s={[3.4, 1.7]} lines={board[0]} k={board[1]} /> : <><Frame p={[-2.2, 2.9, -4.93]} s={[1.3, 1.0]} art={2} /><Frame p={[-0.4, 2.7, -4.93]} s={[0.8, 1.1]} art={1} /></>}
  <Calendar p={[4.15, 2.55, -4.92]} month="DAY" day={day} s={0.8} />
  <SkyWindow p={[5.5, 3.7, -4.94]} s={[1.8, 1.4]} d={d} sun={sun} />
  <Bed p={[5.5, 0, -2.5]} sheet="#e8eef8" wood="#6a3a22" /><Nightstand p={[7.15, 0, -3.6]} /><TableLamp p={[7.15, 1.0, -3.6]} on={lamp} />
  <WritingDesk p={DESK} />
  {plate ? <Sign p={[-1.6, 0.92, -1.3]} s={[1.0, 0.2]} text="G. M. STRATTON" bg="#2a1a10" fg="#f2d27a" size={22} frame={BRASS} /> : null}
  <OilLamp p={[-2.35, 0.81, -1.8]} on={lamp} /><Inkwell p={[-1.9, 0.81, -1.4]} />
  {papers ? <><Paper p={[-1.5, 0.82, -1.5]} rot={[0, 0.2, 0]} /><Paper p={[-1.45, 0.83, -1.55]} rot={[0, -0.1, 0]} /></> : null}
  {cup ? <Teacup p={CUP} /> : null}
  <CafeChair p={[DESK[0], 0, SEATZ - 0.34]} sy={H * 0.154} />
  <Plant p={[-7.2, 0, -4.2]} s={1.2} /><Plant p={[-3.6, 0, -4.4]} s={0.9} />
  <HangLamp p={[0.6, 5.2, -1.6]} color="#c9a24a" o={1 - dim * 0.5} />
  <Shaft p={[5.0, 2.6, -3.5]} s={[1.6, 6]} rot={[0, 0, 0.35]} o={0.1 * d} />
  <Dust t={t} n={12} area={[7, 3, 4]} color="rgba(255,230,180,.6)" />
</>);
const Seated: React.FC<{ look: Look; f: number; pose?: object }> = ({ look, f, pose = {} }) => <Person p={[DESK[0], 0, SEATZ]} h={H} look={look} f={f} pose={{ sit: 1, mood: "smile", ...pose }} />;

/* ============ S1 0 – 4.35  Day one. He reaches for the doorknob, his hand swings through empty air ============ */
const P1: V3 = [2.35, 0, -4.15], KN = [(KNOB[0] - P1[0]) / H, KNOB[1] / H] as [number, number];
const K1: Key[] = [{ t: 0, pos: [0.4, 2.3, 1.6], look: [2.9, 1.5, -4.5], fov: 50 }, { t: 4.6, pos: [1.2, 2.0, 0.0], look: [3.0, 1.3, -4.6], fov: 44 }];
const S1 = ({ t, f }: Ctx) => {
  const reach = tf(t, 1.1, 2.0), sw = tf(t, 2.9, 3.6), miss = t > 3.0;
  const tgt: [number, number] = [lerp(KN[0], -0.05, sw), lerp(KN[1] + 0.32, 0.88, sw)];
  return (<>
    <Cam t={t} keys={K1} fovKick={[3.0]} />
    <Study t={t} />
    <Person p={P1} h={H} look={gog} f={f} pose={{ mood: miss ? "shock" : "smile", lookX: 0.4, armR: tgt, armRK: reach, sweat: miss ? 0.4 : 0, tilt: miss ? 0.06 * Math.sin(clamp((t - 3.0) / 0.6) * PI) : 0 }} />
  </>);
};

/* ============ S2 4.35 – 6.95  the 1890s: a psychology lab at dusk ============ */
const K2: Key[] = [{ t: 4.2, pos: [0, 2.2, 9], look: [0, 3.2, -6], fov: 58 }, { t: 7.1, pos: [0, 3.0, 2.5], look: [0, 3.6, -6], fov: 50 }];
const S2 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K2} />
  <ambientLight intensity={0.85} /><directionalLight position={[-5, 8, 6]} intensity={0.7} color="#ffc890" />
  <Stars p={[0, 9, -16]} s={[40, 14]} t={t} top="#1a1446" bottom="#e07a4a" n={60} />
  <Floor kind="tile" a="#8a8070" b="#6a6050" w={30} d={30} unit={0.8} />
  <Building p={[0, 0, -8]} s={[8, 7, 3]} color="#b05a3a" seed={3} lit={0.5} trim="#4a2a1a" />
  <Building p={[-8.5, 0, -9]} s={[6, 5.5, 3]} color="#c8a070" seed={5} lit={0.3} trim="#5a3a2a" />
  <Building p={[8.5, 0, -9]} s={[6, 6, 3]} color="#8a6a5a" seed={7} lit={0.3} trim="#3a2a2a" />
  <Box p={[0, 1.4, -6.4]} s={[1.8, 2.8, 0.2]} color="#4a2a18" line={3} />
  <Sign p={[0, 3.25, -6.35]} s={[3.6, 0.6]} text="PSYCHOLOGY LAB" bg="#1e2a22" fg="#f2d27a" size={80} frame={BRASS} />
  <StreetLamp p={[-3.2, 0, -5.6]} h={4.6} /><StreetLamp p={[3.2, 0, -5.6]} h={4.6} flip />
  <Box p={[0, 0.15, -5.9]} s={[3, 0.3, 0.8]} color="#9a9080" line={2} />
</>);

/* ============ S3 6.95 – 12.4  George Stratton straps the lens device on ... the world flips upside down ============ */
const P3: V3 = [DESK[0], 0, SEATZ];
const K3: Key[] = [{ t: 6.8, pos: [-1.0, 2.0, 2.4], look: [-1.6, 1.2, -2.4], fov: 48 }, { t: 9.9, pos: [-1.2, 2.0, 1.4], look: [-1.6, 1.6, -2.4], fov: 42, roll: 0 },
  { t: 11.3, pos: [-0.6, 2.2, 2.6], look: [-0.6, 1.6, -3.0], fov: 52, roll: PI }, { t: 12.6, pos: [-0.4, 2.2, 2.9], look: [-0.6, 1.6, -3.0], fov: 54, roll: PI }];
const S3 = ({ t, f }: Ctx) => {
  const lift = tf(t, 7.9, 8.5), on = t > 8.5, flip = tf(t, 10.0, 11.3);
  const gp: V3 = [lerp(0.15 * H, 0.1 * H, lift), lerp(0.85, 0.69 * H, lift), 0.1];
  return (<>
    <Cam t={t} keys={K3} fovKick={[8.5]} />
    <Study t={t} plate />
    <Person p={P3} h={H} look={on ? gog : base} f={f} pose={{ mood: flip > 0.3 ? "shock" : "smile", armR: [0.1, 0.69], armRK: lift * (1 - tf(t, 8.7, 9.1)), armL: [-0.12, 0.7], armLK: tf(t, 8.2, 8.5) * (1 - tf(t, 8.7, 9.1)), sweat: flip > 0.5 ? 0.4 : 0 }} />
    {!on ? <FaceGroup p={P3}><Goggle p={gp} s={1.3} /></FaceGroup> : null}
  </>);
};

/* ============ S4 12.4 – 13.95  his view: the floor hangs overhead ============ */
const K4: Key[] = [{ t: 12.2, pos: [0.4, 1.7, 0.6], look: [1.6, 0.9, -5], fov: 60, roll: PI }, { t: 14.1, pos: [0.8, 1.7, 0.2], look: [3.2, 0.8, -5], fov: 58, roll: PI + 0.08 }];
const S4 = ({ t }: Ctx) => (<><Cam t={t} keys={K4} /><Study t={t} /></>);

/* ============ S5 13.95 – 16.35  his own hands appear where they don't belong ============ */
const P5: V3 = [0.6, 0, -2.8];
const K5: Key[] = [{ t: 13.8, pos: [1.2, 2.0, 2.6], look: [1.0, 1.5, -2.8], fov: 54 }, { t: 16.5, pos: [1.1, 2.0, 2.0], look: [1.0, 1.6, -2.8], fov: 52 }];
const S5 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K5} fovKick={[14.6]} />
  <Study t={t} />
  <Person p={P5} h={H} look={gog} f={f} pose={{ mood: t > 14.6 ? "shock" : "worry", armR: [0.2, 0.6 + 0.04 * Math.sin(t * 5)], armL: [-0.2, 0.6 + 0.04 * Math.sin(t * 5 + 1)], armRK: tf(t, 14.0, 14.4), armLK: tf(t, 14.0, 14.4), lookX: 0.3 * Math.sin(t * 3) }} />
  <Bubble p={[1.4, 3.25, -2.7]} s={0.75} o={tf(t, 14.5, 14.8)} draw={(c, W, Hh) => drawHands(c, W, Hh, t, true)} />
</>);

/* ============ S6 16.35 – 18.05  every reach goes the wrong way ============ */
const CUPL = [(CUP[0] - DESK[0]) / H, (CUP[1] + 0.06) / H] as [number, number];
const K6: Key[] = [{ t: 16.2, pos: [-0.2, 1.9, 1.2], look: [-1.3, 1.1, -2.2], fov: 46 }, { t: 18.2, pos: [-0.4, 1.8, 0.6], look: [-1.3, 1.1, -2.2], fov: 44 }];
const S6 = ({ t, f }: Ctx) => {
  const a = tf(t, 16.5, 16.9), b = tf(t, 17.05, 17.45), c2 = tf(t, 17.55, 17.85);
  const tgt: [number, number] = b < 0.01 ? [-0.32, 0.5] : c2 < 0.01 ? [lerp(-0.32, CUPL[0] + 0.05, b), lerp(0.5, 0.62, b)] : [lerp(CUPL[0] + 0.05, -0.1, c2), lerp(0.62, 0.3, c2)];
  return (<>
    <Cam t={t} keys={K6} fovKick={[16.9, 17.45]} />
    <Study t={t} />
    <Seated look={gog} f={f} pose={{ mood: b > 0.5 ? "worry" : "smile", armR: tgt, armRK: a, lookX: 0.5, sweat: b > 0.5 ? 0.35 : 0 }} />
  </>);
};

/* ============ S7 18.05 – 21.25  he touches one hand; his eyes insist it was the other ============ */
const K7: Key[] = [{ t: 17.9, pos: [1.3, 2.0, 2.2], look: [1.0, 1.6, -2.8], fov: 52 }, { t: 21.4, pos: [1.1, 2.0, 1.6], look: [1.0, 1.7, -2.8], fov: 50 }];
const S7 = ({ t, f }: Ctx) => {
  const touch = tf(t, 18.2, 18.55), insist = t > 19.9, q = tf(t, 20.0, 20.3);
  return (<>
    <Cam t={t} keys={K7} fovKick={[19.95]} />
    <Study t={t} />
    <Person p={P5} h={H} look={gog} f={f} pose={{ mood: insist ? "shock" : "worry", armR: [-0.03, 0.47], armRK: touch, armL: [-0.1, 0.47], armLK: tf(t, 18.1, 18.4), lookX: insist ? -0.5 : 0.5 }} />
    <Bubble p={[1.4, 3.25, -2.7]} s={0.7} o={tf(t, 18.55, 18.8)} draw={(c, W, Hh) => drawTouch(c, W, Hh, insist ? 0 : 1, q)} />
  </>);
};

/* ============ S8 21.25 – 23.05  he wears it for eight days (calendar DAY 1 -> 8, days and nights pass) ============ */
const K8: Key[] = [{ t: 21.1, pos: [3.2, 2.4, 1.4], look: [4.6, 2.6, -4.9], fov: 52 }, { t: 23.2, pos: [3.3, 2.5, 0.6], look: [4.6, 2.7, -4.9], fov: 50 }];
const S8 = ({ t, f }: Ctx) => {
  const k = tf(t, 21.35, 22.9), day = 1 + Math.min(7, Math.floor(k * 7.999)), ph = (k * 7) % 1;
  const d = 0.5 - 0.5 * Math.cos(ph * 2 * PI);
  return (<>
    <Cam t={t} keys={K8} />
    <Study t={t} day={String(day)} d={d} sun={ph} dim={0.6 * (1 - d)} lamp={1 - d} />
    <Person p={[3.7, 0, -2.6]} h={H} look={gog} f={f} pose={{ mood: "deadpan", arms: "chest", armK: 0.5 }} />
  </>);
};

/* ============ S9 23.05 – 24.6  blindfolded whenever it comes off ============ */
const P9: V3 = [3.7, 0, -2.4], BEDTOP: V3 = [4.95, 1.02, -1.8];
const K9: Key[] = [{ t: 22.9, pos: [3.0, 2.3, 0.6], look: [4.0, 1.7, -2.4], fov: 46 }, { t: 24.8, pos: [3.1, 2.2, 0.1], look: [4.0, 1.7, -2.4], fov: 42 }];
const S9 = ({ t, f }: Ctx) => {
  const tie = tf(t, 23.05, 23.4), blind = t > 23.4, off = tf(t, 23.6, 23.85), on = t < 23.85, drop = tf(t, 23.95, 24.4);
  const g0 = hand(H, [0.2, 0.62]);
  return (<>
    <Cam t={t} keys={K9} />
    <Study t={t} day="2" d={0.05} sun={0.8} dim={0.6} lamp={1} />
    <Person p={P9} h={H} look={{ ...base, goggle: on, blind }} f={f} pose={{ mood: "deadpan", arms: "head", armK: tie * (1 - tf(t, 23.4, 23.6)), armR: [lerp(0.1, 0.2, off), lerp(0.69, 0.62, off)], armRK: on ? tf(t, 23.4, 23.6) : 1 - drop }} />
    {!on && drop < 1 ? <FaceGroup p={P9}><Goggle p={[g0[0] + drop * 0.6, g0[1] - drop * 0.4, 0.1]} s={1.3} /></FaceGroup> : null}
    {drop >= 1 ? <Goggle p={BEDTOP} rot={[-PI / 2, 0, 0.4]} s={1.3} /> : null}
  </>);
};

/* ============ S10 24.6 – 27.1  so his eyes never see the world right-side up (blindfolded in bed, moon) ============ */
const K10: Key[] = [{ t: 24.4, pos: [5.4, 3.2, 3.2], look: [5.5, 1.6, -2.4], fov: 50 }, { t: 27.3, pos: [5.4, 2.8, 1.8], look: [5.5, 1.6, -2.4], fov: 46 }];
const S10 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K10} />
  <Study t={t} day="2" d={0} sun={0.3 + (t - 24.6) * 0.04} dim={0.75} lamp={1 - tf(t, 26.2, 26.4)} />
  <LyingMan p={[5.5, 0, -2.5]} look={{ ...base, blind: true }} pose={{ mood: "smile" }} f={f} />
  <Goggle p={[7.0, 1.02, -3.4]} rot={[-PI / 2, 0, 0.6]} s={1.3} />
</>);

/* ============ S11 27.1 – 29.1  then something impossible happens ============ */
const K11: Key[] = [{ t: 26.9, pos: [0.8, 0.9, 2.2], look: [0.6, 1.9, -2.8], fov: 50 }, { t: 29.3, pos: [0.7, 1.1, 0.8], look: [0.6, 2.0, -2.8], fov: 44 }];
const S11 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K11} fovKick={[27.7]} />
  <Study t={t} d={0.85} dim={0.5} />
  <Glow p={[0.6, 2.0, -2.9]} r={2.4} color="rgba(255,236,170,1)" o={0.35 * tf(t, 27.5, 27.9)} />
  <Person p={P5} h={H} look={gog} f={f} pose={{ mood: t > 27.7 ? "shock" : "deadpan", arms: "head", armK: 0.3 * tf(t, 27.7, 28.0) }} />
  <Sparkle p={[0.6, 2.2, -2.7]} k={tf(t, 27.6, 27.9) * (1 - tf(t, 28.5, 28.9))} s={1.6} t={t} />
</>);

/* ============ S12 29.1 – 31.9  after a few days, the chaos starts to settle (papers stop swirling, land in a stack) ============ */
const P12: V3 = [0.4, 0, -2.6];
const K12: Key[] = [{ t: 28.9, pos: [1.4, 2.4, 2.6], look: [-0.4, 1.4, -2.4], fov: 52 }, { t: 32.1, pos: [1.0, 2.2, 1.6], look: [-0.5, 1.3, -2.2], fov: 48 }];
const S12 = ({ t, f }: Ctx) => {
  const calm = tf(t, 30.4, 31.6), day = t < 29.6 ? "3" : "4";
  return (<>
    <Cam t={t} keys={K12} />
    <Study t={t} day={day} papers={false} />
    <Person p={P12} h={H} look={gog} f={f} pose={{ mood: calm > 0.6 ? "smile" : "worry", sweat: 0.4 * (1 - calm), nerv: 0.3 * (1 - calm), lookX: Math.sin(t * 4) * 0.4 * (1 - calm) }} />
    {[0, 1, 2, 3, 4, 5].map((i) => { const a = t * (2.2 - calm * 1.6) + i * PI / 3, r = 1.0, orb: V3 = [P12[0] + Math.cos(a) * r, 1.5 + Math.sin(a * 1.3 + i) * 0.5, P12[2] + Math.sin(a) * r * 0.6];
      const dst: V3 = [-1.5, 0.82 + i * 0.008, -1.5], k = tf(t, 30.4 + i * 0.12, 31.2 + i * 0.12);
      return <Paper key={i} p={[lerp(orb[0], dst[0], k), lerp(orb[1], dst[1], k), lerp(orb[2], dst[2], k)]} rot={[(1 - k) * (a * 2), (1 - k) * a, (1 - k) * 0.8]} />; })}
  </>);
};

/* ============ S13 31.9 – 34.6  he walks through rooms without even thinking about it (knob, door, hall) ============ */
const S13pos = (t: number): V3 => t < 33.1 ? [lerp(-0.4, 2.45, tf(t, 31.95, 33.1)), 0, -3.7] : [lerp(2.45, 2.85, tf(t, 33.65, 34.0)), 0, lerp(-3.7, -7.6, seg(t, 33.65, 34.9, (x) => x))];
const K13: Key[] = [{ t: 31.7, pos: [-0.4, 2.3, 2.2], look: [0.2, 1.4, -3.7], fov: 50 }, { t: 33.1, pos: [1.6, 2.3, 1.4], look: [2.5, 1.4, -4.2], fov: 48 }, { t: 34.8, pos: [2.6, 2.4, 0.4], look: [2.8, 1.4, -6.5], fov: 46 }];
const S13 = ({ t, f }: Ctx) => {
  const p = S13pos(t), walking = (t > 31.95 && t < 33.1) || t > 33.65, reach = tf(t, 33.05, 33.3) * (1 - tf(t, 33.55, 33.75));
  const dist = t < 33.1 ? p[0] : 2.45 + (3.7 + p[2]) * -1 - 0.4;
  return (<>
    <Cam t={t} keys={K13} />
    <Study t={t} day="6" door={tf(t, 33.25, 33.7)} />
    <Person p={p} h={H} look={gog} f={f} pose={{ walk: dist * WK, speed: walking ? 0.9 : 0, mood: "grin", armR: [(KNOB[0] - 2.45) / H, KNOB[1] / H], armRK: reach }} />
  </>);
};

/* ============ S14 34.6 – 38.4  his brain stopped fighting the picture, started rewriting the rules ============ */
const K14: Key[] = [{ t: 34.4, pos: [-0.8, 2.0, 2.4], look: [-1.2, 1.55, -2.4], fov: 52 }, { t: 38.6, pos: [-1.0, 2.0, 1.6], look: [-1.2, 1.65, -2.4], fov: 50 }];
const S14 = ({ t, f }: Ctx) => {
  const rot = tf(t, 36.8, 37.6), fight = t < 35.9 ? Math.sin(t * 14) * 0.12 * tf(t, 34.8, 35.0) : 0, ok = tf(t, 37.6, 37.9);
  return (<>
    <Cam t={t} keys={K14} fovKick={[37.6]} />
    <Study t={t} day="7" />
    <Seated look={gog} f={f} pose={{ mood: rot > 0.5 ? "grin" : t < 35.9 ? "worry" : "smile", armR: [0.12, 0.38 + Math.abs(Math.sin(t * 9)) * 0.01], armRK: 1, lookX: 0.2 }} />
    <Bubble p={[-0.75, 2.75, -2.4]} s={0.7} o={tf(t, 34.75, 35.0)} draw={(c, W, Hh) => drawHouse(c, W, Hh, PI * (1 - rot) + fight, ok)} />
  </>);
};

/* ============ S15 38.4 – 40.6  matching what he sees to what he touches (hand lands on the cup, he sips) ============ */
const K15: Key[] = [{ t: 38.2, pos: [-0.3, 1.8, 0.9], look: [-1.3, 1.2, -2.2], fov: 44 }, { t: 40.8, pos: [-0.5, 1.9, 0.5], look: [-1.4, 1.4, -2.3], fov: 42 }];
const S15 = ({ t, f }: Ctx) => {
  const reach = tf(t, 38.5, 39.15), lift = tf(t, 39.55, 40.2), held = t > 39.5;
  const tgt: [number, number] = [lerp(CUPL[0], 0.06, lift), lerp(CUPL[1], 0.52, lift)];
  const cp = hand(H, tgt);
  return (<>
    <Cam t={t} keys={K15} fovKick={[39.17]} />
    <Study t={t} day="8" cup={!held} />
    <Seated look={gog} f={f} pose={{ mood: "smile", armR: tgt, armRK: reach, lookX: 0.4 * (1 - lift) }} />
    {held ? <FaceGroup p={[DESK[0], 0, SEATZ]}><Teacup p={[cp[0], cp[1] - 0.08, 0.12]} /></FaceGroup> : null}
  </>);
};

/* ============ S16 40.6 – 43.4  Stratton has just proven perceptual adaptation (chalkboard, colleagues clap) ============ */
const K16: Key[] = [{ t: 40.4, pos: [0.7, 2.2, 3.6], look: [0.3, 1.8, -3.5], fov: 60 }, { t: 43.6, pos: [0.6, 2.2, 3.0], look: [0.3, 1.8, -3.5], fov: 58 }];
const S16 = ({ t, f }: Ctx) => {
  const clap = t > 42.6 ? Math.abs(Math.sin((t - 42.6) * 12)) : 0;
  return (<>
    <Cam t={t} keys={K16} fovKick={[42.6]} />
    <Study t={t} board={[["PERCEPTUAL", "ADAPTATION"], tf(t, 41.3, 42.8)]} />
    <Person p={[1.1, 0, -3.6]} h={H} look={base} f={f} pose={{ mood: "grin", arms: "point", armK: tf(t, 40.7, 41.0), flip: true, lookX: -0.5 }} />
    <FaceGroup p={[1.1, 0, -3.6]}><Goggle p={[...hand(H, [-0.22, 0.42]).slice(0, 2), 0.1] as V3} s={1.3} /></FaceGroup>
    {[[2.3, -2.6], [3.1, -2.0]].map(([x, z], i) => <Person key={i} p={[x, 0, z]} h={H * (0.97 + i * 0.03)} look={colleague(i)} f={f + i * 11} pose={{ mood: t > 42.6 ? "grin" : "shock", flip: true, lookX: -0.4, armR: [0.02, 0.5], armL: [-0.02 - clap * 0.12, 0.5], armRK: tf(t, 42.5, 42.7), armLK: tf(t, 42.5, 42.7) }} />)}
  </>);
};

/* ============ S17 43.4 – end  Up was never built into your eyes. Your brain learned it. (view rolls back upright) ============ */
const K17: Key[] = [{ t: 43.2, pos: [0.9, 2.1, 1.2], look: [0.6, 2.0, -2.8], fov: 46, roll: PI }, { t: 43.6, pos: [0.9, 2.1, 1.3], look: [0.6, 2.0, -2.8], fov: 46, roll: PI },
  { t: 45.6, pos: [1.0, 2.4, 3.0], look: [0.6, 1.8, -2.8], fov: 52, roll: 2 * PI }, { t: 47.0, pos: [1.0, 2.6, 4.0], look: [0.6, 1.7, -2.8], fov: 54, roll: 2 * PI }];
const S17 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K17} />
  <Study t={t} day="8" />
  <Person p={P5} h={H} look={base} f={f} pose={{ mood: t > 45.6 ? "grin" : "smile", armR: [0.22, 0.5], armRK: 1, armL: [-0.05, 0.75], armLK: tf(t, 45.4, 45.8) }} />
  <FaceGroup p={P5}><Goggle p={[...hand(H, [0.22, 0.5]).slice(0, 2), 0.1] as V3} s={1.3} /></FaceGroup>
  <Glow p={[0.6, 1.95, -2.7]} r={1.6} color="rgba(255,200,240,1)" o={0.35 * tf(t, 45.4, 45.8)} />
</>);

export const ST_FRAMES = 1407;
const CUTS = [0, 4.35, 6.95, 12.4, 13.95, 16.35, 18.05, 21.25, 23.05, 24.6, 27.1, 29.1, 31.9, 34.6, 38.4, 40.6, 43.4, ST_FRAMES / 30];
const TINT = ["rgba(255,190,110,.05)", "rgba(255,150,90,.08)", "rgba(255,190,110,.05)", "rgba(120,90,200,.08)", "rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(40,60,160,.12)", "rgba(40,60,160,.14)", "rgba(255,210,150,.06)", "rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(255,190,110,.05)", "rgba(255,200,230,.05)"];
export const Stratton: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17];
  const tr = ["ghost", "whip", "zoom", "flash", "ghost", "whip", "zoom", "ghost", "ghost", "ghost", "flash", "ghost", "whip", "zoom", "ghost", "whip", "flash"] as const;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={i === 1 ? "#1a1446" : "#2a1810"} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
void WOOD;
