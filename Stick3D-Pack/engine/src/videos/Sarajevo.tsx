// "Sarajevo 1914: the wrong turn" — 9:16 720x1280 30fps, 14 scenes, timed on Arghya's voiceover (words.json). Violence kept non-graphic:
// the bomb blast is a flash + smoke with nobody hurt on screen; the two shots are two muzzle flashes; death is shown as an empty back seat.
// S1 bomb bounces off the open car, explodes behind.  S2 Sarajevo, June 28 1914.  S3 town hall: furious Franz Ferdinand changes the plan (map).
// S4 nobody tells the driver.  S5 high view: the car turns onto the old route, "WRONG WAY!".  S6 brakes, stops dead, reverses.
// S7 five feet away: 19-year-old Gavrilo Princip.  S8 flashback: he had given up, standing outside a deli.  S9 the car stops in front of him; two shots.
// S10 empty back seat, plumed hat, bouquet.  S11 one month later: Austria-Hungary stamps WAR on Serbia.  S12 alliances fall like dominoes.
// S13 within weeks the world is at war, millions.  S14 the driver, and the memo he never got.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Desk, Sign, Calendar, Grade, seg, lerp, V3, clamp } from "../style/kit";
import { Floor, WallDoor, Glow, Plant, Shelf, Frame, Dust, Cabinet } from "../style/props";
import { Cam, Key, FaceGroup, hand, Building, StreetLamp, Domino, Globe, SpotCone, Curtain, Bin, Bench } from "../style/extra";
import { OpenCar, carPt, SEAT, Bomb, Puff, RouteMap, Deli, Pistol, PlumeHat, Memo, Railing, Water } from "../style/sarajevo";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin), pop = (t: number, a: number) => seg(t, a, a + 0.3, Easing.out(Easing.back(2.2)));
const franz: Look = { skin: "#f6dcc4", body: "#8aa6c8", outfit: "suit", tie: "#c8a040", shirt: "#e8eef8", hair: "short", hairColor: "#4a3a2a", hat: "#2f8a3a", shoe: INK };
const sophie: Look = { skin: "#fbe6d4", body: "#f4f2ec", outfit: "blazer", shirt: "#ffffff", hair: "bob", hairColor: "#3a2416", hat: "#f4f2ec", shoe: INK };
const driver: Look = { skin: "#f3ddc6", body: "#2b2b3a", outfit: "suit", tie: "#1a1a22", shirt: "#e8e8f0", hair: "short", hairColor: "#2a1a10", hat: "#2b2b3a", shoe: INK };
const gov: Look = { skin: "#f3ddc6", body: "#5a6a4a", outfit: "suit", tie: "#3a4a2a", shirt: "#e8e8d8", hair: "grey", hat: "#3a4a2a", shoe: INK };
const princip: Look = { skin: "#f3ddc6", body: "#3a3a46", outfit: "suit", tie: "#1a1a22", shirt: "#f4f4f4", hair: "swept", hairColor: "#1a1410", shoe: INK };
const crowd: Look[] = [
  { skin: "#f3ddc6", body: "#7a4a2a", outfit: "suit", shirt: "#f4efe6", hair: "short", hat: "#3a2416", shoe: INK },
  { skin: "#fbe6d4", body: "#c8202e", outfit: "blazer", shirt: "#fff", hair: "bob", hairColor: "#2a1a10", shoe: INK },
  { skin: "#e8c8a8", body: "#3a5aa8", outfit: "shirt", shirt: "#cfe0f8", hair: "short", hat: "#c8202e", shoe: INK },
  { skin: "#f3ddc6", body: "#4a4a4a", outfit: "suit", shirt: "#f4efe6", hair: "grey", shoe: INK },
];
const official: Look = { skin: "#f6dcc4", body: "#f4f2ec", outfit: "suit", tie: "#c8202e", shirt: "#e8e8f0", hair: "grey", glasses: true, shoe: INK };
const tag = (k: number, p: V3, text: string, bg: string, fg = "#ffffff", w = 2.4, size = 64) => k > 0 ? <group scale={k} position={p}><Sign p={[0, 0, 0]} s={[w, 0.62]} text={text} bg={bg} fg={fg} size={size} frame={INK} face /></group> : null;

/* ---------- the car's path on Appleton Quay: straight along +x, then the wrong turn into the side street ---------- */
const R = 2.0, C0: V3 = [1.8, 0, -R];
const turnA = (t: number) => t < 15.39 ? 0 : t < 19.17 ? 1.15 * seg(t, 15.39, 19.17, Easing.out(Easing.quad)) : t < 21.48 ? 1.15 : 1.15 - 0.15 * seg(t, 21.48, 23.0, io);
const carAt = (t: number): { p: V3; yaw: number; v: number } => {
  if (t < 14.0) return { p: [-4 + 1.2 * t, 0, 0], yaw: 0, v: 1 };
  if (t < 15.39) return { p: [lerp(-8, 1.8, seg(t, 14.0, 15.39, Easing.linear)), 0, 0], yaw: 0, v: 1 };
  const a = turnA(t); return { p: [C0[0] + R * Math.sin(a), 0, C0[2] + R * Math.cos(a)], yaw: a, v: 1 };
};
/* the car with its four riders (seated: legs hidden by the body panel, outside the solid hood/boot) */
const Riders: React.FC<{ p: V3; yaw: number; f: number; m?: Partial<Record<"drv" | "gov" | "franz" | "sophie", object>>; noFranz?: boolean; spin?: number }> = ({ p, yaw, f, m = {}, noFranz, spin = 0 }) => (<>
  <OpenCar p={p} yaw={yaw} spin={spin} />
  <Person p={carPt(p, yaw, SEAT.drv)} h={1.8} look={driver} f={f} shadow={false} pose={{ mood: "deadpan", lookX: 0.4, ...m.drv }} />
  <Person p={carPt(p, yaw, SEAT.gov)} h={1.8} look={gov} f={f} shadow={false} pose={{ mood: "smile", ...m.gov }} />
  {noFranz ? null : <><Person p={carPt(p, yaw, SEAT.back)} h={1.85} look={franz} f={f} shadow={false} pose={{ mood: "deadpan", ...m.franz }} />
  <Person p={carPt(p, yaw, SEAT.back2)} h={1.7} look={sophie} f={f} shadow={false} pose={{ mood: "smile", ...m.sophie }} /></>}
</>);

/* Appleton Quay set: road, river + railing in front, buildings behind, side street at x 1.6..5, deli on its corner */
const Quay: React.FC<{ t: number; deli?: boolean; sepia?: boolean }> = ({ t, deli = true, sepia }) => (<>
  <ambientLight intensity={1.25} /><directionalLight position={[-5, 9, 6]} intensity={1.15} color={sepia ? "#ffd8a0" : "#fff2d8"} /><directionalLight position={[5, 4, 2]} intensity={0.4} color="#9ab8ff" />
  <Box p={[0, -0.05, -4]} s={[44, 0.1, 18]} color="#b8a888" line={0} />
  <Box p={[0, 0.005, 0]} s={[44, 0.02, 3.8]} color="#6a6a72" line={0} />
  <Box p={[3.3, 0.006, -5]} s={[3.4, 0.02, 9]} color="#6a6a72" line={0} />
  {Array.from({ length: 12 }, (_, i) => <Box key={i} p={[-20 + i * 3.6, 0.02, 0]} s={[1.4, 0.01, 0.1]} color="#e8e0c8" line={0} />)}
  <Box p={[0, 0.06, -1.95]} s={[44, 0.12, 0.12]} color="#8a8a90" line={1} />
  <Railing z={2.6} x0={-20} x1={20} /><Water z={2.8} t={t} />
  <Building p={[-12.5, 0, -7.5]} s={[4.6, 7, 3]} color="#e8c890" seed={2} lit={0.15} trim="#8a4a2a" />
  <Building p={[-7.6, 0, -7.5]} s={[4.8, 8.5, 3]} color="#f0e0c0" seed={4} lit={0.15} trim="#6a3a2a" />
  <Building p={[-2.6, 0, -7.5]} s={[4.8, 7.4, 3]} color="#d8a878" seed={6} lit={0.15} trim="#5a2a1a" />
  <Building p={[0.75, 0, -7.5]} s={[1.6, 6.2, 3]} color="#e8d8b8" seed={7} lit={0.15} trim="#5a2a1a" />
  <Building p={[12.6, 0, -7.0]} s={[4.6, 8, 3]} color="#e0b890" seed={9} lit={0.15} trim="#6a3a2a" />
  {deli ? <Deli p={[7.6, 0, -4.4]} /> : null}
  <Cyl p={[-16, 4.5, -10]} rt={0.35} rb={0.5} h={9} color="#f4f2ec" line={3} /><Cyl p={[-16, 9.4, -10]} rt={0} rb={0.5} h={1.2} color="#2b6a5a" line={3} />
  <StreetLamp p={[-9, 0, -2.6]} on={0} /><StreetLamp p={[-3, 0, -2.6]} on={0} /><StreetLamp p={[9.8, 0, -2.6]} on={0} flip />
  <Bin p={[-5.6, 0, -2.8]} /><Bench p={[-13.6, 0, -3.3]} />
</>);

/* =================== S1 0 – 3.3  the bomb bounces off the car and explodes behind it =================== */
const K1: Key[] = [
  { t: 0, pos: [-5.0, 2.4, 9.6], look: [-4.8, 1.5, -0.8], fov: 56 },
  { t: 1.8, pos: [-4.6, 2.5, 9.2], look: [-4.2, 1.4, -0.6], fov: 56 },
  { t: 3.5, pos: [-3.8, 3.0, 9.8], look: [-3.4, 1.5, -0.8], fov: 58 },
];
const S1 = ({ t, f }: Ctx) => {
  const c = carAt(t), hitP: V3 = [-5.3, 1.6, 0], from: V3 = [-7.6, 2.4, -3.0], land: V3 = [-6.7, 0.16, 0.6], rest: V3 = [-7.1, 0.16, 0.7];
  let b: V3 | null = null;
  if (t < 0.46) { const k = seg(t, 0, 0.46, Easing.linear); b = [lerp(from[0], hitP[0], k), lerp(from[1], hitP[1], k) + Math.sin(k * Math.PI) * 1.2, lerp(from[2], hitP[2], k)]; }
  else if (t < 1.1) { const k = seg(t, 0.46, 1.1, Easing.linear); b = [lerp(hitP[0], land[0], k), lerp(hitP[1], land[1], k * k) + Math.sin(k * Math.PI) * 0.9, lerp(hitP[2], land[2], k)]; }
  else if (t < 2.1) { const k = seg(t, 1.1, 2.0, Easing.out(Easing.quad)); b = [lerp(land[0], rest[0], k), 0.16, lerp(land[2], rest[2], k)]; }
  const boom = seg(t, 2.1, 3.4, Easing.linear), scared = t > 2.12;
  return (<>
    <Cam t={t} keys={K1} impacts={[[2.1, 0.05]]} />
    <Quay t={t} />
    {crowd.map((lk, i) => <Person key={i} p={[-10.4 + i * 1.3, 0, -3.0 - (i % 2) * 0.4]} h={2.4} look={lk} f={f} pose={{ mood: scared ? "shock" : "smile", arms: scared ? "head" : "down", armK: seg(t, 2.12, 2.4) }} />)}
    <Person p={[-7.6, 0, -3.3]} h={2.5} look={{ ...crowd[0], body: "#3a3a46", hat: "#1a1a22" }} f={f} pose={{ mood: "angry", arms: "up", armK: 1 - seg(t, 0.1, 0.4), flip: true }} />
    <Riders p={c.p} yaw={c.yaw} f={f} spin={t * 3} m={{ franz: { mood: scared ? "shock" : "smile", lookX: scared ? -0.6 : 0 }, sophie: { mood: scared ? "shock" : "smile", lookX: scared ? -0.6 : 0 }, gov: { mood: scared ? "shock" : "smile" } }} />
    {b ? <group position={b} scale={1.7}><Bomb p={[0, 0, 0]} spin={t * 9} /></group> : null}
    {t > 0.44 && t < 0.62 ? <Glow p={hitP} r={0.7} color="rgba(255,255,255,1)" o={0.5} /> : null}
    <Puff p={[rest[0], 0, rest[2]]} k={boom} />
    {tag(pop(t, 0.46) * (t < 2.0 ? 1 : 0), [-5.0, 3.4, -0.6], "BOUNCES OFF", "#ffd23a", "#1a1a22", 2.6, 60)}
  </>);
};

/* =================== S2 3.3 – 6.2  Sarajevo, June 28, 1914 =================== */
const K2: Key[] = [
  { t: 3.1, pos: [0, 6.5, 12], look: [0, 4.2, -8], fov: 54 },
  { t: 6.4, pos: [0, 4.2, 8.5], look: [0, 3.8, -8], fov: 52 },
];
const S2 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K2} fovKick={[5.11]} />
  <ambientLight intensity={1.3} /><directionalLight position={[-4, 9, 6]} intensity={1.1} color="#fff0d0" />
  <Box p={[0, -0.05, 0]} s={[60, 0.1, 40]} color="#a8a07a" line={0} />
  {[[-14, 9, 7], [-4, 11, 9], [8, 10, 8], [17, 8, 6]].map(([x, h, r], i) => <Cyl key={i} p={[x, h / 2 - 0.5, -24]} rt={0} rb={r} h={h} color={i % 2 ? "#4a7a4a" : "#5a8a52"} line={3} />)}
  <Water z={-3.2} t={t} d={2.2} /><Box p={[0, -0.3, -4.3]} s={[60, 0.5, 2.2]} color="#3a7ab8" line={0} />
  {Array.from({ length: 9 }, (_, i) => <Building key={i} p={[-16 + i * 4, 0, -11 - (i % 3) * 2]} s={[3.4, 4 + ((i * 7) % 5), 3]} color={["#f0d8a8", "#e8b888", "#f4e8d0", "#d89870"][i % 4]} seed={i + 1} lit={0.1} trim="#8a3a2a" />)}
  {[-9, 6].map((x) => <group key={x}><Cyl p={[x, 4.5, -13]} rt={0.3} rb={0.45} h={9} color="#f4f2ec" line={3} /><Cyl p={[x, 9.5, -13]} rt={0} rb={0.45} h={1.2} color="#2b6a5a" line={3} /><Ball p={[x, 6.8, -13]} r={0.55} s={[1, 0.3, 1]} color="#f4f2ec" /></group>)}
  <Ball p={[1.5, 3.6, -13]} r={2.0} s={[1, 0.8, 1]} color="#5a8a9a" /><Box p={[1.5, 1.6, -13]} s={[4.4, 3.2, 4]} color="#f0e0c0" />
  {tag(pop(t, 3.38), [0, 6.6, -4], "SARAJEVO", "#c8202e", "#ffffff", 4.2, 96)}
  {pop(t, 4.2) > 0 ? <group scale={pop(t, 4.2)} position={[0, 3.6, -2.5]}><Calendar p={[0, 0, 0]} month={t > 5.11 ? "JUNE 1914" : "JUNE"} day="28" s={1.7} mark="!" markK={seg(t, 5.11, 5.4)} face /></group> : null}
  <Dust t={t} area={[10, 5, 6]} color="rgba(255,240,200,.8)" />
</>);

/* =================== S3 6.2 – 12.6  town hall: he survives, furious, and changes the plan =================== */
const K3: Key[] = [
  { t: 6.0, pos: [0.0, 3.2, 7.4], look: [0.0, 2.6, -2.0], fov: 54 },
  { t: 9.2, pos: [0.6, 3.4, 6.6], look: [0.8, 2.9, -2.6], fov: 54 },
  { t: 12.8, pos: [1.2, 3.6, 5.6], look: [1.3, 3.3, -3.2], fov: 52 },
];
const S3 = ({ t, f }: Ctx) => {
  const cross = seg(t, 10.08, 10.4), newK = seg(t, 10.5, 12.0, io), point = seg(t, 9.6, 9.9);
  return (<>
    <Cam t={t} keys={K3} fovKick={[7.83, 11.94]} />
    <ambientLight intensity={1.35} /><directionalLight position={[3, 8, 5]} intensity={1.1} color="#fff0d8" />
    <Floor kind="marble" a="#e8d8b8" b="#dccaa4" unit={1.2} />
    <WallDoor z={-3.6} W={22} kind="plain" a="#c88a4a" b="#c08244" base="#5a2a1a" />
    {[-4.2, 5.6].map((x) => <Box key={x} p={[x, 3, -3.4]} s={[0.6, 6, 0.4]} color="#e8c890" />)}
    <RouteMap p={[1.4, 3.4, -3.45]} s={[3.6, 2.4]} k={cross > 0 ? newK : 1} plan={cross > 0 ? 1 : 0} cross={cross} />
    <Frame p={[-2.6, 4.0, -3.5]} s={[1.2, 1.4]} art={2} /><Plant p={[-5.2, 0, -3.0]} /><Cabinet p={[4.6, 0, -3.1]} w={1.0} h={2.2} color="#7a4a2a" />
    <Desk p={[0.0, 0, 0.2]} w={3.2} d={1.1} top="#7a4a2a" leg="#4a2414" />
    <Box p={[-0.8, 1.16, 0.2]} s={[0.6, 0.06, 0.45]} color="#f4efe0" line={2} /><Cyl p={[0.9, 1.25, 0.2]} rt={0.1} h={0.25} color="#c8a040" line={2} />
    <Person p={[-1.0, 0, -1.5]} h={2.7} look={franz} f={f} pose={{ mood: t > 7.6 && t < 9.4 ? "angry" : "deadpan", arms: t < 9.6 ? "chest" : undefined, armK: 1 - point, armR: [0.55, 0.62], armRK: point, squash: t > 7.83 && t < 8.1 ? 0.06 : 0, lookX: t > 9.4 ? 0.5 : 0 }} />
    <Person p={[-2.6, 0, -2.0]} h={2.4} look={sophie} f={f} pose={{ mood: t > 7.6 && t < 9.4 ? "worry" : "smile", lookX: 0.4 }} />
    <Person p={[3.0, 0, -1.6]} h={2.5} look={gov} f={f} pose={{ mood: t > 7.6 && t < 9.4 ? "worry" : "deadpan", lookX: -0.4, flip: true }} />
    {tag(pop(t, 7.17) * (t < 7.8 ? 1 : 0), [-0.2, 4.1, -1.2], "SURVIVES", "#2fd46a", "#0a1a10", 2.4, 64)}
    {tag(pop(t, 7.83) * (t < 9.3 ? 1 : 0), [-0.2, 4.1, -1.2], "FURIOUS", "#e0182d", "#ffffff", 2.4, 70)}
    {tag(pop(t, 10.08) * (t < 11.8 ? 1 : 0), [1.4, 5.15, -3.1], "CHANGE THE PLAN", "#1a1a22", "#ffd24a", 3.2, 52)}
    {tag(pop(t, 11.94), [1.4, 5.15, -3.1], "TO THE HOSPITAL", "#2f6bff", "#ffffff", 3.2, 52)}
  </>);
};

/* =================== S4 12.6 – 14.0  nobody tells his driver =================== */
const K4: Key[] = [
  { t: 12.4, pos: [1.2, 3.2, 5.0], look: [-0.2, 1.8, -0.6], fov: 50 },
  { t: 14.2, pos: [0.8, 3.0, 4.2], look: [-0.2, 1.8, -0.6], fov: 48 },
];
const S4 = ({ t, f }: Ctx) => {
  const P: V3 = [-0.6, 0, -0.8];
  return (<>
    <Cam t={t} keys={K4} />
    <Quay t={t} />
    <Riders p={P} yaw={0} f={f} noFranz m={{ drv: { mood: "smile", lookX: 0.2 }, gov: { mood: "deadpan", lookX: -0.4 } }} />
    {tag(pop(t, 12.65), [-0.3, 3.45, -0.2], "NOBODY TELLS", "#1a1a22", "#ffffff", 2.6, 56)}
    {tag(pop(t, 13.4), [-0.3, 2.85, -0.2], "THE DRIVER", "#e0182d", "#ffffff", 2.4, 60)}
  </>);
};

/* =================== S5 14.0 – 18.6  high view: next corner, he turns onto the old route. "WRONG WAY!" =================== */
const K5: Key[] = [
  { t: 13.9, pos: [-6.5, 7.5, 7.0], look: [-3.5, 0.5, -1.0], fov: 54 },
  { t: 15.6, pos: [-1.5, 8.0, 7.5], look: [2.0, 0.5, -1.5], fov: 54 },
  { t: 18.7, pos: [1.0, 6.0, 5.4], look: [3.0, 1.2, -1.4], fov: 50 },
];
const S5 = ({ t, f }: Ctx) => {
  const c = carAt(t), shout = t > 16.9, go = carPt(c.p, c.yaw, [0.45, 2.7, -0.42]);
  return (<>
    <Cam t={t} keys={K5} fovKick={[16.9]} />
    <Quay t={t} />
    <Riders p={c.p} yaw={c.yaw} f={f} spin={t * 4} m={{ gov: { mood: shout ? "angry" : "deadpan", arms: shout ? "point" : undefined, armK: seg(t, 16.9, 17.1), flip: true }, drv: { mood: shout ? "gulp" : "smile" }, franz: { mood: shout ? "worry" : "deadpan" } }} />
    <Box p={[1.0, 0.03, -1.2]} s={[0.08, 0.02, 0.08]} color="#000" line={0} />
    {tag(pop(t, 14.51) * (t < 15.3 ? 1 : 0), [3.3, 2.2, -3.4], "NEXT CORNER", "#1a1a22", "#ffffff", 2.6, 56)}
    {tag(pop(t, 16.14) * (t < 16.85 ? 1 : 0), [3.3, 2.2, -3.4], "OLD ROUTE", "#2f6bff", "#ffffff", 2.4, 60)}
    {tag(pop(t, 16.9), [go[0], go[1] + 0.4, go[2]], "WRONG WAY!", "#e0182d", "#ffffff", 2.8, 66)}
  </>);
};

/* =================== S6 18.6 – 22.1  the driver brakes, the car stops dead, starts to reverse =================== */
const K6: Key[] = [
  { t: 18.5, pos: [7.8, 3.6, 5.2], look: [3.4, 1.3, -1.2], fov: 52 },
  { t: 20.2, pos: [7.2, 3.2, 4.4], look: [3.6, 1.4, -1.2], fov: 50 },
  { t: 22.3, pos: [7.6, 3.6, 5.2], look: [3.4, 1.3, -1.0], fov: 54 },
];
const S6 = ({ t, f }: Ctx) => {
  const c = carAt(t), brake = t > 19.17 && t < 21.48, rev = t > 21.48;
  return (<>
    <Cam t={t} keys={K6} impacts={[[20.12, 0.03]]} />
    <Quay t={t} />
    <Riders p={c.p} yaw={c.yaw} f={f} spin={turnA(t) * 3} m={{ drv: { mood: brake ? "gulp" : "worry", squash: brake && t < 19.5 ? 0.05 : 0, tilt: t > 20.12 && t < 20.5 ? 0.08 : 0 }, gov: { mood: "angry", arms: t < 19.6 ? "point" : undefined, armK: 1, flip: true }, franz: { mood: "worry", tilt: t > 20.12 && t < 20.5 ? 0.08 : 0 }, sophie: { mood: "worry", tilt: t > 20.12 && t < 20.5 ? 0.08 : 0 } }} />
    {brake ? <Glow p={carPt(c.p, c.yaw, [-2.32, 1.0, 0])} r={0.6} color="rgba(255,40,40,1)" o={0.7} /> : null}
    {tag(pop(t, 19.17) * (t < 20.0 ? 1 : 0), [3.2, 3.6, -1.6], "BRAKES", "#e0182d", "#ffffff", 2.0, 66)}
    {tag(pop(t, 20.12) * (t < 21.3 ? 1 : 0), [3.2, 3.6, -1.6], "STOPS DEAD", "#1a1a22", "#ffffff", 2.4, 60)}
    {tag(pop(t, 21.48) * (rev ? 1 : 0), [3.2, 3.6, -1.6], "REVERSE", "#ffd23a", "#1a1a22", 2.2, 62)}
  </>);
};

/* =================== S7 22.1 – 25.75  five feet away stands a 19-year-old named Gavrilo Princip =================== */
const PP: V3 = [5.9, 0, -2.65];
const K7: Key[] = [
  { t: 22.0, pos: [0.6, 2.6, 3.6], look: [4.4, 1.7, -2.0], fov: 52 },
  { t: 24.0, pos: [2.8, 2.4, 3.2], look: [5.4, 2.0, -2.4], fov: 48 },
  { t: 25.9, pos: [4.6, 2.6, 4.0], look: [5.6, 2.1, -2.6], fov: 50 },
];
let THUMB = false; // thumbnail still: hide the 5 FEET measuring bar
const S7 = ({ t, f }: Ctx) => {
  const c = carAt(t), d = THUMB ? 0 : seg(t, 22.22, 22.7), hood = carPt(c.p, c.yaw, [2.35, 1.6, 0]);
  return (<>
    <Cam t={t} keys={K7} fovKick={[23.46, 25.18]} />
    <Quay t={t} />
    <Riders p={c.p} yaw={c.yaw} f={f} m={{ drv: { mood: "gulp" }, franz: { mood: "deadpan" }, sophie: { mood: "worry" } }} />
    <Person p={PP} h={2.5} look={princip} f={f} pose={{ mood: t > 23.1 ? "shock" : "deadpan", lookX: -0.5, flip: true }} />
    {d > 0 ? <><Box p={[(hood[0] + PP[0]) / 2, 1.6, (hood[2] + PP[2]) / 2]} s={[Math.hypot(PP[0] - hood[0], PP[2] - hood[2]) * d, 0.06, 0.06]} rot={[0, Math.atan2(-(PP[2] - hood[2]), PP[0] - hood[0]), 0]} color="#ffd23a" line={1} />
      {tag(d, [(hood[0] + PP[0]) / 2, 2.1, (hood[2] + PP[2]) / 2], "5 FEET", "#ffd23a", "#1a1a22", 1.7, 70)}</> : null}
    {tag(pop(t, 23.46) * (t < 24.5 ? 1 : 0), [PP[0], 3.35, PP[2] + 0.3], "AGE 19", "#1a1a22", "#ffffff", 1.8, 70)}
    {tag(pop(t, 24.64), [PP[0], 3.35, PP[2] + 0.3], "GAVRILO PRINCIP", "#c8202e", "#ffffff", 3.0, 52)}
  </>);
};

/* =================== S8 25.75 – 30.2  minutes earlier: the plot had failed; he gave up outside a deli =================== */
const K8: Key[] = [
  { t: 25.6, pos: [9.0, 3.8, 3.6], look: [7.0, 2.0, -3.0], fov: 54 },
  { t: 28.0, pos: [7.6, 2.6, 2.4], look: [6.4, 1.8, -2.8], fov: 50 },
  { t: 30.4, pos: [7.2, 3.4, 4.2], look: [7.2, 2.6, -3.6], fov: 54 },
];
const S8 = ({ t, f }: Ctx) => {
  const walk = seg(t, 25.8, 26.9, io), P: V3 = [lerp(4.6, 6.3, walk), 0, -2.75];
  return (<>
    <Cam t={t} keys={K8} fovKick={[27.87]} />
    <Quay t={t} sepia />
    <Person p={P} h={2.5} look={princip} f={f} pose={{ walk: P[0] * 3.4, speed: t < 26.9 ? 0.8 : 0, mood: t > 26.9 ? "worry" : "deadpan", hunch: seg(t, 26.9, 27.3) * 0.6, arms: t > 28.5 ? "chest" : "down", armK: seg(t, 28.5, 28.8), lookX: t > 29.7 ? 0.4 : -0.2 }} />
    {pop(t, 25.8) > 0 && t < 26.9 ? <group scale={pop(t, 25.8)} position={[5.0, 4.4, -2.4]}><Sign p={[0, 0, 0]} s={[2.8, 0.62]} text="MINUTES EARLIER" bg="#f4e6c4" fg="#5a3418" size={52} frame={INK} face /></group> : null}
    {tag(pop(t, 27.04) * (t < 27.85 ? 1 : 0), [6.3, 3.4, -2.4], "GAVE UP", "#5a5a66", "#ffffff", 2.0, 66)}
    {pop(t, 27.87) > 0 ? <group scale={pop(t, 27.87)} position={[6.3, 3.4, -2.4]}><Sign p={[0, 0, 0]} s={[2.6, 0.62]} text="PLOT FAILED" bg="#1a1a22" fg="#ff5a6a" size={58} frame={INK} face /></group> : null}
  </>);
};

/* =================== S9 30.2 – 33.9  the man he came to kill is stopped right in front of him. Two shots. =================== */
const K9: Key[] = [
  { t: 30.0, pos: [10.0, 3.0, 4.2], look: [4.8, 1.6, -1.8], fov: 54 },
  { t: 32.0, pos: [9.2, 2.6, 3.2], look: [5.0, 1.7, -2.0], fov: 50 },
  { t: 34.0, pos: [9.8, 2.9, 4.0], look: [4.8, 1.7, -1.8], fov: 54 },
];
const S9 = ({ t, f }: Ctx) => {
  const c = carAt(t), h = 2.5, aim = seg(t, 32.75, 33.0, io), Rr: [number, number] = [lerp(0.2, 0.46, aim), lerp(0.36, 0.56, aim)];
  const shots = [33.1, 33.4], fl = shots.some((s) => t > s && t < s + 0.1), after = t > 33.1;
  return (<>
    <Cam t={t} keys={K9} impacts={shots.map((s) => [s, 0.02] as [number, number])} fovKick={[30.55, 33.1]} />
    <Quay t={t} />
    <Riders p={c.p} yaw={c.yaw} f={f} m={{ drv: { mood: "gulp" }, gov: { mood: after ? "shock" : "worry" }, franz: { mood: after ? "shock" : "deadpan", lookX: 0.5 }, sophie: { mood: after ? "shock" : "worry", lookX: 0.5 } }} />
    <Person p={PP} h={h} look={princip} f={f} pose={{ mood: t < 31.2 ? "shock" : "angry", flip: true, lookX: -0.6, armR: Rr, armRK: aim }} />
    {aim > 0 ? <FaceGroup p={PP}><Pistol p={hand(h, Rr, 0, true, 0.1)} />{fl ? <Glow p={[-(Rr[0] * h) - 0.4, Rr[1] * h + 0.03, 0.12]} r={0.7} color="rgba(255,230,140,1)" o={0.9} /> : null}</FaceGroup> : null}
    {tag(pop(t, 30.55) * (t < 32.7 ? 1 : 0), [4.9, 3.6, -1.4], "THE MAN HE CAME TO KILL", "#1a1a22", "#ffd24a", 3.2, 38)}
    {tag(pop(t, 33.06), [5.0, 3.4, -1.6], "TWO SHOTS", "#e0182d", "#ffffff", 2.6, 64)}
    {fl ? <Glow p={[5.5, 2.0, -2.2]} r={4} color="rgba(255,255,255,1)" o={0.25} /> : null}
  </>);
};

/* =================== S10 33.9 – 36.95  the back seat, empty: his plumed hat and her flowers. Dead within minutes. =================== */
const K10: Key[] = [
  { t: 33.8, pos: [1.4, 4.4, 5.2], look: [-0.7, 1.4, -0.6], fov: 52 },
  { t: 37.1, pos: [0.8, 3.8, 4.2], look: [-0.7, 1.4, -0.6], fov: 50 },
];
const S10 = ({ t }: Ctx) => {
  const P: V3 = [0, 0, -0.6], dim = seg(t, 35.75, 36.6), seat = carPt(P, 0, [-0.95, 0, 0]);
  return (<>
    <Cam t={t} keys={K10} />
    <Quay t={t} deli={false} />
    <ambientLight intensity={-0.5 * dim} />
    <OpenCar p={P} />
    <Box p={[seat[0] + 0.25, 0.86, seat[2]]} s={[0.6, 0.12, 1.5]} color="#7a3a2a" line={2} />
    <PlumeHat p={[seat[0] + 0.25, 0.92, seat[2] + 0.35]} s={1.1} />
    <group position={[seat[0] + 0.3, 0.95, seat[2] - 0.35]} rotation={[0, 0.4, Math.PI / 2]}>{[0, 1, 2, 3].map((i) => <group key={i}><Cyl p={[0, -0.15, (i - 1.5) * 0.08]} rt={0.015} h={0.4} color="#2f8a3a" line={1} /><Ball p={[0, 0.08, (i - 1.5) * 0.08]} r={0.07} color={i % 2 ? "#e0182d" : "#f4f2ec"} ink={0.02} /></group>)}</group>
    {tag(pop(t, 33.97) * (t < 35.7 ? 1 : 0), [0.0, 3.3, -0.2], "FRANZ FERDINAND", "#1a1a22", "#ffffff", 2.4, 42)}
    {tag(pop(t, 35.25) * (t < 35.7 ? 1 : 0), [0.0, 2.65, -0.2], "& SOPHIE", "#1a1a22", "#ffffff", 1.9, 60)}
    {tag(pop(t, 35.75), [0.0, 3.0, -0.2], "DEAD WITHIN MINUTES", "#e0182d", "#ffffff", 2.6, 38)}
  </>);
};

/* =================== S11 36.95 – 40.2  one month later Austria-Hungary declares war on Serbia =================== */
const K11: Key[] = [
  { t: 36.8, pos: [1.6, 3.8, 7.0], look: [0.4, 2.8, -2.0], fov: 54 },
  { t: 39.0, pos: [0.6, 3.4, 5.4], look: [0.2, 2.2, -1.2], fov: 52 },
  { t: 40.4, pos: [0.4, 3.6, 6.0], look: [0.2, 2.4, -1.2], fov: 54 },
];
const S11 = ({ t, f }: Ctx) => {
  const h = 2.6, P: V3 = [0.2, 0, -2.2], down = seg(t, 38.95, 39.14, Easing.in(Easing.quad)) * (1 - seg(t, 39.45, 39.8, io)), up = seg(t, 37.7, 38.1, io);
  const Rr: [number, number] = [0.08, lerp(0.42, lerp(0.62, 0.5, down), up)], stamped = t > 39.14;
  return (<>
    <Cam t={t} keys={K11} impacts={[[39.14, 0.03]]} fovKick={[39.14]} />
    <ambientLight intensity={1.3} /><directionalLight position={[3, 8, 5]} intensity={1.1} color="#fff0d8" />
    <Floor kind="plank" a="#7a4a2a" b="#704426" unit={1.0} />
    <WallDoor z={-3.6} W={22} kind="wood" a="#8a2a2a" b="#822828" base="#3a1a10" />
    <Box p={[-2.8, 4.1, -3.45]} s={[1.6, 0.4, 0.05]} color="#e0182d" line={2} /><Box p={[-2.8, 3.7, -3.45]} s={[1.6, 0.4, 0.05]} color="#ffffff" line={2} /><Box p={[-2.8, 3.3, -3.45]} s={[1.6, 0.4, 0.05]} color="#e0182d" line={2} />
    <Box p={[-2.8, 2.6, -3.45]} s={[0.06, 3.0, 0.06]} color="#c8a040" line={1} />
    <Calendar p={[1.9, 3.7, -3.5]} month="JULY 1914" day="28" s={1.3} mark="!" markK={seg(t, 37.2, 37.5)} />
    <Shelf p={[5.2, 0, -3.1]} w={1.8} rows={4} seed={4} wood="#4a2a1a" /><Plant p={[-5.0, 0, -3.0]} />
    <Desk p={[0.2, 0, -0.9]} w={3.0} d={1.2} top="#5a3418" leg="#3a2010" />
    <Person p={P} h={h} look={official} f={f} pose={{ mood: stamped ? "angry" : "deadpan", armR: Rr, armRK: up, lookX: 0.1, arms: "down" }} />
    <FaceGroup p={P}>
      <group position={hand(h, Rr, 0, false, 0.95)}><Cyl p={[0, 0.12, 0]} rt={0.05} h={0.25} color="#5a3418" line={2} /><Ball p={[0, 0.26, 0]} r={0.08} color="#5a3418" ink={0.02} /><Box p={[0, -0.04, 0]} s={[0.4, 0.08, 0.28]} color="#2b2b33" line={2} /></group>
      <Box p={[0.2, 1.13, 0.95]} s={[1.1, 0.03, 0.75]} color="#f4efe0" line={2} />
      <Sign p={[0.2, 1.155, 0.75]} s={[1.0, 0.2]} text="DECLARATION" bg="#f4efe0" fg="#1a1a22" size={36} rot={[-Math.PI / 2, 0, 0]} />
      {stamped ? <Sign p={[0.2, 1.16, 1.05]} s={[0.6, 0.3]} text="WAR" bg="#f4efe0" fg="#e0182d" size={80} rot={[-Math.PI / 2, 0, 0]} /> : null}
    </FaceGroup>
    {tag(pop(t, 37.04) * (t < 37.8 ? 1 : 0), [0.2, 4.45, -1.6], "ONE MONTH LATER", "#1a1a22", "#ffffff", 3.0, 54)}
    {tag(pop(t, 37.84) * (t < 39.4 ? 1 : 0), [0.2, 4.45, -1.6], "AUSTRIA-HUNGARY", "#e0182d", "#ffffff", 3.2, 52)}
    {tag(pop(t, 39.62), [0.2, 4.45, -1.6], "WAR ON SERBIA", "#1a1a22", "#ff5a6a", 3.0, 56)}
  </>);
};

/* =================== S12 40.2 – 42.2  alliances fall like dominoes =================== */
const YAW = 0.55, DIR: V3 = [Math.cos(YAW), 0, -Math.sin(YAW)], S0: V3 = [-3.0, 0, 1.4], SP = 1.25, DH = 3.1, DW = 1.5, DT = 0.38;
const NAMES = ["SERBIA", "RUSSIA", "GERMANY", "FRANCE", "BRITAIN", "WORLD"];
const dAng = (i: number, t: number) => { const st = 40.96 + i * 0.2, end = i < 5 ? 1.257 : Math.PI / 2; return end * clamp((t - st) / 0.5) ** 2; };
const K12: Key[] = [
  { t: 40.0, pos: [-4.2, 3.6, 7.6], look: [-0.2, 1.6, -0.6], fov: 54 },
  { t: 42.4, pos: [-3.4, 4.6, 8.6], look: [0.6, 1.4, -1.2], fov: 56 },
];
const S12 = ({ t }: Ctx) => (<>
  <Cam t={t} keys={K12} impacts={[[42.0, 0.02]]} />
  <ambientLight intensity={1.0} /><directionalLight position={[-4, 9, 6]} intensity={1.2} color="#ffe8c8" />
  <Floor kind="plank" a="#3a2a2a" b="#342626" unit={1.0} />
  <Box p={[0, 4, -7]} s={[30, 8, 0.2]} color="#2a1a2a" line={0} />
  <SpotCone p={[0, 8, -1]} h={8} r={4} color="#ffe8c8" o={0.12} />
  {NAMES.map((n, i) => <Domino key={n} p={[S0[0] + DIR[0] * SP * i, 0, S0[2] + DIR[2] * SP * i]} yaw={YAW} h={DH} w={DW} th={DT} ang={dAng(i, t)} label={n} />)}
  {pop(t, 40.3) > 0 ? <group scale={pop(t, 40.3)} position={[-0.8, 4.4, 0.4]}><Sign p={[0, 0, 0]} s={[2.6, 0.62]} text="ALLIANCES" bg="#ffd23a" fg="#1a1a22" size={62} frame={INK} face /></group> : null}
</>);

/* =================== S13 42.2 – 45.25  within weeks the world is at war; millions will die =================== */
const K13: Key[] = [
  { t: 42.0, pos: [0, 3.4, 8.0], look: [0, 3.2, -1.0], fov: 54 },
  { t: 45.4, pos: [0, 2.6, 6.2], look: [0, 2.8, -1.0], fov: 52 },
];
const S13 = ({ t, f }: Ctx) => {
  const red = seg(t, 43.0, 44.2);
  return (<>
    <Cam t={t} keys={K13} fovKick={[44.18]} />
    <ambientLight intensity={1.0 - red * 0.2} /><directionalLight position={[3, 8, 6]} intensity={1.1} color={red > 0.5 ? "#ffb0a0" : "#fff0d8"} />
    <Box p={[0, -0.05, 0]} s={[40, 0.1, 20]} color="#4a3a2a" line={0} />
    <Box p={[0, 5, -6]} s={[40, 12, 0.2]} color="#2a1418" line={0} />
    <Globe p={[0, 3.6, -2.2]} r={1.9} rotY={t * 0.5} />
    <Glow p={[0, 3.6, -1.9]} r={3.6} color="rgba(255,40,30,1)" o={0.45 * red} />
    {Array.from({ length: 9 }, (_, i) => { const x = -5.4 + i * 1.35 + ((t - 42.2) * 0.9) % 1.35; return <Person key={i} p={[x, 0, 0.8]} h={1.5} look={{ skin: "#c8b8a8", body: i % 2 ? "#5a6a4a" : "#6a6a5a", outfit: "suit", tie: "#3a4a2a", hat: "#3a4a2a", hair: "short", shoe: INK }} f={f + i * 7} pose={{ walk: x * 3.4 / 1.5 * 1.5, speed: 0.7, mood: "deadpan" }} />; })}
    {tag(pop(t, 42.62) * (t < 43.5 ? 1 : 0), [0, 6.1, -1.6], "WITHIN WEEKS", "#1a1a22", "#ffffff", 2.8, 58)}
    {tag(pop(t, 43.5) * (t < 44.15 ? 1 : 0), [0, 6.1, -1.6], "WORLD AT WAR", "#e0182d", "#ffffff", 3.0, 60)}
    {tag(pop(t, 44.18), [0, 6.1, -1.6], "MILLIONS", "#1a1a22", "#ff5a6a", 2.6, 74)}
  </>);
};

/* =================== S14 45.25 – end  all because one driver never got the memo =================== */
const K14: Key[] = [
  { t: 45.1, pos: [-1.6, 3.0, 7.6], look: [-0.4, 1.8, -0.6], fov: 54 },
  { t: 47.6, pos: [-1.0, 2.8, 6.0], look: [-0.6, 1.7, -0.4], fov: 52 },
];
const S14 = ({ t, f }: Ctx) => {
  const P: V3 = [1.6, 0, -1.6], D: V3 = [-0.3, 0, 0.5], fall = seg(t, 45.5, 47.0, Easing.out(Easing.quad));
  const m: V3 = [lerp(-1.2, -1.8, fall) + Math.sin(fall * 9) * 0.25, lerp(4.2, 0.03, fall), lerp(0.2, 1.0, fall)];
  return (<>
    <Cam t={t} keys={K14} fovKick={[46.1]} />
    <Quay t={t} deli={false} />
    <OpenCar p={P} />
    <Person p={D} h={2.5} look={driver} f={f} pose={{ mood: "worry", arms: "head", armK: seg(t, 45.6, 45.9), lookX: 0.5 }} />
    <Memo p={m} rot={[fall > 0.98 ? -Math.PI / 2 : Math.sin(t * 6) * 0.4, 0, Math.sin(t * 4) * 0.3]} s={1.3} />
    {tag(pop(t, 46.1), [-0.3, 3.35, 0.6], "ONE DRIVER", "#1a1a22", "#ffffff", 2.2, 60)}
    {tag(pop(t, 46.94), [-1.6, 3.5, 0.6], "THE MEMO", "#e0182d", "#ffffff", 2.0, 60)}
  </>);
};

export const SJ_FRAMES = 1427;
const CUTS = [0, 3.3, 6.2, 12.6, 14.0, 18.6, 22.1, 25.75, 30.2, 33.9, 36.95, 40.2, 42.2, 45.25, SJ_FRAMES / 30];
const TINT = ["rgba(255,170,80,.05)", "rgba(255,200,120,.06)", "rgba(255,160,80,.05)", "rgba(80,120,220,.05)", "rgba(255,190,90,.04)", "rgba(220,60,60,.05)", "rgba(120,90,60,.06)", "rgba(190,140,70,.22)", "rgba(220,40,40,.06)", "rgba(40,50,100,.12)", "rgba(200,40,40,.06)", "rgba(255,170,80,.06)", "rgba(200,30,30,.1)", "rgba(80,90,140,.08)"];
export const Sarajevo: React.FC<{ noCaps?: boolean; thumb?: boolean }> = ({ noCaps, thumb }) => {
  THUMB = !!thumb;
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14];
  const tr = ["ghost", "flash", "zoom", "ghost", "whip", "ghost", "zoom", "ghost", "ghost", "flash", "whip", "zoom", "ghost", "ghost"] as const;
  const bg = ["#b8a888", "#a8a07a", "#c88a4a", "#b8a888", "#b8a888", "#b8a888", "#b8a888", "#b8a888", "#b8a888", "#b8a888", "#8a2a2a", "#2a1a2a", "#2a1418", "#b8a888"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
