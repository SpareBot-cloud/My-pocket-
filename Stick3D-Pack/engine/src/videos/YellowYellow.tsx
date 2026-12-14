// "Yellow-Yellow" (Adirondack black bear who opened bear-proof food canisters, 2007) — 9:16 720x1280 30fps, 15 scenes, timed on Arghya's voiceover.
// In-world text only: kiosk ADIRONDACK MOUNTAINS / NEW YORK + calendar 2007, ranger board YELLOW-YELLOW, blueprint latches 1 / 2,
// final kiosk WARNING / DON'T RELY ON YOUR / BEAR CANISTER HERE. The bear is cute and gentle: no violence.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Easing, Audio, staticFile } from "remotion";
import { Box, Cyl, Ball, CanvasPlane, Shadow, INK } from "../style/toon";
import { Look } from "../style/puppet";
import { Person, Lights, Desk, Calendar, Grade, seg, lerp, clamp, V3 } from "../style/kit";
import { Floor, WallDoor, Glow, Plant, Shelf, Lamp, Cabinet, Dust, Frame, Shaft } from "../style/props";
import { Cam, Key, Stars } from "../style/extra";
import { Pine } from "../style/eagle";
import { Bear, BearO, Canister, Food, Wrapper, Tent, Bush, Boulder, Log, Campfire, Kiosk, PawPrint, Fence } from "../style/bear";
import { Scene } from "./NvidiaV4";
import { Captions } from "../Main";

type Ctx = { t: number; f: number };
const io = Easing.inOut(Easing.sin);
const pop = Easing.out(Easing.back(2.2));
const WALK = 3.4;
const camperA: Look = { skin: "#f3ddc6", body: "#e8683a", outfit: "hoodie", shirt: "#e8683a", hair: "short", hairColor: "#3a2a1a", hat: "#2a6a9a", shoe: "#3a2a1a" };
const camperB: Look = { skin: "#d8a880", body: "#3a8a5a", outfit: "shirt", shirt: "#f0c030", hair: "bob", hairColor: "#1a1008", hat: "#f0c030", shoe: INK };
const ranger: Look = { skin: "#e8c4a0", body: "#6a7a3a", outfit: "shirt", shirt: "#c8b888", hair: "short", hairColor: "#5a3a1a", hat: "#8a6a3a", badge: "#ffd21a", shoe: "#3a2a1a" };
const eng: Look = { skin: "#f3ddc6", body: "#f4f4f0", outfit: "blazer", shirt: "#4a7ac8", tie: "#c8202a", hair: "swept", hairColor: "#2a1a10", glasses: true, hat: "#4a7ac8", shoe: INK };
const BH = 2.0; // Yellow-Yellow sprite height (tiny bear)
const YY = (o: BearO): BearO => ({ tags: true, ...o });
/* world point of the bear's tooth tip (sit=0, rear=0) for a bear at bp with sprite height h and head tilt */
const tooth = (bp: V3, h: number, head: number): V3 => { const u = h / 512; return [bp[0] + (120 + 86 * Math.cos(head) - 46 * Math.sin(head)) * u, bp[1] + (123 - 86 * Math.sin(head) - 46 * Math.cos(head)) * u, bp[2]]; };
const sky = (top = "#5a9ad8", bottom = "#f4e0b8", n = 0, t = 0) => <Stars p={[0, 8, -45]} s={[120, 60]} t={t} top={top} bottom={bottom} n={n} />;
const Forest: React.FC<{ night?: boolean; dusk?: boolean; seed?: number }> = ({ night, dusk, seed = 0 }) => (<>
  <Floor kind="carpet" a={night ? "#2a3a2a" : "#5a6a32"} b={night ? "#26362a" : "#52622e"} />
  {[[-8, -6], [-5.5, -9], [6.5, -7.5], [9, -10], [-11, -12], [3, -13], [-2.5, -15], [12, -14], [-14, -9]].map(([x, z], i) => <Pine key={i} p={[x + ((i + seed) % 3) * 0.4, 0, z]} s={1.4 + ((i + seed) % 3) * 0.35} />)}
  {[[-30, 14, -42], [-8, 18, -46], [16, 15, -44], [34, 12, -42]].map(([x, h, z], i) => <Cyl key={"m" + i} p={[x, h / 2 - 1, z]} rt={0.4} rb={h * 0.9} h={h} color={night ? "#1e2a44" : dusk ? "#6a5a8a" : "#6a8ab8"} line={2} />)}
</>);
const night = (t: number) => sky("#0a1030", "#2a3a6a", 120, t);

/* S1 0 – 1.97  one tooth presses down. click. (close-up) */
const B1: V3 = [-0.8, 0, 0];
const head1 = (t: number) => lerp(-0.15, 0.1, seg(t, 0.25, 1.55, io)) + seg(t, 1.6, 1.7) * 0.015;
const S1 = ({ t }: Ctx) => {
  const tp = tooth(B1, BH, 0.1), press = seg(t, 1.45, 1.63), flash = Math.max(0, 1 - Math.abs(t - 1.65) * 5);
  return (<>
    <Cam t={t} keys={[{ t: 0, pos: [0.9, 0.55, 1.9], look: [0.0, 0.3, -0.1], fov: 40 }, { t: 2.1, pos: [0.4, 0.4, 1.3], look: [tp[0] - 0.05, 0.27, -0.1], fov: 34 }]} fovKick={[1.63]} />
    <Lights warm="#fff0d0" />
    {sky()}
    <Forest />
    <Canister p={[tp[0], 0, -0.12]} s={0.32} press={press} />
    <Bear p={B1} h={BH} res={2.5} o={YY({ head: head1(t), mouth: 0.6, mood: "focus" })} />
    <Shadow p={[B1[0] + 0.3, 0, 0]} r={0.7} o={0.35} />
    <Bush p={[-2.2, 0, -1.6]} s={0.9} /><Boulder p={[1.8, 0, -1.4]} />
    {flash > 0 ? <Glow p={[tp[0], 0.28, 0.05]} r={0.25} color="rgba(255,255,220,1)" o={flash * 0.8} /> : null}
  </>);
};

/* S2 1.97 – 5.73  a lid that has stumped thousand-pound grizzlies begins to turn */
const S2 = ({ t }: Ctx) => {
  const gz = seg(t, 2.6, 3.1, pop), turn = seg(t, 4.7, 5.7, io) * 1.4, scratch = Math.sin(t * 9) * 0.5 + 0.5;
  return (<>
    <Cam t={t} keys={[{ t: 1.8, pos: [0.2, 1.2, 3.4], look: [0.2, 0.6, -1], fov: 46 }, { t: 3.4, pos: [0.0, 2.2, 7.6], look: [0.1, 1.5, -2], fov: 54 }, { t: 4.6, pos: [0.1, 1.6, 5.4], look: [0.2, 0.8, -1], fov: 50 }, { t: 5.9, pos: [0.3, 0.9, 2.4], look: [0.2, 0.4, -0.2], fov: 42 }]} />
    <Lights warm="#ffe8c8" />
    {sky("#4a8ad0", "#f4d8b0")}
    <Forest seed={2} />
    <Boulder p={[0.2, 0, -0.2]} s={[1.1, 0.35, 0.9]} />
    <Canister p={[0.2, 0.2, -0.2]} s={0.42} turn={turn} />
    {gz > 0 ? <group><Bear p={[-2.0, 0, -2.6]} h={3.2 * gz} o={{ grizzly: true, sit: 1, mood: "puzzled", look: 1 }} /><Shadow p={[-1.9, 0, -2.6]} r={1.1} o={0.35 * gz} /></group> : null}
    {gz > 0 ? <Bear p={[2.1, 0, -3.0]} h={3.0 * gz} o={{ grizzly: true, sit: 1, mood: "angry", flip: true, mouth: 0.2 + scratch * 0.2 }} /> : null}
    <Pine p={[-4.6, 0, -4.0]} s={1.1} /><Bush p={[4.2, 0, -1.4]} />
  </>);
};

/* S3 5.73 – 9.40  it is 2007, deep in New York's Adirondack Mountains */
const S3 = ({ t, f }: Ctx) => {
  const cal = seg(t, 6.05, 6.35, pop), wx = lerp(-4.2, -1.6, seg(t, 5.8, 8.2, Easing.linear)), walking = t < 8.2;
  return (<>
    <Cam t={t} keys={[{ t: 5.5, pos: [-1.0, 3.6, 6.8], look: [0.0, 3.2, -2], fov: 50 }, { t: 7.6, pos: [0.4, 2.8, 7.4], look: [0.2, 2.4, -2], fov: 52 }, { t: 9.6, pos: [1.6, 4.0, 9.6], look: [0.6, 3.2, -6], fov: 58 }]} />
    <Lights warm="#ffe2b0" />
    {sky("#3a7ad0", "#f8d8a8")}
    <Forest seed={1} />
    <Kiosk p={[0.8, 0, -2.2]} draw={(c, W, H) => { c.fillStyle = "#2f5a34"; c.fillRect(0, 0, W, H); c.strokeStyle = "#f4ecd8"; c.lineWidth = 8; c.strokeRect(14, 14, W - 28, H - 28);
      c.fillStyle = "#f4ecd8"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "900 66px Inter, Arial"; c.fillText("ADIRONDACK", W / 2, 110); c.fillText("MOUNTAINS", W / 2, 186);
      c.font = "800 44px Inter, Arial"; c.fillText("NEW YORK", W / 2, 290); }} />
    {cal > 0 ? <group position={[2.95, 2.7, -2.1]} scale={cal}><Calendar p={[0, 0, 0]} month="JULY" day="2007" s={0.95} /></group> : null}
    <Person p={[wx, 0, -0.6]} h={2.4} look={camperA} f={f} pose={{ walk: wx * WALK, speed: walking ? 1 : 0, mood: "smile", arms: "hold", armK: 0.4, lookX: 0.6 }} />
    <Box p={[wx - 0.32, 1.35, -0.66]} s={[0.4, 0.62, 0.3]} color="#c8402a" line={2} />
    <Boulder p={[3.6, 0, -0.6]} /><Bush p={[-3.6, 0, -2.4]} />
  </>);
};

/* S4 9.40 – 12.07  campers are finding their food vaults raided */
const S4 = ({ t, f }: Ctx) => {
  const sh = seg(t, 11.15, 11.45, pop);
  return (<>
    <Cam t={t} keys={[{ t: 9.2, pos: [-2.6, 2.6, 5.6], look: [0, 1.0, -1], fov: 50 }, { t: 11.1, pos: [-0.4, 2.1, 5.0], look: [0.2, 1.1, -0.8], fov: 50 }, { t: 12.3, pos: [-0.2, 2.0, 4.6], look: [0.0, 1.2, -0.8], fov: 48 }]} fovKick={[11.15]} />
    <Lights warm="#ffe8c8" />
    {sky("#6aa0d8", "#f8e4c0")}
    <Forest seed={3} />
    <Tent p={[-2.6, 0, -2.6]} rotY={0.35} /><Campfire p={[2.6, 0, -1.8]} t={t} on={0} /><Log p={[2.6, 0, -3.0]} />
    <Canister p={[0.2, 0, -0.3]} s={0.45} open={1} empty tip={0} />
    <Canister p={[1.0, 0.16, -0.7]} s={0.45} open={1} empty tip={Math.PI / 2} rotY={0.4} />
    {[[0.7, -0.1, 0.4], [-0.5, 0.2, 1.4], [0.3, 0.4, 2.2], [1.4, 0.1, 0.9]].map(([x, z, r], i) => <Wrapper key={i} p={[x, 0.02, z]} r={r} color={i % 2 ? "#e85a8a" : "#f0c030"} />)}
    {[[-0.9, 0.5], [-1.3, 0.9], [-1.0, 1.4]].map(([x, z], i) => <PawPrint key={i} p={[x, 0, z]} r={0.5} s={0.8} />)}
    <Person p={[-1.1, 0, -1.0]} h={2.4} look={camperB} f={f} pose={{ mood: sh > 0.1 ? "shock" : "worry", arms: sh > 0.1 ? "head" : "chest", armK: sh > 0.1 ? sh : 0.6, lookX: 0.7, squash: -0.06 * sh }} />
    <Person p={[2.5, 0, -0.9]} h={2.4} look={camperA} f={f} pose={{ mood: sh > 0.1 ? "gulp" : "deadpan", arms: "shrug", armK: seg(t, 10.2, 10.6), lookX: -0.7, flip: true }} />
  </>);
};

/* S5 12.07 – 16.30  built to keep bears out. test bears attacked one and lost. */
const S5 = ({ t, f }: Ctx) => {
  const hit = (a: number) => Math.max(0, 1 - Math.abs(t - a) * 6), whack = hit(14.4) + hit(14.95) + hit(15.4), lost = seg(t, 15.65, 16.0, pop);
  const roll = seg(t, 14.4, 15.6, Easing.linear);
  return (<>
    <Cam t={t} keys={[{ t: 11.9, pos: [0, 3.0, 7.6], look: [0, 1.2, -2], fov: 52 }, { t: 14.2, pos: [0.4, 2.4, 6.6], look: [0.4, 1.2, -2], fov: 52 }, { t: 16.4, pos: [0.0, 2.2, 6.0], look: [0.2, 1.2, -2.4], fov: 50 }]} impacts={[[14.4, 0.05], [14.95, 0.05], [15.4, 0.05]]} />
    <Lights warm="#fff0d8" />
    {sky("#7ab0e0", "#e8f0f0")}
    <Floor kind="carpet" a="#8a7a5a" b="#827252" />
    <Fence p={[0, 0, -5.2]} w={14} h={2.2} />
    {[-8, -4, 5, 9].map((x, i) => <Pine key={i} p={[x, 0, -8 - (i % 2) * 2]} s={1.5} />)}
    <Canister p={[1.5 + roll * 0.25, 0.16, -2.2]} s={0.6} tip={Math.PI / 2} rotY={roll * 3} />
    <Bear p={[-0.6, 0, -2.6]} h={3.6} o={{ grizzly: true, rear: lost > 0 ? 0 : seg(t, 13.6, 14.1) * (1 - seg(t, 15.5, 15.7)), sit: lost, mood: lost > 0 ? "sleepy" : "angry", mouth: whack * 0.6, paw: [330, -40], pawK: lost > 0 ? 0 : whack }} />
    <Shadow p={[-0.1, 0, -2.6]} r={1.1} o={0.35} />
    <Person p={[3.4, 0, -0.4]} h={2.5} look={eng} f={f} pose={{ mood: lost > 0 ? "grin" : "worry", arms: lost > 0 ? "up" : "hold", armK: lost > 0 ? lost : 0.7, lookX: -0.8, flip: true }} />
    <Box p={[3.12, 1.3, -0.35]} s={[0.36, 0.48, 0.04]} color="#f4ecd8" line={2} />
    <Cabinet p={[5.6, 0, -2.4]} w={1.2} h={1.4} color="#8a929a" /><Boulder p={[-4.0, 0, -1.6]} />
    {whack > 0.3 ? <Dust t={t} n={8} area={[0.8, 0.4, 0.4]} color="rgba(210,190,150,.9)" /> : null}
  </>);
};

/* S6 16.30 – 17.60  so who is getting in? (night, two eyes in a bush) */
const S6 = ({ t }: Ctx) => {
  const eyes = seg(t, 16.6, 16.8) * (1 - seg(t, 17.2, 17.25) * 0.9 + seg(t, 17.3, 17.35) * 0.9);
  return (<>
    <Cam t={t} keys={[{ t: 16.1, pos: [0.0, 1.4, 4.4], look: [0, 0.8, -1.5], fov: 46 }, { t: 17.8, pos: [0.0, 1.1, 3.2], look: [0, 0.8, -1.5], fov: 40 }]} />
    <ambientLight intensity={0.9} /><directionalLight position={[3, 6, 4]} intensity={0.6} color="#8aa8ff" />
    {night(t)}
    <Forest night />
    <Canister p={[0.9, 0, -0.4]} s={0.45} />
    <Tent p={[-2.8, 0, -1.8]} rotY={0.4} color="#8a4a3a" />
    <Bush p={[-0.2, 0, -1.6]} s={1.3} color="#1e4a2a" />
    {eyes > 0 ? [-0.18, 0.18].map((x) => <Ball key={x} p={[-0.2 + x, 0.95, -0.85]} r={0.07} s={[1, eyes, 1]} color="#fff6c0" />) : null}
    <Glow p={[-0.2, 0.95, -0.8]} r={0.6} color="rgba(255,240,170,1)" o={0.25 * eyes} />
  </>);
};

/* S7 17.60 – 23.83  clues point to an unlikely thief: a tiny, extremely shy female bear wearing two yellow ear tags */
const S7 = ({ t, f }: Ctx) => {
  const peek = seg(t, 19.55, 20.0, pop), hide = seg(t, 20.05, 20.5, io) * (1 - seg(t, 21.4, 21.9, io)), bx = lerp(1.6, 1.3, peek) + hide * 0.75;
  return (<>
    <Cam t={t} keys={[{ t: 17.4, pos: [-2.2, 3.4, 4.4], look: [-0.6, 0.0, -0.6], fov: 50 }, { t: 19.3, pos: [-0.6, 2.0, 4.6], look: [0.6, 0.6, -1.4], fov: 46 }, { t: 21.6, pos: [0.4, 1.4, 3.6], look: [1.2, 0.8, -1.6], fov: 42 }, { t: 23.9, pos: [0.8, 1.0, 0.6], look: [0.85, 0.85, -1.7], fov: 34 }]} />
    <Lights warm="#ffe8c0" />
    {sky("#5a9ad8", "#f8e8c8")}
    <Forest seed={4} />
    {[[-1.6, 0.6], [-1.1, 0.2], [-0.6, -0.2], [-0.1, -0.6], [0.4, -1.0], [0.9, -1.3]].map(([x, z], i) => <PawPrint key={i} p={[x, 0, z]} r={0.7} s={0.75} />)}
    <Person p={[-2.5, 0, 0.4]} h={2.5} look={ranger} f={f} pose={{ mood: peek > 0.3 ? "smile" : "deadpan", arms: "point", armK: seg(t, 18.0, 18.4) * (1 - seg(t, 20.5, 21)), lookX: 0.8, hunch: 0.6 }} />
    <Pine p={[3.2, 0, -3.4]} s={1.1} />
    <Bear p={[bx, 0, -1.7]} h={BH} o={YY({ mood: hide > 0.4 ? "shy" : "calm", look: -1, blush: 0.6, flip: true, sit: 0.3, head: 0.15 * hide })} />
    <Shadow p={[bx, 0, -1.7]} r={0.5} o={0.3} />
    <Bush p={[2.2, 0, -1.1]} s={0.75} /><Boulder p={[-3.6, 0, -2.2]} /><Bush p={[-1.2, 0, -3.4]} />
  </>);
};

/* S8 23.83 – 25.23  her name is Yellow-Yellow (ranger station board) */
const S8 = ({ t, f }: Ctx) => {
  const w = seg(t, 24.35, 24.85, Easing.linear);
  return (<>
    <Cam t={t} keys={[{ t: 23.6, pos: [-0.6, 2.4, 4.2], look: [0.2, 2.3, -2], fov: 48 }, { t: 25.4, pos: [0.4, 2.5, 3.4], look: [0.4, 2.4, -2], fov: 44 }]} />
    <Lights warm="#ffe0b0" />
    <Floor kind="plank" a="#9a6a3a" b="#8a5e34" />
    <WallDoor z={-2.6} W={22} kind="wood" a="#a8784a" b="#9a6c42" base="#4a2a14" />
    <CanvasPlane p={[0.4, 2.4, -2.5]} s={[2.6, 1.8]} px={[520, 360]} frame="#5a3a1e" draw={(c, W, H) => {
      c.fillStyle = "#c8a870"; c.fillRect(0, 0, W, H); for (let i = 0; i < 40; i++) { c.fillStyle = "rgba(90,60,30,.25)"; c.fillRect((i * 97) % W, (i * 53) % H, 4, 4); }
      c.save(); c.translate(140, 150); c.rotate(-0.06); c.fillStyle = "#fff"; c.fillRect(-90, -100, 180, 190); c.fillStyle = "#8ac0e0"; c.fillRect(-78, -88, 156, 140);
      c.fillStyle = "#2c2622"; c.beginPath(); c.arc(0, -10, 46, 0, 7); c.fill(); c.beginPath(); c.arc(-36, -50, 18, 0, 7); c.arc(36, -50, 18, 0, 7); c.fill();
      c.fillStyle = "#ffd21a"; c.fillRect(-44, -40, 14, 22); c.fillRect(30, -40, 14, 22); c.fillStyle = "#c89a6a"; c.beginPath(); c.ellipse(0, 6, 22, 16, 0, 0, 7); c.fill();
      c.fillStyle = "#fff"; c.beginPath(); c.arc(-17, -20, 8, 0, 7); c.arc(17, -20, 8, 0, 7); c.fill(); c.fillStyle = INK; c.beginPath(); c.arc(-17, -19, 4, 0, 7); c.arc(17, -19, 4, 0, 7); c.fill(); c.restore();
      c.fillStyle = "#e0182d"; c.beginPath(); c.arc(140, 50, 10, 0, 7); c.fill();
      c.save(); c.beginPath(); c.rect(250, 0, 20 + w * (W - 250), H); c.clip(); c.fillStyle = INK; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "900 50px Inter, Arial";
      c.fillText("YELLOW-", 385, 140); c.fillText("YELLOW", 385, 200); c.font = "700 28px Inter, Arial"; c.fillText("BLACK BEAR", 385, 265); c.restore();
    }} />
    <Person p={[-1.7, 0, -1.3]} h={2.5} look={ranger} f={f} pose={{ mood: "smile", armR: [0.42, 0.78], armRK: seg(t, 23.9, 24.3) * (1 - seg(t, 24.9, 25.2)), lookX: 0.6 }} />
    <Shelf p={[3.6, 0, -2.2]} w={1.6} rows={4} seed={5} wood="#5a3a1e" /><Plant p={[-3.4, 0, -2.0]} /><Lamp p={[2.4, 0, -2.1]} />
  </>);
};

/* S9 25.23 – 30.20  no trainer, no instructions, just trial-and-error learning, one stolen dinner at a time */
const S9 = ({ t, f }: Ctx) => {
  const n = clamp((t - 28.4) / 0.45, 0, 4), dk = seg(t, 28.4, 28.8, io) * (1 - seg(t, 29.6, 30.0, io)), moon = seg(t, 28.4, 30.2, Easing.linear);
  const tryK = (t - 26.9) * 3.2, tr = t > 26.9 && t < 28.0;
  const flop = seg(t, 27.6, 27.9, pop) * (1 - seg(t, 28.0, 28.3));
  return (<>
    <Cam t={t} keys={[{ t: 25.0, pos: [-0.8, 1.6, 4.4], look: [0.4, 0.6, -0.6], fov: 46 }, { t: 27.8, pos: [0.0, 1.3, 3.4], look: [0.6, 0.5, -0.6], fov: 42 }, { t: 30.4, pos: [0.6, 2.4, 5.4], look: [0.6, 1.2, -1.6], fov: 50 }]} />
    <ambientLight intensity={lerp(1.55, 0.9, dk)} /><directionalLight position={[4, 8, 5]} intensity={lerp(1.3, 0.5, dk)} color={dk > 0.5 ? "#9ab8ff" : "#fff0d8"} />
    {dk > 0.5 ? night(t) : sky("#5a9ad8", "#f8e0b8")}
    <Forest seed={5} night={dk > 0.5} />
    {t > 28.4 ? <Ball p={[lerp(-6, 6, moon), 6 + Math.sin(moon * Math.PI) * 2, -20]} r={0.8} color={dk > 0.5 ? "#f4f0d0" : "#ffe27a"} /> : null}
    <Person p={[-3.0, 0, -2.4]} h={2.4} look={ranger} f={f} pose={{ mood: "deadpan", arms: "chest", armK: 0.7, lookX: 0.6 }} />
    <Box p={[-3.3, 1.2, -2.35]} s={[0.4, 0.5, 0.04]} color="#f4ecd8" line={2} />
    {t < 28.4 ? <>
      <Canister p={[0.95 + (tr ? Math.sin(tryK) * 0.06 : 0), 0, -0.4]} s={0.4} tip={flop * 0.4} turn={tr ? Math.sin(tryK * 0.7) * 0.4 : 0} />
      <Bear p={[0.0, 0, -0.5]} h={BH} o={YY({ mood: t < 26.9 ? "puzzled" : flop > 0.3 ? "puzzled" : "focus", sit: t < 26.9 ? 0.7 : 0, head: tr ? 0.15 + Math.sin(tryK) * 0.1 : 0, mouth: tr ? 0.4 : 0, paw: [190, -80], pawK: tr ? 0.5 + Math.sin(tryK) * 0.5 : 0, look: 1 })} />
    </> : <>
      {Array.from({ length: Math.floor(n) + 1 }, (_, i) => <Canister key={i} p={[1.6 + i * 0.45, i === Math.floor(n) ? 0 : 0.14, -0.6 - (i % 2) * 0.4]} s={0.36} open={1} empty={i < Math.floor(n)} tip={i === Math.floor(n) ? 0 : Math.PI / 2} rotY={i * 0.8} />)}
      <Food p={[1.1, 0, -0.3]} s={0.7} k={1 - (n % 1)} />
      <Bear p={[0.1, 0, -0.5]} h={BH} o={YY({ mood: "happy", sit: 1, chew: t * 14, mouth: 0.1 })} />
    </>}
    <Shadow p={[0.3, 0, -0.5]} r={0.6} o={0.3} />
    <Bush p={[-1.4, 0, -1.6]} s={0.8} /><Tent p={[3.6, 0, -2.8]} rotY={-0.4} />
  </>);
};

/* S10 30.20 – 33.47  she pushes the latch with her tooth, twists the lid, and feasts */
const B10: V3 = [-0.8, 0, 0];
const S10 = ({ t }: Ctx) => {
  const tp = tooth(B10, BH, 0.1), down = seg(t, 30.5, 30.95, io) * (1 - seg(t, 31.4, 31.7, io)), press = seg(t, 30.85, 31.0);
  const turn = seg(t, 31.7, 32.5, io) * 2.2, open = seg(t, 32.55, 32.9, pop), eat = t > 32.9;
  return (<>
    <Cam t={t} keys={[{ t: 30.0, pos: [0.6, 0.5, 1.6], look: [tp[0] - 0.1, 0.27, -0.1], fov: 36 }, { t: 31.8, pos: [1.0, 0.7, 1.9], look: [tp[0] - 0.1, 0.3, -0.1], fov: 40 }, { t: 33.6, pos: [0.2, 0.9, 2.8], look: [0.0, 0.45, -0.1], fov: 46 }]} fovKick={[30.95]} />
    <Lights warm="#ffd8a8" />
    {sky("#4a6ab8", "#f8b880")}
    <Forest seed={6} dusk />
    <Canister p={[tp[0], 0, -0.12]} s={0.32} press={press * (1 - open)} turn={turn} open={open} food={!eat} />
    {eat ? <Food p={[tp[0] + 0.05, 0, 0.15]} s={0.55} /> : null}
    <Bear p={B10} h={BH} res={2.5} o={YY(eat ? { mood: "happy", head: 0.35, chew: t * 16, mouth: 0.2 } : { head: lerp(-0.1, 0.1, down) + (t > 31.7 ? Math.sin(turn * 3) * 0.04 : 0), mouth: 0.6 * Math.max(down, t > 31.6 && t < 32.6 ? 1 : 0), mood: "focus", paw: [215, -40], pawK: t > 31.6 && t < 32.6 ? 1 : 0 })} />
    <Shadow p={[B10[0] + 0.3, 0, 0]} r={0.7} o={0.35} />
    <Campfire p={[-2.4, 0, -2.6]} t={t} /><Tent p={[2.4, 0, -3.0]} rotY={-0.3} />
  </>);
};

/* S11 33.47 – 37.63  the company fights back with a second latch. now it takes two precise moves. */
const S11 = ({ t, f }: Ctx) => {
  const l2 = seg(t, 34.7, 35.1, pop), n1 = seg(t, 36.2, 36.45, pop), n2 = seg(t, 36.5, 36.75, pop);
  return (<>
    <Cam t={t} keys={[{ t: 33.3, pos: [-1.4, 2.6, 4.4], look: [0.2, 1.3, -1.2], fov: 48 }, { t: 35.3, pos: [0.2, 2.1, 3.0], look: [0.4, 1.3, -1.2], fov: 42 }, { t: 37.8, pos: [1.2, 2.8, 4.4], look: [1.4, 2.4, -2.4], fov: 46 }]} />
    <Lights warm="#e8f0ff" />
    <Floor kind="tile" a="#cfd8e0" b="#c0cad4" />
    <WallDoor z={-2.8} W={22} kind="plain" a="#3a5a8a" b="#34527e" base="#1e2e48" />
    <CanvasPlane p={[1.8, 2.6, -2.7]} s={[2.4, 1.8]} px={[480, 360]} frame="#d8e0e8" draw={(c, W, H) => {
      c.fillStyle = "#1a4a8a"; c.fillRect(0, 0, W, H); c.strokeStyle = "rgba(255,255,255,.15)"; c.lineWidth = 1; for (let x = 0; x < W; x += 24) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); } for (let y = 0; y < H; y += 24) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
      c.strokeStyle = "#eaf4ff"; c.lineWidth = 5; c.strokeRect(150, 120, 180, 210); c.strokeRect(138, 90, 204, 34);
      const num = (x: number, k: number, s: string) => { if (k <= 0) return; c.save(); c.translate(x, 60); c.scale(k, k); c.fillStyle = "#ffd21a"; c.beginPath(); c.arc(0, 0, 30, 0, 7); c.fill(); c.fillStyle = INK; c.font = "900 40px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(s, 0, 2); c.restore(); };
      c.fillStyle = "#eaf4ff"; c.fillRect(165, 96, 30, 22); if (l2 > 0) { c.fillStyle = "#ffd21a"; c.fillRect(285, 96, 30, 22); }
      num(180, n1, "1"); num(300, n2, "2");
    }} />
    <Desk p={[-0.4, 0, -0.9]} w={2.4} d={1.1} top="#c8d0d8" leg="#6a7a8a" />
    <Canister p={[-0.4, 1.12, -0.9]} s={0.7} latches={l2 > 0 ? 2 : 1} rotY={Math.PI * 0.85 + seg(t, 35.2, 36.0, io) * Math.PI} />
    {l2 > 0 && l2 < 1 ? <Glow p={[-0.4, 1.75, -1.15]} r={0.4} color="rgba(255,220,80,1)" o={0.6 * (1 - l2)} /> : null}
    <Person p={[-2.2, 0, -1.4]} h={2.5} look={eng} f={f} pose={{ mood: l2 > 0.5 ? "grin" : "deadpan", armR: [0.5, 0.6], armRK: (1 - seg(t, 35.2, 35.5)) * 0.9, lookX: 0.7 }} />
    <Cabinet p={[-4.2, 0, -2.2]} color="#8a96b8" /><Lamp p={[3.6, 0, -2.0]} /><Plant p={[-3.0, 0, -2.3]} />
    <Shaft p={[0, 3.5, -1]} s={[3, 5]} color="220,235,255" o={0.12} />
  </>);
};

/* S12 37.63 – 39.43  surely no bear can manage that. */
const S12 = ({ t, f }: Ctx) => {
  const x = lerp(-0.2, -1.6, seg(t, 38.5, 39.5, Easing.linear)), walking = t > 38.5;
  return (<>
    <Cam t={t} keys={[{ t: 37.4, pos: [0.6, 1.6, 4.2], look: [0.2, 1.1, -1], fov: 46 }, { t: 39.6, pos: [-0.2, 1.9, 4.8], look: [-0.2, 1.1, -1], fov: 50 }]} />
    <Lights warm="#ffd8a8" />
    {sky("#4a6ab8", "#f8b880")}
    <Forest seed={7} dusk />
    <Canister p={[0.9, 0, -0.6]} s={0.42} latches={2} />
    <Person p={[x, 0, -0.9]} h={2.5} look={eng} f={f} pose={{ walk: walking ? -x * WALK : undefined, speed: walking ? 1 : 0, flip: walking, mood: "grin", arms: walking ? "down" : "chest", armK: 0.8, lookX: walking ? -0.6 : 0.6, tilt: walking ? 0 : -0.06 }} />
    <Tent p={[-3.2, 0, -2.8]} rotY={0.4} /><Bush p={[2.6, 0, -1.8]} />
    <Bush p={[3.6, 0, -2.6]} s={1.2} />
  </>);
};

/* S13 39.43 – 43.23  Yellow-Yellow presses the first. turns. presses the second. click. */
const B13: V3 = [-0.8, 0, 0];
const S13 = ({ t }: Ctx) => {
  const tp = tooth(B13, BH, 0.1), p1 = seg(t, 39.9, 40.1), turn = seg(t, 40.9, 41.5, io) * Math.PI, p2 = seg(t, 41.95, 42.15) , open = seg(t, 42.8, 43.1, pop);
  const down = Math.max(seg(t, 39.6, 40.0, io) * (1 - seg(t, 40.4, 40.7, io)), seg(t, 41.6, 42.0, io) * (1 - seg(t, 42.6, 42.8, io)));
  return (<>
    <Cam t={t} keys={[{ t: 39.2, pos: [0.4, 0.45, 1.3], look: [tp[0] - 0.1, 0.27, -0.1], fov: 36 }, { t: 41.5, pos: [0.9, 0.6, 1.6], look: [tp[0] - 0.1, 0.27, -0.1], fov: 36 }, { t: 43.4, pos: [0.3, 0.9, 2.6], look: [0.1, 0.4, -0.1], fov: 44 }]} fovKick={[40.05, 42.1, 42.8]} />
    <ambientLight intensity={1.0} /><directionalLight position={[3, 6, 4]} intensity={0.8} color="#9ab8ff" />
    {night(t)}
    <Forest night seed={8} />
    <Canister p={[tp[0], 0, -0.12]} s={0.32} latches={2} press={p1 * (1 - seg(t, 40.5, 40.7))} turn={turn} press2={p2} open={open} food={open < 1} />
    {open > 0.9 ? <Food p={[tp[0] + 0.1, 0, 0.15]} s={0.5} /> : null}
    <Bear p={B13} h={BH} res={2.5} o={YY(open > 0.5 ? { mood: "happy", head: 0.2 } : { head: lerp(-0.1, 0.1, down), mouth: 0.6 * down + (t > 40.7 && t < 41.6 ? 0.3 : 0), mood: "focus", paw: [215, -40], pawK: t > 40.7 && t < 41.6 ? 1 : 0 })} />
    <Shadow p={[B13[0] + 0.3, 0, 0]} r={0.7} o={0.35} />
    {[40.05, 42.1].map((a) => { const fl = Math.max(0, 1 - Math.abs(t - a) * 6); return fl > 0 ? <Glow key={a} p={[tp[0], 0.28, 0.05]} r={0.22} color="rgba(255,255,220,1)" o={fl * 0.8} /> : null; })}
    <Tent p={[1.8, 0, -2.6]} rotY={-0.3} color="#8a4a3a" />
  </>);
};

/* S14 43.23 – 45.47  finally, the company does the unthinkable */
const S14 = ({ t, f }: Ctx) => {
  const sigh = seg(t, 43.7, 44.1, io), write = seg(t, 44.6, 45.4, Easing.linear);
  return (<>
    <Cam t={t} keys={[{ t: 43.0, pos: [-1.0, 2.4, 4.6], look: [0, 1.4, -1.2], fov: 48 }, { t: 45.6, pos: [0.2, 2.0, 3.4], look: [0.2, 1.2, -1.2], fov: 42 }]} />
    <Lights warm="#e8f0ff" />
    <Floor kind="tile" a="#cfd8e0" b="#c0cad4" />
    <WallDoor z={-2.8} W={22} kind="plain" a="#3a5a8a" b="#34527e" base="#1e2e48" />
    <Desk p={[0.2, 0, -0.9]} w={2.6} d={1.1} top="#c8d0d8" leg="#6a7a8a" />
    {[[-0.7, 0], [-0.25, 0.4], [0.2, 0]].map(([x, r], i) => <Canister key={i} p={[x, 1.12, -1.0 - i * 0.05]} s={0.42} latches={2} open={1} empty rotY={r} />)}
    <Box p={[0.9, 1.12, -0.7]} s={[0.6, 0.02, 0.42]} color="#fbf6ea" line={2} />
    <Box p={[0.9, 1.14, -0.7 + 0.15 - write * 0.3]} s={[0.4, 0.01, 0.03]} color={INK} line={0} />
    <Person p={[0.4, 0, 0.6]} h={2.5} look={eng} f={f} pose={{ mood: sigh > 0.5 ? "worry" : "shock", arms: write > 0 ? "hold" : "head", armK: write > 0 ? 0.8 : 1 - sigh * 0.5, lookX: -0.2, hunch: sigh, sweat: 0.4 }} />
    <Frame p={[-2.6, 2.8, -2.7]} s={[1.2, 0.9]} art={1} /><Cabinet p={[3.4, 0, -2.2]} color="#8a96b8" /><Plant p={[-3.4, 0, -2.3]} />
  </>);
};

/* S15 45.47 – end  it warns campers not to rely on its own bear vault in her woods */
const S15 = ({ t, f }: Ctx) => {
  const post = seg(t, 45.6, 46.0, pop), read = seg(t, 46.2, 46.6), peek = seg(t, 48.2, 48.6, pop);
  return (<>
    <Cam t={t} keys={[{ t: 45.3, pos: [0.0, 2.8, 5.8], look: [0.0, 2.2, -2], fov: 50 }, { t: 47.4, pos: [0.4, 2.6, 6.4], look: [0.4, 1.8, -2], fov: 52 }, { t: 49.4, pos: [3.0, 1.4, 3.4], look: [3.6, 0.8, -1.3], fov: 46 }]} />
    <Lights warm="#ffc890" />
    {sky("#4a5aa8", "#f4a870")}
    <Forest seed={9} dusk />
    <Kiosk p={[-0.2, 0, -2.4]} draw={(c, W, H) => { c.fillStyle = "#2f5a34"; c.fillRect(0, 0, W, H);
      if (post > 0) { c.save(); c.translate(W / 2, H / 2); c.scale(post, post); c.fillStyle = "#fbf6ea"; c.fillRect(-250, -150, 500, 300); c.fillStyle = "#e0182d"; c.fillRect(-250, -150, 500, 80);
        c.fillStyle = "#fff"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "900 56px Inter, Arial"; c.fillText("WARNING", 0, -108);
        c.fillStyle = INK; c.font = "900 38px Inter, Arial"; c.fillText("DON'T RELY ON YOUR", 0, -20); c.fillText("BEAR CANISTER", 0, 34); c.fillText("IN THESE WOODS", 0, 88); c.restore(); } }} />
    <Person p={[-2.4, 0, -0.9]} h={2.4} look={camperA} f={f} pose={{ mood: read > 0.5 ? "shock" : "deadpan", arms: read > 0.5 ? "head" : "down", armK: read, lookX: 0.6, squash: -0.04 * read }} />
    <Person p={[1.9, 0, -0.9]} h={2.4} look={camperB} f={f} pose={{ mood: read > 0.5 ? "gulp" : "smile", arms: "chest", armK: read * 0.8, lookX: -0.6, flip: true, sweat: read * 0.5 }} />
    <Pine p={[3.0, 0, -2.6]} s={1.0} />
    <Bear p={[lerp(5.2, 3.9, peek), 0, -1.3]} h={BH} o={YY({ flip: true, mood: peek > 0.5 ? "happy" : "shy", sit: 0.4, blush: 0.6, chew: t > 48.6 ? t * 10 : 0 })} />
    <Shadow p={[lerp(5.4, 4.1, peek), 0, -1.3]} r={0.5} o={0.3 * peek} />
    <Canister p={[0.9, 0, 0.2]} s={0.4} latches={2} /><Tent p={[-4.2, 0, -3.0]} rotY={0.4} /><Bush p={[5.6, 0, -2.6]} />
  </>);
};

export const YY_FRAMES = 1478;
const CUTS = [0, 1.97, 5.73, 9.4, 12.07, 16.3, 17.6, 23.83, 25.23, 30.2, 33.47, 37.63, 39.43, 43.23, 45.47, YY_FRAMES / 30];
const TINT = ["rgba(255,200,120,.04)", "rgba(255,180,100,.05)", "rgba(255,210,140,.04)", "rgba(255,200,120,.04)", "rgba(120,200,255,.04)", "rgba(40,80,200,.08)", "rgba(255,220,150,.04)", "rgba(255,190,110,.05)", "rgba(255,200,120,.04)", "rgba(255,150,80,.06)", "rgba(120,180,255,.05)", "rgba(255,150,80,.06)", "rgba(40,80,200,.08)", "rgba(120,180,255,.05)", "rgba(255,140,70,.07)"];
export const YellowYellow: React.FC<{ noCaps?: boolean }> = ({ noCaps }) => {
  const f = useCurrentFrame(), t = f / 30;
  const si = Math.max(0, CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]));
  const S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15];
  const tr = ["ghost", "zoom", "whip", "flash", "ghost", "flash", "whip", "zoom", "ghost", "zoom", "whip", "ghost", "zoom", "flash", "whip"] as const;
  const bg = ["#5a9ad8", "#4a8ad0", "#3a7ad0", "#6aa0d8", "#7ab0e0", "#0a1030", "#5a9ad8", "#a8784a", "#5a9ad8", "#4a6ab8", "#3a5a8a", "#4a6ab8", "#0a1030", "#3a5a8a", "#4a5aa8"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("mix.wav")} />
      {S.map((Sc, i) => <Scene key={i} first={i === 0} start={CUTS[i]} end={CUTS[i + 1]} bg={bg[i]} trans={tr[i]}>{(c) => <Sc t={c.t} f={c.f} />}</Scene>)}
      <Grade t={t} shaft={false} tint={TINT[si]} />
      {noCaps ? null : <Captions />}
    </AbsoluteFill>
  );
};
void Ball; void Cyl;
