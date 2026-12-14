// Props for "Yellow-Yellow" (Adirondack black bear who opened bear-proof canisters, 2007): cute cartoon bear sprite
// (side view, walk / sit / rear-up / head-down bite / paw reach, two yellow ear tags), grizzly variant, 3D bear canister
// with turning lid + 1 or 2 latches, tent, bush, boulder, trailhead kiosk (solid), log, campfire, paw prints, food.
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, solidBox, solidRound, lerp } from "./kit";
import { Glow } from "./props";
import { Sprite } from "./eagle";

const stroke = (c: CanvasRenderingContext2D, fill: string, lw = 7) => { c.fillStyle = fill; c.fill(); c.lineWidth = lw; c.strokeStyle = INK; c.lineJoin = "round"; c.stroke(); };

export type BearO = {
  walk?: number; /* phase radians */ speed?: number; sit?: number; rear?: number; /* 1 = standing on hind legs */
  head?: number; /* + = nose down (radians) */ mouth?: number; chew?: number; paw?: [number, number] /* near front paw target, canvas px from ground origin */; pawK?: number;
  mood?: "calm" | "shy" | "happy" | "focus" | "puzzled" | "angry" | "sleepy"; tags?: boolean; flip?: boolean; grizzly?: boolean; look?: number; blush?: number;
};
/* canvas 768x512, ground origin at (384, 482). Facing +x. Returns key points for placing props. */
export const BEAR_GROUND = 482;
export const drawBear = (c: CanvasRenderingContext2D, W: number, H: number, o: BearO) => {
  const { walk = 0, speed = 0, sit = 0, rear = 0, head = 0, mouth = 0, chew = 0, paw, pawK = 0, mood = "calm", tags, flip, grizzly, look = 0, blush = 0 } = o;
  const fur = grizzly ? "#8a5a32" : "#2c2622", furD = grizzly ? "#6a4224" : "#1a1614", muz = grizzly ? "#d8b088" : "#c89a6a";
  c.save(); c.translate(W / 2, BEAR_GROUND); if (flip) c.scale(-1, 1);
  const hip: [number, number] = [-95, -78 + sit * 18], ang = -(sit * 0.85 + rear * 1.25);
  const R = (x: number, y: number): [number, number] => [hip[0] + x * Math.cos(ang) - y * Math.sin(ang), hip[1] + x * Math.sin(ang) + y * Math.cos(ang)];
  const sh = R(170, 0), neck = R(215, -45), bob = speed > 0 ? Math.abs(Math.sin(walk)) * 5 * speed : 0;
  const leg = (x0: number, y0: number, fx: number, fy: number, col: string) => { c.beginPath(); c.moveTo(x0, y0); c.lineTo(fx, fy); c.lineWidth = 46; c.strokeStyle = INK; c.lineCap = "round"; c.stroke(); c.lineWidth = 34; c.strokeStyle = col; c.stroke();
    c.beginPath(); c.ellipse(fx + 6, fy - 2, 26, 14, 0, 0, 7); stroke(c, col, 6); };
  const sw = (k: number) => (speed > 0 ? Math.sin(walk + k) * 34 * speed : 0), lift = (k: number) => (speed > 0 ? Math.max(0, -Math.cos(walk + k)) * 14 * speed : 0);
  // far legs
  leg(hip[0] + 18, hip[1] - bob, lerp(hip[0] + 24 + sw(Math.PI), hip[0] + 110, sit * (1 - rear)) + rear * 20, -14 - lift(Math.PI), furD);
  if (rear < 0.5) leg(sh[0] - 10, sh[1] + 20 - bob, lerp(sh[0] + sw(0) - 6, sh[0] + 4, sit), -14 - lift(0) - sit * 0, furD);
  else leg(sh[0] - 10, sh[1] + 10, sh[0] + 60, sh[1] - 30, furD);
  // body
  c.save(); c.translate(R(85, -bob)[0], R(85, -bob)[1]); c.rotate(ang); c.beginPath(); c.ellipse(0, -10, 150, 88, 0, 0, 7); stroke(c, fur, 8);
  if (grizzly) { c.beginPath(); c.ellipse(70, -78, 60, 30, -0.2, 0, 7); stroke(c, fur, 6); }
  c.beginPath(); c.ellipse(-30, -40, 80, 26, -0.1, 0, 7); c.fillStyle = "rgba(255,255,255,.07)"; c.fill(); c.restore();
  // tail
  const tl = R(-48, -30); c.beginPath(); c.arc(tl[0], tl[1], 16, 0, 7); stroke(c, furD, 6);
  // near legs
  leg(hip[0] - 4, hip[1] + 6 - bob, lerp(hip[0] + sw(0), hip[0] + 140, sit * (1 - rear)) + rear * 50, -10 - lift(0), fur);
  if (pawK > 0 && paw) { const fx = lerp(sh[0] + 30, paw[0], pawK), fy = lerp(-10, paw[1], pawK); leg(sh[0] + 6, sh[1] + 20 - bob, fx, fy, fur); }
  else if (rear > 0.5) leg(sh[0] + 6, sh[1] + 12, sh[0] + 78, sh[1] - 50, fur);
  else leg(sh[0] + 6, sh[1] + 20 - bob, lerp(sh[0] + 16 + sw(Math.PI), sh[0] + 30, sit), -10 - lift(Math.PI), fur);
  // head
  c.save(); c.translate(neck[0], neck[1] - bob); c.rotate(ang * 0.55 + head);
  const ear = (x: number, y: number, back: boolean) => { c.beginPath(); c.arc(x, y, 26, 0, 7); stroke(c, back ? furD : fur, 7); c.beginPath(); c.arc(x, y, 12, 0, 7); c.fillStyle = muz; c.fill();
  };
  const tag = (x: number, y: number) => { c.save(); c.translate(x, y); c.rotate(0.15 + Math.sin(walk * 2) * 0.12 * speed); c.beginPath(); c.roundRect(-12, 0, 24, 34, 6); stroke(c, "#ffd21a", 5); c.beginPath(); c.arc(0, 7, 4, 0, 7); c.fillStyle = INK; c.fill(); c.restore(); };
  ear(-38, -58, true); ear(16, -66, false);
  c.beginPath(); c.arc(0, 0, 66, 0, 7); stroke(c, fur, 8);
  if (tags) { tag(-44, -40); tag(10, -48); }
  // snout + jaw
  const jaw = mouth * 0.5 + (chew > 0 ? Math.abs(Math.sin(chew)) * 0.22 : 0);
  c.save(); c.translate(52, 22); c.rotate(jaw); c.beginPath(); c.ellipse(26, 14, 38, 14, 0, 0, 7); stroke(c, muz, 6); c.restore();
  if (jaw > 0.05) { c.beginPath(); c.ellipse(70, 26, 20, 12 * jaw * 2, 0.2, 0, 7); c.fillStyle = "#7a1a2a"; c.fill(); }
  c.beginPath(); c.ellipse(64, 8, 44, 28, 0.08, 0, 7); stroke(c, muz, 7);
  if (mouth > 0.05) { c.beginPath(); c.moveTo(80, 30); c.lineTo(92, 30); c.lineTo(86, 46); c.closePath(); stroke(c, "#fffef4", 3); } // the tooth
  c.beginPath(); c.ellipse(102, -2, 14, 10, 0, 0, 7); c.fillStyle = INK; c.fill(); c.beginPath(); c.arc(98, -6, 4, 0, 7); c.fillStyle = "rgba(255,255,255,.7)"; c.fill();
  // eyes
  const ex = 26, ey = -18;
  if (mood === "happy") { c.beginPath(); c.arc(ex, ey + 6, 13, Math.PI * 1.1, Math.PI * 1.9); c.lineWidth = 7; c.strokeStyle = INK; c.lineCap = "round"; c.stroke(); }
  else if (mood === "sleepy") { c.beginPath(); c.moveTo(ex - 13, ey + 2); c.lineTo(ex + 13, ey + 2); c.lineWidth = 7; c.stroke(); }
  else { const r = mood === "puzzled" ? 17 : 15; c.beginPath(); c.arc(ex, ey, r, 0, 7); stroke(c, "#fffef8", 5);
    const lx = mood === "shy" ? -6 : mood === "focus" ? 7 : look * 7, ly = mood === "shy" ? 5 : mood === "focus" ? 6 : 0;
    c.beginPath(); c.arc(ex + lx, ey + ly, 8, 0, 7); c.fillStyle = INK; c.fill(); c.beginPath(); c.arc(ex + lx + 3, ey + ly - 3, 3, 0, 7); c.fillStyle = "#fff"; c.fill();
    if (mood === "angry" || mood === "focus") { c.beginPath(); c.moveTo(ex - 18, ey - 24); c.lineTo(ex + 16, ey - 16); c.lineWidth = 7; c.strokeStyle = INK; c.stroke(); }
    if (mood === "puzzled") { c.beginPath(); c.moveTo(ex - 16, ey - 26); c.quadraticCurveTo(ex, ey - 36, ex + 16, ey - 28); c.lineWidth = 6; c.strokeStyle = INK; c.stroke(); } }
  if (blush > 0 || mood === "shy" || mood === "happy") { c.beginPath(); c.ellipse(16, 18, 15, 8, 0, 0, 7); c.fillStyle = `rgba(255,120,150,${mood === "calm" ? blush * 0.6 : 0.6})`; c.fill(); }
  c.restore();
  c.restore();
};
/* res > 1 draws the sprite on a bigger canvas (sharp in macro close-ups / thumbnails) */
export const Bear: React.FC<{ p: V3; h?: number; o: BearO; res?: number }> = ({ p, h = 1.5, o, res = 1 }) => <Sprite p={p} h={h} W={768 * res} H={512 * res} oy={BEAR_GROUND * res} draw={(c) => { c.save(); c.scale(res, res); drawBear(c, 768, 512, o); c.restore(); }} />;

/* bear-resistant food canister. lid turns (turn radians); latches pressed (press 0..1) ; open lifts the lid off. Solid. */
export const Canister: React.FC<{ p: V3; s?: number; turn?: number; press?: number; press2?: number; latches?: 1 | 2; open?: number; tip?: number; rotY?: number; food?: boolean; empty?: boolean }> = ({ p, s = 1, turn = 0, press = 0, press2 = 0, latches = 1, open = 0, tip = 0, rotY = 0, food = true, empty }) => (
  <group position={p} scale={s} rotation={[0, rotY, tip]} name="bear canister" userData={solidRound(0.36, 0.9)}>
    <Cyl p={[0, 0.38, 0]} rt={0.33} rb={0.31} h={0.76} color="#4a9ae0" line={3} />
    {[0.16, 0.38, 0.6].map((y, i) => <Cyl key={i} p={[0, y, 0]} rt={0.34} h={0.05} color="#2a6aa8" line={1} />)}
    {food && !empty ? <Cyl p={[0, 0.3, 0]} rt={0.24} h={0.5} color="#e8c878" line={0} /> : null}
    <group position={[0, 0.8 + open * 0.55, open * 0.25]} rotation={[open * 0.9, turn, 0]}>
      <Cyl p={[0, 0, 0]} rt={0.36} h={0.1} color="#1e2026" line={3} />
      <Cyl p={[0, 0.07, 0]} rt={0.18} h={0.05} color="#33363e" line={2} />
      <Box p={[0, -0.02 - press * 0.04, 0.37]} s={[0.12, 0.08, 0.06]} color="#f0f0f0" line={2} />
      {latches === 2 ? <Box p={[0, -0.02 - press2 * 0.04, -0.37]} s={[0.12, 0.08, 0.06]} color="#ffd21a" line={2} /> : null}
    </group>
  </group>
);
/* things spilled from an opened canister */
export const Food: React.FC<{ p: V3; k?: number; s?: number }> = ({ p, k = 1, s = 1 }) => (<group position={p} scale={s * k}>
  <Ball p={[0.25, 0.1, 0.15]} r={0.1} color="#e0302a" /><Ball p={[-0.2, 0.09, 0.25]} r={0.09} color="#8ac83a" />
  <Box p={[0, 0.06, 0]} s={[0.36, 0.1, 0.24]} rot={[0, 0.4, 0]} color="#f2d29a" line={2} /><Box p={[0, 0.12, 0]} s={[0.3, 0.03, 0.2]} rot={[0, 0.4, 0]} color="#6ab84a" line={1} />
  <Box p={[-0.35, 0.05, -0.1]} s={[0.22, 0.08, 0.3]} rot={[0, -0.3, 0]} color="#e85a8a" line={2} />
</group>);
export const Wrapper: React.FC<{ p: V3; r?: number; color?: string }> = ({ p, r = 0, color = "#f0c030" }) => <Box p={p} s={[0.22, 0.02, 0.14]} rot={[0, r, 0.1]} color={color} line={1} />;

export const Tent: React.FC<{ p: V3; rotY?: number; color?: string; s?: number }> = ({ p, rotY = 0, color = "#e8683a", s = 1 }) => (
  <group position={p} rotation={[0, rotY, 0]} scale={s} name="tent" userData={solidBox(2.4, 2.2, 1.6)}>
    <Box p={[-0.55, 0.75, 0]} s={[0.08, 1.9, 2.2]} rot={[0, 0, -0.62]} color={color} line={3} />
    <Box p={[0.55, 0.75, 0]} s={[0.08, 1.9, 2.2]} rot={[0, 0, 0.62]} color={color} line={3} />
    <Box p={[0, 0.55, 1.08]} s={[0.5, 1.0, 0.03]} color="#3a2418" line={2} />
    <Box p={[0, 0.02, 0]} s={[2.4, 0.04, 2.3]} color="#5a4a3a" line={1} />
  </group>
);
export const Bush: React.FC<{ p: V3; s?: number; color?: string }> = ({ p, s = 1, color = "#2e7a3a" }) => (<group position={p} scale={s}>
  <Ball p={[0, 0.45, 0]} r={0.6} color={color} /><Ball p={[0.55, 0.35, 0.1]} r={0.45} color="#3a8a44" /><Ball p={[-0.55, 0.32, 0.05]} r={0.42} color="#28703a" /><Ball p={[0.1, 0.85, -0.1]} r={0.4} color="#3a8a44" />
</group>);
export const Boulder: React.FC<{ p: V3; s?: [number, number, number]; color?: string }> = ({ p, s = [1, 0.6, 0.8], color = "#8a8478" }) => (
  <group position={p} name="boulder" userData={solidRound(s[0] * 0.55, s[1] * 0.6)}><Ball p={[0, s[1] * 0.25, 0]} r={0.6} s={s} color={color} /></group>);
export const Log: React.FC<{ p: V3; L?: number; rotY?: number }> = ({ p, L = 2.4, rotY = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]} name="log" userData={solidBox(L, 0.5, 0.45)}><Cyl p={[0, 0.22, 0]} rt={0.22} h={L} rot={[0, 0, Math.PI / 2]} color="#7a4a2a" line={3} /><Cyl p={[L / 2 + 0.01, 0.22, 0]} rt={0.18} h={0.02} rot={[0, 0, Math.PI / 2]} color="#e8c890" line={1} /></group>);
export const Campfire: React.FC<{ p: V3; t: number; on?: number }> = ({ p, t, on = 1 }) => (<group position={p} name="campfire" userData={solidRound(0.5, 0.5)}>
  {[0, 1, 2, 3, 4, 5, 6].map((i) => { const a = (i / 7) * Math.PI * 2; return <Ball key={i} p={[Math.cos(a) * 0.5, 0.08, Math.sin(a) * 0.5]} r={0.13} color="#7a746a" />; })}
  <Cyl p={[0, 0.1, 0]} rt={0.06} h={0.8} rot={[0, 0.5, Math.PI / 2]} color="#5a3a22" line={2} /><Cyl p={[0, 0.12, 0]} rt={0.06} h={0.8} rot={[0, -0.6, Math.PI / 2]} color="#5a3a22" line={2} />
  {on > 0 ? <><Ball p={[0, 0.3 + Math.sin(t * 0.9) * 0.03, 0]} r={0.2} s={[1, 1.6 + Math.sin(t * 1.3) * 0.2, 1]} color="#ff9a2a" /><Ball p={[0.02, 0.32, 0.05]} r={0.11} s={[1, 1.7, 1]} color="#ffe25a" /><Glow p={[0, 0.5, 0]} r={1.6} color="rgba(255,160,60,1)" o={0.45 * on} /></> : null}
</group>);
/* trailhead notice kiosk: two posts, roof, board drawn by draw(). Solid. */
export const Kiosk: React.FC<{ p: V3; w?: number; draw: (c: CanvasRenderingContext2D, W: number, H: number) => void }> = ({ p, w = 3.0, draw }) => (
  <group position={p} name="kiosk" userData={solidBox(w + 0.4, 0.4, 3.6)}>
    <Cyl p={[-w / 2 - 0.1, 1.6, 0]} rt={0.1} h={3.2} color="#6a4426" line={2} /><Cyl p={[w / 2 + 0.1, 1.6, 0]} rt={0.1} h={3.2} color="#6a4426" line={2} />
    <Box p={[0, 3.35, 0.1]} s={[w + 0.8, 0.12, 0.9]} rot={[0.25, 0, 0]} color="#5a3a1e" line={3} />
    <CanvasPlane p={[0, 2.15, 0.06]} s={[w, w * 0.62]} px={[Math.round(w * 200), Math.round(w * 124)]} frame="#5a3a1e" draw={draw} />
  </group>
);
export const PawPrint: React.FC<{ p: V3; r?: number; s?: number }> = ({ p, r = 0, s = 1 }) => (<group position={[p[0], p[1] + 0.015, p[2]]} rotation={[0, r, 0]} scale={s}>
  <Box p={[0, 0, 0]} s={[0.16, 0.01, 0.12]} color="#3a2a1e" line={0} />{[-0.07, -0.025, 0.025, 0.07].map((x, i) => <Box key={i} p={[x, 0, -0.1]} s={[0.04, 0.01, 0.04]} color="#3a2a1e" line={0} />)}</group>);
/* fenced test pen: chain-link panels along x at z, posts solid */
export const Fence: React.FC<{ p: V3; w?: number; h?: number }> = ({ p, w = 8, h = 1.6 }) => (<group position={p} name="fence" userData={solidBox(w, 0.2, h)}>
  {Array.from({ length: Math.round(w / 1.6) + 1 }, (_, i) => <Cyl key={i} p={[-w / 2 + i * 1.6, h / 2, 0]} rt={0.05} h={h} color="#8a929a" line={2} />)}
  <Cyl p={[0, h, 0]} rt={0.04} h={w} rot={[0, 0, Math.PI / 2]} color="#8a929a" line={2} />
  <CanvasPlane p={[0, h / 2, 0]} s={[w, h]} px={[Math.round(w * 60), Math.round(h * 60)]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.strokeStyle = "rgba(170,180,190,.8)"; c.lineWidth = 2; for (let x = -H; x < W + H; x += 14) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x + H, H); c.moveTo(x + H, 0); c.lineTo(x, H); c.stroke(); } }} />
</group>);
void INK;
