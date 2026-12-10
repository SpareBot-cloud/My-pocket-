// Props for "The Vasa" (Stockholm 1628): the warship (hull profile, two gun decks of open gunports with bronze muzzles,
// gilded stern with crown, three masts with sails, Swedish flags), heel/sink controls, water pouring in through gunports;
// harbour sea with moving wave stripes; deck cannon on carriage (solid), crate (solid), barrel (solid), mast (solid);
// rowing boat, seaweed, fish; blank letter + quill; Swedish flag canvas.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, solidBox, solidRound } from "./kit";
import { Extrude } from "./extra";

export const WOOD = "#5a3418", GOLD = "#e0a82e", RED = "#a8202a", SEA = "#2f6fa8";
const drawFlag = (c: CanvasRenderingContext2D, W: number, H: number) => { c.fillStyle = "#1f5aa8"; c.fillRect(0, 0, W, H); c.fillStyle = "#ffc928"; c.fillRect(W * 0.3, 0, W * 0.14, H); c.fillRect(0, H * 0.42, W, H * 0.18); };
export const Flag: React.FC<{ p: V3; s?: number; t: number; rot?: V3 }> = ({ p, s = 1, t, rot }) => (
  <group position={p} rotation={rot} scale={s}><Cyl p={[0, -0.5, 0]} rt={0.03} h={1.6} color="#d8c8a0" line={1} />
    <group position={[0, 0.05, 0]} rotation={[0, Math.sin(t * 2.2) * 0.25, 0]}><CanvasPlane p={[0.55, 0, 0]} s={[1.1, 0.7]} px={[160, 100]} draw={drawFlag} /></group></group>
);

/* hull side profile (x: bow +, y: up from keel); extruded across the beam */
const HULL: [number, number][] = [[-5.2, 0], [4.6, 0], [6.4, 2.9], [5.6, 3.0], [4.4, 2.7], [-4.2, 2.7], [-4.9, 4.4], [-6.2, 4.6], [-6.0, 1.2]];
const PORTS_LO = [-3.4, -2.4, -1.4, -0.4, 0.6, 1.6, 2.6, 3.5], PORTS_HI = [-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0];
/* The Vasa. roll > 0 heels her to +z (the side the camera usually sees). sail 0 = furled, 1 = set; billow = wind.
   pour 0..1 = water rushing in through the lower gunports. mast 0..1 = how much of the masts is left (broken on the seabed). */
export const Ship: React.FC<{ p: V3; yaw?: number; roll?: number; pitch?: number; s?: number; t: number; sail?: number; billow?: number; pour?: number; mast?: number; flags?: boolean }> = ({ p, yaw = 0, roll = 0, pitch = 0, s = 1, t, sail = 1, billow = 0.2, pour = 0, mast = 1, flags = true }) => {
  const PIV = 1.3;
  return (
    <group position={p} rotation={[0, yaw, 0]} scale={s} name="vasa">
      <group position={[0, PIV, 0]} rotation={[roll, 0, pitch]}><group position={[0, -PIV, 0]}>
        <Extrude pts={HULL} depth={3.0} color={WOOD} />
        <Extrude pts={[[-4.25, 2.7], [4.4, 2.7], [4.4, 2.95], [-4.25, 2.95]]} depth={3.15} color={RED} line={3} />
        {[1.05, 2.35].map((y) => <Box key={y} p={[-0.2, y, 0]} s={[9.6, 0.08, 3.06]} color={GOLD} line={2} />)}
        <Box p={[-0.4, 2.71, 0]} s={[8.6, 0.02, 2.9]} color="#c89a62" line={1} />
        {/* gunports both sides: dark hole, red lid hinged up, bronze muzzle */}
        {[1, -1].map((side) => [...PORTS_LO.map((x) => [x, 1.45] as const), ...PORTS_HI.map((x) => [x, 2.0] as const)].map(([x, y], i) => (
          <group key={side + ":" + i} position={[x, y, side * 1.51]}>
            <Box p={[0, 0, 0]} s={[0.34, 0.32, 0.03]} color="#1a0f08" line={2} />
            <Box p={[0, 0.27, side * 0.1]} s={[0.36, 0.3, 0.04]} rot={[side * -0.9, 0, 0]} color={RED} line={2} />
            <Cyl p={[0, 0, side * 0.16]} rt={0.08} h={0.32} color="#c8862a" line={2} rot={[Math.PI / 2, 0, 0]} />
          </group>)))}
        {/* gilded stern with crown */}
        <Box p={[-6.05, 3.2, 0]} s={[0.12, 2.4, 2.6]} color={GOLD} line={3} />
        <Box p={[-6.13, 3.3, 0]} s={[0.04, 1.2, 1.6]} color="#1f5aa8" line={2} />
        <group position={[-6.2, 3.35, 0]} rotation={[0, 0, Math.PI / 2]} scale={0.5}><Cyl p={[0, 0.0, 0]} rt={0.42} h={0.08} color={GOLD} line={2} /></group>
        {[-0.7, 0, 0.7].map((z) => <Ball key={z} p={[-6.15, 4.25, z]} r={0.14} color="#ffc928" ink={0.02} />)}
        <Box p={[-5.2, 4.75, 0]} s={[2.0, 0.08, 3.0]} color={GOLD} line={2} />
        {/* bowsprit + figurehead lion */}
        <Cyl p={[7.0, 3.5, 0]} rt={0.08} rb={0.12} h={2.6} color={WOOD} line={2} rot={[0, 0, -1.1]} />
        <Ball p={[6.3, 2.6, 0]} r={0.28} color={GOLD} ink={0.03} />
        {/* masts, yards, sails */}
        {[[3.0, 8.5], [0.2, 10.5], [-3.2, 7.0]].map(([x, H], m) => { const h = H * mast; return (<group key={m}>
          <Cyl p={[x, 2.7 + h / 2, 0]} rt={0.11} rb={0.16} h={h} color="#7a4a22" line={2} />
          {mast > 0.95 ? [0.42, 0.78].map((k, j) => { const y = 2.7 + H * k, sw = (j ? 2.0 : 2.8) * (m === 2 ? 0.8 : 1), sh = (j ? 1.5 : 2.4) * (m === 2 ? 0.8 : 1);
            return (<group key={j}><Cyl p={[x, y + sh * 0.5, 0]} rt={0.05} h={sw + 0.4} color="#7a4a22" line={2} rot={[Math.PI / 2, 0, 0]} />
              {sail > 0.02 ? <Box p={[x + billow * 0.35 * sail, y + sh * 0.5 - (sh * sail) / 2, 0]} s={[0.06 + billow * 0.25 * sail, sh * sail, sw]} color="#f2e8cf" line={2} /> : <Cyl p={[x, y + sh * 0.5 - 0.1, 0]} rt={0.1} h={sw} color="#e8dcc0" line={2} rot={[Math.PI / 2, 0, 0]} />}
            </group>); }) : null}
          {flags && mast > 0.95 ? <Flag p={[x, 2.7 + H + 0.75, 0]} s={0.9} t={t + m} /> : null}
        </group>); })}
        {flags ? <Flag p={[-6.3, 5.6, 0]} s={1.2} t={t} /> : null}
        {/* rigging lines */}
        {[3.0, 0.2, -3.2].map((x) => [1, -1].map((side) => <Box key={x + ":" + side} p={[x - 0.2, 5.6, side * 1.0]} s={[0.03, 5.6, 0.03]} rot={[side * 0.18, 0, 0]} color={INK} line={0} />))}
        {/* water rushing in: streams arcing into the lower gunports on the heeled side */}
        {pour > 0 ? PORTS_LO.map((x, i) => { const k = Math.min(1, pour * 1.6 - i * 0.06); if (k <= 0) return null; const w = Math.sin(t * 14 + i) * 0.03;
          return (<group key={i} position={[x, 1.45, 1.52]}><Box p={[0, 0.02 + w, 0.35 * k]} s={[0.3, 0.26, 0.7 * k]} color="#7cc4f4" line={2} /><Ball p={[0, -0.08, 0.72 * k]} r={0.16 * k} s={[1.4, 0.6, 1]} color="#e4f6ff" ink={0.02} /></group>); }) : null}
      </group></group>
    </group>
  );
};

/* harbour sea at y = 0 (opaque, hides everything below), wave stripes drifting; tilt = horizon roll for on-deck shots */
export const Sea: React.FC<{ t: number; y?: number; w?: number; d?: number; z?: number; color?: string; dark?: boolean }> = ({ t, y = 0, w = 140, d = 120, z = -40, color = SEA }) => (<group>
  <Box p={[0, y - 0.5, z]} s={[w, 1, d]} color={color} line={0} />
  {Array.from({ length: 40 }, (_, i) => { const zz = z + d / 2 - ((i * 5.3) % d), xx = -w / 2 + ((i * 17.7 + t * (1.2 + (i % 3) * 0.3)) % w); return <Box key={i} p={[xx, y + 0.02, zz]} s={[2.2 + (i % 4) * 0.8, 0.02, 0.14]} color="#a8dcff" line={0} />; })}
</group>);

/* deck cannon on a red carriage, barrel pointing to ±x (out through the bulwark). solid. */
export const DeckGun: React.FC<{ p: V3; side: 1 | -1 }> = ({ p, side }) => (
  <group position={p} name="deck gun" userData={solidBox(1.0, 0.8, 0.95)}>
    <Box p={[0, 0.3, 0]} s={[1.0, 0.36, 0.75]} color={RED} line={3} />
    {[-0.3, 0.3].map((x) => [-0.42, 0.42].map((z) => <Cyl key={x + ":" + z} p={[x, 0.15, z]} rt={0.15} h={0.08} color="#3a2010" line={2} rot={[Math.PI / 2, 0, 0]} />))}
    <Cyl p={[side * 0.25, 0.68, 0]} rt={0.14} rb={0.2} h={1.5} color="#c8862a" line={3} rot={[0, 0, side * -Math.PI / 2]} />
    <Ball p={[side * -0.52, 0.68, 0]} r={0.12} color="#c8862a" ink={0.02} />
  </group>
);
export const Crate: React.FC<{ p: V3; s?: number }> = ({ p, s = 0.8 }) => (<group position={p} name="crate" userData={solidBox(s, s, s)}><Box p={[0, s / 2, 0]} s={[s, s, s]} color="#a8743a" line={3} /><Box p={[0, s / 2, s / 2 + 0.01]} s={[s * 0.9, 0.08, 0.02]} color="#6a4420" line={1} /></group>);
export const Barrel: React.FC<{ p: V3 }> = ({ p }) => (<group position={p} name="barrel" userData={solidRound(0.4, 1.0)}><Cyl p={[0, 0.5, 0]} rt={0.34} rb={0.34} h={1.0} color="#8a5a2a" line={3} />{[0.2, 0.8].map((y) => <Cyl key={y} p={[0, y, 0]} rt={0.36} h={0.06} color="#3a3a42" line={1} />)}</group>);
export const Mast: React.FC<{ p: V3; h?: number }> = ({ p, h = 14 }) => (<group position={p} name="mast" userData={solidRound(0.4, h)}><Cyl p={[0, h / 2, 0]} rt={0.26} rb={0.34} h={h} color="#7a4a22" line={3} /><Box p={[0, 1.2, 0]} s={[0.9, 0.2, 0.9]} color={WOOD} line={2} /></group>);
export const Rowboat: React.FC<{ p: V3; yaw?: number; s?: number; oar?: number }> = ({ p, yaw = 0, s = 1, oar = 0 }) => (
  <group position={p} rotation={[0, yaw, 0]} scale={s}><Box p={[0, 0.15, 0]} s={[2.2, 0.45, 0.9]} color="#8a5a2a" line={3} /><Box p={[0, 0.39, 0]} s={[2.3, 0.06, 1.0]} color="#5a3418" line={2} />
    {[-1, 1].map((sd) => <Cyl key={sd} p={[0, 0.4, sd * 0.75]} rt={0.03} h={1.4} color="#d8c8a0" line={1} rot={[Math.PI / 2 + sd * 0.5, Math.sin(oar) * 0.6, 0]} />)}
    <Ball p={[0.3, 0.75, 0]} r={0.2} color="#f3ddc6" ink={0.03} /><Box p={[0.3, 0.5, 0]} s={[0.3, 0.3, 0.3]} color="#3a4a6a" line={2} /></group>
);
export const Weed: React.FC<{ p: V3; h: number; t: number }> = ({ p, h, t }) => h <= 0.02 ? null : (<group position={p}>{[0, 1, 2].map((i) => <Cyl key={i} p={[Math.sin(t * 1.3 + i) * 0.08 * h + (i - 1) * 0.12, h * (0.4 + i * 0.12) / 2, 0]} rt={0.04} rb={0.07} h={h * (0.4 + i * 0.12)} color={i % 2 ? "#2f8a4a" : "#3aa858"} line={2} rot={[0, 0, Math.sin(t + i * 2) * 0.15]} />)}</group>);
export const Fish: React.FC<{ p: V3; color?: string; dir?: number }> = ({ p, color = "#ffb030", dir = 1 }) => (<group position={p} scale={[dir, 1, 1]}><Ball p={[0, 0, 0]} r={0.2} s={[1.6, 0.9, 0.6]} color={color} ink={0.03} /><Box p={[-0.38, 0, 0]} s={[0.16, 0.26, 0.04]} color={color} line={2} /></group>);
/* a letter on the table: "TO THE KING" heading and nothing else (the news nobody writes) */
export const Letter: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot = [-Math.PI / 2, 0, 0], s = 1 }) => (
  <group position={p} rotation={rot} scale={s}><CanvasPlane p={[0, 0, 0]} s={[0.9, 1.2]} px={[240, 320]} draw={(c, W, H) => { c.fillStyle = "#f4e8cc"; c.fillRect(0, 0, W, H); c.strokeStyle = "#8a6a3a"; c.lineWidth = 6; c.strokeRect(3, 3, W - 6, H - 6); c.fillStyle = "#3a2410"; c.font = "900 30px Inter, Arial"; c.textAlign = "center"; c.fillText("TO THE KING", W / 2, 50); c.strokeStyle = "rgba(90,60,30,.25)"; c.lineWidth = 2; for (let y = 90; y < H - 20; y += 30) { c.beginPath(); c.moveTo(24, y); c.lineTo(W - 24, y); c.stroke(); } }} /></group>
);
export const Quill: React.FC<{ p: V3 }> = ({ p }) => (<group position={p}><Cyl p={[0, 0.1, 0]} rt={0.12} rb={0.1} h={0.2} color="#1a1a22" line={2} /><Box p={[0.05, 0.5, 0]} s={[0.05, 0.7, 0.16]} rot={[0, 0, -0.3]} color="#f4f2ec" line={2} /></group>);
export const Candle: React.FC<{ p: V3; t: number; on?: number }> = ({ p, t, on = 1 }) => (<group position={p}><Cyl p={[0, 0.03, 0]} rt={0.16} h={0.06} color={GOLD} line={2} /><Cyl p={[0, 0.25, 0]} rt={0.06} h={0.4} color="#f4efe0" line={2} />{on > 0 ? <Ball p={[0, 0.52 + Math.sin(t * 13) * 0.01, 0]} r={0.06} s={[1, 1.7, 1]} color="#ffc83a" ink={0} /> : null}</group>);
export { INK };
