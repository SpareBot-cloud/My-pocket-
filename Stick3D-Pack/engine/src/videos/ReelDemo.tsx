// 10 s style demo of the opt-in "reel" look (bright outdoor diorama, white faces, aviator cap + scarf, tank, 3D title, two-tone caption). Silent.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Look } from "../style/puppet";
import { Person, seg, lerp, V3 } from "../style/kit";
import { Cam, Key } from "../style/extra";
import { SkyDay, Cloud, Field, Tree, Tank, TANK_HULL, Title3D, ReelCaption } from "../style/reel";
import { Scene } from "./NvidiaV4";

export const RD_FRAMES = 300;
type Ctx = { t: number; f: number };
const W = "#ffffff";
const hero: Look = { skin: W, body: "#2f86b8", outfit: "shirt", aviator: "#7a4a24", scarf: "#f2b51e", shoe: "#6a4626" };
const officer: Look = { skin: W, body: "#7a6440", outfit: "suit", shirt: "#e8e2cc", tie: "#3a2a16", hat: "#4a4630", mustache: "#2a1a10", shoe: "#3a2a16" };
const soldier: Look = { skin: W, body: "#5a6442", outfit: "shirt", hat: "#4a5040", shoe: "#3a2a16" };
const crew: Look = { skin: W, body: "#26282a", outfit: "leather", aviator: "#2a2c2e", shoe: "#111" };
const World: React.FC<{ t: number; tankX: number; tankZ: number; yaw?: number }> = ({ t, tankX, tankZ, yaw = 0 }) => (<>
  <SkyDay t={t} />
  {[[-7, 7, -26, 2.2], [6, 9, -30, 2.6], [12, 6, -24, 1.8], [-14, 9.5, -32, 2.4]].map(([x, y, z, s], i) => <Cloud key={i} p={[x, y, z]} s={s} t={t} />)}
  <Field />
  <Tree p={[-4.6, 0, -5.5]} s={1.2} /><Tree p={[5.2, 0, -8]} s={1.4} /><Tree p={[-7, 0, -10]} s={1.5} /><Tree p={[8, 0, -4]} s={1.1} />
  <Tank p={[tankX, 0, tankZ]} yaw={yaw} roll={tankX * 2} />
  <Person p={[tankX - 0.45, TANK_HULL, tankZ]} h={1.5} look={crew} f={0} pose={{ mood: "deadpan", lookX: 0.5, t: t * 30 }} shadow={false} />
</>);

/* S1 0–5.2: hero cheers, officer + soldier, tank parked behind */
const K1: Key[] = [{ t: 0, pos: [0.4, 1.6, 6.0], look: [0.3, 1.6, -2], fov: 50 }, { t: 5.3, pos: [0.1, 1.4, 4.6], look: [0, 1.7, -2], fov: 48 }];
const S1 = ({ t, f }: Ctx) => {
  const up = seg(t, 0.4, 0.8);
  return (<>
    <Cam t={t} keys={K1} />
    <World t={t} tankX={1.9} tankZ={-4.4} yaw={0.3} />
    <Person p={[-1.7, 0, -1.0]} h={2.3} look={officer} f={f + 7} pose={{ mood: "smile", lookX: 0.6, arms: "chest", armK: 0.7 }} />
    <Person p={[1.8, 0, -1.6]} h={2.2} look={soldier} f={f + 3} pose={{ mood: "grin", lookX: -0.5, flip: true }} />
    <Person p={[0, 0, 0]} h={2.6} look={hero} f={f} pose={{ mood: "laugh", armR: [0.3, lerp(0.45, 0.8, up)], armL: [-0.3, lerp(0.45, 0.8, up)], armRK: up, armLK: up, squash: Math.max(0, Math.sin(t * 9)) * 0.04 * up }} />
  </>);
};
/* S2 5.2–10: tank rolls in along the road, hero turns to look, shocked */
const K2: Key[] = [{ t: 5.0, pos: [4.6, 0.9, 4.2], look: [-0.6, 1.4, -2], fov: 54 }, { t: 10.2, pos: [3.6, 1.1, 3.0], look: [-0.8, 1.5, -2.2], fov: 50 }];
const S2 = ({ t, f }: Ctx) => {
  const tx = lerp(-8, -1.8, seg(t, 5.2, 8.4)), turn = t > 6.6;
  return (<>
    <Cam t={t} keys={K2} impacts={[[8.4, 0.01]]} />
    <World t={t} tankX={tx} tankZ={-4.2} />
    <Person p={[1.6, 0, -1.4]} h={2.2} look={soldier} f={f + 3} pose={{ mood: turn ? "shock" : "smile", lookX: -0.8, flip: true, arms: turn ? "head" : "down", armK: seg(t, 6.6, 6.9) }} />
    <Person p={[0.6, 0, 0.6]} h={2.6} look={hero} f={f} pose={{ mood: turn ? "shock" : "laugh", lookX: -0.8, flip: true, arms: turn ? "point" : "down", armK: turn ? seg(t, 6.6, 6.9) : 1, ...(turn ? {} : { armR: [0.3, 0.8] as [number, number], armL: [-0.3, 0.8] as [number, number] }), tilt: turn ? -0.06 : 0 }} />
  </>);
};

export const ReelDemo: React.FC = () => {
  const t = useCurrentFrame() / 30;
  return (<AbsoluteFill style={{ background: "#000" }}>
    <Scene first start={0} end={5.2} bg="#8cc4f4">{(c) => <S1 {...c} />}</Scene>
    <Scene start={5.2} end={10} trans="whip" bg="#8cc4f4">{(c) => <S2 {...c} />}</Scene>
    {t < 5.2 ? <Title3D text="1944" t={t} t0={0.15} /> : <Title3D text="18,000 FT" t={t} t0={5.35} size={118} top={120} />}
    {t < 5.2 ? <ReelCaption words="HE FELL" t={t} t0={1.4} /> : <ReelCaption words="NO PARACHUTE" t={t} t0={6.0} size={62} />}
  </AbsoluteFill>);
};
