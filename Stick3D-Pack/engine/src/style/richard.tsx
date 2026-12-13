// Props for "Richard III under the car park": asphalt car park with bays + painted R, parked car, digger, trench with drawn skeleton,
// river, stone bridge, donation jar, wide-brim hat, shovel, spear, DNA helix, family tree. Solid props carry solidBox/solidRound tags.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, solidBox, clamp } from "./kit";

const FLAT: V3 = [-Math.PI / 2, 0, 0];

/* painted letter R (canvas helper), centred at (x,y), height s */
export const drawR = (c: CanvasRenderingContext2D, x: number, y: number, s: number, glow = 0) => {
  c.save(); c.font = `900 ${s}px Inter, Arial`; c.textAlign = "center"; c.textBaseline = "middle";
  if (glow > 0) { c.shadowColor = `rgba(255,240,170,${glow})`; c.shadowBlur = 40 * glow; }
  c.fillStyle = "rgba(246,246,240,.94)"; c.fillText("R", x, y); c.restore();
};

/* asphalt car park: bays run along x, bay lines toward -z. rBay = index of the bay holding the R (centre x = x0 + i*bw) */
export const CarPark: React.FC<{ w?: number; d?: number; bays?: number; bw?: number; x0?: number; z0?: number; rBay?: number; glow?: number; cut?: [number, number, number, number] }> = ({ w = 40, d = 30, bays = 9, bw = 2.6, x0 = -10.4, z0 = -2, rBay = 4, glow = 0, cut }) => (<>
  <Box p={[0, -0.06, -d / 2 + 8]} s={[w, 0.1, d]} color="#4a4c52" line={0} />
  <CanvasPlane p={[x0 + ((bays - 1) * bw) / 2, 0.012, z0]} rot={FLAT} s={[bays * bw, 5]} px={[Math.round(bays * bw * 60), 300]} draw={(c, W, H) => {
    c.clearRect(0, 0, W, H); const u = W / (bays * bw);
    c.fillStyle = "rgba(255,255,255,.05)"; for (let i = 0; i < 160; i++) c.fillRect((i * 137) % W, (i * 71) % H, 3, 3);
    if (cut) { c.fillStyle = "#5a3a22"; c.fillRect(cut[0] * u, cut[1] * 60, cut[2] * u, cut[3] * 60); }
    c.fillStyle = "rgba(240,240,232,.9)"; for (let i = 0; i <= bays; i++) c.fillRect(i * bw * u - 4, 0, 8, H * 0.92);
    c.fillRect(0, 0, W, 8);
    drawR(c, (rBay + 0.5) * bw * u, H * 0.56, 150, glow);
  }} />
</>);

export const ParkedCar: React.FC<{ p: V3; yaw?: number; color?: string }> = ({ p, yaw = 0, color = "#c8202a" }) => (
  <group position={p} rotation={[0, yaw, 0]} name="parked car" userData={solidBox(1.7, 3.6, 1.4)}>
    <Box p={[0, 0.55, 0]} s={[1.7, 0.6, 3.6]} color={color} />
    <Box p={[0, 1.1, -0.1]} s={[1.5, 0.55, 2.0]} color={color} />
    <Box p={[0, 1.1, 0.92]} s={[1.38, 0.42, 0.06]} color="#9fc8e8" line={2} /><Box p={[0, 1.1, -1.12]} s={[1.38, 0.42, 0.06]} color="#9fc8e8" line={2} />
    {[[-0.82, 1.15], [0.82, 1.15], [-0.82, -1.15], [0.82, -1.15]].map(([x, z], i) => <Cyl key={i} p={[x, 0.32, z]} rt={0.32} h={0.22} rot={[0, 0, Math.PI / 2]} color="#1b1b22" line={2} />)}
    <Box p={[0.5, 0.6, 1.82]} s={[0.32, 0.16, 0.04]} color="#fff6c0" line={1} /><Box p={[-0.5, 0.6, 1.82]} s={[0.32, 0.16, 0.04]} color="#fff6c0" line={1} />
  </group>
);

/* yellow excavator, faces +x. arm 0..1 lowers boom; scoop rotates bucket */
export const Digger: React.FC<{ p: V3; yaw?: number; arm?: number; scoop?: number }> = ({ p, yaw = 0, arm = 0, scoop = 0 }) => {
  const a1 = -0.5 + arm * 0.75, a2 = 0.9 + arm * 0.55;
  return (<group position={p} rotation={[0, yaw, 0]} name="digger" userData={solidBox(3.0, 2.2, 2.6)}>
    {[-0.85, 0.85].map((z) => <Box key={z} p={[0, 0.35, z]} s={[3.0, 0.7, 0.55]} color="#2a2a30" />)}
    <Box p={[-0.2, 1.15, 0]} s={[2.4, 0.9, 1.9]} color="#f2b21a" />
    <Box p={[0.55, 2.0, 0.45]} s={[0.9, 0.9, 0.9]} color="#f2b21a" /><Box p={[1.0, 2.05, 0.45]} s={[0.04, 0.6, 0.7]} color="#9fc8e8" line={2} />
    <group position={[0.9, 1.5, -0.3]} rotation={[0, 0, a1]}>
      <Box p={[1.3, 0, 0]} s={[2.6, 0.32, 0.3]} color="#f2b21a" />
      <group position={[2.6, 0, 0]} rotation={[0, 0, -a2]}>
        <Box p={[0, -1.0, 0]} s={[0.26, 2.0, 0.26]} color="#e0a010" />
        <group position={[0, -2.0, 0]} rotation={[0, 0, scoop]}><Box p={[0.25, -0.15, 0]} s={[0.7, 0.4, 0.7]} color="#3a3a40" />{[-0.2, 0, 0.2].map((z) => <Box key={z} p={[0.62, -0.3, z]} s={[0.12, 0.14, 0.08]} color="#8a8a90" line={1} />)}</group>
      </group>
    </group>
  </group>);
};

/* skeleton drawn on a canvas, head toward -x of canvas. k* = reveal amounts 0..1 */
export const drawSkeleton = (c: CanvasRenderingContext2D, W: number, H: number, legs = 1, spine = 1, skull = 1, wounds = 0, soil: boolean | string = true) => {
  if (typeof soil === "string") { c.fillStyle = soil; c.fillRect(0, 0, W, H); } else if (soil) { c.fillStyle = "#5a3a22"; c.fillRect(0, 0, W, H); c.fillStyle = "rgba(0,0,0,.12)"; for (let i = 0; i < 90; i++) c.fillRect((i * 113) % W, (i * 59) % H, 14, 6); } else c.clearRect(0, 0, W, H);
  const cy = H / 2, bone = "#efe6cc"; c.strokeStyle = bone; c.fillStyle = bone; c.lineCap = "round";
  const knob = (x: number, y: number, r: number) => { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
  if (legs > 0) { c.globalAlpha = legs; c.lineWidth = W * 0.022;
    for (const s of [-1, 1]) { c.beginPath(); c.moveTo(W * 0.56, cy + s * H * 0.08); c.lineTo(W * 0.74, cy + s * H * 0.1); c.lineTo(W * 0.92, cy + s * H * 0.09); c.stroke(); knob(W * 0.56, cy + s * H * 0.08, W * 0.018); knob(W * 0.74, cy + s * H * 0.1, W * 0.017); knob(W * 0.92, cy + s * H * 0.09, W * 0.015); }
    c.globalAlpha = 1; }
  if (spine > 0) { c.globalAlpha = spine; c.lineWidth = W * 0.008; c.beginPath(); c.ellipse(W * 0.53, cy, W * 0.035, H * 0.15, 0, 0, 7); c.stroke();
    for (let i = 0; i < 12; i++) { const k = i / 11, x = W * (0.5 - k * 0.24), y = cy + Math.sin(k * Math.PI * 1.6) * H * 0.11; knob(x, y, W * 0.011); }
    c.lineWidth = W * 0.006; for (let i = 0; i < 6; i++) { const x = W * (0.34 + i * 0.022); for (const s of [-1, 1]) { c.beginPath(); c.moveTo(x, cy + Math.sin(((0.5 - x / W) / 0.24) * Math.PI * 1.6) * H * 0.11); c.quadraticCurveTo(x + W * 0.02, cy + s * H * 0.2, x + W * 0.035, cy + s * H * 0.24); c.stroke(); } }
    c.lineWidth = W * 0.012; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(W * 0.3, cy + s * H * 0.12); c.lineTo(W * 0.42, cy + s * H * 0.3); c.lineTo(W * 0.52, cy + s * H * 0.24); c.stroke(); }
    c.globalAlpha = 1; }
  if (skull > 0) { c.globalAlpha = skull; knob(W * 0.19, cy, W * 0.06); c.fillStyle = "#2a1a10"; knob(W * 0.17, cy - H * 0.045, W * 0.014); knob(W * 0.17, cy + H * 0.045, W * 0.014); c.fillRect(W * 0.13, cy - H * 0.03, W * 0.012, H * 0.06);
    if (wounds > 0) { c.strokeStyle = `rgba(70,40,24,${wounds})`; c.lineWidth = W * 0.007; c.beginPath(); c.moveTo(W * 0.22, cy - H * 0.11); c.lineTo(W * 0.25, cy - H * 0.03); c.moveTo(W * 0.2, cy + H * 0.06); c.lineTo(W * 0.245, cy + H * 0.1); c.stroke();
      c.strokeStyle = `rgba(255,220,74,${wounds})`; c.lineWidth = W * 0.005; c.beginPath(); c.arc(W * 0.235, cy - H * 0.07, W * 0.03, 0, 7); c.arc(W * 0.225, cy + H * 0.08, W * 0.026, 0, 7); c.stroke(); }
    c.globalAlpha = 1; c.fillStyle = bone; }
};

/* trench: drawn soil + skeleton flat on the ground, raised broken-asphalt rim */
export const Trench: React.FC<{ p: V3; w?: number; d?: number; legs?: number; spine?: number; skull?: number; wounds?: number }> = ({ p, w = 3.2, d = 1.5, legs = 0, spine = 0, skull = 0, wounds = 0 }) => (
  <group position={p}>
    <CanvasPlane p={[0, 0.02, 0]} rot={FLAT} s={[w, d]} px={[640, 300]} draw={(c, W, H) => drawSkeleton(c, W, H, legs, spine, skull, wounds)} />
    <Box p={[0, 0.06, -d / 2 - 0.08]} s={[w + 0.3, 0.14, 0.16]} color="#5e6066" line={2} /><Box p={[0, 0.06, d / 2 + 0.08]} s={[w + 0.3, 0.14, 0.16]} color="#5e6066" line={2} />
    <Box p={[-w / 2 - 0.08, 0.06, 0]} s={[0.16, 0.14, d]} color="#5e6066" line={2} /><Box p={[w / 2 + 0.08, 0.06, 0]} s={[0.16, 0.14, d]} color="#5e6066" line={2} />
  </group>
);

export const Spoil: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (<group position={p} scale={s}><Ball p={[0, 0, 0]} r={0.7} s={[1.4, 0.55, 1]} color="#6a4428" /><Ball p={[0.6, 0, 0.3]} r={0.45} s={[1.3, 0.6, 1]} color="#5a3a22" /></group>);

/* river along x, flowing +x; t animates ripples */
export const River: React.FC<{ z?: number; w?: number; d?: number; t: number }> = ({ z = -3, w = 40, d = 5, t }) => (<>
  <CanvasPlane p={[0, 0.03, z]} rot={FLAT} s={[w, d]} px={[1200, 150]} draw={(c, W, H) => {
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#1a5a8a"); g.addColorStop(0.5, "#2a7ab0"); g.addColorStop(1, "#1a5a8a"); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.strokeStyle = "rgba(220,240,255,.45)"; c.lineWidth = 3; for (let i = 0; i < 40; i++) { const x = ((i * 157 + t * 60) % (W + 80)) - 40, y = (i * 37) % H; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 15, y - 5, x + 30, y); c.stroke(); }
  }} />
  <Box p={[0, -0.02, z - d / 2 - 0.2]} s={[w, 0.25, 0.4]} color="#5a7a3a" line={2} /><Box p={[0, -0.02, z + d / 2 + 0.2]} s={[w, 0.25, 0.4]} color="#5a7a3a" line={2} />
</>);

export const StoneBridge: React.FC<{ p: V3; span?: number }> = ({ p, span = 6.5 }) => (
  <group position={p} name="bridge">
    <Box p={[0, 1.6, 0]} s={[1.8, 0.4, span]} color="#9a8a72" />
    {[-1, 1].map((s) => <Box key={s} p={[s * 0.85, 2.0, 0]} s={[0.12, 0.5, span]} color="#8a7a62" line={2} />)}
    {[-1, 1].map((s) => <Box key={s} p={[0, 0.8, s * (span / 2 - 0.4)]} s={[1.8, 1.6, 0.8]} color="#8a7a62" />)}
    <Box p={[0, 0.7, 0]} s={[1.0, 1.4, 0.7]} color="#8a7a62" />
  </group>
);

export const Bone: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}><Cyl p={[0, 0, 0]} rt={0.05} h={0.6} color="#efe6cc" line={2} /><Ball p={[0.04, 0.32, 0]} r={0.07} color="#efe6cc" /><Ball p={[-0.04, 0.32, 0]} r={0.07} color="#efe6cc" /><Ball p={[0.04, -0.32, 0]} r={0.07} color="#efe6cc" /><Ball p={[-0.04, -0.32, 0]} r={0.07} color="#efe6cc" /></group>
);

/* glass jar, fill 0..1 of coins */
export const Jar: React.FC<{ p: V3; fill: number; label?: string }> = ({ p, fill, label }) => (
  <group position={p}>
    {fill > 0 ? <Box p={[0, (0.8 * fill) / 2 + 0.04, 0]} s={[0.56, 0.8 * fill, 0.56]} color="#ffc928" line={1} /> : null}
    <Box p={[0, 0.45, 0]} s={[0.64, 0.9, 0.64]} color="#cfe8f4" opacity={0.32} line={2} />
    {label ? <CanvasPlane p={[0, 0.3, 0.33]} s={[0.6, 0.24]} px={[200, 80]} draw={(c, W, H) => { c.fillStyle = "#c8202a"; c.fillRect(0, 0, W, H); c.fillStyle = "#fff"; c.font = "900 44px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(label, W / 2, H / 2 + 2); }} /> : null}
  </group>
);
export const Coin: React.FC<{ p: V3; r?: number }> = ({ p, r = 0.09 }) => <Cyl p={p} rt={r} h={0.03} color="#ffd23a" line={1} rot={[Math.PI / 2, 0, 0]} />;

export const WideHat: React.FC<{ p: V3; s?: number; rot?: V3 }> = ({ p, s = 1, rot }) => (
  <group position={p} scale={s} rotation={rot}><Cyl p={[0, 0, 0]} rt={0.42} h={0.05} color="#8a6a3a" line={2} /><Cyl p={[0, 0.14, 0]} rt={0.22} rb={0.25} h={0.26} color="#8a6a3a" line={2} /><Cyl p={[0, 0.06, 0]} rt={0.255} h={0.07} color="#3a2a1a" line={1} /></group>
);

export const Shovel: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}><Cyl p={[0, 0, 0]} rt={0.035} h={1.4} color="#8a5a2a" line={2} /><Box p={[0, -0.82, 0]} s={[0.3, 0.32, 0.04]} color="#7a7a82" line={2} /></group>
);
export const Spear: React.FC<{ p: V3; rot?: V3; L?: number }> = ({ p, rot, L = 3.2 }) => (
  <group position={p} rotation={rot}><Cyl p={[0, 0, 0]} rt={0.03} h={L} color="#7a5a2a" line={2} /><Cyl p={[0, L / 2 + 0.15, 0]} rt={0} rb={0.08} h={0.32} color="#c8c8d0" line={2} /></group>
);
export const Banner: React.FC<{ p: V3; color: string; text?: string; wave?: number }> = ({ p, color, text, wave = 0 }) => (
  <group position={p}><Cyl p={[0, 1.8, 0]} rt={0.04} h={3.6} color="#5a3a1e" line={2} />
    <CanvasPlane p={[0.55, 3.0, 0]} rot={[0, Math.sin(wave) * 0.2, 0]} s={[1.1, 1.3]} px={[220, 260]} draw={(c, W, H) => { c.fillStyle = color; c.beginPath(); c.moveTo(0, 0); c.lineTo(W, 0); c.lineTo(W, H); c.lineTo(W / 2, H * 0.82); c.lineTo(0, H); c.fill(); c.strokeStyle = "#ffc928"; c.lineWidth = 8; c.stroke();
      if (text) { c.fillStyle = "#fff"; c.font = "900 64px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(text, W / 2, H * 0.4); } }} /></group>
);

/* DNA double helix, vertical, n rungs */
export const Helix: React.FC<{ p: V3; h?: number; r?: number; rotY?: number; k?: number; n?: number; glow?: string }> = ({ p, h = 4, r = 0.6, rotY = 0, k = 1, n = 16, glow = "#6ad0ff" }) => (
  <group position={p} rotation={[0, rotY, 0.12]}>
    {Array.from({ length: Math.ceil(n * clamp(k)) }, (_, i) => { const y = (i / (n - 1)) * h - h / 2, a = i * 0.55; const A: V3 = [Math.cos(a) * r, y, Math.sin(a) * r], B: V3 = [-Math.cos(a) * r, y, -Math.sin(a) * r];
      return <React.Fragment key={i}><Ball p={A} r={0.11} color={glow} ink={0.03} /><Ball p={B} r={0.11} color="#ff6ab0" ink={0.03} />
        <Box p={[0, y, 0]} s={[r * 2, 0.05, 0.05]} rot={[0, -a, 0]} color={i % 2 ? "#ffd23a" : "#7aff9a"} line={1} /></React.Fragment>; })}
  </group>
);

/* family tree on a canvas: two crowned nodes at top (Richard + sister), chain down from the sister, k = draw progress, hot = highlight */
export const drawTree = (c: CanvasRenderingContext2D, W: number, H: number, k: number, hot: number) => {
  c.fillStyle = "#f4ecd8"; c.fillRect(0, 0, W, H);
  const node = (x: number, y: number, r: number, col: string) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.strokeStyle = INK; c.lineWidth = 4; c.stroke(); };
  const crown = (x: number, y: number) => { c.fillStyle = "#ffc928"; c.beginPath(); c.moveTo(x - 22, y); c.lineTo(x - 22, y - 22); c.lineTo(x - 11, y - 10); c.lineTo(x, y - 26); c.lineTo(x + 11, y - 10); c.lineTo(x + 22, y - 22); c.lineTo(x + 22, y); c.closePath(); c.fill(); c.strokeStyle = INK; c.lineWidth = 3; c.stroke(); };
  const top = 80, xs = W * 0.32, xr = W * 0.68; c.strokeStyle = "#5a3a1e"; c.lineWidth = 6; c.beginPath(); c.moveTo(xs, top); c.lineTo(xr, top); c.stroke();
  node(xr, top, 26, "#8a8aa0"); crown(xr, top - 26); node(xs, top, 26, `rgb(${200 + hot * 55},${110 + hot * 80},${140})`); crown(xs, top - 26);
  const N = 9, step = (H - top - 70) / N;
  for (let i = 1; i <= N; i++) { const p = clamp(k * N - (i - 1)); if (p <= 0) break; const y0 = top + (i - 1) * step + 26, y = top + i * step, x = xs + Math.sin(i * 1.7) * W * 0.06, xp = xs + Math.sin((i - 1) * 1.7) * W * 0.06 * (i > 1 ? 1 : 0);
    c.strokeStyle = "#5a3a1e"; c.lineWidth = 5; c.beginPath(); c.moveTo(xp, y0); c.lineTo(lerpN(xp, x, p), lerpN(y0, y, p)); c.stroke(); if (p >= 1) node(x, y, i === N ? 22 : 16, i === N ? "#2a8a5a" : i % 2 ? "#e88aa8" : "#8ab8e8"); }
};
const lerpN = (a: number, b: number, k: number) => a + (b - a) * k;

/* stone friary front, collapse 0..1 */
export const Friary: React.FC<{ p: V3; collapse?: number }> = ({ p, collapse = 0 }) => {
  const sy = Math.max(0.02, 1 - collapse);
  return (<group position={p} name="friary">
    <group scale={[1, sy, 1]}>
      <Box p={[0, 2.6, 0]} s={[7, 5.2, 3]} color="#b8a888" />
      <Box p={[0, 5.9, 0]} s={[5.2, 1.4, 2.6]} rot={[0, 0, 0]} color="#8a5a3a" />
      <Box p={[-2.6, 4.2, 1.2]} s={[1.6, 8.4, 1.6]} color="#a89878" />
      <Box p={[-2.6, 9.0, 1.2]} s={[0.12, 1.2, 0.12]} color="#5a3a1e" line={2} /><Box p={[-2.6, 9.2, 1.2]} s={[0.7, 0.12, 0.12]} color="#5a3a1e" line={2} />
      {[-1.2, 0.6, 2.2].map((x) => <CanvasPlane key={x} p={[x, 3.2, 1.52]} s={[0.8, 1.6]} px={[80, 160]} draw={(c, W, H) => { c.fillStyle = "#2a2a4a"; c.beginPath(); c.moveTo(0, H); c.lineTo(0, W / 2); c.arc(W / 2, W / 2, W / 2, Math.PI, 0); c.lineTo(W, H); c.fill(); c.fillStyle = "rgba(255,210,120,.6)"; c.fillRect(W / 2 - 3, W / 2, 6, H); }} />)}
      <Box p={[0.6, 1.0, 1.52]} s={[1.2, 2.0, 0.04]} color="#5a3a1e" line={2} />
    </group>
    {collapse > 0.1 ? [[-2.5, 0.3, 1.6], [-0.8, 0.25, 2.0], [1.2, 0.35, 1.4], [2.8, 0.25, 1.9], [0.2, 0.5, 0.4], [-1.8, 0.45, 0.2]].map((q, i) => <Box key={i} p={[q[0], q[1] * collapse, q[2]]} s={[0.7, 0.5 * collapse, 0.55]} rot={[0, i, 0.2 * i]} color={i % 2 ? "#b8a888" : "#a89878"} line={2} />) : null}
  </group>);
};
