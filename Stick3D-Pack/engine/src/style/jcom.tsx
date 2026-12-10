// Props for "J-Com fat finger" (Tokyo 2005): trading desk (solid) with a camera-facing order screen, order-form drawer,
// share-certificate stacks, ghost (non-existent) certificates, exchange server rack (solid), red cancel envelope, empty delivery crate (solid),
// yen coin, red lattice tower for the skyline.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, solidBox } from "./kit";

export const NAVY = "#0e1630";
type Form = { qty: string; price: string; hi?: "qty" | "price" | "both"; bad?: number; status?: string; statusColor?: string; warn?: number; err?: number; blank?: boolean };
const rr = (c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
/* order ticket UI drawn on any screen canvas */
export const drawForm = (c: CanvasRenderingContext2D, W: number, H: number, f: Form) => {
  c.fillStyle = NAVY; c.fillRect(0, 0, W, H);
  c.fillStyle = "#1f3a8a"; c.fillRect(0, 0, W, H * 0.16); c.fillStyle = "#fff"; c.font = `900 ${H * 0.09}px Inter, Arial`; c.textAlign = "left"; c.textBaseline = "middle"; c.fillText("SELL ORDER", W * 0.05, H * 0.08);
  c.fillStyle = "#ffd23a"; c.textAlign = "right"; c.fillText("J-COM", W * 0.95, H * 0.08);
  const box = (y: number, label: string, val: string, on: boolean) => {
    c.textAlign = "left"; c.fillStyle = "#9fb4ff"; c.font = `800 ${H * 0.075}px Inter, Arial`; c.fillText(label, W * 0.06, y + H * 0.1);
    rr(c, W * 0.34, y, W * 0.6, H * 0.2, 12); c.fillStyle = "#f4f6ff"; c.fill(); c.lineWidth = H * 0.02;
    c.strokeStyle = on ? (f.bad ? `rgba(255,40,50,${0.5 + 0.5 * f.bad})` : "#31d46a") : "#3a4a7a"; c.stroke();
    if (!f.blank) { c.fillStyle = "#0b0d1a"; c.font = `900 ${H * 0.13}px Inter, Arial`; c.textAlign = "right"; c.fillText(val, W * 0.91, y + H * 0.105); }
  };
  box(H * 0.22, "SHARES", f.qty, f.hi === "qty" || f.hi === "both"); box(H * 0.48, "PRICE", f.price, f.hi === "price" || f.hi === "both");
  if (f.status) { c.fillStyle = f.statusColor ?? "#31d46a"; c.font = `900 ${H * 0.1}px Inter, Arial`; c.textAlign = "center"; c.fillText(f.status, W / 2, H * 0.84); }
  if (f.warn && f.warn > 0) { // warning popup
    const k = f.warn, w = W * 0.78 * k, h = H * 0.56 * k; c.save(); c.translate(W / 2, H * 0.52);
    rr(c, -w / 2, -h / 2, w, h, 14); c.fillStyle = "#f4f1e8"; c.fill(); c.lineWidth = 8; c.strokeStyle = INK; c.stroke();
    c.fillStyle = "#ffcc1a"; c.beginPath(); c.moveTo(0, -h * 0.4); c.lineTo(h * 0.2, -h * 0.05); c.lineTo(-h * 0.2, -h * 0.05); c.closePath(); c.fill(); c.lineWidth = 5; c.stroke();
    c.fillStyle = INK; c.font = `900 ${h * 0.22}px Inter, Arial`; c.textAlign = "center"; c.fillText("!", 0, -h * 0.17);
    c.font = `900 ${h * 0.15}px Inter, Arial`; c.fillText("WARNING", 0, h * 0.1);
    rr(c, -w * 0.18, h * 0.22, w * 0.36, h * 0.18, 8); c.fillStyle = "#2f6bff"; c.fill(); c.fillStyle = "#fff"; c.font = `900 ${h * 0.12}px Inter, Arial`; c.fillText("OK", 0, h * 0.31); c.restore();
  }
  if (f.err && f.err > 0) { c.fillStyle = `rgba(200,20,30,${0.85 * f.err})`; c.fillRect(0, H * 0.72, W, H * 0.24); c.fillStyle = "#fff"; c.font = `900 ${H * 0.1}px Inter, Arial`; c.textAlign = "center"; c.fillText("CANCEL FAILED", W / 2, H * 0.84); }
};
/* generic screen with a draw fn; framed monitor shell, faces +z */
export const Screen: React.FC<{ p: V3; s: [number, number]; rot?: V3; draw: (c: CanvasRenderingContext2D, W: number, H: number) => void; stand?: boolean }> = ({ p, s, rot, draw, stand = true }) => (
  <group position={p} rotation={rot}>
    {stand ? <><Box p={[0, -s[1] / 2 - 0.2, -0.06]} s={[0.12, 0.4, 0.1]} color="#2b3350" line={2} /><Box p={[0, -s[1] / 2 - 0.39, -0.06]} s={[0.6, 0.04, 0.4]} color="#2b3350" line={2} /></> : null}
    <CanvasPlane p={[0, 0, 0.03]} s={s} px={[Math.round(s[0] * 400), Math.round(s[1] * 400)]} frame="#1b1f33" draw={draw} />
  </group>
);
/* trading desk (solid), keyboard, phone, mug, papers; screens are added by the scene */
export const TradeDesk: React.FC<{ p: V3; w?: number; d?: number; top?: string; leg?: string }> = ({ p, w = 3.0, d = 1.2, top = "#d8dce8", leg = "#5a6488" }) => (
  <group position={p} name="trade desk" userData={solidBox(w, d, 1.1)}>
    <Box p={[0, 1.0, 0]} s={[w, 0.16, d]} color={top} /><Box p={[0, 0.5, d / 2 - 0.08]} s={[w - 0.1, 0.92, 0.1]} color={leg} />
    <Box p={[-w / 2 + 0.1, 0.5, 0]} s={[0.12, 0.92, d - 0.1]} color={leg} line={2} /><Box p={[w / 2 - 0.1, 0.5, 0]} s={[0.12, 0.92, d - 0.1]} color={leg} line={2} />
    <Box p={[-0.3, 1.11, -0.25]} s={[1.0, 0.05, 0.32]} color="#2b2f40" line={2} />
    <Box p={[w / 2 - 0.45, 1.13, 0.2]} s={[0.4, 0.1, 0.28]} color="#3a3a46" line={2} /><Cyl p={[-w / 2 + 0.35, 1.2, 0.25]} rt={0.1} h={0.22} color="#e8e0d0" line={2} />
    <Box p={[w / 2 - 0.9, 1.1, -0.2]} s={[0.5, 0.02, 0.36]} color="#f4efe0" line={1} rot={[0, 0.3, 0]} />
  </group>
);
/* a stack of share certificates; n sheets tall (h = n*0.06) */
export const CertStack: React.FC<{ p: V3; h: number; w?: number; color?: string; band?: string }> = ({ p, h, w = 1.0, color = "#f4ecd0", band = "#2f6bff" }) => h <= 0.01 ? null : (
  <group position={p}>
    <Box p={[0, h / 2, 0]} s={[w, h, w * 0.7]} color={color} line={2} />
    {Array.from({ length: Math.max(1, Math.floor(h / 0.5)) }, (_, i) => <Box key={i} p={[0, 0.25 + i * 0.5, 0]} s={[w + 0.02, 0.06, w * 0.7 + 0.02]} color={band} line={1} />)}
  </group>
);
/* see-through dashed certificate: a share that doesn't exist */
export const GhostCert: React.FC<{ p: V3; s?: number; o?: number; rot?: V3 }> = ({ p, s = 1, o = 1, rot }) => (
  <CanvasPlane p={p} rot={rot} s={[0.9 * s, 0.6 * s]} px={[180, 120]} face additive draw={(c, W, H) => {
    c.clearRect(0, 0, W, H); c.globalAlpha = o; c.strokeStyle = "#9fe8ff"; c.lineWidth = 6; c.setLineDash([12, 8]); c.strokeRect(6, 6, W - 12, H - 12);
    c.setLineDash([]); c.fillStyle = "rgba(120,200,255,.25)"; c.fillRect(10, 10, W - 20, H - 20); c.fillStyle = "#cff4ff"; c.font = "900 34px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("SHARE", W / 2, H / 2); }} />
);
/* exchange server rack (solid) with blinking LEDs; glitch 0..1 turns them red and flickers */
export const Rack: React.FC<{ p: V3; t: number; glitch?: number; seed?: number }> = ({ p, t, glitch = 0, seed = 1 }) => (
  <group position={p} name="server rack" userData={solidBox(1.2, 1.0, 3.2)}>
    <Box p={[0, 1.6, 0]} s={[1.2, 3.2, 1.0]} color="#20243a" />
    {Array.from({ length: 8 }, (_, i) => <group key={i}><Box p={[0, 0.35 + i * 0.36, 0.51]} s={[1.0, 0.26, 0.03]} color="#2e3452" line={1} />
      {[0, 1, 2].map((j) => { const on = Math.sin(t * (7 + j * 3 + i) + seed * 5 + i * j) > (glitch > 0.5 ? -0.6 : 0.2); return <Ball key={j} p={[-0.38 + j * 0.12, 0.35 + i * 0.36, 0.54]} r={0.035} color={on ? (glitch > 0.5 && (i + j + seed) % 2 ? "#ff2a3a" : "#31f47a") : "#0a0c14"} ink={0} />; })}</group>)}
  </group>
);
export const Envelope: React.FC<{ p: V3; s?: number; rot?: V3; color?: string }> = ({ p, s = 1, rot, color = "#e0182d" }) => (
  <group position={p} rotation={rot} scale={s}><Box p={[0, 0, 0]} s={[0.6, 0.38, 0.05]} color={color} line={2} />
    <CanvasPlane p={[0, 0, 0.03]} s={[0.56, 0.34]} px={[112, 68]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.strokeStyle = "#fff"; c.lineWidth = 4; c.beginPath(); c.moveTo(4, 4); c.lineTo(W / 2, H * 0.6); c.lineTo(W - 4, 4); c.stroke(); c.fillStyle = "#fff"; c.font = "900 18px Inter, Arial"; c.textAlign = "center"; c.fillText("CANCEL", W / 2, H * 0.9); }} /></group>
);
/* open delivery crate (solid), empty inside */
export const Crate: React.FC<{ p: V3; rotY?: number; label?: string }> = ({ p, rotY = 0, label = "DELIVERY" }) => (
  <group position={p} rotation={[0, rotY, 0]} name="crate" userData={solidBox(1.8, 1.4, 1.1)}>
    <Box p={[0, 0.05, 0]} s={[1.8, 0.1, 1.4]} color="#7a5a32" line={2} />
    <Box p={[0, 0.55, 0.67]} s={[1.8, 1.0, 0.08]} color="#c89a5a" /><Box p={[0, 0.55, -0.67]} s={[1.8, 1.0, 0.08]} color="#c89a5a" />
    <Box p={[0.87, 0.55, 0]} s={[0.08, 1.0, 1.4]} color="#b88a4a" /><Box p={[-0.87, 0.55, 0]} s={[0.08, 1.0, 1.4]} color="#b88a4a" />
    <Box p={[0, 0.12, 0]} s={[1.6, 0.03, 1.2]} color="#3a2a18" line={0} />
    <CanvasPlane p={[0, 0.6, 0.72]} s={[1.4, 0.4]} px={[280, 80]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.fillStyle = "#1a1a22"; c.font = "900 44px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(label, W / 2, H / 2); }} />
  </group>
);
export const YenCoin: React.FC<{ p: V3; r?: number; spin?: number }> = ({ p, r = 0.5, spin = 0 }) => (
  <group position={p} rotation={[0, spin, 0]}><Cyl p={[0, 0, 0]} rt={r} h={0.12} color="#e8b830" rot={[Math.PI / 2, 0, 0]} />
    <CanvasPlane p={[0, 0, 0.07]} s={[r * 1.4, r * 1.4]} px={[128, 128]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.fillStyle = "#8a5a10"; c.font = "900 100px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("¥", W / 2, H / 2 + 6); }} /></group>
);
/* red-and-white lattice tower (Tokyo skyline landmark, generic) */
export const RedTower: React.FC<{ p: V3; h?: number }> = ({ p, h = 12 }) => (
  <group position={p}>
    {Array.from({ length: 6 }, (_, i) => { const y0 = (i / 6) * h, y1 = ((i + 1) / 6) * h, r0 = 1.6 * (1 - i / 6) + 0.15, r1 = 1.6 * (1 - (i + 1) / 6) + 0.15; return <Cyl key={i} p={[0, (y0 + y1) / 2, 0]} rt={r1} rb={r0} h={y1 - y0} color={i % 2 ? "#f4f2ec" : "#e0302a"} line={3} />; })}
    <Box p={[0, h * 0.42, 0]} s={[1.6, 0.4, 1.6]} color="#f4f2ec" line={3} /><Box p={[0, h * 0.72, 0]} s={[0.9, 0.3, 0.9]} color="#f4f2ec" line={3} />
    <Cyl p={[0, h + 1, 0]} rt={0.04} rb={0.12} h={2} color="#e0302a" line={2} />
  </group>
);
export { INK };
