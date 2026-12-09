// Casino / card-counting props (first used in videos/MitBlackjack.tsx): blackjack table with felt print + card shoe,
// slot machine with spinning reels, cocktail glass (holdable), standing card (upright, for flying/fanned cards),
// count bubble (+1 / -1 running count), odds balance (HOUSE vs PLAYER tips), CCTV monitor wall, chalkboard, briefcase.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, clamp, lerp, solidRound, solidBox } from "./kit";
import { Glow } from "./props";

// Half-moon blackjack table: top surface at y = 1.1, players stand on the +z (curved) side, dealer on -z.
export const BJTable: React.FC<{ p: V3; s?: number; rotY?: number; frost?: number }> = ({ p, s = 1, rotY = 0, frost = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]} scale={s} name="blackjack table" userData={solidRound(2.3, 1.12)}>
    <Box p={[0, 0.5, -0.2]} s={[3.2, 1.0, 1.2]} color="#4a2414" />
    <Cyl p={[0, 1.02, 0]} rt={2.3} h={0.16} color="#6a3418" />
    <Cyl p={[0, 1.1, 0]} rt={2.05} h={0.04} color={frost > 0 ? "#4a8aa8" : "#1d7a4a"} line={1} />
    <CanvasPlane p={[0, 1.13, 0]} rot={[-Math.PI / 2, 0, 0]} s={[3.9, 3.9]} px={[400, 400]} draw={(c, W, H) => {
      c.clearRect(0, 0, W, H); c.strokeStyle = "rgba(255,230,160,.85)"; c.lineWidth = 4; c.beginPath(); c.arc(W / 2, H / 2, 150, 0.15, Math.PI - 0.15); c.stroke();
      c.fillStyle = "rgba(255,230,160,.9)"; c.font = "900 22px Inter, Arial"; c.textAlign = "center"; c.fillText("BLACKJACK PAYS 3 TO 2", W / 2, H / 2 + 70);
      c.font = "700 15px Inter, Arial"; c.fillText("DEALER MUST HIT SOFT 17", W / 2, H / 2 + 96);
      for (let i = 0; i < 5; i++) { const a = 0.45 + i * 0.56; c.strokeStyle = "rgba(255,230,160,.8)"; c.lineWidth = 3; c.strokeRect(W / 2 + Math.cos(a) * 160 - 16, H / 2 + Math.sin(a) * 160 - 22, 32, 44); }
      if (frost > 0) { c.fillStyle = `rgba(220,240,255,${0.35 * frost})`; c.fillRect(0, 0, W, H); }
    }} />
    {/* card shoe + chip tray on dealer side */}
    <Box p={[1.3, 1.3, -1.2]} s={[0.5, 0.34, 0.7]} color="#2a1a10" rot={[0, -0.3, 0]} />
    <Box p={[1.3, 1.35, -0.86]} s={[0.36, 0.22, 0.05]} color="#fffdf6" line={1} rot={[0, -0.3, 0]} />
    <Box p={[0, 1.18, -1.55]} s={[1.6, 0.1, 0.4]} color="#2a1a10" />
    {["#e5233a", "#2f6bff", "#111", "#2fd46a", "#7c4dff", "#f7f2e6"].map((col, i) => <Cyl key={i} p={[-0.65 + i * 0.26, 1.26, -1.55]} rt={0.1} h={0.08} color={col} line={1} rot={[Math.PI / 2, 0, 0]} />)}
  </group>
);

// Upright card: face toward +z, rotate it via `rot` (used for flying cards and fans). label like "10", "A"; red hearts / black spades.
export const StandCard: React.FC<{ p: V3; rot?: V3; s?: number; label: string; red?: boolean; back?: boolean }> = ({ p, rot, s = 1, label, red, back }) => (
  <CanvasPlane p={p} rot={rot} s={[0.7 * s, 1.0 * s]} px={[140, 200]} frame={INK} draw={(c, W, H) => {
    if (back) { c.fillStyle = "#b3122e"; c.fillRect(0, 0, W, H); c.strokeStyle = "#fff"; c.lineWidth = 6; c.strokeRect(12, 12, W - 24, H - 24); for (let i = -H; i < W; i += 18) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + H, H); c.lineWidth = 2; c.stroke(); } return; }
    c.fillStyle = "#fffdf6"; c.fillRect(0, 0, W, H); c.fillStyle = red ? "#e5233a" : "#111"; c.textAlign = "center"; c.textBaseline = "middle";
    c.font = "900 44px Inter, Arial"; c.fillText(label, 34, 34); c.font = "900 90px Inter, Arial"; c.fillText(red ? "♥" : "♠", W / 2, H / 2 + 14);
  }} />
);

// Cocktail (martini) glass; base at p, ~0.5 tall at s=1.
export const Cocktail: React.FC<{ p: V3; rot?: V3; s?: number; slosh?: number }> = ({ p, rot, s = 1, slosh = 0 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Cyl p={[0, 0.01, 0]} rt={0.13} h={0.02} color="#dff4ff" line={1} />
    <Cyl p={[0, 0.14, 0]} rt={0.018} h={0.26} color="#dff4ff" line={1} />
    <Cyl p={[0, 0.36, 0]} rt={0.2} rb={0.02} h={0.2} color="#e8f8ff" line={2} />
    <Cyl p={[0, 0.4, 0]} rt={0.16} rb={0.06} h={0.08} color="#ff7a3a" line={0} rot={[slosh * 0.3, 0, slosh * 0.4]} />
    <Ball p={[0.1, 0.48, 0]} r={0.04} color="#2fd46a" ink={0} />
  </group>
);

// Slot machine, faces +z. spin 0..1 blurs reels; win shows 7 7 7.
export const Slot: React.FC<{ p: V3; t: number; color?: string; rotY?: number; seed?: number }> = ({ p, t, color = "#c8202e", rotY = 0, seed = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]} name="slot machine" userData={solidBox(1.1, 0.8, 1.8)}>
    <Box p={[0, 0.9, 0]} s={[1.1, 1.8, 0.8]} color={color} />
    <Box p={[0, 2.0, 0.05]} s={[1.2, 0.4, 0.7]} color="#ffc23a" />
    <CanvasPlane p={[0, 1.25, 0.41]} s={[0.86, 0.5]} px={[172, 100]} frame={INK} draw={(c, W, H) => {
      c.fillStyle = "#fffdf6"; c.fillRect(0, 0, W, H); c.font = "900 50px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      const sy = ["7", "♦", "★", "♣", "$"]; for (let i = 0; i < 3; i++) { const k = Math.floor(t * 9 + i * 3 + seed * 5) % 5; c.fillStyle = k === 0 ? "#e5233a" : "#1a1a22"; c.fillText(sy[k], W * (i + 0.5) / 3, H / 2 + 3); }
    }} />
    <Glow p={[0, 2.0, 0.5]} r={0.7} color="rgba(255,210,90,1)" o={0.35 + 0.2 * Math.sin(t * 6 + seed)} />
    <Cyl p={[0.66, 1.3, 0]} rt={0.04} h={0.6} color="#c8ccd6" line={1} /><Ball p={[0.66, 1.62, 0]} r={0.09} color="#e5233a" />
    <Box p={[0, 0.55, 0.42]} s={[0.6, 0.1, 0.06]} color="#1a1a22" line={1} />
  </group>
);

// Floating running-count bubble ("+1", "-1", "+5")
export const CountBubble: React.FC<{ p: V3; text: string; color?: string; s?: number }> = ({ p, text, color = "#2fd46a", s = 1 }) => (
  <CanvasPlane p={p} s={[0.9 * s, 0.55 * s]} px={[180, 110]} face draw={(c, W, H) => {
    c.clearRect(0, 0, W, H); c.fillStyle = color; c.strokeStyle = INK; c.lineWidth = 8; c.beginPath(); c.roundRect(6, 6, W - 12, H - 12, 40); c.fill(); c.stroke();
    c.fillStyle = "#fff"; c.font = "900 64px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.lineWidth = 6; c.strokeText(text, W / 2, H / 2 + 3); c.fillText(text, W / 2, H / 2 + 3);
  }} />
);

// Balance: tip -1 = HOUSE side down (left), +1 = PLAYER side down (right). Pans hang level.
export const OddsScale: React.FC<{ p: V3; tip: number; s?: number }> = ({ p, tip, s = 1 }) => {
  const a = -tip * 0.32, L = 1.6;
  return (<group position={p} scale={s}>
    <Cyl p={[0, 0.06, 0]} rt={0.6} h={0.12} color="#8a5a1e" /><Cyl p={[0, 1.3, 0]} rt={0.08} h={2.5} color="#ffc23a" />
    <group position={[0, 2.5, 0]} rotation={[0, 0, a]}>
      <Box p={[0, 0, 0]} s={[L * 2 + 0.2, 0.12, 0.12]} color="#ffc23a" />
      {[-1, 1].map((sd) => (<group key={sd} position={[sd * L, 0, 0]} rotation={[0, 0, -a]}>
        <Cyl p={[0, -0.5, 0]} rt={0.015} h={1.0} color="#2b3350" line={0} />
        <Cyl p={[0, -1.0, 0]} rt={0.55} rb={0.4} h={0.12} color="#ffc23a" />
        <CanvasPlane p={[0, -1.35, 0.1]} s={[1.2, 0.36]} px={[240, 72]} frame={INK} draw={(c, W, H) => { c.fillStyle = sd < 0 ? "#1a1a22" : "#2fd46a"; c.fillRect(0, 0, W, H); c.fillStyle = "#fff"; c.font = "900 44px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(sd < 0 ? "HOUSE" : "PLAYER", W / 2, H / 2 + 2); }} />
      </group>))}
    </group>
    <Ball p={[0, 2.62, 0]} r={0.14} color="#ffc23a" />
  </group>);
};

// CCTV monitor wall: n x m screens, each drawing a top-down table with a few heads; `hi` index highlights one red.
export const CctvWall: React.FC<{ p: V3; t: number; cols?: number; rows?: number; hi?: number; scan?: number }> = ({ p, t, cols = 3, rows = 2, hi = -1, scan = 0 }) => (
  <group position={p}>
    <Box p={[0, 0, -0.12]} s={[cols * 1.5 + 0.3, rows * 1.0 + 0.3, 0.2]} color="#1a1e28" />
    {Array.from({ length: cols * rows }, (_, i) => { const cx = (i % cols - (cols - 1) / 2) * 1.5, cy = ((rows - 1) / 2 - Math.floor(i / cols)) * 1.0; return (
      <CanvasPlane key={i} p={[cx, cy, 0]} s={[1.38, 0.88]} px={[208, 132]} frame="#3a3e48" draw={(c, W, H) => {
        c.fillStyle = "#0c2a1c"; c.fillRect(0, 0, W, H); c.fillStyle = "#1d7a4a"; c.beginPath(); c.ellipse(W / 2, H * 0.3, 80, 50, 0, 0, Math.PI); c.fill();
        for (let k = 0; k < 4; k++) { const x = W / 2 + Math.cos(0.5 + k * 0.7) * 86, y = H * 0.3 + Math.sin(0.5 + k * 0.7) * 56 + Math.sin(t * 2 + i + k) * 2; c.fillStyle = "#e8e8e8"; c.beginPath(); c.arc(x, y, 9, 0, 7); c.fill(); }
        c.fillStyle = "rgba(255,255,255,.06)"; for (let y = (t * 40 + i * 13) % 8; y < H; y += 8) c.fillRect(0, y, W, 2);
        c.fillStyle = "#e5233a"; c.font = "700 13px Inter, Arial"; c.fillText(`● CAM ${i + 1}`, 8, 16);
        if (i === hi) { c.strokeStyle = "#ff2a3d"; c.lineWidth = 8; c.strokeRect(4, 4, W - 8, H - 8); }
        if (scan > 0) { c.fillStyle = "rgba(120,255,160,.18)"; c.fillRect(0, ((t * 1.2 + i * 0.3) % 1) * H, W, 10); }
      }} />); })}
  </group>
);

// Chalkboard on a wall plane (faces +z). lines appear with k 0..1 (each line by its share of k).
export const Chalkboard: React.FC<{ p: V3; s: [number, number]; lines: string[]; k: number }> = ({ p, s, lines, k }) => (
  <CanvasPlane p={p} s={s} px={[Math.round(s[0] * 120), Math.round(s[1] * 120)]} frame="#6a3a1e" draw={(c, W, H) => {
    c.fillStyle = "#20382c"; c.fillRect(0, 0, W, H); c.fillStyle = "rgba(255,255,255,.05)"; for (let i = 0; i < 30; i++) c.fillRect((i * 97) % W, (i * 53) % H, 40, 3);
    c.fillStyle = "#f4f0e0"; c.textAlign = "left"; c.textBaseline = "top"; const sz = Math.round(H / (lines.length + 1.2)); c.font = `700 ${Math.round(sz * 0.7)}px Inter, Arial`;
    lines.forEach((ln, i) => { const share = clamp(k * lines.length - i); if (share <= 0) return; const n = Math.ceil(ln.length * share); c.fillText(ln.slice(0, n), 24, 18 + i * sz); });
  }} />
);

// Briefcase, faces +z; open 0..1 lifts the lid back (hinge at the back top).
export const Briefcase: React.FC<{ p: V3; s?: number; open?: number; rotY?: number; cash?: number }> = ({ p, s = 1, open = 0, rotY = 0, cash = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]} scale={s}>
    <Box p={[0, 0.18, 0]} s={[1.4, 0.36, 0.9]} color="#3a2416" />
    {cash > 0 ? Array.from({ length: Math.round(cash * 12) }, (_, i) => <Box key={i} p={[-0.45 + (i % 4) * 0.3, 0.36 + Math.floor(i / 4) * 0.08, (Math.floor(i / 4) % 2) * 0.1 - 0.05]} s={[0.26, 0.08, 0.5]} color="#9fd68a" line={1} />) : null}
    <group position={[0, 0.36, -0.45]} rotation={[-open * 1.9, 0, 0]}><Box p={[0, 0.06, 0.45]} s={[1.4, 0.12, 0.9]} color="#4a2e1c" /></group>
    <Box p={[0, 0.48, 0.0]} s={[0.4, 0.08, 0.08]} color="#c8a040" line={1} />
  </group>
);

// Simple neon glow ring around a point (used for the ear-touch signal)
export const Ping: React.FC<{ p: V3; k: number; color?: string }> = ({ p, k, color = "#ffe14a" }) => k <= 0 || k >= 1 ? null : (
  <group position={p}>{[0, 0.33].map((d) => { const q = clamp((k - d) / 0.67); return q > 0 && q < 1 ? <Glow key={d} p={[0, 0, 0]} r={lerp(0.2, 1.1, q)} color={color === "#ffe14a" ? "rgba(255,225,74,1)" : color} o={0.7 * (1 - q)} /> : null; })}</group>
);
