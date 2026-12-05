// Naval / medical / home props (added for "impostor"). Logged in rules/ACTION-LIBRARY.md.
import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { V3, lerp, clamp } from "./kit";
import { Glow } from "./props";
import { Extrude, FaceGroup } from "./extra";
import { drawPuppet, Look, Pose } from "./puppet";

const ramp = (() => { const d = new Uint8Array([90, 170, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();

/* outlined torus (life ring, brass porthole rim) */
export const Ring: React.FC<{ p: V3; r: number; tube: number; color: string; rot?: V3 }> = ({ p, r, tube, color, rot }) => (
  <group position={p} rotation={rot}>
    <mesh><torusGeometry args={[r, tube, 14, 40]} /><meshToonMaterial color={color} gradientMap={ramp} /></mesh>
    <mesh><torusGeometry args={[r, tube + 0.05, 14, 40]} /><meshBasicMaterial color={INK} side={THREE.BackSide} /></mesh>
  </group>
);
export const LifeRing: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Ring p={[0, 0, 0]} r={0.55} tube={0.17} color="#f4f4f0" />
    {[0, 1, 2, 3].map((i) => <Box key={i} p={[Math.cos(i * Math.PI / 2 + 0.78) * 0.55, Math.sin(i * Math.PI / 2 + 0.78) * 0.55, 0]} rot={[0, 0, i * Math.PI / 2 + 0.78]} s={[0.2, 0.38, 0.38]} color="#e5233a" line={2} />)}
  </group>
);

/* sea view used inside portholes / windows: sky + moving waves; mode 0 day .. 1 night */
export const drawSea = (c: CanvasRenderingContext2D, W: number, H: number, t: number, night = 0, roll = 0) => {
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, night > 0.5 ? "#0b1040" : "#5ab4ff"); g.addColorStop(1, night > 0.5 ? "#2a3a8a" : "#cfeeff"); c.fillStyle = g; c.fillRect(0, 0, W, H);
  if (night > 0.5) { c.fillStyle = "#fff8d0"; c.beginPath(); c.arc(W * 0.7, H * 0.25, W * 0.09, 0, 7); c.fill(); }
  c.save(); c.translate(W / 2, H / 2); c.rotate(roll); c.translate(-W / 2, -H / 2);
  const hy = H * 0.56; c.fillStyle = night > 0.5 ? "#13245e" : "#1f74d0"; c.fillRect(-W, hy, W * 3, H * 2);
  c.strokeStyle = night > 0.5 ? "rgba(140,170,255,.6)" : "rgba(255,255,255,.75)"; c.lineWidth = W * 0.02;
  for (let r = 0; r < 5; r++) { const y = hy + 10 + r * H * 0.09, off = (t * 40 * (1 + r * 0.3)) % 60; c.beginPath(); for (let x = -60 - off; x < W + 60; x += 60) { c.moveTo(x, y); c.quadraticCurveTo(x + 15, y - 8, x + 30, y); } c.stroke(); }
  c.restore();
};
export const Porthole: React.FC<{ p: V3; r?: number; rot?: V3; t: number; night?: number; draw?: (c: CanvasRenderingContext2D, W: number, H: number) => void }> = ({ p, r = 0.7, rot, t, night = 0, draw }) => (
  <group position={p} rotation={rot}>
    <CanvasPlane p={[0, 0, 0.01]} s={[r * 2, r * 2]} px={[200, 200]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.save(); c.beginPath(); c.arc(W / 2, H / 2, W / 2 - 2, 0, 7); c.clip(); if (draw) draw(c, W, H); else drawSea(c, W, H, t, night, Math.sin(t * 0.9) * 0.06); c.fillStyle = "rgba(255,255,255,.18)"; c.beginPath(); c.ellipse(W * 0.35, H * 0.3, W * 0.12, H * 0.25, 0.6, 0, 7); c.fill(); c.restore(); }} />
    <Ring p={[0, 0, 0.04]} r={r + 0.06} tube={0.1} color="#d9a441" />
    {[0, 1, 2, 3, 4, 5].map((i) => <Ball key={i} p={[Math.cos(i * 1.047) * (r + 0.28), Math.sin(i * 1.047) * (r + 0.28), 0.05]} r={0.05} color="#d9a441" ink={0.02} />)}
  </group>
);
// pipes along a ceiling/wall
export const Pipe: React.FC<{ a: V3; b: V3; r?: number; color?: string }> = ({ a, b, r = 0.09, color = "#b8c4cc" }) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]); const L = d.length(); const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()); const e = new THREE.Euler().setFromQuaternion(q);
  return <Cyl p={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} rt={r} h={L} color={color} line={2} rot={[e.x, e.y, e.z]} />;
};
// hanging lantern that swings against the ship's roll (pivot at p)
export const Lantern: React.FC<{ p: V3; swing: number; on?: number }> = ({ p, swing, on = 1 }) => (
  <group position={p} rotation={[0, 0, swing]}>
    <Cyl p={[0, -0.4, 0]} rt={0.02} h={0.8} color="#2b3350" line={1} />
    <Cyl p={[0, -0.95, 0]} rt={0.12} rb={0.26} h={0.18} color="#2b3350" line={2} />
    <Cyl p={[0, -1.25, 0]} rt={0.2} h={0.45} color="#ffe39a" line={2} />
    <Cyl p={[0, -1.5, 0]} rt={0.24} h={0.06} color="#2b3350" line={2} />
    <Glow p={[0, -1.25, 0.1]} r={1.5} color="rgba(255,214,120,1)" o={0.6 * on} />
  </group>
);

/* teeth / dental */
export const Tooth: React.FC<{ p: V3; s?: number; rot?: V3; color?: string }> = ({ p, s = 1, rot, color = "#fbf8ee" }) => (
  <group position={p} scale={s} rotation={rot}>
    <Ball p={[0, 0.12, 0]} r={0.3} color={color} s={[1.1, 0.8, 1]} ink={0.04} />
    {[-0.15, 0.15].map((x) => <Cyl key={x} p={[x, -0.18, 0]} rt={0.11} rb={0.04} h={0.42} color={color} line={2} rot={[0, 0, x * -0.8]} />)}
  </group>
);
// dental pliers, jaw at +x; open 0..1
export const Pliers: React.FC<{ p: V3; rot?: V3; s?: number; open?: number }> = ({ p, rot, s = 1, open = 0 }) => (
  <group position={p} rotation={rot} scale={s}>
    {[-1, 1].map((k) => <group key={k} rotation={[0, 0, k * (0.08 + open * 0.18)]}>
      <Box p={[-0.32, k * 0.05, 0]} s={[0.62, 0.07, 0.07]} color="#c9d3e0" line={2} />
      <Box p={[0.14, -k * 0.015, 0]} s={[0.3, 0.06, 0.06]} color="#c9d3e0" line={2} />
    </group>)}
    <Ball p={[0, 0, 0]} r={0.05} color="#8c92a8" ink={0.02} />
  </group>
);
export const Tray: React.FC<{ p: V3; rot?: V3 }> = ({ p, rot }) => (
  <group position={p} rotation={rot}><Box p={[0, 0.03, 0]} s={[0.9, 0.06, 0.6]} color="#c9d3e0" line={2} />{[-0.43, 0.43].map((x) => <Box key={x} p={[x, 0.08, 0]} s={[0.04, 0.1, 0.6]} color="#c9d3e0" line={1} />)}</group>
);
// X-ray lightbox on a wall (glows when on)
export const Lightbox: React.FC<{ p: V3; s: [number, number]; on: number; throb: number; rot?: V3 }> = ({ p, s, on, throb, rot }) => (
  <group position={p} rotation={rot}>
    <CanvasPlane p={[0, 0, 0]} s={s} px={[Math.round(s[0] * 120), Math.round(s[1] * 120)]} frame="#5b6478" draw={(c, W, H) => {
      c.fillStyle = on > 0.5 ? "#dff1ff" : "#3a4458"; c.fillRect(0, 0, W, H); if (on < 0.5) return;
      c.fillStyle = "#0e1a2c"; c.fillRect(W * 0.06, H * 0.08, W * 0.88, H * 0.84);
      c.strokeStyle = "#cfe6ff"; c.fillStyle = "rgba(220,240,255,.85)"; c.lineWidth = 6;
      for (let i = 0; i < 4; i++) { const x = W * (0.2 + i * 0.2); c.beginPath(); c.moveTo(x - 30, H * 0.3); c.quadraticCurveTo(x, H * 0.2, x + 30, H * 0.3); c.lineTo(x + 20, H * 0.5); c.lineTo(x + 10, H * 0.75); c.lineTo(x, H * 0.55); c.lineTo(x - 10, H * 0.75); c.lineTo(x - 20, H * 0.5); c.closePath(); c.fill(); }
      const x = W * 0.6, r = (0.12 + 0.05 * throb) * H; const g = c.createRadialGradient(x, H * 0.4, 2, x, H * 0.4, r); g.addColorStop(0, `rgba(255,40,40,${0.6 + 0.4 * throb})`); g.addColorStop(1, "rgba(255,40,40,0)"); c.fillStyle = g; c.fillRect(0, 0, W, H);
      c.fillStyle = "#ff3b3b"; c.font = `900 ${H * 0.1}px Inter, Arial`; c.textAlign = "left"; c.fillText("MOLAR #3", W * 0.1, H * 0.9);
    }} />
    <Glow p={[0, 0, 0.3]} r={s[0] * 0.8} color="rgba(180,220,255,1)" o={0.35 * on} />
  </group>
);
// exam / dental chair (seat top ~1.1)
export const ExamChair: React.FC<{ p: V3; rotY?: number; color?: string }> = ({ p, rotY = 0, color = "#2fb3a0" }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Cyl p={[0, 0.4, 0]} rt={0.12} h={0.8} color="#8c92a8" line={2} /><Cyl p={[0, 0.06, 0]} rt={0.6} h={0.12} color="#2b3350" line={2} />
    <Box p={[0, 0.95, 0]} s={[1.3, 0.3, 1.1]} color={color} /><Box p={[0, 1.9, -0.55]} s={[1.3, 1.8, 0.25]} color={color} rot={[-0.15, 0, 0]} />
    <Box p={[0, 2.95, -0.7]} s={[0.7, 0.4, 0.25]} color={color} rot={[-0.15, 0, 0]} />
  </group>
);

/* bunk, book, desk dressing */
export const Bunk: React.FC<{ p: V3; rotY?: number; blanket?: string }> = ({ p, rotY = 0, blanket = "#3a5fd0" }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Box p={[0, 0.55, 0]} s={[3.6, 0.3, 1.5]} color="#7a4a2a" /><Box p={[0.2, 0.8, 0]} s={[3.1, 0.22, 1.4]} color={blanket} line={3} />
    <Box p={[-1.45, 0.85, 0]} s={[0.55, 0.3, 1.1]} color="#f4f4f0" line={2} />
    {[-1.7, 1.7].map((x) => <Box key={x} p={[x, 1.1, 0]} s={[0.18, 2.2, 1.5]} color="#6a3e22" />)}
    <Box p={[0, 2.1, 0]} s={[3.6, 0.22, 1.5]} color="#7a4a2a" />
  </group>
);
// book: closed (open=0) or open (open=1) with page flip progress (0..1 per flip)
export const Book: React.FC<{ p: V3; rot?: V3; s?: number; open?: number; flip?: number; title?: string; cover?: string }> = ({ p, rot, s = 1, open = 0, flip = 0, title = "TEETH", cover = "#c0392b" }) => (
  <group position={p} rotation={rot} scale={s}>
    <group rotation={[0, 0, 0]}>
      {/* left half (fixed) */}
      <group position={[0, 0, 0]} rotation={[0, (1 - open) * 0, 0]}>
        <Box p={[-0.35, 0, -0.02]} s={[0.7, 0.95, 0.06]} color={cover} line={3} />
        <CanvasPlane p={[-0.35, 0, 0.015]} s={[0.64, 0.88]} px={[128, 176]} draw={(c, W, H) => { c.fillStyle = "#fffaf0"; c.fillRect(0, 0, W, H); c.fillStyle = "#555"; for (let y = 16; y < H - 10; y += 12) c.fillRect(10, y, W - 20 - ((y * 7) % 30), 4); c.strokeStyle = "#c0392b"; c.lineWidth = 3; c.beginPath(); c.arc(W / 2, H * 0.62, 22, 0, 7); c.stroke(); }} />
      </group>
      {/* right cover hinged at x=0 (closed = folded over the left half) */}
      <group rotation={[0, -Math.PI * (1 - open), 0]}>
        <Box p={[0.35, 0, -0.02]} s={[0.7, 0.95, 0.06]} color={cover} line={3} />
        <CanvasPlane p={[0.35, 0, 0.015]} s={[0.64, 0.88]} px={[128, 176]} draw={(c, W, H) => { c.fillStyle = "#fffaf0"; c.fillRect(0, 0, W, H); c.fillStyle = "#555"; for (let y = 16; y < H - 10; y += 12) c.fillRect(10, y, W - 20 - ((y * 5) % 26), 4); }} />
        <CanvasPlane p={[0.35, 0, -0.055]} rot={[0, Math.PI, 0]} s={[0.66, 0.9]} px={[132, 180]} draw={(c, W, H) => { c.fillStyle = cover; c.fillRect(0, 0, W, H); c.fillStyle = "#ffe39a"; c.font = "900 26px Inter, Arial"; c.textAlign = "center"; c.fillText("BASIC", W / 2, 50); c.font = "900 30px Inter, Arial"; c.fillText(title, W / 2, 86); c.fillStyle = "#fff"; c.beginPath(); c.arc(W / 2, 130, 22, 0, 7); c.fill(); }} />
      </group>
      {/* flipping page */}
      {open > 0.9 && flip > 0 && flip < 1 ? <group rotation={[0, -Math.PI * flip, 0]}><CanvasPlane p={[0.33, 0, 0.03]} s={[0.62, 0.86]} px={[64, 88]} draw={(c, W, H) => { c.fillStyle = "#fff6e0"; c.fillRect(0, 0, W, H); c.strokeStyle = "#bbb"; c.strokeRect(1, 1, W - 2, H - 2); }} /></group> : null}
    </group>
  </group>
);
export const WallClock: React.FC<{ p: V3; t: number; speed?: number; r?: number; rot?: V3 }> = ({ p, t, speed = 1, r = 0.5, rot }) => (
  <CanvasPlane p={p} rot={rot} s={[r * 2, r * 2]} px={[200, 200]} draw={(c, W, H) => {
    c.clearRect(0, 0, W, H); c.fillStyle = "#d9a441"; c.strokeStyle = INK; c.lineWidth = 8; c.beginPath(); c.arc(W / 2, H / 2, W / 2 - 5, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#fffaf0"; c.beginPath(); c.arc(W / 2, H / 2, W / 2 - 20, 0, 7); c.fill(); c.stroke();
    c.fillStyle = INK; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.fillRect(W / 2 + Math.sin(a) * 62 - 3, H / 2 - Math.cos(a) * 62 - 3, 6, 6); }
    const hand = (a: number, l: number, w: number) => { c.lineWidth = w; c.lineCap = "round"; c.beginPath(); c.moveTo(W / 2, H / 2); c.lineTo(W / 2 + Math.sin(a) * l, H / 2 - Math.cos(a) * l); c.stroke(); };
    hand(t * speed * 0.1 + 2, 40, 9); hand(t * speed * 1.2, 60, 6);
  }} />
);

/* ocean + destroyer */
export const Ocean: React.FC<{ t: number; y?: number; size?: number; night?: boolean; color?: string }> = ({ t, y = 0, size = 260, night, color }) => {
  const tex = useMemo(() => {
    const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d")!;
    g.fillStyle = color ?? (night ? "#132a6a" : "#1a6fd0"); g.fillRect(0, 0, 256, 256);
    g.strokeStyle = night ? "rgba(140,170,255,.45)" : "rgba(255,255,255,.7)"; g.lineWidth = 5; g.lineCap = "round";
    for (let i = 0; i < 14; i++) { const x = (i * 97) % 256, yy = (i * 61) % 256; g.beginPath(); g.moveTo(x, yy); g.quadraticCurveTo(x + 14, yy - 9, x + 28, yy); g.stroke(); }
    g.fillStyle = night ? "rgba(255,255,255,.04)" : "rgba(255,255,255,.08)"; for (let i = 0; i < 6; i++) g.fillRect(0, i * 44, 256, 10);
    const tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(size / 7, size / 7); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
  }, [night, size, color]);
  tex.offset.set(t * 0.05, t * 0.11);
  return <mesh position={[0, y, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[size, size]} /><meshBasicMaterial map={tex} /></mesh>;
};
// wake foam around a hull (flat ring of white blobs)
export const Foam: React.FC<{ p: V3; L: number; W: number; t: number }> = ({ p, L, W, t }) => (
  <CanvasPlane p={[p[0], p[1] + 0.03, p[2]]} rot={[-Math.PI / 2, 0, 0]} s={[L, W]} px={[512, 128]} draw={(c, Wd, H) => { c.clearRect(0, 0, Wd, H); c.fillStyle = "rgba(255,255,255,.85)"; for (let i = 0; i < 60; i++) { const u = ((i * 0.137 + t * 0.15) % 1), x = u * Wd, y = H / 2 + Math.sin(i * 3.1) * H * 0.42; c.beginPath(); c.ellipse(x, y, 10 + (i % 4) * 4, 5, 0, 0, 7); c.fill(); } }} />
);
// destroyer: bow toward +x, deck at y = 2.2 (local), waterline at y = 0, beam 3.2
export const Destroyer: React.FC<{ p: V3; rot?: V3; num?: string; name?: string; lights?: number }> = ({ p, rot, num = "218", name = "CAYUGA", lights = 0 }) => {
  const hull = "#8d9aab", dk = "#5d6a7c";
  return (<group position={p} rotation={rot}>
    <Extrude pts={[[-11, 2.2], [-11.2, 0.6], [-10, -0.6], [9.5, -0.6], [12.6, 2.9], [10.5, 2.6], [0, 2.2]]} depth={3.2} color={hull} line={4} />
    <Box p={[0, 2.25, 0]} s={[21, 0.1, 3.0]} color="#a07a52" line={2} />
    {[-1, 1].map((sd) => <React.Fragment key={sd}>
      <CanvasPlane p={[9.2, 1.3, sd * 1.62]} rot={[0, sd < 0 ? Math.PI : 0, 0]} s={[2.4, 1.3]} px={[240, 130]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.fillStyle = "#fff"; c.strokeStyle = INK; c.lineWidth = 6; c.font = "900 110px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.strokeText(num, W / 2, H / 2 + 6); c.fillText(num, W / 2, H / 2 + 6); }} />
      <CanvasPlane p={[-7.5, 1.4, sd * 1.62]} rot={[0, sd < 0 ? Math.PI : 0, 0]} s={[4.0, 0.7]} px={[400, 70]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.fillStyle = "#fff"; c.font = "900 54px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("HMCS " + name, W / 2, H / 2 + 2); }} />
      <Box p={[0, 0.02, sd * 1.61]} s={[19.5, 0.25, 0.02]} color="#b8262e" line={1} />
      {[-5, -3.5, -2, 2, 3.5].map((x) => <Ball key={x} p={[x, 1.55, sd * 1.61]} r={0.13} color={lights > 0.5 ? "#ffe39a" : "#2b3350"} ink={0.03} />)}
    </React.Fragment>)}
    {/* rails */}
    {[-1, 1].map((sd) => <Box key={"r" + sd} p={[0, 2.75, sd * 1.45]} s={[20, 0.05, 0.05]} color="#e8eef4" line={1} />)}
    {Array.from({ length: 14 }, (_, i) => [-1, 1].map((sd) => <Box key={i + "p" + sd} p={[-9.5 + i * 1.5, 2.5, sd * 1.45]} s={[0.05, 0.5, 0.05]} color="#e8eef4" line={1} />))}
    {/* superstructure */}
    <Box p={[2.6, 3.4, 0]} s={[4.2, 2.2, 2.4]} color="#b8c4d2" /><Box p={[3.1, 4.9, 0]} s={[2.6, 0.9, 2.0]} color="#c8d2de" />
    {[-0.6, 0, 0.6].map((z) => <Box key={z} p={[4.42, 4.95, z]} s={[0.04, 0.35, 0.45]} color={lights > 0.5 ? "#ffe39a" : "#1c2a5a"} line={1} />)}
    <Box p={[-2.6, 3.0, 0]} s={[3.6, 1.5, 2.2]} color="#b8c4d2" />
    <Cyl p={[-0.4, 4.1, 0]} rt={0.55} rb={0.7} h={2.6} color={dk} /><Box p={[-0.4, 5.45, 0]} s={[1.3, 0.12, 1.3]} color="#1b1b2a" line={2} />
    <Cyl p={[1.6, 6.6, 0]} rt={0.07} h={4.6} color="#2b3350" line={2} /><Box p={[1.6, 7.8, 0]} s={[0.07, 0.07, 2.0]} color="#2b3350" line={2} /><Box p={[1.6, 8.6, 0]} s={[0.9, 0.15, 0.15]} color="#2b3350" line={2} />
    {/* guns */}
    {[[7.0, 0], [-8.0, Math.PI]].map(([x, ry], i) => <group key={i} position={[x, 2.25, 0]} rotation={[0, ry, 0]}><Cyl p={[0, 0.4, 0]} rt={0.75} rb={0.9} h={0.8} color="#a7b3c2" /><Box p={[0.9, 0.5, 0.18]} s={[1.6, 0.14, 0.14]} color={dk} line={2} /><Box p={[0.9, 0.5, -0.18]} s={[1.6, 0.14, 0.14]} color={dk} line={2} /></group>)}
    <Box p={[-5.2, 2.6, 0]} s={[1.6, 0.6, 1.2]} color={dk} />
    {/* flag */}
    <Cyl p={[-10.6, 3.4, 0]} rt={0.04} h={2.4} color="#2b3350" line={1} />
    <CanvasPlane p={[-11.2, 4.2, 0]} s={[1.2, 0.7]} px={[120, 70]} draw={(c, W, H) => { c.fillStyle = "#fff"; c.fillRect(0, 0, W, H); c.fillStyle = "#d8262e"; c.fillRect(0, 0, W * 0.4, H * 0.5); c.fillRect(W * 0.62, H * 0.43, W * 0.38, H * 0.14); c.fillRect(W * 0.77, 0, W * 0.08, H); c.strokeStyle = INK; c.lineWidth = 3; c.strokeRect(1, 1, W - 2, H - 2); }} />
  </group>);
};
// seagull: two wing strokes, flapping
export const Gull: React.FC<{ p: V3; t: number; s?: number }> = ({ p, t, s = 1 }) => (
  <CanvasPlane face p={p} s={[0.9 * s, 0.45 * s]} px={[120, 60]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); const k = Math.sin(t * 9) * 14; c.strokeStyle = INK; c.lineWidth = 6; c.lineCap = "round"; c.beginPath(); c.moveTo(6, 30 - k); c.quadraticCurveTo(W * 0.3, 10 - k * 0.5, W / 2, 32); c.quadraticCurveTo(W * 0.7, 10 - k * 0.5, W - 6, 30 - k); c.stroke(); }} />
);

/* medical */
export const OpTable: React.FC<{ p: V3; rotY?: number }> = ({ p, rotY = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Cyl p={[0, 0.5, 0]} rt={0.2} h={1.0} color="#8c92a8" line={2} /><Box p={[0, 0.06, 0]} s={[1.6, 0.12, 0.9]} color="#2b3350" line={2} />
    <Box p={[0, 1.08, 0]} s={[3.4, 0.2, 1.2]} color="#d9e6ea" /><Box p={[0, 1.22, 0]} s={[3.2, 0.1, 1.1]} color="#7ec8c0" line={2} />
  </group>
);
export const SurgLamp: React.FC<{ p: V3; on?: number }> = ({ p, on = 1 }) => (
  <group position={p}>
    <Cyl p={[0, 1.5, 0]} rt={0.06} h={3} color="#8c92a8" line={2} />
    <Cyl p={[0, 0, 0]} rt={0.5} rb={1.1} h={0.45} color="#e8eef4" />
    {[-0.5, 0, 0.5].map((x) => <Ball key={x} p={[x, -0.24, 0.1]} r={0.2} color="#fffbe0" ink={0.02} />)}
    <Glow p={[0, -0.5, 0.3]} r={2.2} color="rgba(255,250,220,1)" o={0.7 * on} />
  </group>
);
export const HeartMonitor: React.FC<{ p: V3; t: number; rot?: V3; bpm?: number; alarm?: boolean }> = ({ p, t, rot, bpm = 80, alarm }) => (
  <group position={p} rotation={rot}>
    <Box p={[0, 0, -0.08]} s={[1.5, 1.1, 0.25]} color="#3a4458" />
    <CanvasPlane p={[0, 0.05, 0.06]} s={[1.3, 0.85]} px={[260, 170]} draw={(c, W, H) => {
      c.fillStyle = "#04140e"; c.fillRect(0, 0, W, H); c.strokeStyle = alarm ? "#ff3b3b" : "#31f08a"; c.lineWidth = 5; c.beginPath();
      const per = 60 / bpm; for (let x = 0; x <= W; x += 3) { const tt = t - (W - x) / W * 2.2, ph = ((tt % per) + per) % per / per; let y = H * 0.55; if (ph > 0.1 && ph < 0.14) y -= (ph - 0.1) / 0.04 * H * 0.4; else if (ph >= 0.14 && ph < 0.18) y += -H * 0.4 + (ph - 0.14) / 0.04 * H * 0.6; else if (ph >= 0.18 && ph < 0.21) y += H * 0.2 * (1 - (ph - 0.18) / 0.03); x ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
      c.fillStyle = alarm ? "#ff3b3b" : "#31f08a"; c.font = "900 34px Inter, Arial"; c.fillText(String(bpm), W - 70, 38);
    }} />
  </group>
);
export const Stretcher: React.FC<{ p: V3; rotY?: number }> = ({ p, rotY = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    {[-0.45, 0.45].map((z) => <Box key={z} p={[0, 0, z]} s={[3.6, 0.09, 0.09]} color="#5a3420" line={2} />)}
    <Box p={[0, 0.03, 0]} s={[2.8, 0.05, 0.9]} color="#5f7a3a" line={2} />
  </group>
);
// a puppet lying on its back (head toward -x local), drawn into a flat camera-facing card
export const LyingPerson: React.FC<{ p: V3; h: number; look: Look; pose: Omit<Pose, "t">; f: number; flipHead?: boolean }> = ({ p, h, look, pose, f, flipHead }) => {
  const off = useMemo(() => { const c = document.createElement("canvas"); c.width = 512; c.height = 768; return c; }, []);
  return (<FaceGroup p={p}>
    <CanvasPlane p={[0, h * 0.333 * 0.5, 0]} s={[h, h * 0.667]} px={[768, 512]} draw={(c, W, H) => {
      drawPuppet(off.getContext("2d")!, 512, 768, look, { ...pose, t: f });
      c.clearRect(0, 0, W, H); c.save();
      if (flipHead) { c.translate(W, 0); c.rotate(Math.PI / 2); } else { c.translate(0, H); c.rotate(-Math.PI / 2); }
      c.drawImage(off, 0, 0); c.restore();
    }} />
  </FaceGroup>);
};

/* home */
export const Armchair: React.FC<{ p: V3; rotY?: number; color?: string }> = ({ p, rotY = 0, color = "#8a2a3a" }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Box p={[0, 0.55, 0]} s={[1.8, 0.7, 1.5]} color={color} /><Box p={[0, 1.6, -0.6]} s={[1.8, 1.5, 0.35]} color={color} />
    {[-0.95, 0.95].map((x) => <Box key={x} p={[x, 1.0, 0]} s={[0.3, 0.7, 1.5]} color={color} />)}
    <Box p={[0, 0.95, 0.1]} s={[1.5, 0.18, 1.2]} color="#a8404f" line={2} />
  </group>
);
export const Fireplace: React.FC<{ p: V3; t: number; rot?: V3 }> = ({ p, t, rot }) => (
  <group position={p} rotation={rot}>
    <Box p={[0, 1.4, 0]} s={[3.2, 2.8, 0.8]} color="#a0503a" /><Box p={[0, 2.9, 0.1]} s={[3.6, 0.25, 1.0]} color="#5a3420" />
    <Box p={[0, 0.9, 0.36]} s={[1.8, 1.4, 0.1]} color="#1b0f0a" line={3} />
    <CanvasPlane p={[0, 0.85, 0.43]} s={[1.5, 1.1]} px={[150, 110]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); for (let i = 0; i < 5; i++) { const x = W * (0.2 + i * 0.15), hh = H * (0.5 + 0.25 * Math.sin(t * 9 + i * 2)); c.fillStyle = i % 2 ? "#ffb02e" : "#ff5a1f"; c.beginPath(); c.moveTo(x - 16, H); c.quadraticCurveTo(x - 12, H - hh * 0.6, x, H - hh); c.quadraticCurveTo(x + 12, H - hh * 0.6, x + 16, H); c.fill(); } c.fillStyle = "#ffe39a"; c.beginPath(); c.ellipse(W / 2, H - 10, 40, 14, 0, 0, 7); c.fill(); }} />
    <Glow p={[0, 0.9, 0.9]} r={2.4} color="rgba(255,150,60,1)" o={0.5 + 0.1 * Math.sin(t * 7)} />
  </group>
);
// window looking out on snow; draws a road sign through it
export const SnowWindow: React.FC<{ p: V3; s: [number, number]; t: number; sign?: string; sub?: string }> = ({ p, s, t, sign = "NEW BRUNSWICK", sub = "GRAND FALLS" }) => (
  <CanvasPlane p={p} s={s} px={[Math.round(s[0] * 140), Math.round(s[1] * 140)]} frame="#f4f0e6" draw={(c, W, H) => {
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#8fb4e8"); g.addColorStop(1, "#dfe9f8"); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.fillStyle = "#f6f9ff"; c.beginPath(); c.moveTo(0, H * 0.72); c.quadraticCurveTo(W * 0.5, H * 0.62, W, H * 0.74); c.lineTo(W, H); c.lineTo(0, H); c.fill();
    for (let i = 0; i < 6; i++) { const x = W * (0.05 + i * 0.19), b = H * (0.72 - (i % 2) * 0.04), th = H * 0.3; c.fillStyle = "#1f6a4a"; c.beginPath(); c.moveTo(x, b - th); c.lineTo(x - 30, b); c.lineTo(x + 30, b); c.fill(); c.fillStyle = "#fff"; c.beginPath(); c.moveTo(x, b - th); c.lineTo(x - 10, b - th * 0.66); c.lineTo(x + 10, b - th * 0.66); c.fill(); }
    // road sign
    c.fillStyle = "#3a3a4a"; c.fillRect(W * 0.62, H * 0.38, 8, H * 0.38);
    c.fillStyle = "#11804a"; c.strokeStyle = "#fff"; c.lineWidth = 5; c.fillRect(W * 0.36, H * 0.2, W * 0.56, H * 0.22); c.strokeRect(W * 0.37, H * 0.21, W * 0.54, H * 0.2);
    c.fillStyle = "#fff"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = `900 ${H * 0.07}px Inter, Arial`; c.fillText(sign, W * 0.64, H * 0.28); c.font = `800 ${H * 0.045}px Inter, Arial`; c.fillText(sub, W * 0.64, H * 0.36);
    c.fillStyle = "#fff"; for (let i = 0; i < 70; i++) { const x = ((i * 0.618 * W + Math.sin(t + i) * 12) % W), y = ((i * 37 + t * 60 * (1 + (i % 3) * 0.3)) % H); c.beginPath(); c.arc(x, y, 2 + (i % 3), 0, 7); c.fill(); }
    c.strokeStyle = "#f4f0e6"; c.lineWidth = 12; c.beginPath(); c.moveTo(W / 2, 0); c.lineTo(W / 2, H); c.moveTo(0, H / 2); c.lineTo(W, H / 2); c.stroke();
  }} />
);
// newspaper sheet (front page), w x h
export const drawPaper = (c: CanvasRenderingContext2D, W: number, H: number, head: string, sub: string) => {
  c.fillStyle = "#f3eedf"; c.fillRect(0, 0, W, H); c.fillStyle = INK; c.textAlign = "center"; c.textBaseline = "middle";
  c.font = `900 ${H * 0.075}px Georgia, serif`; c.fillText("THE DAILY GLEANER", W / 2, H * 0.07); c.fillRect(W * 0.04, H * 0.12, W * 0.92, 4);
  const ls = head.split("\n"); c.font = `900 ${H * 0.1}px Inter, Arial`; ls.forEach((l, i) => c.fillText(l, W / 2, H * (0.22 + i * 0.11)));
  c.fillStyle = "#555"; c.font = `700 ${H * 0.04}px Inter, Arial`; c.fillText(sub, W / 2, H * (0.25 + ls.length * 0.11));
  c.fillStyle = "#8a96a8"; c.fillRect(W * 0.06, H * 0.5, W * 0.46, H * 0.42); c.fillStyle = "#5d6a7c"; c.beginPath(); c.moveTo(W * 0.08, H * 0.8); c.lineTo(W * 0.5, H * 0.8); c.lineTo(W * 0.46, H * 0.86); c.lineTo(W * 0.1, H * 0.86); c.fill(); c.fillRect(W * 0.25, H * 0.7, W * 0.1, H * 0.1); c.fillStyle = "#2b5fa8"; c.fillRect(W * 0.06, H * 0.86, W * 0.46, H * 0.06);
  c.fillStyle = "#777"; for (let y = H * 0.52; y < H * 0.92; y += H * 0.035) c.fillRect(W * 0.56, y, W * 0.38 - ((y * 13) % 40), H * 0.012);
};

/* radio / documents */
export const RadioSet: React.FC<{ p: V3; t: number; on?: number }> = ({ p, t, on = 1 }) => (
  <group position={p}>
    <Box p={[0, 1.2, 0]} s={[3.0, 2.4, 1.0]} color="#4a5a48" />
    {[[-0.9, 1.7], [0, 1.7], [0.9, 1.7]].map(([x, y], i) => <React.Fragment key={i}><Cyl p={[x, y, 0.52]} rt={0.32} h={0.06} color="#f4ecd0" line={2} rot={[Math.PI / 2, 0, 0]} /><Box p={[x + Math.sin(t * (2 + i) + i) * 0.15, y + 0.05, 0.57]} s={[0.03, 0.4, 0.02]} rot={[0, 0, Math.sin(t * (2 + i) + i) * 0.6]} color="#d8262e" line={1} /></React.Fragment>)}
    {[-1.0, -0.5, 0, 0.5, 1.0].map((x, i) => <Ball key={x} p={[x, 0.75, 0.52]} r={0.11} color={on && Math.sin(t * 7 + i * 2) > 0 ? "#ffcf4a" : "#6a4a20"} ink={0.03} />)}
    <Glow p={[0, 1.6, 0.7]} r={1.4} color="rgba(255,200,90,1)" o={0.35 * on} />
  </group>
);
export const Certificate: React.FC<{ p: V3; s?: number; rot?: V3; stamp?: number; title?: string; name?: string }> = ({ p, s = 1, rot, stamp = 0, title = "COMMENDATION", name = "SURG. LT. J. CYR" }) => (
  <CanvasPlane p={p} rot={rot} s={[2.2 * s, 1.6 * s]} px={[440, 320]} frame="#d9a441" draw={(c, W, H) => {
    c.fillStyle = "#fffaf0"; c.fillRect(0, 0, W, H); c.strokeStyle = "#d9a441"; c.lineWidth = 8; c.strokeRect(14, 14, W - 28, H - 28);
    c.fillStyle = "#1d2b5a"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "900 46px Georgia, serif"; c.fillText(title, W / 2, 70); c.font = "700 26px Inter, Arial"; c.fillText("for gallantry at sea", W / 2, 112); c.font = "900 34px Inter, Arial"; c.fillText(name, W / 2, 170);
    c.fillStyle = "#d9a441"; c.beginPath(); c.arc(W * 0.8, H * 0.78, 34, 0, 7); c.fill(); c.fillStyle = "#b8262e"; c.fillRect(W * 0.8 - 12, H * 0.78 + 20, 24, 40);
    if (stamp > 0) { c.save(); c.translate(W / 2, H * 0.62); c.rotate(-0.18); c.globalAlpha = Math.min(1, stamp); c.strokeStyle = "#e01b2a"; c.lineWidth = 12; c.strokeRect(-180, -48, 360, 96); c.fillStyle = "#e01b2a"; c.font = "900 72px Inter, Arial"; c.fillText("REVERSED", 0, 6); c.restore(); }
  }} />
);
export const RubberStamp: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Box p={[0, 0.08, 0]} s={[1.0, 0.16, 0.6]} color="#e01b2a" line={3} /><Box p={[0, 0.26, 0]} s={[0.9, 0.2, 0.5]} color="#5a3420" />
    <Cyl p={[0, 0.65, 0]} rt={0.1} h={0.6} color="#5a3420" /><Ball p={[0, 1.05, 0]} r={0.22} color="#7a4a2a" />
  </group>
);
export const Medal: React.FC<{ p: V3; s?: number; rot?: V3 }> = ({ p, s = 1, rot }) => (
  <group position={p} scale={s} rotation={rot}>
    <Box p={[0, 0.32, 0]} s={[0.26, 0.4, 0.03]} color="#2f6bff" line={2} /><Box p={[0, 0.32, 0.02]} s={[0.08, 0.4, 0.02]} color="#ffffff" line={1} />
    <Cyl p={[0, 0, 0]} rt={0.2} h={0.06} color="#ffc23a" line={2} rot={[Math.PI / 2, 0, 0]} />
  </group>
);
// framed portrait of a puppet (museum)
export const Portrait: React.FC<{ p: V3; s: [number, number]; look: Look; pose?: Omit<Pose, "t">; bg?: string; label?: string; rot?: V3; f: number }> = ({ p, s, look, pose = {}, bg = "#c9a46a", label, rot, f }) => {
  const off = useMemo(() => { const c = document.createElement("canvas"); c.width = 256; c.height = 384; return c; }, []);
  return (<group position={p} rotation={rot}>
    <CanvasPlane p={[0, 0, 0]} s={s} px={[Math.round(s[0] * 110), Math.round(s[1] * 110)]} frame="#c8952e" draw={(c, W, H) => {
      const g = c.createRadialGradient(W / 2, H * 0.4, 10, W / 2, H * 0.5, H * 0.8); g.addColorStop(0, bg); g.addColorStop(1, "#3a2414"); c.fillStyle = g; c.fillRect(0, 0, W, H);
      drawPuppet(off.getContext("2d")!, 256, 384, look, { mood: "grin", ...pose, t: f }); const sc = H * 1.25 / 384; c.drawImage(off, W / 2 - 128 * sc, H * 0.06, 256 * sc, 384 * sc);
      if (label) { c.fillStyle = "#c8952e"; c.fillRect(W * 0.15, H * 0.84, W * 0.7, H * 0.12); c.fillStyle = INK; c.font = `900 ${H * 0.075}px Inter, Arial`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(label, W / 2, H * 0.905); }
    }} />
  </group>);
};
export const Crate: React.FC<{ p: V3; s?: number; rotY?: number; label?: string }> = ({ p, s = 1, rotY = 0, label }) => (
  <group position={p} rotation={[0, rotY, 0]} scale={s}><Box p={[0, 0.5, 0]} s={[1, 1, 1]} color="#b07a42" /><Box p={[0, 0.5, 0.51]} s={[0.9, 0.12, 0.02]} color="#7a4a2a" line={1} rot={[0, 0, 0.78]} />
    {label ? <CanvasPlane p={[0, 0.5, 0.52]} s={[0.7, 0.35]} px={[140, 70]} draw={(c, W, H) => { c.clearRect(0, 0, W, H); c.fillStyle = "#1b1b2a"; c.font = "900 34px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(label, W / 2, H / 2); }} /> : null}</group>
);
export const Barrel: React.FC<{ p: V3; color?: string }> = ({ p, color = "#8a5a32" }) => (<group position={p}><Cyl p={[0, 0.6, 0]} rt={0.45} rb={0.42} h={1.2} color={color} />{[0.25, 0.95].map((y) => <Cyl key={y} p={[0, y, 0]} rt={0.47} h={0.07} color="#2b3350" line={1} />)}</group>);
export const RopeCoil: React.FC<{ p: V3 }> = ({ p }) => (<group position={p}>{[0, 1, 2].map((i) => <Ring key={i} p={[0, 0.08 + i * 0.12, 0]} r={0.45 - i * 0.06} tube={0.07} color="#d8b46a" rot={[Math.PI / 2, 0, 0]} />)}</group>);
export const Bunting: React.FC<{ a: V3; b: V3; n?: number; t: number }> = ({ a, b, n = 12, t }) => (
  <>{Array.from({ length: n }, (_, i) => { const u = (i + 0.5) / n, sag = Math.sin(u * Math.PI) * 0.7; const p: V3 = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - sag, lerp(a[2], b[2], u)];
    return <Extrude key={i} p={p} rot={[0, 0, Math.sin(t * 2 + i) * 0.1]} depth={0.02} line={2} color={["#e5233a", "#ffc23a", "#2f6bff", "#ffffff"][i % 4]} pts={[[-0.25, 0], [0.25, 0], [0, -0.5]]} />; })}</>
);
void clamp; void useThree;
