// "Fatal familial insomnia" — 9:16 720x1280 30fps, 12 scenes, timed on Arghya's voiceover (words.json). Handled gently: no gore, no body shown at death.
// S1 Venice bedroom at night: man in bed, eyes wide open, day counter climbs (NO SLEEP).  S2 bathroom: not stressed, pills do nothing, trembling + sweat.
// S3 Bologna sleep clinic 1980s: Dr Elio Lugaresi, EEG cart, family tree on the wall.  S4 family tree close-up: every few generations a head lights red.
// S5 archive: old ledger opens to the 1700s.  S6 the same bed, empty; the lamp goes out (death, implied).  S7 autopsy lightbox: same damage on every scan.
// S8 brain model: thalamus = sleep switch, eaten away by misfolded prions.  S9 DNA helix: one faulty gene hops down three generations.
// S10 back in bed: not exhaustion; his brain's power button won't switch off.  S11 the name: FATAL FAMILIAL INSOMNIA.  S12 sleep (Zzz) drifts to him and can't get in.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Clock, Sign, Calendar, Grade, seg, lerp, V3 } from "../style/kit";
import { Floor, WallDoor, Glow, Plant, Shelf, Frame, Rug, Dust, Cabinet } from "../style/props";
import { Cam, Key, FaceGroup, hand, SpotCone, Curtain } from "../style/extra";
import { Bed, LyingMan, Nightstand, TableLamp, VeniceWindow, BolognaWindow, PillBottle, Pill, Vanity, EegCart, FamilyTree, Ledger, ScanBox, BrainModel, Prion, Helix, PowerBubble, Zzz } from "../style/insomnia";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin), pop = (t: number, a: number) => seg(t, a, a + 0.3, Easing.out(Easing.back(2.2)));
const man: Look = { skin: "#f3ddc6", body: "#4a6aa8", outfit: "shirt", shirt: "#cfe0f8", hair: "short", hairColor: "#2a1a10", shoe: INK };
const doc: Look = { skin: "#fbe6d4", body: "#f4f6fa", outfit: "blazer", shirt: "#bcd4f0", tie: "#2f6bff", hair: "grey", hairColor: "#9a9aa8", glasses: true, shoe: INK };
const gpa: Look = { skin: "#f3ddc6", body: "#6a4a32", outfit: "suit", tie: "#3a2416", shirt: "#f4efe6", hair: "grey", shoe: INK };
const son: Look = { skin: "#fbe6d4", body: "#e07a20", outfit: "shirt", shirt: "#fff6e0", hair: "short", hairColor: "#3a2416", shoe: INK };
const BED: V3 = [0, 0, -1.9];
const tag = (k: number, p: V3, text: string, bg: string, fg = "#ffffff", w = 2.4, size = 64) => k > 0 ? <group scale={k} position={p}><Sign p={[0, 0, 0]} s={[w, 0.62]} text={text} bg={bg} fg={fg} size={size} frame={INK} face /></group> : null;

/* the Venice bedroom shared by S1 / S6 / S10 / S12 */
const Bedroom: React.FC<{ t: number; lamp: number; day?: number; mark?: number }> = ({ t, lamp, day, mark = 0 }) => (<>
  <ambientLight intensity={0.85 + lamp * 0.35} /><directionalLight position={[-4, 7, 3]} intensity={0.9} color="#9ab8ff" /><directionalLight position={[3, 5, 4]} intensity={0.5 * lamp} color="#ffd8a0" />
  <Floor kind="plank" a="#5a3a2a" b="#523424" unit={1.0} />
  <WallDoor z={-3.6} W={22} kind="wood" a="#3a4a7a" b="#364574" base="#2a1a10" />
  <VeniceWindow p={[-2.7, 3.5, -3.5]} s={[2.4, 2.6]} t={t} />
  <Glow p={[-2.7, 3.5, -3.2]} r={2.2} color="rgba(150,180,255,1)" o={0.25} />
  <Bed p={BED} sheet="#e8eef8" />
  <Nightstand p={[1.65, 0, -3.0]} /><TableLamp p={[1.65, 1.0, -3.0]} on={lamp} />
  <PillBottle p={[1.85, 1.0, -2.8]} s={0.7} /><Box p={[1.4, 1.02, -2.8]} s={[0.4, 0.04, 0.3]} color="#ffffff" line={1} />
  {day !== undefined ? <Calendar p={[2.2, 3.4, -3.5]} month="NO SLEEP" day={String(day)} s={1.15} mark="DAYS" markK={mark} /> : <Frame p={[2.2, 3.4, -3.5]} s={[1.2, 1.4]} art={1} />}
  <Clock p={[2.2, 5.2, -3.5]} r={0.42} t={t} />
  <Shelf p={[-5.4, 0, -3.1]} w={2.0} rows={4} seed={5} wood="#4a2a1a" /><Plant p={[4.4, 0, -3.0]} />
  <Rug p={[0, 0.02, 0.4]} s={[4.4, 2.4]} a="#7a2a3a" b="#722636" />
  <Box p={[0.9, 0.07, 0.3]} s={[0.36, 0.14, 0.6]} color="#3a5aa8" line={2} /><Box p={[1.4, 0.07, 0.35]} s={[0.36, 0.14, 0.6]} color="#3a5aa8" line={2} />
  <Dust t={t} area={[6, 4, 4]} color="rgba(190,210,255,.8)" />
</>);

/* =================== S1 0 – 4.2  a man in a Venice bed, eyes wide open, weeks without sleep =================== */
const K1: Key[] = [
  { t: 0, pos: [-1.6, 3.6, 2.6], look: [-2.5, 3.3, -3.5], fov: 50 },
  { t: 1.6, pos: [0.4, 3.8, 3.0], look: [0, 2.1, -1.2], fov: 50 },
  { t: 4.4, pos: [1.3, 3.3, 2.4], look: [1.1, 2.7, -2.0], fov: 50 },
];
const S1 = ({ t, f }: Ctx) => {
  const day = Math.round(lerp(1, 21, seg(t, 2.85, 3.75, Easing.in(Easing.quad))));
  return (<>
    <Cam t={t} keys={K1} fovKick={[1.71]} />
    <Bedroom t={t} lamp={1} day={day} mark={seg(t, 3.62, 4.0)} />
    <LyingMan p={BED} look={man} f={f} pose={{ mood: t > 1.71 && t < 3.0 ? "shock" : "worry", lookX: Math.sin(t * 0.9) * 0.4 }} />
    {tag(pop(t, 0.88), [-2.7, 5.25, -3.2], "VENICE", "#1a2a6a", "#ffe14a", 2.2, 78)}
  </>);
};

/* =================== S2 4.2 – 9.0  not stressed; pills do nothing; trembling and sweat =================== */
const K2: Key[] = [
  { t: 4.0, pos: [1.8, 3.0, 4.6], look: [0.2, 2.2, -1.6], fov: 50 },
  { t: 6.4, pos: [0.8, 2.9, 3.0], look: [0.2, 2.1, -1.7], fov: 50 },
  { t: 9.2, pos: [0.4, 2.8, 2.1], look: [0.1, 2.4, -1.8], fov: 48 },
];
const S2 = ({ t, f }: Ctx) => {
  const h = 2.6, P: V3 = [0.2, 0, -1.75], up = seg(t, 5.24, 5.55, io), mouth = seg(t, 5.68, 5.95, io) * (1 - seg(t, 6.25, 6.6, io));
  const R: [number, number] = [lerp(0.3, 0.12, mouth), lerp(lerp(0.34, 0.5, up), 0.78, mouth)], nerv = seg(t, 7.0, 7.4) * 0.9;
  return (<>
    <Cam t={t} keys={K2} fovKick={[6.24]} />
    <ambientLight intensity={1.25} /><directionalLight position={[2, 7, 5]} intensity={1.0} color="#dff0ff" />
    <Floor kind="tile" a="#d8e4ee" b="#c8d6e4" unit={0.8} />
    <WallDoor z={-3.5} W={22} kind="plain" a="#7ab8c8" b="#72b0c0" base="#3a6a7a" />
    <Vanity p={[0, 0, -2.9]} />
    <Box p={[-2.6, 2.6, -3.4]} s={[1.2, 0.08, 0.1]} color="#c0c8d8" line={2} /><Box p={[-2.6, 2.1, -3.38]} s={[0.9, 1.0, 0.05]} color="#e0182d" line={2} />
    <Cabinet p={[3.0, 0, -2.9]} w={1.2} h={2.4} color="#e8eef8" />
    <Box p={[0, 0.02, -1.4]} s={[1.6, 0.03, 0.9]} color="#2f8c9a" line={2} />
    <Cyl p={[0.9, 1.25, -3.0]} rt={0.1} h={0.3} color="#ffe14a" line={2} /><Glow p={[-3.6, 0.6, -3.3]} r={0.8} color="rgba(255,200,120,1)" o={0.5} />
    <Clock p={[2.6, 5.0, -3.4]} r={0.4} t={t} />
    <Person p={P} h={h} look={man} f={f} pose={{ t: f % 96, mood: t < 6.24 ? "deadpan" : "worry", nerv, sweat: seg(t, 7.9, 8.4) * 0.9, armR: R, armRK: up, lookX: 0.2, hunch: nerv * 0.5 }} />
    {up > 0 ? <FaceGroup p={P}><PillBottle p={hand(h, R, 0, false, 0.12)} s={0.55} />{mouth > 0.2 && mouth < 0.95 ? <Pill p={[R[0] * h, R[1] * h + 0.14, 0.14]} s={0.8} /> : null}</FaceGroup> : null}
    {tag(pop(t, 4.5) * (t < 5.2 ? 1 : 0), [0.0, 4.0, -3.2], "NOT STRESSED", "#2fd46a", "#0a1a10", 2.6, 58)}
    {tag(pop(t, 6.24), [0.0, 4.0, -3.2], "NOTHING", "#e0182d", "#ffffff", 2.2, 70)}
    {false ? Array.from({ length: 4 }, (_, i) => { const k = ((t - 8.0) * 0.9 + i * 0.25) % 1; return <Ball key={i} p={[P[0] + (i % 2 ? 0.55 : -0.55), lerp(2.3, 1.2, k), P[2] + 0.1]} r={0.06} color="#9ad8ff" ink={0.02} />; }) : null}
  </>);
};

/* =================== S3 9.0 – 15.15  Bologna sleep clinic, 1980s: Dr Elio Lugaresi studies the family =================== */
const K3: Key[] = [
  { t: 8.8, pos: [0, 4.2, 6.8], look: [0, 2.6, -2], fov: 54 },
  { t: 11.4, pos: [0.4, 2.8, 4.2], look: [0, 1.6, -0.6], fov: 50 },
  { t: 13.2, pos: [0.2, 2.6, 3.6], look: [0, 1.4, -0.6], fov: 50 },
  { t: 15.3, pos: [0, 3.4, 4.0], look: [0.1, 3.5, -3.2], fov: 54 },
];
const S3 = ({ t, f }: Ctx) => {
  const chill = seg(t, 14.6, 15.0, io), tree = seg(t, 13.32, 14.5, Easing.linear), folder = pop(t, 12.76);
  return (<>
    <Cam t={t} keys={K3} fovKick={[11.77]} />
    <ambientLight intensity={1.4 - chill * 0.3} /><directionalLight position={[3, 8, 5]} intensity={1.2} color={chill > 0.5 ? "#b8d0ff" : "#fff0d8"} />
    <Floor kind="tile" a="#e8e0d0" b="#ddd4c2" unit={1.0} />
    <WallDoor z={-3.6} W={22} kind="plain" a="#f0e2c4" b="#eadcbc" base="#7a4a2a" />
    <BolognaWindow p={[3.2, 3.6, -3.5]} s={[2.2, 2.4]} />
    <FamilyTree p={[0.2, 4.05, -3.5]} s={[2.6, 2.3]} k={tree} hk={[]} />
    <EegCart p={[-3.0, 0, -2.6]} t={t} />
    <Shelf p={[-5.4, 0, -3.1]} w={2.0} rows={4} seed={7} /><Plant p={[5.2, 0, -3.0]} /><Frame p={[-2.6, 4.4, -3.5]} s={[1.0, 0.8]} art={3} />
    <Desk p={[0, 0, -0.9]} w={3.0} d={1.2} top="#8a5a32" leg="#5a3418" />
    <Person p={[-0.3, 0, -2.3]} h={2.6} look={doc} f={f} pose={{ mood: t < 14.6 ? (t < 12.76 ? "smile" : "deadpan") : "worry", lookX: t > 13.3 ? -0.3 : 0.2, arms: t > 12.76 && t < 13.4 ? "hold" : "chest", armK: 0.5, armR: [0.42, 0.72], armRK: seg(t, 13.4, 13.7) * (1 - seg(t, 14.4, 14.7)) }} />
    {folder > 0 ? <group position={[0.4, 1.11, -0.9]} scale={folder}><Box p={[0, 0.03, 0]} s={[0.9, 0.06, 0.65]} color="#e8c070" line={2} /><Sign p={[0, 0.07, 0]} s={[0.7, 0.4]} text="FAMILY" bg="#e8c070" fg="#5a3418" size={40} rot={[-Math.PI / 2, 0, 0]} /></group> : null}
    <Box p={[-0.9, 1.25, -1.0]} s={[0.5, 0.3, 0.4]} color="#2b3350" line={2} /><Cyl p={[1.1, 1.25, -1.1]} rt={0.12} h={0.3} color="#ffffff" line={2} />
    {pop(t, 11.77) > 0 ? <group scale={pop(t, 11.77)} position={[0, 0.65, -0.27]}><Sign p={[0, 0, 0]} s={[2.6, 0.42]} text="DR. ELIO LUGARESI" bg="#1a1a22" fg="#ffd24a" size={48} frame="#c8a040" /></group> : null}
    {tag(pop(t, 9.19), [-2.4, 5.4, -2.6], "1980s", "#7c4dff", "#ffe14a", 1.8, 80)}
    {tag(pop(t, 10.99), [3.2, 2.0, -3.2], "BOLOGNA", "#c8643a", "#ffffff", 2.0, 64)}
    {tag(pop(t, 10.19) * (t < 11.6 ? 1 : 0), [-0.3, 3.3, -1.9], "SLEEP DOCTOR", "#2f6bff", "#ffffff", 2.4, 56)}
    {chill > 0 ? <Glow p={[0.2, 4.0, -3.2]} r={2.6} color="rgba(120,170,255,1)" o={0.3 * chill} /> : null}
  </>);
};

/* =================== S4 15.15 – 18.8  every few generations someone stops sleeping =================== */
const K4: Key[] = [
  { t: 15.0, pos: [0, 5.8, 3.6], look: [0, 5.0, -3.4], fov: 52 },
  { t: 17.0, pos: [0.2, 4.2, 3.8], look: [0, 3.6, -3.4], fov: 54 },
  { t: 19.0, pos: [0.6, 3.2, 4.6], look: [0.2, 2.8, -3.4], fov: 56 },
];
const S4 = ({ t, f }: Ctx) => {
  const hk = [seg(t, 15.68, 16.0), seg(t, 16.2, 16.5), seg(t, 16.78, 17.1), seg(t, 17.71, 18.0)], nz = pop(t, 16.78), nv = pop(t, 17.71);
  return (<>
    <Cam t={t} keys={K4} fovKick={[16.49]} />
    <ambientLight intensity={1.2} /><directionalLight position={[3, 8, 5]} intensity={1.1} color="#d8e4ff" />
    <Floor kind="tile" a="#e8e0d0" b="#ddd4c2" unit={1.0} />
    <WallDoor z={-3.6} W={22} kind="wood" a="#6a4a32" b="#62442e" base="#3a2416" />
    <FamilyTree p={[0, 3.6, -3.5]} s={[4.2, 4.6]} k={1} hk={hk} years />
    <Glow p={[0, 3.6, -3.2]} r={3.2} color="rgba(255,240,200,1)" o={0.18} />
    <Person p={[-3.1, 0, -2.2]} h={2.6} look={doc} f={f} pose={{ mood: "worry", lookX: 0.6, armR: [0.45, 0.78], armRK: 0.9 }} />
    <Plant p={[3.6, 0, -3.0]} /><Cabinet p={[4.6, 0, -3.0]} w={1.0} h={2.0} color="#8a6a4a" />
    {nz > 0 ? <group scale={nz} position={[2.9, 4.2, -2.8]}><Zzz p={[0, 0, 0]} s={0.9} />{[0.6, -0.6].map((a) => <Box key={a} p={[0, 0, 0.1]} s={[1.3, 0.12, 0.05]} rot={[0, 0, a]} color="#e0182d" line={0} />)}</group> : null}
    {tag(nv, [2.6, 2.2, -2.6], "NEVER AGAIN", "#e0182d", "#ffffff", 2.4, 60)}
  </>);
};

/* =================== S5 18.8 – 21.25  the records reach back to the 1700s =================== */
const K5: Key[] = [
  { t: 18.6, pos: [0, 5.4, 1.8], look: [0, 1.1, -0.7], fov: 52 },
  { t: 20.1, pos: [0.2, 4.6, 2.0], look: [-0.3, 1.2, -0.7], fov: 46 },
  { t: 21.4, pos: [0.4, 4.4, 3.0], look: [0, 2.0, -1.0], fov: 52 },
];
const S5 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K5} fovKick={[20.12]} />
  <ambientLight intensity={1.0} /><directionalLight position={[2, 8, 4]} intensity={0.9} color="#ffd8a0" />
  <Floor kind="plank" a="#4a3020" b="#422a1c" unit={1.0} />
  <WallDoor z={-3.6} W={22} kind="brick" a="#6a3a2a" b="#623626" base="#2a1a10" />
  <Shelf p={[-2.6, 0, -3.1]} w={2.6} rows={5} seed={2} wood="#4a2a1a" /><Shelf p={[2.6, 0, -3.1]} w={2.6} rows={5} seed={8} wood="#4a2a1a" />
  <Desk p={[0, 0, -0.7]} w={2.6} d={1.6} top="#6a3a1e" leg="#4a2414" />
  <Ledger p={[-0.1, 1.1, -0.7]} flip={seg(t, 18.98, 19.7, io)} year="1742" k={seg(t, 20.0, 20.1)} />
  <Cyl p={[1.0, 1.25, -1.1]} rt={0.07} h={0.3} color="#f4efe6" line={2} /><Ball p={[1.0, 1.47, -1.1]} r={0.06} color="#ffc23a" s={[1, 1.6, 1]} ink={0} /><Glow p={[1.0, 1.5, -1.0]} r={1.4} color="rgba(255,190,90,1)" o={0.5 + Math.sin(t * 9) * 0.05} />
  <Person p={[0.4, 0, -2.25]} h={2.6} look={doc} f={f} pose={{ mood: t > 20.12 ? "shock" : "deadpan", lookX: -0.3, arms: "hold", armK: 0.4 }} />
  {tag(pop(t, 20.12), [-0.2, 3.3, -1.3], "1700s", "#7a1a10", "#ffe8b0", 2.0, 90)}
  <Dust t={t} area={[5, 4, 3]} color="rgba(255,220,170,.9)" />
</>);

/* =================== S6 21.25 – 22.45  when the man dies: the bed is empty, the lamp goes out =================== */
const K6: Key[] = [
  { t: 21.1, pos: [0.4, 3.6, 3.0], look: [0, 1.8, -1.6], fov: 50 },
  { t: 22.6, pos: [0.4, 4.2, 4.4], look: [0, 1.9, -1.8], fov: 52 },
];
const S6 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K6} />
  <Bedroom t={t} lamp={1 - seg(t, 21.85, 22.0)} />
  <LyingMan p={BED} look={man} f={f} pose={{}} empty />
</>);

/* =================== S7 22.45 – 25.3  the autopsy shows the same damage every time =================== */
const K7: Key[] = [
  { t: 22.3, pos: [1.4, 3.0, 5.0], look: [0, 3.0, -3], fov: 54 },
  { t: 25.4, pos: [0, 3.3, 3.2], look: [0, 3.3, -3.4], fov: 52 },
];
const S7 = ({ t, f }: Ctx) => {
  const on = seg(t, 22.6, 22.9), marks = [seg(t, 23.66, 23.95), seg(t, 24.04, 24.33), seg(t, 24.49, 24.78)];
  return (<>
    <Cam t={t} keys={K7} fovKick={[24.49]} />
    <ambientLight intensity={1.05} /><directionalLight position={[2, 8, 6]} intensity={1.0} color="#d8e8ff" />
    <Floor kind="tile" a="#3a4250" b="#353c4a" unit={1.0} />
    <WallDoor z={-3.6} W={22} kind="plain" a="#2a3040" b="#283040" base="#1a1e28" />
    <ScanBox p={[0, 3.4, -3.5]} s={[4.2, 2.0]} on={on} marks={marks} />
    {on > 0 ? <Glow p={[0, 3.4, -3.2]} r={3.2} color="rgba(200,230,255,1)" o={0.3 * on} /> : null}
    <Desk p={[3.2, 0, -2.6]} w={2.0} d={1.0} top="#e8eef8" leg="#8a96b8" />
    <Cyl p={[3.0, 1.45, -2.6]} rt={0.1} h={0.7} color="#2b3350" line={2} /><Box p={[3.0, 1.15, -2.5]} s={[0.5, 0.1, 0.4]} color="#2b3350" line={2} /><Cyl p={[3.6, 1.3, -2.5]} rt={0.08} rb={0.18} h={0.4} color="#9ad8ff" line={2} />
    <Cabinet p={[-4.2, 0, -3.0]} w={1.4} h={2.6} color="#8a96b8" />
    <Person p={[-2.5, 0, -1.6]} h={2.6} look={doc} f={f} pose={{ mood: t > 24.04 ? "worry" : "deadpan", lookX: 0.6, armR: [0.45, 0.72], armRK: seg(t, 23.5, 23.8) }} />
    {tag(pop(t, 22.6) * (t < 24.0 ? 1 : 0), [0, 5.0, -3.2], "AUTOPSY", "#1a1a22", "#ffffff", 2.4, 70)}
    {tag(pop(t, 24.04) * (t < 24.45 ? 1 : 0), [0, 5.0, -3.2], "SAME DAMAGE", "#e0182d", "#ffffff", 2.4, 54)}
    {tag(pop(t, 24.49), [0, 5.0, -3.2], "EVERY TIME", "#ffe14a", "#1a1a22", 2.2, 54)}
  </>);
};

/* =================== S8 25.3 – 30.7  the thalamus, the brain's sleep switch, eaten away by prions =================== */
const K8: Key[] = [
  { t: 25.1, pos: [0.6, 3.2, 7.2], look: [0.6, 2.9, -1.2], fov: 52 },
  { t: 27.6, pos: [0.6, 3.0, 5.0], look: [0.6, 2.7, -0.6], fov: 50 },
  { t: 30.9, pos: [1.6, 3.2, 6.0], look: [0.4, 2.9, -1.0], fov: 52 },
];
const S8 = ({ t, f }: Ctx) => {
  const thal = seg(t, 25.44, 25.8), eat = seg(t, 27.65, 29.3, Easing.linear), sw = seg(t, 26.83, 27.1) * (1 - seg(t, 27.7, 28.0)), pr = seg(t, 28.34, 28.8);
  return (<>
    <Cam t={t} keys={K8} fovKick={[25.44, 29.85]} />
    <ambientLight intensity={1.1} /><directionalLight position={[2, 8, 6]} intensity={1.1} color="#e8dcff" />
    <Floor kind="marble" a="#2a2e4a" b="#262a44" unit={1.4} />
    <WallDoor z={-3.6} W={22} kind="plain" a="#1e2240" b="#1c203c" />
    <SpotCone p={[0.6, 7, -1.2]} h={7} r={2.2} color="#ffe8f0" o={0.14} />
    <BrainModel p={[0.6, 0, -1.2]} t={t} thal={thal} eat={eat} />
    {pr > 0 ? Array.from({ length: 9 }, (_, i) => { const a = i * 0.7 + t * 1.4, r = lerp(1.9, 0.75, seg(t, 28.4 + i * 0.05, 29.4, io)); return <Prion key={i} p={[0.6 + Math.cos(a) * r, 2.6 + Math.sin(a * 1.3) * 0.5, -0.1 + Math.sin(a) * 0.4]} s={pr} t={t + i} />; }) : null}
    <Person p={[-2.2, 0, -0.5]} h={2.6} look={doc} f={f} pose={{ mood: t > 27.65 ? "worry" : "deadpan", lookX: 0.6, armR: [0.42, 0.62], armRK: seg(t, 25.4, 25.7) * (1 - seg(t, 28.0, 28.3)) }} />
    <Shelf p={[-5.0, 0, -3.1]} w={2.0} rows={4} seed={3} /><Frame p={[4.0, 4.0, -3.5]} s={[1.6, 1.2]} art={2} /><Plant p={[4.6, 0, -3.0]} />
    {tag(pop(t, 25.44) * (t < 28.3 ? 1 : 0), [0.6, 4.55, -0.8], "THALAMUS", "#ffd24a", "#1a1a22", 2.4, 66)}
    {sw > 0 ? <group scale={sw} position={[2.6, 3.4, -0.6]}><Box p={[0, 0, 0]} s={[0.7, 1.0, 0.1]} color="#ffffff" line={3} /><Box p={[0, 0.15, 0.08]} s={[0.22, 0.4, 0.1]} color="#2fd46a" line={2} /><Sign p={[0, -0.8, 0]} s={[1.9, 0.5]} text="SLEEP SWITCH" bg="#1a1a22" fg="#ffffff" size={46} frame={INK} face /></group> : null}
    {tag(pop(t, 28.34) * (t < 29.8 ? 1 : 0), [0.6, 4.55, -0.8], "MISFOLDED", "#a05ae8", "#ffffff", 2.4, 60)}
    {tag(pop(t, 29.85), [0.6, 4.55, -0.8], "PRIONS", "#7c3ad8", "#ffffff", 2.0, 78)}
  </>);
};

/* =================== S9 30.7 – 34.15  one faulty gene, passed down through the family =================== */
const K9: Key[] = [
  { t: 30.5, pos: [-1.0, 3.4, 5.4], look: [-1.4, 2.4, -1.6], fov: 52 },
  { t: 32.2, pos: [0.2, 3.2, 6.0], look: [0.6, 2.2, -1.0], fov: 54 },
  { t: 34.3, pos: [1.6, 3.0, 5.4], look: [1.8, 1.9, -0.6], fov: 52 },
];
const FAM: [V3, number, Look][] = [[[0.2, 0, -0.9], 2.6, gpa], [[1.8, 0, -0.7], 2.5, man], [[3.3, 0, -0.5], 2.0, son]];
const S9 = ({ t, f }: Ctx) => {
  const badK = seg(t, 31.2, 31.5), hops = [31.64, 32.09, 32.46, 33.02], src: V3 = [-2.4, 2.75, -2.0];
  const pts: V3[] = [src, ...FAM.map(([p, h]) => [p[0], h * 0.42, p[2] + 0.2] as V3)];
  let orb: V3 | null = null;
  for (let i = 0; i < 3; i++) { const k = seg(t, hops[i] + 0.0, hops[i + 1] - 0.05, io); if (t >= hops[i] && t < hops[i + 1]) { const a = pts[i], b = pts[i + 1]; orb = [lerp(a[0], b[0], k), lerp(a[1], b[1], k) + Math.sin(k * Math.PI) * 1.0, lerp(a[2], b[2], k)]; } }
  if (t >= hops[3]) orb = pts[3];
  return (<>
    <Cam t={t} keys={K9} fovKick={[31.64]} />
    <ambientLight intensity={1.15} /><directionalLight position={[3, 8, 5]} intensity={1.1} color="#ffe8d8" />
    <Floor kind="plank" a="#4a3a5a" b="#443654" unit={1.0} />
    <WallDoor z={-3.6} W={22} kind="wood" a="#3a2a4a" b="#362846" base="#1a1024" />
    <Helix p={[-2.4, 0.4, -2.0]} t={t} h={4.2} bad={7} badK={badK} />
    {FAM.map(([p, h, lk], i) => <Person key={i} p={p} h={h} look={lk} f={f} pose={{ mood: t > hops[i + 1] + 0.1 ? "worry" : "smile", lookX: -0.4 }} />)}
    {FAM.map(([p, h], i) => t > hops[i + 1] + 0.05 ? <Glow key={i} p={[p[0], h * 0.42, p[2] + 0.25]} r={0.7} color="rgba(255,40,60,1)" o={0.45} /> : null)}
    {orb ? <><Ball p={orb} r={0.16} color="#e0182d" ink={0.03} /><Glow p={orb} r={0.8} color="rgba(255,40,60,1)" o={0.6} /></> : null}
    <Frame p={[1.0, 4.6, -3.5]} s={[1.2, 0.9]} art={1} /><Frame p={[2.8, 4.6, -3.5]} s={[1.0, 0.9]} art={2} /><Plant p={[5.0, 0, -3.0]} />
    {tag(pop(t, 31.64), [-2.4, 5.3, -1.6], "1 FAULTY GENE", "#e0182d", "#ffffff", 2.8, 60)}
    {tag(pop(t, 33.5), [2.0, 3.9, -0.6], "CAUSED IT", "#1a1a22", "#ff5a6a", 2.2, 60)}
  </>);
};

/* =================== S10 34.15 – 38.85  not exhaustion: his brain lost the ability to power down =================== */
const K10: Key[] = [
  { t: 34.0, pos: [1.6, 4.8, 3.4], look: [0, 1.8, -1.4], fov: 50 },
  { t: 36.0, pos: [1.2, 4.2, 3.0], look: [0.3, 2.5, -1.4], fov: 52 },
  { t: 39.0, pos: [0.8, 3.8, 2.4], look: [0.4, 2.7, -1.4], fov: 50 },
];
const S10 = ({ t, f }: Ctx) => {
  const ex = pop(t, 35.02), xk = seg(t, 35.4, 35.65), bub = pop(t, 35.87), press = seg(t, 37.97, 38.2), fail = t > 38.33 ? 1 : 0;
  return (<>
    <Cam t={t} keys={K10} fovKick={[38.33]} />
    <Bedroom t={t} lamp={1} />
    <LyingMan p={BED} look={man} f={f} pose={{ mood: fail ? "shock" : "worry", nerv: 0.45, lookX: 0.3 }} />
    {ex > 0 && t < 35.85 ? <group scale={ex} position={[0.0, 3.9, -1.0]}><Sign p={[0, 0, 0]} s={[2.6, 0.6]} text="EXHAUSTION" bg="#ffffff" fg="#1a1a22" size={60} frame={INK} face />{xk > 0 ? [0.25, -0.25].map((a) => <Box key={a} p={[0, 0, 0.15]} s={[2.8 * xk, 0.12, 0.05]} rot={[0, 0, a]} color="#e0182d" line={0} />) : null}</group> : null}
    {bub > 0 ? <group scale={bub} position={[1.1, 3.3, -1.0]}><PowerBubble p={[0, 0, 0]} s={0.7} press={press} fail={fail} t={t} /></group> : null}
    {tag(pop(t, 38.33), [0.4, 4.5, -1.6], "WON'T SWITCH OFF", "#e0182d", "#ffffff", 2.9, 50)}
  </>);
};

/* =================== S11 38.85 – 41.6  doctors named it: FATAL FAMILIAL INSOMNIA =================== */
const K11: Key[] = [
  { t: 38.7, pos: [0, 1.8, 6.4], look: [0, 3.6, -1], fov: 56 },
  { t: 41.8, pos: [0, 2.4, 7.4], look: [0, 3.9, -1], fov: 56 },
];
const S11 = ({ t, f }: Ctx) => {
  const W3: [string, number, string][] = [["FATAL", 39.77, "#e0182d"], ["FAMILIAL", 40.17, "#7c3ad8"], ["INSOMNIA", 40.78, "#1b5fae"]];
  return (<>
    <Cam t={t} keys={K11} impacts={[[40.9, 0.02]]} />
    <ambientLight intensity={0.9} /><directionalLight position={[2, 9, 5]} intensity={1.1} color="#e0e8ff" />
    <Box p={[0, -0.05, 0]} s={[30, 0.1, 20]} color="#1a1430" line={0} />
    <Box p={[0, 5, -3.6]} s={[30, 10, 0.2]} color="#100a20" line={0} />
    <Curtain p={[-4.4, 3.5, -3.4]} s={[3, 7]} color="#2a2a6a" /><Curtain p={[4.4, 3.5, -3.4]} s={[3, 7]} color="#2a2a6a" />
    <SpotCone p={[0, 7.5, -1]} h={7.5} r={2.8} color="#dfe8ff" o={0.18} />
    {W3.map(([w, a, c], i) => { const d = seg(t, a, a + 0.4, Easing.bounce); return d > 0 ? <group key={w} position={[0, lerp(9, 5.6 - i * 1.0, d), -1.6]}><Sign p={[0, 0, 0]} s={[3.8, 0.85]} text={w} bg={c} fg="#ffffff" size={96} frame={INK} /></group> : null; })}
    <Person p={[-1.2, 0, 0.9]} h={2.5} look={doc} f={f} pose={{ mood: "deadpan", lookX: 0.5, armR: [0.42, 0.75], armRK: seg(t, 39.4, 39.7) }} />
  </>);
};

/* =================== S12 41.6 – end  the one thing the body needs most, it can no longer do =================== */
const K12: Key[] = [
  { t: 41.4, pos: [-0.8, 4.0, 4.0], look: [-0.6, 2.4, -1.6], fov: 52 },
  { t: 44.0, pos: [-0.2, 3.3, 3.0], look: [-0.2, 2.3, -1.4], fov: 48 },
  { t: 46.3, pos: [0.1, 2.8, 2.0], look: [0, 2.2, -1.2], fov: 44 },
];
const S12 = ({ t, f }: Ctx) => {
  const go = seg(t, 41.71, 43.9, io), bounce = seg(t, 44.13, 45.4, Easing.out(Easing.quad)), o = (1 - seg(t, 44.9, 45.8)) * seg(t, 41.6, 41.9);
  const near: V3 = [-0.4, 2.7, -0.6], from: V3 = [-2.7, 3.6, -3.1];
  const z: V3 = t < 44.13 ? [lerp(from[0], near[0], go), lerp(from[1], near[1], go) + Math.sin(go * 6) * 0.12, lerp(from[2], near[2], go)] : [lerp(near[0], -1.6, bounce), near[1] + Math.sin(bounce * Math.PI) * 0.6 + bounce * 0.4, lerp(near[2], -2.6, bounce)];
  return (<>
    <Cam t={t} keys={K12} />
    <Bedroom t={t} lamp={0} />
    <Glow p={[-1.0, 2.6, -2.6]} r={2.6} color="rgba(140,170,255,1)" o={0.25} />
    <LyingMan p={BED} look={man} f={f} pose={{ mood: "worry", lookX: t < 44.13 ? -0.5 : 0, nerv: 0.3 }} />
    <Zzz p={z} s={0.8} o={o} />
    {t > 44.13 && t < 44.6 ? <Glow p={near} r={0.9} color="rgba(255,80,80,1)" o={0.6 * (1 - seg(t, 44.13, 44.6))} /> : null}
  </>);
};

export const FI_FRAMES = 1386;
const CUTS = [0, 4.2, 9.0, 15.15, 18.8, 21.25, 22.45, 25.3, 30.7, 34.15, 38.85, 41.6, FI_FRAMES / 30];
const TINT = ["rgba(60,90,200,.08)", "rgba(80,180,200,.05)", "rgba(255,190,90,.05)", "rgba(80,120,220,.06)", "rgba(255,160,60,.07)", "rgba(40,60,140,.12)", "rgba(120,170,255,.07)", "rgba(160,80,220,.06)", "rgba(200,40,80,.05)", "rgba(60,90,200,.08)", "rgba(40,40,120,.08)", "rgba(40,60,160,.12)"];
export const FatalInsomnia: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12];
  const tr = ["ghost", "ghost", "zoom", "whip", "flash", "ghost", "flash", "zoom", "whip", "ghost", "flash", "ghost"] as const;
  const bg = ["#3a4a7a", "#7ab8c8", "#f0e2c4", "#6a4a32", "#6a3a2a", "#3a4a7a", "#2a3040", "#1e2240", "#3a2a4a", "#3a4a7a", "#100a20", "#3a4a7a"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
