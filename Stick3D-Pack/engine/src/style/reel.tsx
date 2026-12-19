// Opt-in "reel" look (bright outdoor toy-diorama, like popular history reels): sky, clouds, grass, road, trees, tank, chunky 3D title + two-tone caption.
// Nothing here changes the default Stick3D style; a video opts in by importing these and using white skin + aviator/scarf looks.
import React from "react";
import { interpolate, Easing } from "remotion";
import { Box, Cyl, Ball } from "./toon";
import { Stars } from "./extra";
import { solidBox, V3 } from "./kit";

export const SkyDay: React.FC<{ t: number }> = ({ t }) => (<>
  <ambientLight intensity={1.5} /><directionalLight position={[-6, 10, 7]} intensity={1.8} color="#fff4dc" />
  <Stars p={[0, 10, -40]} s={[140, 50]} t={t} top="#1f6fd8" bottom="#bfe2ff" n={0} />
</>);
export const Cloud: React.FC<{ p: V3; s?: number; t: number }> = ({ p, s = 1, t }) => (
  <group position={[p[0] + t * 0.08, p[1], p[2]]} scale={s}>
    {[[-1.6, 0, 0.9], [-0.6, 0.5, 1.2], [0.6, 0.6, 1.3], [1.7, 0.1, 0.95], [0, -0.2, 1.1]].map(([x, y, r], i) => <Ball key={i} p={[x, y, 0]} r={r} color="#ffffff" ink={0} />)}
    <Ball p={[0, -0.5, 0.2]} r={1.4} s={[2, 0.5, 0.7]} color="#e4eefc" ink={0} />
  </group>
);
export const Field: React.FC = () => (<>
  <Box p={[0, -0.05, -10]} s={[80, 0.1, 60]} color="#74c04c" line={0} />
  <Box p={[0, 0.005, -10]} s={[4.2, 0.02, 60]} color="#b39874" line={0} />
  {Array.from({ length: 60 }, (_, i) => { const x = ((i * 7919) % 1000) / 1000 * 22 - 11, z = ((i * 104729) % 1000) / 1000 * -26 + 4; if (Math.abs(x) < 2.4) return null;
    return <Cyl key={i} p={[x, 0.14, z]} rt={0} rb={0.09} h={0.3} color={i % 2 ? "#4f9e34" : "#63b440"} line={1} />; })}
</>);
export const Tree: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s} name="tree" userData={solidBox(0.5, 0.5, 2)}>
    <Cyl p={[0, 0.9, 0]} rt={0.14} rb={0.2} h={1.8} color="#7a4e2a" />
    <Ball p={[0, 2.3, 0]} r={0.95} color="#3f9a3a" /><Ball p={[0.55, 1.9, 0.2]} r={0.6} color="#4fae42" /><Ball p={[-0.5, 2.0, 0.15]} r={0.65} color="#4fae42" />
  </group>
);
// light tank, ~3.6 long; turret yaw; hull is solid (stand a commander at y = TANK_HULL so the turret hides his legs)
export const TANK_HULL = 1.0;
export const Tank: React.FC<{ p: V3; rotY?: number; yaw?: number; color?: string; roll?: number }> = ({ p, rotY = 0, yaw = 0, color = "#55595a", roll = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]} name="tank" userData={solidBox(3.6, 2.2, TANK_HULL)}>
    {[-1, 1].map((s) => <group key={s}>
      <Box p={[0, 0.38, s * 0.95]} s={[3.8, 0.7, 0.42]} color="#2e3132" />
      {[-1.4, -0.7, 0, 0.7, 1.4].map((x) => <Cyl key={x} p={[x, 0.35, s * 1.17]} rt={0.24} h={0.06} rot={[Math.PI / 2, 0, roll]} color="#6a6e6e" line={2} />)}
    </group>)}
    <Box p={[0, 0.78, 0]} s={[3.6, 0.5, 1.9]} color={color} />
    <Box p={[1.55, 0.72, 0]} s={[0.5, 0.36, 1.7]} rot={[0, 0, 0.6]} color={color} />
    <group position={[-0.2, TANK_HULL + 0.3, 0]} rotation={[0, yaw, 0]}>
      <Box p={[0, 0, 0]} s={[1.6, 0.6, 1.3]} color={color} />
      <Cyl p={[1.55, 0.02, 0]} rt={0.09} h={1.8} rot={[0, 0, Math.PI / 2]} color="#3a3d3e" />
      <Cyl p={[0.85, 0.02, 0]} rt={0.17} h={0.3} rot={[0, 0, Math.PI / 2]} color="#3a3d3e" />
      <Cyl p={[-0.3, 0.33, 0]} rt={0.36} h={0.08} color="#3a3d3e" />
    </group>
  </group>
);
// chunky extruded 3D title (HTML overlay): cream face, layered dark sides, pop-in
export const Title3D: React.FC<{ text: string; t: number; t0?: number; top?: number; size?: number }> = ({ text, t, t0 = 0.2, top = 95, size = 170 }) => {
  const k = interpolate(t - t0, [0, 0.35], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.2)) });
  const depth = Array.from({ length: 16 }, (_, i) => `${(i + 1) * 0.6}px ${i + 1}px 0 ${i < 12 ? "#8a7552" : "#2a2016"}`).join(",");
  return <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: size, letterSpacing: -4, lineHeight: 1,
    color: "#f6efd6", WebkitTextStroke: "5px #2a2016", paintOrder: "stroke fill", textShadow: `${depth}, 6px 24px 18px rgba(0,0,0,.35)`,
    transform: `scale(${k}) rotate(${Math.sin(t * 1.3) * 1.2}deg)`, opacity: k > 0.01 ? 1 : 0 }}>{text}</div>;
};
// two-tone bold caption: first word yellow, rest white
export const ReelCaption: React.FC<{ words: string; t: number; t0: number; top?: number; size?: number }> = ({ words, t, t0, top = 820, size = 80 }) => {
  if (t < t0) return null; const [a, ...rest] = words.split(" ");
  const sc = interpolate(t - t0, [0, 0.14], [0.7, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.6)) });
  const st: React.CSSProperties = { WebkitTextStroke: "10px #000", paintOrder: "stroke fill", textShadow: "0 6px 0 #000" };
  return <div style={{ position: "absolute", left: 40, right: 40, top, textAlign: "center", fontFamily: "Inter, Arial", fontWeight: 900, fontSize: size, lineHeight: 1, transform: `scale(${sc})` }}>
    <span style={{ ...st, color: "#ffd21e" }}>{a}</span> <span style={{ ...st, color: "#fff" }}>{rest.join(" ")}</span></div>;
};
