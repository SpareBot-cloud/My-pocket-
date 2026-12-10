// "J-Com fat finger" (Tokyo, Dec 8 2005) — 9:16 720x1280 30fps, 15 scenes timed on Arghya's voiceover (words.json).
// Numbers live inside the world (order screen, wall boards); no floating label tags.
// S1 Tokyo, Dec 8 2005.  S2 trading floor: a Mizuho trader, one simple order.  S3 the order: SELL 1 share at ¥610,000.
// S4 the two numbers swap boxes.  S5 he sends 610,000 shares at ¥1.  S6 warning pops up; warnings everywhere; he clicks OK.
// S7 one problem: only 14,500 J-Com shares exist.  S8 he sold over 40 times the company (40 towering stacks).
// S9 price crashes; cancel fails.  S10 exchange glitch bounces every cancel.  S11 traders across Tokyo pounce on ghost shares.
// S12 empty delivery crate: stock he can never deliver.  S13 the dust settles: ¥40 billion loss.  S14 money flies out, gone in minutes.
// S15 night: one man, two numbers, wrong boxes.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, CanvasPlane, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Desk, Sign, Calendar, ChartScreen, Clock, Grade, seg, lerp, V3, clamp, solidBox } from "../style/kit";
import { Floor, WallDoor, Glow, Plant, Shelf, Frame, Dust, WindowCity, Cabinet } from "../style/props";
import { Cam, Key, Building, Taxi, StreetLamp, HangLamp, Bin } from "../style/extra";
import { CashBrick } from "../style/money";
import { TradeDesk, Screen, drawForm, CertStack, GhostCert, Rack, Envelope, Crate, YenCoin, RedTower } from "../style/jcom";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin), pop = (t: number, a: number) => seg(t, a, a + 0.3, Easing.out(Easing.back(2.2)));
const hero: Look = { skin: "#f3d9bc", body: "#2b3350", outfit: "suit", tie: "#c8202e", shirt: "#f4f6ff", hair: "short", hairColor: "#111", glasses: true, shoe: INK };
const boss: Look = { skin: "#f0d4b4", body: "#3a3a46", outfit: "suit", tie: "#1f3a8a", shirt: "#ffffff", hair: "grey", glasses: true, shoe: INK };
const looks: Look[] = [
  { skin: "#f3d9bc", body: "#4a5a8a", outfit: "suit", tie: "#e0a020", shirt: "#e8eef8", hair: "swept", hairColor: "#1a1410", shoe: INK },
  { skin: "#f6dcc4", body: "#f4f2ec", outfit: "blazer", shirt: "#cfe0f8", hair: "bob", hairColor: "#1a1410", shoe: INK },
  { skin: "#e8c8a8", body: "#5a3a5a", outfit: "suit", tie: "#31a46a", shirt: "#f4f4f4", hair: "short", hairColor: "#222", shoe: INK },
  { skin: "#f3d9bc", body: "#2a5a5a", outfit: "shirt", shirt: "#cfeee8", hair: "short", hairColor: "#111", glasses: true, shoe: INK },
];

/* ---------- the hero's desk: desk at origin, order screen on its right, trader behind (outside the desk footprint) ---------- */
const HP: V3 = [-0.7, 0, -1.45], SC: V3 = [0.9, 1.96, -0.1], KB = [0.16, 0.45] as [number, number];
type FormS = Parameters<typeof drawForm>[3];
const HeroDesk: React.FC<{ f: number; form: FormS; pose?: object; noHero?: boolean }> = ({ f, form, pose = {}, noHero }) => (<>
  <TradeDesk p={[0, 0, 0]} />
  <Screen p={SC} s={[1.4, 0.9]} draw={(c, W, H) => drawForm(c, W, H, form)} />
  {noHero ? null : <Person p={HP} h={2.5} look={hero} f={f} pose={{ mood: "deadpan", lookX: 0.5, ...pose }} />}
</>);
/* trading floor: back wall with windows, name plate, big board slot, two rows of desks with traders */
const BG_DESKS: V3[] = [[-5.0, 0, -3.4], [-1.8, 0, -4.2], [1.8, 0, -4.2], [5.0, 0, -3.4]];
const miniChart = (c: CanvasRenderingContext2D, W: number, H: number, i: number, t: number, warn: number) => {
  c.fillStyle = "#0e1630"; c.fillRect(0, 0, W, H); c.strokeStyle = i % 2 ? "#31d46a" : "#ff5a5a"; c.lineWidth = 8; c.beginPath();
  for (let k = 0; k <= 10; k++) { const y = H * (0.5 + 0.3 * Math.sin(k * 1.3 + i * 2 + t * 0.6)); k ? c.lineTo(k * W / 10, y) : c.moveTo(0, y); } c.stroke();
  if (warn > 0) { c.fillStyle = "#f4f1e8"; c.fillRect(W * 0.15, H * 0.2, W * 0.7 * warn, H * 0.6 * warn); c.fillStyle = "#ffcc1a"; c.font = `900 ${H * 0.4 * warn}px Inter, Arial`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("⚠", W / 2, H / 2); }
};
const Floor1: React.FC<{ t: number; f: number; warn?: number; people?: boolean; dark?: number; board?: React.ReactNode; moods?: object }> = ({ t, f, warn = 0, people = true, dark = 0, board, moods = {} }) => (<>
  <ambientLight intensity={1.3 - dark * 0.95} /><directionalLight position={[3, 9, 6]} intensity={1.1 - dark * 0.8} color="#f4f8ff" /><directionalLight position={[-5, 4, 3]} intensity={0.45} color="#9ab8ff" />
  <Floor kind="carpet" a="#3a4a7a" b="#34446e" unit={1.2} />
  <WallDoor z={-7} W={26} kind="plain" a="#d8e0f0" b="#d0d8ea" base="#2b3350" />
  {[-9, 9].map((x) => <WindowCity key={x} p={[x, 4.2, -6.85]} s={[5, 3.6]} dusk={dark > 0.5} />)}
  {board ?? <ChartScreen p={[0, 4.6, -6.8]} s={[6.4, 3.0]} prog={1} up label="NIKKEI" />}
  <Sign p={[0, 7.0, -6.85]} s={[6.0, 0.8]} text="MIZUHO SECURITIES" bg="#1f3a8a" fg="#ffffff" size={92} />
  {BG_DESKS.map((d, i) => <group key={i}>
    <TradeDesk p={d} top="#c8d0e4" />
    <Screen p={[d[0] + 0.6, 1.79, d[2] - 0.1]} s={[1.0, 0.56]} draw={(c, W, H) => miniChart(c, W, H, i, t, clamp(warn * 3 - i * 0.4))} />
    <Screen p={[d[0] - 0.6, 1.79, d[2] - 0.1]} s={[1.0, 0.56]} draw={(c, W, H) => miniChart(c, W, H, i + 5, t, clamp(warn * 3 - i * 0.4 - 0.3))} />
    {people ? <Person p={[d[0] + (i % 2 ? 0.3 : -0.3), 0, d[2] - 1.5]} h={2.3} look={looks[i]} f={f + i * 11} pose={{ mood: "deadpan", arms: "hold", armK: 0.5, lookX: i < 2 ? 0.4 : -0.4, ...moods }} /> : null}
  </group>)}
  <Plant p={[-11, 0, -6]} /><Plant p={[11, 0, -6]} /><Cabinet p={[-8, 0, -6.3]} w={1.4} h={1.8} color="#8a96b8" /><Cabinet p={[8, 0, -6.3]} w={1.4} h={1.8} color="#8a96b8" />
  {[-6, 0, 6].map((x) => <HangLamp key={x} p={[x, 7.6, -2]} color="#2b3350" o={1 - dark * 0.5} />)}
  <Clock p={[-4.4, 5.6, -6.85]} r={0.55} t={t} />
</>);

/* =================== S1 0 – 2.72  Tokyo, December 8, 2005 =================== */
const K1: Key[] = [
  { t: 0, pos: [0, 9, 14], look: [0, 5, -10], fov: 56 },
  { t: 2.9, pos: [-1, 3.4, 9], look: [0, 3.2, -6], fov: 52 },
];
const S1 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K1} fovKick={[1.35]} />
  <ambientLight intensity={1.25} /><directionalLight position={[-6, 10, 6]} intensity={1.1} color="#fff0d8" />
  <CanvasPlane p={[0, 12, -40]} s={[120, 40]} px={[64, 256]} draw={(c, W, H) => { const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#3a7ad8"); g.addColorStop(1, "#ffd8b0"); c.fillStyle = g; c.fillRect(0, 0, W, H); }} />
  <Box p={[0, -0.05, -8]} s={[80, 0.1, 40]} color="#8a8a92" line={0} />
  <Box p={[0, 0.005, 1.5]} s={[80, 0.02, 3.6]} color="#4a4a52" line={0} />
  {Array.from({ length: 14 }, (_, i) => <Box key={i} p={[-26 + i * 4, 0.02, 1.5]} s={[1.6, 0.01, 0.1]} color="#f4f2ec" line={0} />)}
  {Array.from({ length: 10 }, (_, i) => <Building key={i} p={[-18 + i * 4, 0, -6 - (i % 3) * 2.5]} s={[3.4, 6 + ((i * 7) % 6) * 1.4, 3]} color={["#c8d0e4", "#e8e0d0", "#9ab0d0", "#f0d8c0"][i % 4]} seed={i + 2} lit={0.25} trim="#2b3350" />)}
  {Array.from({ length: 6 }, (_, i) => <Building key={"b" + i} p={[-20 + i * 8, 0, -22]} s={[5, 14 + (i % 3) * 4, 4]} color={["#7a8ab0", "#8a9ac0", "#6a7aa0"][i % 3]} seed={i + 9} lit={0.2} trim="#2b3350" />)}
  <RedTower p={[5, 0, -18]} h={13} />
  <Taxi p={[-14 + t * 3.2, 0, 2.1]} color="#e8c020" /><Taxi p={[10 - t * 2.6, 0, 0.9]} rotY={Math.PI} color="#2f6bff" />
  <StreetLamp p={[-6, 0, -0.6]} on={0} /><StreetLamp p={[4, 0, -0.6]} on={0} flip /><Bin p={[-2.5, 0, -0.8]} />
  {[0, 1, 2].map((i) => { const x = -7 + i * 2.2 + t * 0.9; return <Person key={i} p={[x, 0, -2.1]} h={2.2} look={looks[i]} f={f + i * 9} pose={{ walk: x * 3.4 / 2.2 * 2.5, speed: 0.8, mood: "smile" }} />; })}
  {pop(t, 0.65) > 0 ? <group scale={pop(t, 0.65)} position={[-1.6, 4.2, -2.5]}><Calendar p={[0, 0, 0]} month={t > 1.35 ? "DEC 2005" : "DECEMBER"} day="8" s={1.7} mark="!" markK={seg(t, 1.35, 1.6)} face /></group> : null}
</>);

/* =================== S2 2.72 – 5.8  a trader at Mizuho Securities has one simple order =================== */
const K2: Key[] = [
  { t: 2.6, pos: [0.5, 6.4, 12.5], look: [0, 3.4, -4], fov: 56 },
  { t: 4.4, pos: [0.3, 4.2, 8.6], look: [0.1, 2.4, -2], fov: 54 },
  { t: 6.0, pos: [0.1, 3.3, 6.4], look: [0.1, 2.1, -0.8], fov: 52 },
];
const S2 = ({ t, f }: Ctx) => {
  const ord = t > 5.34;
  return (<>
    <Cam t={t} keys={K2} fovKick={[5.34]} />
    <Floor1 t={t} f={f} />
    <HeroDesk f={f} form={{ qty: "", price: "", blank: true, status: ord ? "NEW ORDER" : undefined, statusColor: "#ffd23a" }} pose={{ mood: ord ? "smile" : "deadpan", arms: "hold", armK: 0.6, lookX: t > 4.4 ? 0.5 : 0 }} />
    <Plant p={[-2.6, 0, 0.4]} s={0.9} />
    {ord ? <Glow p={[SC[0], SC[1], SC[2] + 0.1]} r={1.1} color="rgba(255,220,80,1)" o={0.35 * (1 - seg(t, 5.4, 5.8))} /> : null}
  </>);
};

/* =================== S3 5.8 – 10.4  sell one share of a new company called J-Com for 610,000 yen =================== */
const K3: Key[] = [
  { t: 5.6, pos: [0.35, 2.5, 3.6], look: [0.7, 2.0, -0.1], fov: 46 },
  { t: 8.2, pos: [0.65, 2.3, 2.9], look: [0.85, 2.0, -0.1], fov: 42 },
  { t: 10.6, pos: [0.85, 2.2, 2.5], look: [0.9, 1.98, -0.1], fov: 40 },
];
const S3 = ({ t, f }: Ctx) => {
  const q = t > 6.13, p = t > 8.46;
  return (<>
    <Cam t={t} keys={K3} fovKick={[6.13, 8.46]} />
    <Floor1 t={t} f={f} />
    <HeroDesk f={f} form={{ qty: q ? "1" : "", price: p ? "¥610,000" : "", hi: t > 9.96 ? "both" : p ? "price" : q ? "qty" : undefined }} pose={{ mood: t > 9.96 ? "smile" : "deadpan", arms: "hold", armK: 0.6, lookX: 0.6, squash: t > 6.13 && t < 6.35 ? 0.03 : 0 }} />
  </>);
};

/* =================== S4 10.4 – 12.0  his fingers flip the numbers (they jump out and swap boxes) =================== */
const QB: V3 = [1.1, 2.12, -0.04], PB: V3 = [1.1, 1.89, -0.04];
const K4: Key[] = [
  { t: 10.3, pos: [1.5, 2.0, 4.8], look: [0.55, 2.0, -0.1], fov: 46 },
  { t: 12.1, pos: [1.1, 2.0, 4.3], look: [0.55, 2.0, -0.1], fov: 46 },
];
const S4 = ({ t, f }: Ctx) => {
  const lift = seg(t, 10.63, 10.95), sw = seg(t, 11.04, 11.6, io), done = t > 11.62;
  const a: V3 = [lerp(QB[0], PB[0], sw) + Math.sin(sw * Math.PI) * 0.35, lerp(QB[1], PB[1], sw), QB[2] + 0.06 + lift * 0.18 + Math.sin(sw * Math.PI) * 0.25];
  const b: V3 = [lerp(PB[0], QB[0], sw) - Math.sin(sw * Math.PI) * 0.35, lerp(PB[1], QB[1], sw), PB[2] + 0.06 + lift * 0.12 - Math.sin(sw * Math.PI) * 0.0];
  const jit = Math.sin(t * 40) * 0.02;
  return (<>
    <Cam t={t} keys={K4} fovKick={[11.04]} />
    <Floor1 t={t} f={f} />
    <HeroDesk f={f} form={done ? { qty: "610,000", price: "¥1", hi: "both", bad: seg(t, 11.62, 11.9) * 0.8 } : { qty: "", price: "", blank: true, hi: "both" }} pose={{ mood: "deadpan", armR: [KB[0] + jit, KB[1]], armRK: 1, armL: [-0.05 - jit, KB[1]], armLK: 1, lookX: 0.4 }} />
    {!done ? <><group position={a} scale={1 + lift * 0.3}><Sign p={[0, 0, 0]} s={[0.22, 0.17]} text="1" bg="#f4f6ff" fg="#0b0d1a" size={34} /></group>
      <group position={b} scale={1 + lift * 0.3}><Sign p={[0, 0, 0]} s={[0.56, 0.17]} text={sw > 0.5 ? "610,000" : "¥610,000"} bg="#f4f6ff" fg="#0b0d1a" size={30} /></group></> : null}
  </>);
};

/* =================== S5 12.0 – 15.3  he sells 610,000 shares for one yen each (presses enter) =================== */
const K5: Key[] = [
  { t: 11.9, pos: [-1.4, 1.6, 6.8], look: [0.15, 2.0, -0.6], fov: 52 },
  { t: 15.4, pos: [-0.8, 1.7, 6.0], look: [0.15, 2.0, -0.6], fov: 52 },
];
const S5 = ({ t, f }: Ctx) => {
  const press = seg(t, 12.0, 12.18) * (1 - seg(t, 12.35, 12.6)), sent = t > 12.2;
  return (<>
    <Cam t={t} keys={K5} fovKick={[12.53, 14.37]} />
    <Floor1 t={t} f={f} />
    <HeroDesk f={f} form={{ qty: "610,000", price: "¥1", hi: t > 12.53 ? "qty" : undefined, status: sent ? (t > 13.85 ? "SOLD @ ¥1 EACH" : "ORDER SENT") : undefined, statusColor: t > 13.85 ? "#ffd23a" : "#31d46a" }}
      pose={{ mood: "smile", armR: [KB[0], lerp(0.56, KB[1], press)], armRK: 1, lookX: 0.5 }} />
    {t > 14.37 ? <YenCoin p={[SC[0] + 1.1, 2.6, 0.2]} r={0.3} spin={t * 4} /> : null}
  </>);
};

/* =================== S6 15.3 – 19.8  a warning pops up; warnings pop up all the time; he clicks past it =================== */
const K6: Key[] = [
  { t: 15.2, pos: [3.6, 5.2, 4.8], look: [0.3, 1.9, -1.2], fov: 50 },
  { t: 17.3, pos: [2.6, 6.8, 7.0], look: [0, 2.0, -2.5], fov: 56 },
  { t: 19.9, pos: [2.4, 3.6, 4.2], look: [0.5, 2.0, -0.6], fov: 48 },
];
const S6 = ({ t, f }: Ctx) => {
  const w = pop(t, 15.4) * (1 - seg(t, 19.28, 19.4)), reach = seg(t, 18.82, 19.2) * (1 - seg(t, 19.4, 19.7));
  return (<>
    <Cam t={t} keys={K6} fovKick={[15.4]} />
    <Floor1 t={t} f={f} warn={seg(t, 17.25, 18.0) * (1 - seg(t, 18.9, 19.3))} moods={{ arms: t > 17.7 && t < 18.8 ? "shrug" : "hold", armK: 0.7 }} />
    <HeroDesk f={f} form={{ qty: "610,000", price: "¥1", warn: w }} pose={{ mood: w > 0.5 && t < 17.6 ? "worry" : "deadpan", arms: t > 17.7 && t < 18.7 ? "shrug" : undefined, armK: seg(t, 17.7, 17.95) * (1 - seg(t, 18.5, 18.7)), armR: [0.42, 0.72], armRK: reach, lookX: 0.6 }} />
  </>);
};

/* =================== S7/S8 vault: only 14,500 J-Com shares exist ... he sold over forty times that =================== */
const VaultSet: React.FC<{ t: number; board: string; board2: string; red?: number }> = ({ t, board, board2, red = 0 }) => (<>
  <ambientLight intensity={1.2} /><directionalLight position={[3, 10, 6]} intensity={1.1} color="#e8fff8" />
  <Floor kind="tile" a="#2a6a6a" b="#246262" unit={1.4} />
  <WallDoor z={-14} W={34} kind="brick" a="#3a7a7a" b="#347272" base="#123a3a" />
  <CanvasPlane p={[0, 7.4, -13.8]} s={[9, 3.2]} px={[900, 320]} frame={INK} draw={(c, W, H) => { c.fillStyle = red > 0.5 ? "#3a0a10" : "#0e1630"; c.fillRect(0, 0, W, H); c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#9fb4ff"; c.font = "900 64px Inter, Arial"; c.fillText(board, W / 2, H * 0.27); c.fillStyle = red > 0.5 ? "#ff5a6a" : "#ffd23a"; c.font = "900 150px Inter, Arial"; c.fillText(board2, W / 2, H * 0.66); }} />
  <group name="pedestal" userData={solidBox(1.5, 1.5, 1.0)} position={[0, 0, -1]}><Box p={[0, 0.5, 0]} s={[1.5, 1.0, 1.5]} color="#d8c8a0" /><Box p={[0, 1.02, 0]} s={[1.7, 0.06, 1.7]} color="#b89a5a" line={2} /></group>
  <CertStack p={[0, 1.05, -1]} h={0.55} w={0.9} />
  <Glow p={[0, 1.6, -0.6]} r={1.2} color="rgba(255,240,180,1)" o={0.4} />
  {[-12, 12].map((x) => <group key={x}><Box p={[x, 4, -13.5]} s={[0.8, 8, 0.6]} color="#1f5a5a" /><Glow p={[x, 6.5, -13]} r={1.2} color="rgba(180,255,240,1)" o={0.5} /></group>)}
  <Dust t={t} area={[6, 5, 3]} color="rgba(220,255,240,.7)" />
</>);
const CLERK: V3 = [1.9, 0, -0.7];
const K7: Key[] = [
  { t: 19.7, pos: [-1.0, 2.8, 6.4], look: [0.7, 2.0, -1.5], fov: 56 },
  { t: 22.3, pos: [-0.4, 2.6, 5.2], look: [0.7, 2.6, -2], fov: 56 },
  { t: 25.6, pos: [0.2, 2.6, 4.8], look: [0.6, 2.8, -3], fov: 56 },
];
const S7 = ({ t, f }: Ctx) => {
  const n = Math.round(14500 * seg(t, 22.44, 23.6, Easing.out(Easing.quad)));
  return (<>
    <Cam t={t} keys={K7} fovKick={[20.59, 22.44]} />
    <VaultSet t={t} board={t > 21.26 ? "J-COM SHARES THAT EXIST" : "J-COM"} board2={t > 22.44 ? n.toLocaleString("en-US") : "?"} />
    <Person p={CLERK} h={2.3} look={boss} f={f} pose={{ mood: t > 20.59 ? "worry" : "deadpan", arms: t > 21.3 ? "point" : "down", armK: seg(t, 21.3, 21.6), flip: true, lookX: -0.4 }} />
    <Shelf p={[-5, 0, -12.8]} w={3} rows={4} seed={3} wood="#4a3a2a" /><Plant p={[5, 0, -12.6]} />
  </>);
};
const GRID: V3[] = Array.from({ length: 40 }, (_, i) => [-7 + (i % 8) * 2, 0, -4 - Math.floor(i / 8) * 1.9]);
const K8: Key[] = [
  { t: 25.3, pos: [0.4, 2.4, 3.6], look: [0, 1.8, -2], fov: 52 },
  { t: 27.0, pos: [0, 5.5, 8.5], look: [0, 2.8, -6], fov: 58 },
  { t: 28.6, pos: [0, 8.0, 11.5], look: [0, 3.2, -7], fov: 60 },
];
const S8 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K8} impacts={[[26.54, 0.02]]} />
  <VaultSet t={t} board={t > 26.54 ? "HE SOLD" : "SOLD"} board2={t > 26.9 ? "OVER 40x" : "610,000"} red={t > 26.54 ? 1 : 0} />
  {GRID.map((g, i) => <CertStack key={i} p={g} h={3.0 * seg(t, 25.98 + i * 0.03, 26.5 + i * 0.03, Easing.out(Easing.back(1.4)))} w={1.2} color="#f4ecd0" band="#e0182d" />)}
  <Person p={CLERK} h={2.3} look={boss} f={f} pose={{ mood: t > 25.98 ? "shock" : "worry", arms: t > 26.0 ? "head" : "down", armK: seg(t, 26.0, 26.3), squash: t > 25.98 && t < 26.2 ? -0.06 : 0, flip: true, lookX: -0.3 }} />
</>);

/* =================== S9 28.45 – 32.2  the price crashes; he tries to cancel; the order won't cancel =================== */
const K9: Key[] = [
  { t: 28.3, pos: [-2.6, 3.4, 7.4], look: [0, 3.0, -3], fov: 54 },
  { t: 30.0, pos: [-1.8, 2.8, 6.2], look: [0.2, 2.3, -1.0], fov: 52 },
  { t: 32.3, pos: [-1.2, 2.6, 5.5], look: [0.2, 2.2, -1.0], fov: 50 },
];
let THUMB = false; // thumbnail still: wider camera so trader + whole order screen fit
const K9T: Key[] = [{ t: 28, pos: [-0.7, 2.6, 6.6], look: [0.35, 2.25, -1.0], fov: 50 }, { t: 33, pos: [-0.7, 2.6, 6.6], look: [0.35, 2.25, -1.0], fov: 50 }];
const S9 = ({ t, f }: Ctx) => {
  const jab = t > 30.25 ? Math.abs(Math.sin((t - 30.25) * 11)) : 0, failed = t > 31.31;
  return (<>
    <Cam t={t} keys={THUMB ? K9T : K9} impacts={[[28.94, 0.02]]} fovKick={[28.94, 31.31]} />
    <Floor1 t={t} f={f} board={<ChartScreen p={[0, 4.6, -6.8]} s={[6.4, 3.0]} prog={seg(t, 28.61, 29.6, Easing.in(Easing.quad))} label="J-COM" shake={t > 28.94 && t < 29.4 ? Math.sin(t * 60) * 0.03 : 0} />} moods={{ mood: t > 28.94 ? "shock" : "deadpan", lookX: 0 }} />
    <HeroDesk f={f} form={{ qty: "610,000", price: "¥1", hi: "both", bad: failed ? 0.6 + 0.4 * Math.sin(t * 12) : 0, status: !failed && t > 30.25 ? "CANCEL..." : undefined, statusColor: "#ffd23a", err: seg(t, 31.31, 31.5) }}
      pose={{ mood: failed ? "shock" : t > 28.94 ? "worry" : "deadpan", armR: [KB[0], KB[1] + 0.08 * jab], armRK: t > 29.8 ? 1 : 0, sweat: t > 29.0 ? 0.8 : 0, nerv: t > 31.31 ? 0.7 : 0.2, lookX: 0.5 }} />
  </>);
};

/* =================== S10 32.2 – 35.0  a glitch in the exchange's system blocks every attempt =================== */
const RX = [-5.6, -4.2, -2.8, -1.4, 1.4, 2.8, 4.2, 5.6];
const K10: Key[] = [
  { t: 32.1, pos: [-3.2, 3.4, 6.2], look: [0, 2.0, -2], fov: 54 },
  { t: 35.1, pos: [-1.2, 2.8, 5.0], look: [0, 2.0, -2], fov: 50 },
];
const S10 = ({ t, f }: Ctx) => {
  const g = seg(t, 32.33, 32.6), hits = [33.8, 34.12, 34.44, 34.7];
  return (<>
    <Cam t={t} keys={K10} impacts={hits.map((h) => [h, 0.012] as [number, number])} fovKick={[32.33]} />
    <ambientLight intensity={0.9} /><directionalLight position={[2, 9, 6]} intensity={0.9} color="#c8d8ff" />
    <Floor kind="tile" a="#2a2e44" b="#262a3e" unit={1.0} />
    <WallDoor z={-6} W={24} kind="plain" a="#1a1e30" b="#1a1e30" base="#0a0c14" />
    <CanvasPlane p={[0, 5.0, -5.85]} s={[6, 1.6]} px={[600, 160]} frame={INK} draw={(c, W, H) => { c.fillStyle = "#0e1630"; c.fillRect(0, 0, W, H); c.textAlign = "center"; c.textBaseline = "middle"; c.font = "900 70px Inter, Arial";
      if (g > 0.5) { for (let i = 0; i < 6; i++) { c.fillStyle = `rgba(255,${40 + i * 30},60,.5)`; c.fillRect(0, ((t * 400 + i * 47) % H), W, 6); } c.fillStyle = "#ff3a4a"; c.fillText(Math.sin(t * 25) > 0 ? "SYSTEM ERROR" : "SYST#M ERR0R", W / 2 + Math.sin(t * 31) * 8, H / 2); } else { c.fillStyle = "#9fb4ff"; c.fillText("EXCHANGE", W / 2, H / 2); } }} />
    {RX.map((x, i) => <Rack key={i} p={[x, 0, -2.4]} t={t} glitch={g} seed={i} />)}
    {RX.map((x, i) => <Rack key={"b" + i} p={[x * 1.1, 0, -4.6]} t={t + 1} glitch={g} seed={i + 4} />)}
    <Rack p={[0, 0, -2.4]} t={t} glitch={g} seed={9} />
    {g > 0.5 ? <Glow p={[0, 2.2, -1.7]} r={1.6} color="rgba(255,30,40,1)" o={0.35 + 0.15 * Math.sin(t * 20)} /> : null}
    {hits.map((h, i) => { const a = seg(t, h - 0.45, h, Easing.linear), b = seg(t, h, h + 0.5, Easing.out(Easing.quad)); if (t < h - 0.45 || t > h + 0.5) return null;
      const p: V3 = t < h ? [lerp(-4.5, -0.1, a), lerp(2.6, 1.9 + i * 0.25, a) + Math.sin(a * Math.PI) * 0.4, lerp(3.0, -1.75, a)] : [lerp(-0.1, -2.2 + i * 1.3, b), 1.9 + i * 0.25 - b * 1.8 + Math.sin(b * Math.PI) * 0.6, lerp(-1.75, 1.6, b)];
      return <group key={i}><Envelope p={p} rot={[0, 0.3, t < h ? 0 : b * 4]} s={0.9} />{t > h && t < h + 0.12 ? <Glow p={[0, 1.9 + i * 0.25, -1.7]} r={0.8} color="rgba(255,80,80,1)" o={0.8} /> : null}</group>; })}
    <Person p={[2.1, 0, 0.6]} h={2.3} look={looks[3]} f={f} pose={{ mood: g > 0.5 ? "worry" : "deadpan", arms: t > 33.4 ? "head" : "down", armK: seg(t, 33.4, 33.7), flip: true, lookX: -0.5 }} />
  </>);
};

/* =================== S11 35.0 – 39.05  traders across Tokyo pounce on shares that don't even exist =================== */
const K11: Key[] = [
  { t: 34.9, pos: [0, 8.6, 9.5], look: [0, 1.5, -3.2], fov: 56 },
  { t: 37.0, pos: [1.6, 6.2, 7.6], look: [0, 2.0, -3.0], fov: 54 },
  { t: 39.2, pos: [2.4, 4.8, 6.4], look: [0, 2.2, -2.6], fov: 52 },
];
const S11 = ({ t, f }: Ctx) => {
  const jump = (i: number) => { const s = 36.34 + i * 0.07, k = clamp((t - s) / 0.55); return k > 0 && k < 1 ? Math.sin(k * Math.PI) * 0.6 : 0; };
  const ghostO = t > 38.03 && t < 38.6 ? 0.35 + 0.65 * Math.abs(Math.sin(t * 22)) : 1;
  const tgt = BG_DESKS.map((d, i): V3 => [d[0] + (i % 2 ? 0.3 : -0.3), 2.0, d[2] - 1.5]);
  return (<>
    <Cam t={t} keys={K11} />
    <Floor1 t={t} f={f} people={false} />
    {BG_DESKS.map((d, i) => { const p: V3 = [tgt[i][0], jump(i), tgt[i][2]]; return <Person key={i} p={p} sy={0} h={2.3} look={looks[i]} f={f + i * 11} pose={{ mood: t > 36.34 ? "grin" : "smile", arms: t > 36.2 ? "up" : "hold", armK: seg(t, 36.2, 36.45), squash: jump(i) > 0 ? -0.05 : 0, lookX: i < 2 ? 0.4 : -0.4 }} />; })}
    {[[-7.6, -0.6], [7.4, -0.6]].map(([x, z], i) => <group key={i}><Desk p={[x, 0, z]} w={2.2} d={1.0} top="#c8d0e4" leg="#5a6488" /><Person p={[x, jump(i + 4), z - 1.2]} sy={0} h={2.2} look={looks[(i + 2) % 4]} f={f + 40 + i} pose={{ mood: "grin", arms: t > 36.2 ? "up" : "hold", armK: seg(t, 36.2, 36.45) }} /></group>)}
    <HeroDesk f={f} form={{ qty: "610,000", price: "¥1", hi: "both", bad: 0.8 }} pose={{ mood: "gulp", sweat: 0.6, lookX: 0 }} />
    {Array.from({ length: 18 }, (_, j) => { const i = j % 6, st = 36.89 + j * 0.1, k = seg(t, st, st + 0.6, io); if (k <= 0 || k >= 1) return null;
      const to: V3 = i < 4 ? tgt[i] : [i === 4 ? -7.6 : 7.4, 2.0, -1.8], from: V3 = [SC[0], SC[1], SC[2] + 0.3];
      return <GhostCert key={j} p={[lerp(from[0], to[0], k), lerp(from[1], to[1], k) + Math.sin(k * Math.PI) * 1.4, lerp(from[2], to[2], k)]} s={0.8} o={ghostO} />; })}
    {t > 37.5 ? BG_DESKS.map((d, i) => <GhostCert key={"h" + i} p={[tgt[i][0], 3.0 + jump(i), tgt[i][2] + 0.3]} s={0.7} o={ghostO} />) : null}
  </>);
};

/* =================== S12 39.05 – 41.7  Mizuho now owes stock it can never deliver (empty crate) =================== */
const K12: Key[] = [
  { t: 38.9, pos: [0.4, 5.4, 4.4], look: [0, 0.6, -0.2], fov: 52 },
  { t: 41.9, pos: [0.2, 3.2, 5.6], look: [0, 1.6, -0.4], fov: 52 },
];
const S12 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K12} fovKick={[40.86]} />
  <ambientLight intensity={1.2} /><directionalLight position={[-4, 9, 6]} intensity={1.1} color="#fff0d0" />
  <Floor kind="plank" a="#8a6a42" b="#80623c" unit={1.0} />
  <WallDoor z={-4.5} W={22} kind="brick" a="#a8583a" b="#a05236" base="#3a1a10" door={{ x: 4.2, w: 2.8, h: 4 }} />
  <Shelf p={[-4.6, 0, -4.0]} w={2.6} rows={4} seed={2} wood="#5a3a22" />
  {[[-3.2, -2.8], [3.4, -3.0]].map(([x, z], i) => <group key={i} name="box" userData={solidBox(1, 1, 1)} position={[x, 0, z]}><Box p={[0, 0.5, 0]} s={[1, 1, 1]} color="#c89a5a" /><Box p={[0, 1.4, 0]} s={[0.8, 0.8, 0.8]} color="#b88a4a" /></group>)}
  <Crate p={[0, 0, 0]} label="J-COM SHARES" />
  <Glow p={[0, 0.5, 0]} r={0.6} color="rgba(0,0,0,1)" o={0} />
  <Person p={[-2.0, 0, -0.3]} h={2.4} look={hero} f={f} pose={{ mood: t > 40.86 ? "gulp" : "worry", arms: t > 40.86 ? "shrug" : "down", armK: seg(t, 40.86, 41.1), sweat: 0.7, lookX: 0.5, hunch: 0.3 }} />
  <Person p={[2.1, 0, -0.3]} h={2.4} look={looks[0]} f={f} pose={{ mood: t > 39.73 ? "angry" : "deadpan", arms: "point", armK: seg(t, 39.73, 40.0), flip: true, lookX: -0.4 }} />
  <Person p={[3.3, 0, -1.6]} h={2.3} look={looks[2]} f={f + 5} pose={{ mood: "angry", arms: t > 40.2 ? "chest" : "down", armK: seg(t, 40.2, 40.5), flip: true }} />
</>);

/* =================== S13 41.7 – 46.05  the dust settles: the mistake costs about 40 billion yen =================== */
const K13: Key[] = [
  { t: 41.6, pos: [-0.6, 2.6, 3.4], look: [-0.6, 2.2, -1.4], fov: 48 },
  { t: 44.0, pos: [0, 3.6, 7.0], look: [0, 3.0, -3], fov: 54 },
  { t: 46.2, pos: [0, 4.6, 9.6], look: [0, 3.8, -5], fov: 56 },
];
const S13 = ({ t, f }: Ctx) => {
  const n = Math.round(40 * seg(t, 44.77, 45.55, Easing.out(Easing.quad)));
  const board = <CanvasPlane p={[0, 4.6, -6.8]} s={[6.4, 3.0]} px={[960, 450]} frame="#2b3350" draw={(c, W, H) => { c.fillStyle = "#1a0a12"; c.fillRect(0, 0, W, H); c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#ff9aa6"; c.font = "900 90px Inter, Arial"; c.fillText("LOSS", W / 2, H * 0.24); c.fillStyle = "#ff3a4a"; c.font = "900 150px Inter, Arial"; c.fillText(t > 44.77 ? `¥${n} BILLION` : t > 43.75 ? "¥ ..." : "", W / 2, H * 0.64); }} />;
  return (<>
    <Cam t={t} keys={K13} fovKick={[44.77]} />
    <Floor1 t={t} f={f} board={board} dark={0.25} moods={{ mood: "worry", arms: "down" }} />
    <HeroDesk f={f} form={{ qty: "610,000", price: "¥1", hi: "both", bad: 0.7 }} pose={{ mood: "worry", hunch: seg(t, 42.3, 43.0) * 0.6, arms: t > 43.75 ? "head" : "down", armK: seg(t, 43.75, 44.05), lookX: 0 }} />
    <Person p={[2.6, 0, -1.6]} h={2.6} look={boss} f={f} pose={{ mood: t > 44.77 ? "angry" : "deadpan", arms: t > 44.77 ? "point" : "chest", armK: 1, flip: true, lookX: -0.5 }} />
    <Dust t={t} n={30} area={[7, 7, 4]} color="rgba(230,220,200,.8)" fall />
  </>);
};

/* =================== S14 46.05 – 48.75  hundreds of millions of dollars, gone in minutes =================== */
const K14: Key[] = [
  { t: 45.9, pos: [0.8, 3.2, 8.2], look: [0, 2.2, -1.2], fov: 58 },
  { t: 48.9, pos: [0.2, 3.4, 7.2], look: [-0.3, 2.4, -1.4], fov: 56 },
];
const BR: V3[] = Array.from({ length: 14 }, (_, i) => [-0.9 + (i % 4) * 0.6, 1.21 + Math.floor(i / 4) * 0.23, -0.2 + ((i * 3) % 2) * 0.36]);
const S14 = ({ t, f }: Ctx) => (<>
  <Cam t={t} keys={K14} fovKick={[46.12, 47.77]} />
  <ambientLight intensity={1.25} /><directionalLight position={[3, 9, 6]} intensity={1.1} color="#fff4e0" />
  <Floor kind="plank" a="#6a4a32" b="#62442e" unit={1.0} />
  <WallDoor z={-3.6} W={22} kind="wood" a="#3a4a7a" b="#364574" base="#1a2040" />
  <WindowCity p={[-2.2, 3.4, -3.45]} s={[3.2, 2.6]} />
  <Clock p={[2.6, 4.4, -3.45]} r={0.7} t={t} speed={40} />
  <Frame p={[5.0, 3.6, -3.5]} s={[1.2, 1.4]} art={1} /><Plant p={[-5.2, 0, -3.0]} /><Cabinet p={[5.0, 0, -3.0]} w={1.2} h={2.0} color="#5a6488" />
  <Desk p={[0, 0, 0]} w={3.0} d={1.2} top="#7a4a2a" leg="#4a2414" />
  {BR.map((b, i) => { const st = 46.12 + i * 0.14, k = seg(t, st, st + 0.7, Easing.in(Easing.quad)); if (k >= 1) return null;
    const to: V3 = [-2.2 + Math.sin(i) * 0.6, 3.4 + Math.cos(i) * 0.5, -3.2];
    return <CashBrick key={i} p={[lerp(b[0], to[0], k), lerp(b[1], to[1], k) + Math.sin(k * Math.PI) * 0.8, lerp(b[2], to[2], k)]} rot={[k * 5, k * 3 + i, 0]} s={1 - k * 0.7} />; })}
  <Person p={[1.9, 0, -1.3]} h={2.6} look={boss} f={f} pose={{ mood: "shock", arms: t > 46.4 ? "head" : "down", armK: seg(t, 46.4, 46.7), lookX: -0.6, flip: true }} />
  <Person p={[-1.9, 0, 0.9]} h={2.5} look={hero} f={f} pose={{ mood: "gulp", sweat: 0.8, lookX: 0.5, hunch: 0.4 }} />
</>);

/* =================== S15 48.75 – end  all because one man typed two numbers in the wrong boxes =================== */
const K15: Key[] = [
  { t: 48.6, pos: [-1.2, 3.6, 8.0], look: [0.1, 2.0, -1.0], fov: 54 },
  { t: 50.6, pos: [-0.3, 2.8, 6.6], look: [0.15, 2.0, -0.6], fov: 52 },
  { t: 52.2, pos: [0.1, 2.5, 5.7], look: [0.15, 2.1, -0.6], fov: 50 },
];
const S15 = ({ t, f }: Ctx) => {
  const red = t > 50.9 ? 0.6 + 0.4 * Math.sin(t * 9) : 0;
  return (<>
    <Cam t={t} keys={K15} fovKick={[50.15, 50.9]} />
    <Floor1 t={t} f={f} people={false} dark={0.85} />
    <HeroDesk f={f} form={{ qty: "610,000", price: "¥1", hi: t > 50.15 ? "both" : undefined, bad: red }} pose={{ mood: "worry", arms: t > 49.29 ? "head" : "down", armK: seg(t, 49.29, 49.6), hunch: 0.5, lookX: 0.4 }} />
    <Glow p={[SC[0], SC[1], SC[2] + 0.2]} r={1.6} color={red ? "rgba(255,60,60,1)" : "rgba(120,160,255,1)"} o={0.45} />
    <HangLamp p={[-0.4, 6.0, -0.6]} color="#2b3350" o={1} />
  </>);
};

export const JC_FRAMES = 1561;
const CUTS = [0, 2.72, 5.8, 10.4, 12.0, 15.3, 19.8, 25.45, 28.45, 32.2, 35.0, 39.05, 41.7, 46.05, 48.75, JC_FRAMES / 30];
const TINT = ["rgba(255,190,120,.05)", "rgba(80,120,220,.05)", "rgba(80,120,220,.04)", "rgba(80,120,220,.05)", "rgba(80,200,120,.04)", "rgba(255,200,40,.05)", "rgba(40,200,180,.05)", "rgba(220,40,40,.06)", "rgba(220,40,40,.07)", "rgba(200,20,40,.1)", "rgba(80,200,255,.06)", "rgba(255,160,80,.05)", "rgba(120,90,60,.12)", "rgba(80,200,120,.05)", "rgba(20,30,90,.15)"];
export const JCom: React.FC<{ noCaps?: boolean; thumb?: boolean }> = ({ noCaps, thumb }) => {
  THUMB = !!thumb;
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15];
  const tr = ["ghost", "whip", "zoom", "ghost", "flash", "ghost", "whip", "ghost", "flash", "zoom", "whip", "ghost", "ghost", "zoom", "ghost"] as const;
  const bg = ["#8a8a92", "#3a4a7a", "#3a4a7a", "#3a4a7a", "#3a4a7a", "#3a4a7a", "#2a6a6a", "#2a6a6a", "#3a4a7a", "#1a1e30", "#3a4a7a", "#8a6a42", "#3a4a7a", "#6a4a32", "#0e1630"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
