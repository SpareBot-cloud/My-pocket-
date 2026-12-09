// Sleep / brain props (first used in videos/FatalInsomnia.tsx): bed (solid) + man lying in it (puppet drawn on a tilted plane under a blanket),
// nightstand, Venice night window, Bologna window, pill bottle + pill, bathroom counter + mirror, EEG cart, family-tree board, old ledger book,
// lightbox with brain scans, brain cross-section on a pedestal (thalamus that can be "eaten"), prion blob, DNA helix, power-button bubble, Zzz.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, clamp, lerp, solidBox, solidRound } from "./kit";
import { Look, Pose, drawPuppet } from "./puppet";
import { Glow } from "./props";

const txt = (c: CanvasRenderingContext2D, s: string, x: number, y: number, px: number, col = INK) => { c.fillStyle = col; c.font = `900 ${px}px Inter, Arial`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(s, x, y); };

// Bed: 2.0 wide (x) x 3.0 long (z), head at -z, mattress top y = 0.95. Solid.
export const Bed: React.FC<{ p: V3; rotY?: number; sheet?: string; wood?: string }> = ({ p, rotY = 0, sheet = "#e8eef8", wood = "#6a3a22" }) => (
  <group position={p} rotation={[0, rotY, 0]} name="bed" userData={solidBox(2.1, 3.1, 0.95)}>
    <Box p={[0, 0.35, 0]} s={[2.1, 0.5, 3.1]} color={wood} />
    <Box p={[0, 0.78, 0.02]} s={[2.0, 0.34, 3.0]} color={sheet} line={2} />
    <Box p={[0, 1.1, -1.55]} s={[2.3, 2.2, 0.18]} color={wood} />
    <Box p={[0, 2.25, -1.55]} s={[2.5, 0.16, 0.26]} color="#4a2414" />
    <Box p={[0, 0.65, 1.55]} s={[2.3, 1.3, 0.16]} color={wood} />
  </group>
);
// Man in the bed (place at the bed's p): puppet canvas propped up on pillows (tilted back), legs under a flat blanket inside the mattress.
export const LyingMan: React.FC<{ p: V3; look: Look; pose: Omit<Pose, "t">; f: number; h?: number; blanket?: string; empty?: boolean }> = ({ p, look, pose, f, h = 2.4, blanket = "#3a5aa8", empty }) => (
  <group position={p}>
    <group position={[0, 1.52, -0.5]} rotation={[-0.5, 0, 0]}>
      <Box p={[0, h * 0.3, -0.26]} s={[1.3, 0.6, 0.3]} color="#ffffff" line={2} />
      {empty ? null : <CanvasPlane p={[0, 0, 0]} s={[h * 512 / 768, h]} px={[512, 768]} draw={(c, W, H) => drawPuppet(c, W, H, look, { arms: "chest", armK: 0.6, ...pose, t: f % 96 })} />}
    </group>
    <Box p={[0, 1.04, 0.62]} s={[2.06, 0.18, 1.9]} color={blanket} line={3} />
    <Box p={[0, 1.1, -0.18]} s={[2.08, 0.2, 0.34]} color="#e8eef8" line={2} />
  </group>
);
export const Nightstand: React.FC<{ p: V3; color?: string }> = ({ p, color = "#7a4a2a" }) => (
  <group position={p} name="nightstand" userData={solidBox(0.9, 0.8, 1.0)}>
    <Box p={[0, 0.5, 0]} s={[0.9, 1.0, 0.8]} color={color} /><Box p={[0, 0.62, 0.41]} s={[0.6, 0.22, 0.03]} color="#5a3418" line={1} />
  </group>
);
export const TableLamp: React.FC<{ p: V3; on?: number }> = ({ p, on = 1 }) => (
  <group position={p}><Cyl p={[0, 0.25, 0]} rt={0.08} rb={0.16} h={0.5} color="#c89a62" line={2} /><Cyl p={[0, 0.7, 0]} rt={0.2} rb={0.34} h={0.42} color={on > 0.5 ? "#ffe9a8" : "#8a8270"} />
    {on > 0 ? <Glow p={[0, 0.7, 0.1]} r={1.6} color="rgba(255,210,120,1)" o={0.45 * on} /> : null}</group>
);
// Venice at night through a window: moon, canal, arched houses, a gondola.
export const VeniceWindow: React.FC<{ p: V3; s: [number, number]; t: number }> = ({ p, s, t }) => (
  <CanvasPlane p={p} s={s} px={[Math.round(s[0] * 150), Math.round(s[1] * 150)]} frame="#3a2416" draw={(c, W, H) => {
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#0a1240"); g.addColorStop(0.6, "#2a3a8a"); g.addColorStop(1, "#1a2a5a"); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.fillStyle = "#fff6d0"; for (let i = 0; i < 26; i++) c.fillRect((i * 97) % W, (i * 53) % (H * 0.4), 3, 3);
    c.fillStyle = "#fff2b0"; c.beginPath(); c.arc(W * 0.74, H * 0.2, W * 0.09, 0, 7); c.fill();
    const cols = ["#c8643a", "#d8a040", "#a83a2a", "#e0b870", "#b8582e"];
    for (let i = 0; i < 6; i++) { const bw = W / 5, x = i * bw * 0.9 - 8, top = H * (0.32 + (i % 3) * 0.05); c.fillStyle = cols[i % 5]; c.fillRect(x, top, bw * 0.92, H * 0.7 - top);
      c.fillStyle = "#ffd36a"; for (let yy = top + 14; yy < H * 0.64; yy += 30) for (let xx = x + 10; xx < x + bw * 0.85; xx += 26) if (((xx + yy + i) | 0) % 3) { c.beginPath(); c.arc(xx + 6, yy, 6, Math.PI, 0); c.lineTo(xx + 12, yy + 14); c.lineTo(xx, yy + 14); c.fill(); } }
    const w2 = c.createLinearGradient(0, H * 0.7, 0, H); w2.addColorStop(0, "#1a3a7a"); w2.addColorStop(1, "#0a1a40"); c.fillStyle = w2; c.fillRect(0, H * 0.7, W, H * 0.3);
    c.strokeStyle = "rgba(255,230,150,.5)"; c.lineWidth = 3; for (let i = 0; i < 6; i++) { const y = H * 0.75 + i * 12, o = Math.sin(t * 2 + i) * 10; c.beginPath(); c.moveTo(W * 0.62 + o, y); c.lineTo(W * 0.82 + o, y); c.stroke(); }
    const gx = ((t * 18) % (W + 160)) - 80; c.fillStyle = INK; c.beginPath(); c.moveTo(gx - 60, H * 0.82); c.quadraticCurveTo(gx, H * 0.88, gx + 60, H * 0.8); c.lineTo(gx + 50, H * 0.84); c.quadraticCurveTo(gx, H * 0.9, gx - 50, H * 0.85); c.fill(); c.fillRect(gx + 30, H * 0.7, 3, H * 0.12);
    c.strokeStyle = INK; c.lineWidth = 8; c.beginPath(); c.moveTo(W / 2, 0); c.lineTo(W / 2, H); c.moveTo(0, H * 0.45); c.lineTo(W, H * 0.45); c.stroke();
  }} />
);
// Bologna: terracotta roofs and the two leaning towers at dusk.
export const BolognaWindow: React.FC<{ p: V3; s: [number, number] }> = ({ p, s }) => (
  <CanvasPlane p={p} s={s} px={[Math.round(s[0] * 150), Math.round(s[1] * 150)]} frame="#2b3350" draw={(c, W, H) => {
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#4a6ad8"); g.addColorStop(1, "#ffb070"); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.fillStyle = "#9a3a1e"; c.fillRect(W * 0.38, H * 0.12, W * 0.1, H * 0.9); c.save(); c.translate(W * 0.6, H); c.rotate(0.06); c.fillRect(-W * 0.05, -H * 0.6, W * 0.1, H * 0.6); c.restore();
    for (let i = 0; i < 8; i++) { const x = i * W / 7 - 10, top = H * (0.62 + (i % 3) * 0.06); c.fillStyle = i % 2 ? "#c8643a" : "#d88a4a"; c.fillRect(x, top, W / 7, H - top); c.fillStyle = "#7a2a14"; c.beginPath(); c.moveTo(x - 4, top); c.lineTo(x + W / 14, top - 18); c.lineTo(x + W / 7 + 4, top); c.fill(); }
    c.strokeStyle = INK; c.lineWidth = 8; c.beginPath(); c.moveTo(W / 2, 0); c.lineTo(W / 2, H); c.stroke();
  }} />
);
export const PillBottle: React.FC<{ p: V3; s?: number; rot?: V3 }> = ({ p, s = 1, rot }) => (
  <group position={p} scale={s} rotation={rot}><Cyl p={[0, 0.18, 0]} rt={0.13} h={0.36} color="#e8862a" line={2} /><Cyl p={[0, 0.4, 0]} rt={0.14} h={0.08} color="#ffffff" line={2} /><Box p={[0, 0.17, 0.12]} s={[0.2, 0.16, 0.02]} color="#ffffff" line={1} /></group>
);
export const Pill: React.FC<{ p: V3; s?: number; rot?: V3 }> = ({ p, s = 1, rot }) => (
  <group position={p} scale={s} rotation={rot}><Ball p={[-0.05, 0, 0]} r={0.06} color="#ffffff" s={[1.4, 1, 1]} ink={0.03} /><Ball p={[0.05, 0, 0]} r={0.06} color="#e0182d" s={[1.4, 1, 1]} ink={0.03} /></group>
);
// Bathroom vanity: counter + sink + mirror on the wall behind. Solid.
export const Vanity: React.FC<{ p: V3; w?: number }> = ({ p, w = 2.6 }) => (
  <group position={p} name="vanity" userData={solidBox(w, 1.0, 1.1)}>
    <Box p={[0, 0.5, 0]} s={[w, 1.0, 1.0]} color="#e8eef8" /><Box p={[0, 1.05, 0]} s={[w + 0.1, 0.1, 1.06]} color="#b8c4d8" />
    <Cyl p={[0, 1.06, 0.05]} rt={0.36} h={0.06} color="#ffffff" line={2} /><Cyl p={[0, 1.3, -0.35]} rt={0.04} h={0.45} color="#c0c8d8" line={2} />
    {[-0.6, 0, 0.6].map((x) => <Box key={x} p={[x * w / 2, 0.55, 0.51]} s={[w / 3 - 0.1, 0.8, 0.02]} color="#d8e0ee" line={1} />)}
    <Box p={[0, 2.6, -0.48]} s={[w * 0.75, 1.7, 0.06]} color="#9ac8e8" line={3} /><Box p={[-w * 0.15, 2.9, -0.44]} s={[0.08, 0.9, 0.01]} color="#e8f6ff" line={0} />
  </group>
);
// EEG / sleep-lab cart with a squiggly brainwave screen. Solid.
export const EegCart: React.FC<{ p: V3; t: number }> = ({ p, t }) => (
  <group position={p} name="eeg cart" userData={solidBox(1.2, 0.8, 1.6)}>
    <Box p={[0, 0.5, 0]} s={[1.2, 1.0, 0.8]} color="#c8ccd8" /><Box p={[0, 1.4, -0.1]} s={[1.1, 0.8, 0.5]} color="#4a5068" />
    <CanvasPlane p={[0, 1.42, 0.16]} s={[0.9, 0.6]} px={[300, 200]} draw={(c, W, H) => { c.fillStyle = "#06140c"; c.fillRect(0, 0, W, H); c.strokeStyle = "#2fd46a"; c.lineWidth = 4;
      for (let r = 0; r < 3; r++) { c.beginPath(); for (let x = 0; x < W; x += 4) { const y = H * (0.25 + r * 0.25) + Math.sin(x * 0.12 + t * 6 + r) * 10 * Math.sin(x * 0.03 + r); x ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); } }} />
    {[-0.3, 0, 0.3].map((x) => <Ball key={x} p={[x, 1.05, 0.38]} r={0.05} color={x ? "#e0182d" : "#ffe14a"} ink={0.02} />)}
  </group>
);
// Family tree: 5 generations of round heads; `hit` lists the heads (gen,index) that never slept; k reveals rows, hk lights the hits.
export const FamilyTree: React.FC<{ p: V3; s: [number, number]; k: number; hk: number[]; years?: boolean }> = ({ p, s, k, hk, years }) => (
  <CanvasPlane p={p} s={s} px={[Math.round(s[0] * 140), Math.round(s[1] * 140)]} frame="#5a3418" draw={(c, W, H) => {
    c.fillStyle = "#f4e6c8"; c.fillRect(0, 0, W, H); const rows = 5, n = [2, 3, 4, 3, 2], hits = [[0, 1], [2, 0], [3, 2], [4, 1]];
    const at = (r: number, i: number) => [W * (i + 1) / (n[r] + 1), H * (0.12 + r * 0.19)];
    for (let r = 0; r < rows; r++) { const rk = clamp(k * rows - r); if (rk <= 0) break;
      for (let i = 0; i < n[r]; i++) { const [x, y] = at(r, i); if (r > 0) { const [px, py] = at(r - 1, Math.min(i, n[r - 1] - 1)); c.strokeStyle = "#5a3418"; c.lineWidth = 4; c.beginPath(); c.moveTo(px, py + 22); c.lineTo(x, y - 22); c.stroke(); }
        const hi = hits.findIndex(([a, b]) => a === r && b === i), lit = hi >= 0 ? clamp(hk[hi] ?? 0) : 0;
        c.globalAlpha = rk; c.fillStyle = lit > 0 ? `rgb(${lerp(255, 230, lit)},${lerp(255, 40, lit)},${lerp(255, 50, lit)})` : "#ffffff"; c.strokeStyle = INK; c.lineWidth = 5; c.beginPath(); c.arc(x, y, 22, 0, 7); c.fill(); c.stroke();
        c.fillStyle = INK; for (const sx of [-7, 7]) { c.beginPath(); c.arc(x + sx, y - 2, lit > 0.5 ? 6 : 3, 0, 7); c.fill(); }
        if (lit > 0.5) { c.strokeStyle = "#e0182d"; c.lineWidth = 5; c.beginPath(); c.arc(x, y, 32, 0, 7); c.stroke(); }
        c.globalAlpha = 1; }
      if (years) txt(c, ["1700s", "1800s", "1850s", "1900s", "1980s"][r], W * 0.1, H * (0.12 + r * 0.19), 22, "#7a4a2a"); }
  }} />
);
// Old ledger book lying open on a table (pages flip; the left page shows the given year once `k` > 0.5).
export const Ledger: React.FC<{ p: V3; flip: number; year: string; k: number }> = ({ p, flip, year, k }) => {
  const page = (c: CanvasRenderingContext2D, W: number, H: number, y?: string) => { c.fillStyle = "#efdcae"; c.fillRect(0, 0, W, H); c.strokeStyle = "rgba(90,52,24,.55)"; c.lineWidth = 3; for (let yy = 50; yy < H - 20; yy += 26) { c.beginPath(); c.moveTo(20, yy); for (let x = 20; x < W - 20; x += 18) c.lineTo(x, yy + Math.sin(x * 0.5 + yy) * 3); c.stroke(); } if (y) { c.fillStyle = "rgba(239,220,174,.9)"; c.fillRect(20, 10, W - 40, 70); txt(c, y, W / 2, 46, 54, "#7a1a10"); } };
  return (<group position={p}>
    <Box p={[0, 0.03, 0]} s={[1.9, 0.06, 1.3]} color="#5a2a14" line={2} />
    <CanvasPlane p={[-0.45, 0.075, 0]} s={[0.86, 1.2]} rot={[-Math.PI / 2, 0, 0]} px={[200, 280]} draw={(c, W, H) => page(c, W, H, k > 0.5 ? year : undefined)} />
    <CanvasPlane p={[0.45, 0.075, 0]} s={[0.86, 1.2]} rot={[-Math.PI / 2, 0, 0]} px={[200, 280]} draw={(c, W, H) => page(c, W, H)} />
    {flip > 0 && flip < 1 ? <group position={[0, 0.08, 0]} rotation={[0, 0, flip * Math.PI]}><CanvasPlane p={[0.43, 0, 0]} s={[0.86, 1.2]} rot={[-Math.PI / 2, 0, 0]} px={[100, 140]} draw={(c, W, H) => page(c, W, H)} /></group> : null}
  </group>);
};
// Lightbox on the wall with three brain scans; each scan's dark damaged centre circles in at its own k.
export const ScanBox: React.FC<{ p: V3; s: [number, number]; on: number; marks: number[] }> = ({ p, s, on, marks }) => (
  <CanvasPlane p={p} s={s} px={[Math.round(s[0] * 140), Math.round(s[1] * 140)]} frame="#2b3350" draw={(c, W, H) => {
    c.fillStyle = on > 0 ? `rgb(${lerp(30, 220, on)},${lerp(34, 236, on)},${lerp(44, 250, on)})` : "#1e222c"; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 3; i++) { const x = W * (i + 0.5) / 3, y = H / 2, r = W / 8; c.globalAlpha = on; c.fillStyle = "#2a2e3a"; c.beginPath(); c.ellipse(x, y, r, r * 1.2, 0, 0, 7); c.fill();
      c.strokeStyle = "#8a90a8"; c.lineWidth = 3; for (let j = 0; j < 5; j++) { c.beginPath(); c.arc(x + (j - 2) * 8, y - r * 0.4 + j * 10, r * 0.5, 0.3, 2.6); c.stroke(); }
      c.fillStyle = "#06080e"; c.beginPath(); c.ellipse(x, y + 4, r * 0.24, r * 0.18, 0, 0, 7); c.fill();
      const m = clamp(marks[i] ?? 0); if (m > 0) { c.strokeStyle = "#e0182d"; c.lineWidth = 7; c.beginPath(); c.arc(x, y + 4, r * 0.42, -1.5, -1.5 + m * 6.3); c.stroke(); }
      c.globalAlpha = 1; }
  }} />
);
// Brain cross-section on a pedestal. thal: thalamus glow 0..1; eat: 0..1 holes eaten out of the thalamus. Solid pedestal.
export const BrainModel: React.FC<{ p: V3; t: number; thal: number; eat: number; s?: number }> = ({ p, t, thal, eat, s = 1 }) => (
  <group position={p} scale={s} name="brain pedestal" userData={solidRound(0.9, 1.3)}>
    <Cyl p={[0, 0.65, 0]} rt={0.7} rb={0.85} h={1.3} color="#e8e4dc" /><Cyl p={[0, 1.33, 0]} rt={0.9} h={0.08} color="#c8a040" line={2} />
    <group position={[0, 2.6, 0]} rotation={[0, Math.sin(t * 0.6) * 0.25, 0]}>
      <Ball p={[-0.55, 0, 0]} r={1.05} color="#f2a0b4" s={[0.95, 1.0, 1.1]} /><Ball p={[0.55, 0, 0]} r={1.05} color="#f2a0b4" s={[0.95, 1.0, 1.1]} />
      <Ball p={[0, -0.85, -0.6]} r={0.5} color="#e08aa0" s={[1.4, 0.8, 1]} /><Cyl p={[0, -1.25, -0.3]} rt={0.18} h={0.6} color="#e08aa0" line={2} />
      <CanvasPlane p={[0, 0.05, 1.06]} s={[1.9, 1.7]} px={[300, 270]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.strokeStyle = "rgba(160,40,80,.55)"; c.lineWidth = 5;
        for (let i = 0; i < 9; i++) { c.beginPath(); c.arc(W / 2 + (i % 3 - 1) * 70, 40 + Math.floor(i / 3) * 40, 30, 0.2, 2.9); c.stroke(); } }} />
      <Ball p={[-0.22, 0.0, 0.95]} r={0.28 * (1 - eat * 0.35)} color={eat > 0.5 ? "#8a6a70" : "#ffd24a"} ink={0.03} />
      <Ball p={[0.22, 0.0, 0.95]} r={0.28 * (1 - eat * 0.35)} color={eat > 0.5 ? "#8a6a70" : "#ffd24a"} ink={0.03} />
      {[[-0.28, 0.1], [0.18, -0.1], [0.3, 0.12], [-0.12, -0.12], [0.02, 0.16]].map(([x, y], i) => clamp(eat * 5 - i) > 0 ? <Ball key={i} p={[x, y, 1.2]} r={0.07 * clamp(eat * 5 - i)} color="#1a0a10" ink={0} /> : null)}
      {thal > 0 ? <Glow p={[0, 0, 1.3]} r={1.1} color={eat > 0.5 ? "rgba(200,60,80,1)" : "rgba(255,220,80,1)"} o={0.55 * thal * (1 - eat * 0.6)} /> : null}
    </group>
  </group>
);
// A misfolded protein: crumpled spiky purple blob.
export const Prion: React.FC<{ p: V3; s?: number; t: number }> = ({ p, s = 1, t }) => (
  <group position={p} scale={s} rotation={[t * 1.3, t * 0.9, 0]}>
    <Ball p={[0, 0, 0]} r={0.14} color="#7c3ad8" ink={0.03} />
    {[[1, 0, 0], [-0.7, 0.7, 0], [0, -1, 0.3], [0.3, 0.5, -0.8], [-0.4, -0.3, 0.9]].map((d, i) => <Ball key={i} p={[d[0] * 0.14, d[1] * 0.14, d[2] * 0.14]} r={0.07} color="#a05ae8" ink={0.03} />)}
  </group>
);
// Rotating DNA double helix; the rung at index `bad` glows red when badK > 0.
export const Helix: React.FC<{ p: V3; t: number; h?: number; bad?: number; badK?: number }> = ({ p, t, h = 4, bad = 6, badK = 0 }) => {
  const n = 14;
  return (<group position={p} rotation={[0, t * 0.9, 0]}>
    {Array.from({ length: n }, (_, i) => { const y = (i / (n - 1)) * h, a = i * 0.55, x = Math.cos(a) * 0.6, z = Math.sin(a) * 0.6, isBad = i === bad && badK > 0;
      return (<group key={i}><Ball p={[x, y, z]} r={0.13} color="#2f6bff" ink={0.03} /><Ball p={[-x, y, -z]} r={0.13} color="#2fd46a" ink={0.03} />
        <group position={[0, y, 0]} rotation={[0, -a, 0]}><Box p={[0, 0, 0]} s={[1.2, 0.07, 0.07]} color={isBad ? "#e0182d" : "#ffe14a"} line={1} /></group>
        {isBad ? <Glow p={[0, y, 0]} r={0.9} color="rgba(255,40,60,1)" o={0.6 * badK} /> : null}</group>); })}
  </group>);
};
// Thought bubble with a power button; state 0 = ON (green), pressing (0..1) dims it, fail flashes red.
export const PowerBubble: React.FC<{ p: V3; s?: number; press: number; fail: number; t: number }> = ({ p, s = 1, press, fail, t }) => (
  <CanvasPlane p={p} s={[1.8 * s, 1.5 * s]} px={[300, 250]} face draw={(c, W, H) => {
    c.clearRect(0, 0, W, H); c.fillStyle = "#ffffff"; c.strokeStyle = INK; c.lineWidth = 7; c.beginPath(); c.ellipse(W / 2, H * 0.42, W * 0.46, H * 0.38, 0, 0, 7); c.fill(); c.stroke();
    c.beginPath(); c.arc(W * 0.2, H * 0.9, 12, 0, 7); c.fill(); c.stroke();
    const red = fail > 0 && Math.floor(t * 8) % 2 === 0, col = red ? "#e0182d" : press > 0.5 ? "#8a90a8" : "#2fd46a", r = 58 * (1 - press * 0.08);
    c.fillStyle = col; c.beginPath(); c.arc(W / 2, H * 0.42, r, 0, 7); c.fill(); c.stroke();
    c.strokeStyle = "#ffffff"; c.lineWidth = 12; c.lineCap = "round"; c.beginPath(); c.arc(W / 2, H * 0.44, 30, -1.1, 4.25); c.stroke(); c.beginPath(); c.moveTo(W / 2, H * 0.44 - 44); c.lineTo(W / 2, H * 0.44 - 8); c.stroke();
  }} />
);
// Floating "Z z z" letters.
export const Zzz: React.FC<{ p: V3; s?: number; o?: number }> = ({ p, s = 1, o = 1 }) => o <= 0 ? null : (
  <CanvasPlane p={p} s={[1.2 * s, 1.0 * s]} px={[240, 200]} face draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.globalAlpha = o; c.strokeStyle = INK; c.lineWidth = 8; c.font = "900 90px Inter, Arial"; c.textBaseline = "middle";
    [["Z", 20, 140, 90], ["z", 110, 90, 64], ["z", 170, 46, 46]].forEach(([l, x, y, px]) => { c.font = `900 ${px}px Inter, Arial`; c.strokeText(l as string, x as number, y as number); c.fillStyle = "#9ac8ff"; c.fillText(l as string, x as number, y as number); }); c.globalAlpha = 1; }} />
);
