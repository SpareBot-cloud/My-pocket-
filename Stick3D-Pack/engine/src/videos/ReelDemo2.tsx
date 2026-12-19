// 10 s demo v2 of the opt-in reel 3D look: real 3D characters with soft shadows, textured world, depth of field, punchy cuts. Silent.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Key } from "../style/extra";
import { seg, lerp } from "../style/kit";
import { Person3, Look3, Ground, Tufts, Fence, Cottage, Tree3, Cloud3, Smoke, Tank3, TANK3_HULL, Hedgehog, Shot } from "../style/reel3d";
import { Title3D, ReelCaption } from "../style/reel";

export const RD2_FRAMES = 300;
const hero: Look3 = { coat: "#3f8fc0", trim: "#2a6a94", pants: "#1c1a18", boots: "#6a4426", glove: "#7a4e2a", aviator: "#7a4a24", scarf: "#f6c838" };
const officer: Look3 = { coat: "#7a6a48", belt: "#4a3220", pants: "#3a3226", boots: "#2a1e14", peak: "#6a5e40" };
const soldier: Look3 = { coat: "#5e6848", belt: "#3a2a1a", pants: "#4a503a", boots: "#2a1e14", helmet: "#4e5642" };
const crew: Look3 = { coat: "#2a2c2e", aviator: "#2a2c2e", glove: "#2a2c2e" };
const NEAR = -7; // sharp layer up to here, blurred beyond
const Far = ({ t }: { t: number }) => (<>
  <Ground z0={NEAR} z1={-90} /><Tufts n={260} z0={NEAR} z1={-30} />
  {[[-11, 10, -40, 2.4], [6, 12, -46, 3], [16, 9, -38, 2], [-20, 13, -50, 2.8], [0, 15, -60, 3.2]].map(([x, y, z, s], i) => <Cloud3 key={i} p={[x, y, z]} s={s} t={t} />)}
  <Cottage p={[-6.5, 0, -12]} rotY={0.35} /><Cottage p={[6.8, 0, -15]} rotY={-0.4} wall="#e8dcc0" roof="#7a3a26" /><Cottage p={[-2.5, 0, -22]} w={5} wall="#f0e8d8" />
  <Tree3 p={[-10, 0, -16]} s={1.6} /><Tree3 p={[10.5, 0, -11]} s={1.4} /><Tree3 p={[3, 0, -26]} s={1.8} /><Tree3 p={[-4, 0, -9]} s={1.2} />
  <Smoke p={[-4.5, 0, -14]} t={t} fire s={1.1} /><Smoke p={[8.5, 0, -19]} t={t + 1.3} s={1.4} /><Smoke p={[1.2, 0, -30]} t={t + 2} fire s={1.6} />
</>);
const Near = ({ t, tankX, children }: { t: number; tankX: number; children: React.ReactNode }) => (<>
  <Ground z0={12} z1={NEAR} /><Tufts n={200} z0={4} z1={NEAR} s={0.7} />
  <Fence x={-3.4} z0={8} z1={NEAR} /><Hedgehog p={[3.6, 0, -3.2]} rotY={0.4} /><Hedgehog p={[-4.4, 0, -5.5]} rotY={1.1} />
  <Tank3 p={[tankX, 0, -4.4]} yaw={0.15} roll={tankX * 1.6} />
  <Person3 p={[tankX - 0.55, TANK3_HULL, -4.4]} h={1.6} look={crew} t={t} pose={{ mood: "grit", armR: 0.3, yaw: 0.3 }} />
  {children}
</>);

/* A 0–3.3: hero cheers + hops, crew around, tank parked */
const KA: Key[] = [{ t: 0, pos: [0.3, 1.5, 6.4], look: [0.2, 1.5, -2], fov: 46 }, { t: 3.4, pos: [0.1, 1.35, 5.0], look: [0.1, 1.55, -2], fov: 44 }];
/* B 3.3–6.4: low close-up of the hero, smile drops to shock */
const KB: Key[] = [{ t: 3.3, pos: [0.9, 1.2, 4.6], look: [0.05, 1.8, 0], fov: 42 }, { t: 6.5, pos: [0.5, 1.3, 3.8], look: [0.0, 1.85, 0], fov: 40 }];
/* C 6.4–10: wide side angle, tank rolls up the road, everyone reacts */
const KC: Key[] = [{ t: 6.3, pos: [5.6, 1.4, 5.2], look: [-0.6, 1.3, -2.4], fov: 50 }, { t: 10.1, pos: [4.6, 1.6, 4.0], look: [-0.8, 1.4, -2.6], fov: 47 }];

export const ReelDemo2: React.FC = () => {
  const t = useCurrentFrame() / 30;
  const hopA = (tt: number) => Math.abs(Math.sin(tt * 7.5)) * 0.18 * seg(tt, 0.3, 0.6);
  return (<AbsoluteFill style={{ background: "#9cc8f0" }}>
    <Shot start={0} end={3.3} keys={KA} punch={false} back={(tt) => <Far t={tt} />} front={(tt) => <Near t={tt} tankX={2.3}>
      <Person3 p={[-1.6, 0, -1.2]} h={2.3} look={officer} t={tt} pose={{ mood: "smile", yaw: 0.35, armR: lerp(0.1, 2.3, seg(tt, 0.8, 1.1)), armL: 0.15 }} />
      <Person3 p={[1.5, 0, -1.6]} h={2.2} look={soldier} t={tt + 1} pose={{ mood: "laugh", yaw: -0.3, armL: 0.4, armR: 0.4, hop: hopA(tt + 0.2) * 0.6 }} />
      <Person3 p={[0, 0, 0]} h={2.5} look={hero} t={tt} pose={{ mood: "laugh", armR: lerp(0.15, 2.6, seg(tt, 0.3, 0.6)), armL: lerp(0.15, 2.6, seg(tt, 0.3, 0.6)), hop: hopA(tt), lean: Math.sin(tt * 7.5) * 0.04 }} />
    </Near>} />
    <Shot start={3.3} end={6.4} keys={KB} back={(tt) => <Far t={tt} />} front={(tt) => <Near t={tt} tankX={2.3}>
      <Person3 p={[1.5, 0, -1.6]} h={2.2} look={soldier} t={tt + 1} pose={{ mood: tt > 4.6 ? "shock" : "smile", yaw: -0.3 }} />
      <Person3 p={[0, 0, 0]} h={2.5} look={hero} t={tt} pose={{ mood: tt > 4.6 ? "shock" : "smile", yaw: 0.2, armR: tt > 4.6 ? lerp(0.15, 2.0, seg(tt, 4.6, 4.8)) : 0.15, armFwdR: tt > 4.6 ? 0.9 : 0, armL: tt > 4.6 ? lerp(0.15, 2.0, seg(tt, 4.6, 4.8)) : 0.15, hop: tt > 4.6 && tt < 4.9 ? Math.sin(seg(tt, 4.6, 4.9) * Math.PI) * 0.12 : 0 }} />
    </Near>} />
    <Shot start={6.4} end={10} keys={KC} impacts={[[8.6, 0.012]]} back={(tt) => <Far t={tt} />} front={(tt) => { const tx = lerp(-9, -1.6, seg(tt, 6.4, 8.6)); return <Near t={tt} tankX={tx}>
      <Person3 p={[-1.4, 0, 0.8]} h={2.3} look={officer} t={tt} pose={{ mood: "grit", yaw: -0.9, armR: 1.55, armFwdR: 0.4 }} />
      <Person3 p={[1.6, 0, -1.4]} h={2.2} look={soldier} t={tt + 1} pose={{ mood: "shock", yaw: -0.8, armL: 2.4, armR: 2.4 }} />
      <Person3 p={[0.6, 0, 1.2]} h={2.5} look={hero} t={tt} pose={{ mood: "shock", yaw: -0.7, look: -1, armL: 0.5, armR: 0.5, hop: tt > 8.6 && tt < 8.9 ? Math.sin(seg(tt, 8.6, 8.9) * Math.PI) * 0.15 : 0 }} />
    </Near>; }} />
    {t < 3.3 ? <Title3D text="1944" t={t} t0={0.15} /> : t < 6.4 ? <Title3D text="18,000 FT" t={t} t0={3.4} size={118} top={120} /> : null}
    {t < 3.3 ? <ReelCaption words="HE FELL" t={t} t0={1.3} /> : t < 6.4 ? <ReelCaption words="WITHOUT A PARACHUTE" t={t} t0={4.6} size={54} /> : <ReelCaption words="AND LIVED" t={t} t0={7.0} />}
  </AbsoluteFill>);
};
