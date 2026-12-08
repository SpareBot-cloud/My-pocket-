// Money / con-artist props (first used in videos/RomanianBox.tsx).
import React from "react";
import { Box, Cyl, Ball, CanvasPlane, INK } from "./toon";
import { Glow } from "./props";
import { V3 } from "./kit";

// Generic banknote (no real-currency likeness). s = width in world units.
export const Bill: React.FC<{ p: V3; s?: number; rot?: V3; face?: boolean; blank?: boolean; text?: string; ink?: string }> = ({ p, s = 0.8, rot, face, blank, text, ink = "#1f6b3a" }) => (
  <CanvasPlane p={p} s={[s, s * 0.45]} rot={rot} face={face} px={[320, 144]} draw={(c, W, H) => {
    c.fillStyle = blank ? "#fbfaf4" : "#cfe6c4"; c.fillRect(0, 0, W, H); c.strokeStyle = blank ? "#c9c6b8" : ink; c.lineWidth = 8; c.strokeRect(4, 4, W - 8, H - 8);
    if (text) { c.fillStyle = "#c8901a"; c.font = "900 72px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(text, W / 2, H / 2 + 4); return; }
    if (blank) return;
    c.lineWidth = 4; c.strokeRect(16, 16, W - 32, H - 32); c.fillStyle = "#a9d39a"; c.beginPath(); c.ellipse(W / 2, H / 2, 40, 48, 0, 0, 7); c.fill(); c.stroke();
    c.fillStyle = ink; c.font = "900 40px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("100", 52, 40); c.fillText("100", W - 52, H - 38);
    c.font = "700 16px Inter, Arial"; c.fillText("No. 4471 0392", W - 74, 36);
  }} />
);

// Bundle of cash with a paper band
export const CashBrick: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot, s = 1 }) => (
  <group position={p} rotation={rot} scale={s}><Box p={[0, 0, 0]} s={[0.7, 0.22, 0.34]} color="#7fc27a" line={3} /><Box p={[0, 0, 0]} s={[0.16, 0.24, 0.36]} color="#f4ead0" line={2} /></group>
);

// Mahogany box with brass rollers on the front. feed: 0..1 sheet going in, out: 0..1 sheet coming out (label printed on it),
// cut: show the front cut away (x-ray) with the hidden compartment holding two bills; drawer 0..1 = compartment open.
export const MoneyBox: React.FC<{ p: V3; s?: number; rotY?: number; feed?: number; out?: number; outLabel?: string; cut?: boolean; drawer?: number; glint?: number; spin?: number }> = ({ p, s = 1, rotY = 0, feed = 0, out = 0, outLabel, cut, drawer = 0, glint = 0, spin = 0 }) => {
  const wood = "#7a2e18", dark = "#4e1a0c", brass = "#e0ad3a";
  return (
    <group position={p} scale={s} rotation={[0, rotY, 0]}>
      {cut ? <>
        <Box p={[0, 0.45, -0.47]} s={[1.6, 0.9, 0.06]} color={dark} /><Box p={[-0.77, 0.45, 0]} s={[0.06, 0.9, 1.0]} color={wood} /><Box p={[0.77, 0.45, 0]} s={[0.06, 0.9, 1.0]} color={wood} />
        <Box p={[0, 0.03, 0]} s={[1.6, 0.06, 1.0]} color={wood} /><Box p={[0, 0.87, 0]} s={[1.6, 0.06, 1.0]} color={wood} />
        <Box p={[0, 0.5, 0.48]} s={[1.6, 0.04, 0.04]} color="#9fe8ff" line={1} /><Box p={[0, 0.06, 0.48]} s={[1.6, 0.04, 0.04]} color="#9fe8ff" line={1} />
        {/* fake gears */}{[-0.4, 0.05].map((x) => <Cyl key={x} p={[x, 0.62, -0.1]} rt={0.16} h={0.06} color="#b99a5a" rot={[Math.PI / 2, 0, 0]} />)}
        {/* hidden compartment under a false floor */}
        <group position={[0.1, 0.16, drawer * 0.6]}><Box p={[0, 0, 0]} s={[1.1, 0.16, 0.8]} color="#3a1408" /><Bill p={[-0.25, 0.2, 0.1]} s={0.5} rot={[-0.7, 0, 0.1]} /><Bill p={[0.27, 0.21, 0.05]} s={0.5} rot={[-0.7, 0, -0.15]} /><Glow p={[0, 0.25, 0]} r={0.8} color="rgba(140,255,160,1)" o={0.5} /></group>
      </> : <>
        <Box p={[0, 0.45, 0]} s={[1.6, 0.9, 1.0]} color={wood} />
        <Box p={[0, 0.45, 0.505]} s={[1.3, 0.62, 0.02]} color="#8f3a1f" line={2} />
      </>}
      <Box p={[0, 0.93, 0]} s={[1.72, 0.08, 1.1]} color={dark} />
      {[-1, 1].flatMap((sx) => [-1, 1].map((sz) => <Ball key={`${sx}${sz}`} p={[sx * 0.7, 0.0, sz * 0.4]} r={0.08} color={brass} />))}
      {[-1, 1].map((sx) => <Box key={sx} p={[sx * 0.79, 0.93, 0.54]} s={[0.14, 0.12, 0.06]} color={brass} line={2} />)}
      {/* brass rollers on the front, crank on the right side */}
      {[0.58, 0.42].map((y, i) => <group key={y} position={[0, y, 0.6]} rotation={[spin * (i ? -1 : 1), 0, 0]}><Cyl p={[0, 0, 0]} rt={0.075} h={1.3} color={brass} rot={[0, 0, Math.PI / 2]} line={2} /><Box p={[0, 0.07, 0]} s={[1.3, 0.015, 0.02]} color="#8a6418" line={0} /></group>)}
      {[-1, 1].map((sx) => <Box key={sx} p={[sx * 0.68, 0.5, 0.56]} s={[0.06, 0.32, 0.14]} color={brass} line={2} />)}
      <group position={[0.84, 0.5, 0]} rotation={[spin, 0, 0]}><Cyl p={[0.05, 0, 0]} rt={0.05} h={0.12} color={brass} rot={[0, 0, Math.PI / 2]} line={2} /><Box p={[0.12, 0.16, 0]} s={[0.04, 0.34, 0.06]} color={brass} line={2} /><Cyl p={[0.2, 0.3, 0]} rt={0.05} h={0.16} color={INK} rot={[0, 0, Math.PI / 2]} line={2} /></group>
      {glint > 0 ? <Glow p={[0.3, 0.55, 0.7]} r={0.5 * glint} color="rgba(255,230,140,1)" o={0.9 * glint} /> : null}
      {/* paper going in (lies on a tray in front of the rollers and slides between them) */}
      {feed > 0 && feed < 1 ? <Box p={[0, 0.5, 0.6 + 0.45 * (1 - feed)]} s={[0.9, 0.012, 0.9 * (1 - feed) + 0.001]} color="#fbfaf4" line={1} /> : null}
      {out > 0 ? <group position={[0, 0.5 + 0.12 * out, 0.62 + 0.36 * out]} rotation={[-Math.PI / 2 + 0.7 * out, 0, 0]}><Bill p={[0, 0, 0]} s={0.9} blank={!outLabel} text={outLabel} /></group> : null}
    </group>
  );
};
