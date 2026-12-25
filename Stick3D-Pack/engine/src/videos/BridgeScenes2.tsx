// Suspension-bridge Short, scenes 9a-14: gauge, flawed link, crack, collapse, hero's tower in the gale, broomstick vs reeds.
import React from "react";
import { Easing, AbsoluteFill } from "remotion";
import { INK, proj } from "../style/flat2d";
import { Wide, swaySkew } from "./BridgeWide";
import { CAM, IM, Z, Svg, Fade, k, L } from "./BridgeKit";
import { Gauge, MacroArm, crackPath, Glints, RS } from "./BridgeParts";
import { Streaks, rnd } from "./SkyParts";

const sh = (t: number, t0: number, d: number, amp: number) => (t > t0 && t < t0 + d ? Math.sin((t - t0) * 90) * amp * (1 - (t - t0) / d) : 0);

/* ---- S9a 24.70-26.50 "At fifty-five, a hidden flaw inside..." big dial climbs 40 -> 55, needle shakes ---- */
export const S9a = ({ t }: { t: number }) => {
  const v = L(40, 55, k(t, 24.9, 25.9, Easing.out(Easing.cubic))) + Math.sin(t * 31) * 0.8, red = k(t, 25.3, 25.9);
  return <Z t={t} a={24.7} b={26.5} z0={1.0} z1={1.05} fx={360} fy={640}>
    <AbsoluteFill style={{ filter: "blur(7px) brightness(0.85)", transform: "scale(1.5)", transformOrigin: "380px 760px" }}><IM n="b1_gale.jpg" /></AbsoluteFill>
    <Svg>
      <rect x={0} y={0} width={720} height={1280} fill="#c02a2a" opacity={0.12 * red} />
      <Gauge x={360} y={470} s={2.55} v={v} shake={0.6 + red} t={t} />
      <Streaks t={t} n={26} a={0.7} w={4} sp={2000} y0={60} y1={1200} len={300} seed={11} />
    </Svg>
  </Z>;
};

/* ---- S9b 26.50-27.45 "...inside one thick forged link": link glows with strain, creaks ---- */
export const S9b = ({ t }: { t: number }) => {
  const s = k(t, 26.5, 27.4), pulse = 0.5 + 0.5 * Math.sin(t * 14);
  return <Z t={t} a={26.5} b={27.45} z0={1.0} z1={1.22} fx={360} fy={800}>
    <div style={{ position: "absolute", inset: 0, transform: `translate(${Math.sin(t * 70) * 1.4 * s}px, ${Math.cos(t * 83) * 1.2 * s}px)` }}><IM n="b2_gale.jpg" />
      <Svg><ellipse cx={360} cy={660} rx={120} ry={190} fill="none" stroke="#ff6a38" strokeWidth={34} opacity={(0.12 + 0.3 * pulse) * s} style={{ filter: "blur(10px)" }} />
        {[0, 1, 2].map((i) => <g key={i} opacity={s * (0.5 + 0.5 * pulse)}><path d={`M${230 + i * 6},${800 + i * 30} q-26,-12 -48,6 M${490 - i * 6},${800 + i * 30} q26,-12 48,6`} stroke="#fff" strokeWidth={4} fill="none" strokeLinecap="round" /></g>)}
        <Streaks t={t} n={18} a={0.6} w={4} sp={2000} y0={60} y1={1200} len={260} seed={4} /></Svg></div>
  </Z>;
};

/* ---- S9c 27.45-30.40 magnifier on the steel: air pocket appears (28.22), crack unzips (29.4-30.4) ---- */
export const S9c = ({ t }: { t: number }) => {
  const cx = 360, cy = 650, R = 300, pocket = k(t, 28.15, 28.45, Easing.out(Easing.back(2))), look = k(t, 28.45, 29.3), zip = k(t, 29.35, 30.38, Easing.in(Easing.quad)), mag = k(t, 27.45, 27.85, Easing.out(Easing.cubic));
  const px = 360, py = 650, grain = Array.from({ length: 34 }, (_, i) => ({ y: cy - R + (i + 0.5) * ((2 * R) / 34), o: rnd(i) * 60, w: 120 + rnd(i + 9) * 420 }));
  const crackL = crackPath([px, py], [px - 300 * zip, py - 14 * zip], 14, 7, 3), crackR = crackPath([px, py], [px + 300 * zip, py + 12 * zip], 14, 7, 8), arrow = 14 * Math.sin(t * 40) * zip + 36 * zip;
  const tooth = Array.from({ length: 12 }, (_, i) => i);
  return <Z t={t} a={27.45} b={30.4} z0={1.0} z1={1.08} fx={360} fy={650}>
    <AbsoluteFill style={{ filter: "blur(8px) brightness(0.55)", transform: "scale(1.2)" }}><IM n="b2_gale.jpg" /></AbsoluteFill>
    <Svg>
      <defs><clipPath id="lens"><circle cx={cx} cy={cy} r={R} /></clipPath><radialGradient id="steel" cx="40%" cy="35%" r="80%"><stop offset="0" stopColor="#c8ced6" /><stop offset="1" stopColor="#6c7480" /></radialGradient></defs>
      <g transform={`translate(${cx} ${cy}) scale(${mag}) translate(${-cx} ${-cy})`}>
        <rect x={cx + 190} y={cy + 190} width={250} height={56} rx={26} transform={`rotate(45 ${cx + 190} ${cy + 190})`} fill="#6a4426" stroke={INK} strokeWidth={9} />
        <circle cx={cx} cy={cy} r={R + 18} fill="#c9a24a" stroke={INK} strokeWidth={10} />
        <circle cx={cx} cy={cy} r={R} fill="url(#steel)" stroke={INK} strokeWidth={6} />
        <g clipPath="url(#lens)">
          {grain.map((g, i) => <line key={i} x1={cx - R + g.o} y1={g.y} x2={cx - R + g.o + g.w} y2={g.y + (i % 3) - 1} stroke="#fff" opacity={0.16} strokeWidth={3} />)}
          {/* tension arrows pulling the metal apart (up/down) */}
          <g opacity={look}>{[-170, 0, 170].map((o) => <g key={o}><path d={`M${cx + o},${cy - R + 60 - arrow * 0.3} l0,-40 m-18,18 l18,-22 l18,22`} stroke="#ff6a38" strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" /><path d={`M${cx + o},${cy + R - 60 + arrow * 0.3} l0,40 m-18,-18 l18,22 l18,-22`} stroke="#ff6a38" strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" /></g>)}</g>
          {/* the microscopic air pocket */}
          <g transform={`translate(${px} ${py}) scale(${pocket})`}><ellipse rx={30} ry={20} fill="#161b22" stroke={INK} strokeWidth={5} /><ellipse cx={-9} cy={-6} rx={9} ry={5} fill="#fff" opacity={0.5} /></g>
          {zip > 0 ? <><path d={crackL} stroke={INK} strokeWidth={11} fill="none" strokeLinejoin="round" strokeLinecap="round" /><path d={crackR} stroke={INK} strokeWidth={11} fill="none" strokeLinejoin="round" strokeLinecap="round" />
            {tooth.map((i) => { const s = i / 12, x = px + (i % 2 ? 1 : -1) * 0, xl = px - 300 * zip * s, xr = px + 300 * zip * s; void x; return <g key={i}><rect x={xl - 7} y={py - 22 - 12 * s} width={14} height={10} fill="#ffd23a" stroke={INK} strokeWidth={2.5} /><rect x={xr - 7} y={py + 12 + 12 * s} width={14} height={10} fill="#ffd23a" stroke={INK} strokeWidth={2.5} /></g>; })}</> : null}
        </g>
        <path d={`M${cx - 230},${cy - 190} A300,300 0 0 1 ${cx - 90},${cy - 285}`} stroke="#fff" strokeWidth={14} opacity={0.5} fill="none" strokeLinecap="round" />
      </g>
      {look > 0 && pocket > 0.9 && t < 29.3 ? <g opacity={Math.min(1, look * 3) * (1 - k(t, 29.1, 29.3))}><circle cx={px + 130} cy={py - 190} r={46} fill="#fff" stroke={INK} strokeWidth={6} /><text x={px + 130} y={py - 172} fontSize={64} fontWeight={900} textAnchor="middle" fill={INK} fontFamily="Arial, sans-serif">?</text></g> : null}
    </Svg>
  </Z>;
};

/* ---- S10 30.40-31.15 "Crack." flash; the link splits into two halves that drop away ---- */
export const S10 = ({ t }: { t: number }) => {
  const c = 30.56, a = Math.max(0, t - c), fl = t >= c ? Math.max(0, 1 - a / 0.18) : 0, drop = a * a * 1500, spread = Math.min(1, a * 6) * 95 + a * 60, rot = Math.min(1, a * 5) * 14 + a * 25;
  const half = (side: 1 | -1) => <AbsoluteFill style={{ clipPath: side < 0 ? "inset(0 50% 0 0)" : "inset(0 0 0 50%)", transform: `translate(${side * spread}px, ${drop}px) rotate(${side * rot}deg)`, transformOrigin: "360px 460px" }}><IM n="b2_gale_link.png" /></AbsoluteFill>;
  return <Z t={t} a={30.4} b={31.15} z0={1.12} z1={1.0} fx={360} fy={800}>
    <div style={{ position: "absolute", inset: 0, transform: `translate(${sh(t, c, 0.5, 10)}px, ${sh(t, c + 0.03, 0.5, 8)}px)` }}>
      <IM n="b2_gale_nolink.jpg" />{t < c ? <IM n="b2_gale_link.png" /> : <>{half(-1)}{half(1)}</>}
      <Svg>{t >= c && a < 0.5 ? <g opacity={1 - a * 2}><path d={crackPath([360, 870], [360, 940], 6, 10, 5)} stroke="#fff" strokeWidth={8} fill="none" /><path d="M360,870 l-70,-34 M360,870 l70,-34 M360,870 l-90,20 M360,870 l90,20 M360,870 l0,-80" stroke="#ffd23a" strokeWidth={9} strokeLinecap="round" /></g> : null}</Svg>
    </div>
    <div style={{ position: "absolute", inset: 0, background: "#fff", opacity: fl * 0.85 }} />
  </Z>;
};

/* ---- S11 31.15-32.85 "Half a bridge drops into the tide." the rival's half-built span falls zipper-style, splashes ---- */
const FALL0 = 31.2, G = 70, Y0 = 55, ZD = 0.5, SPAN = 150;
export const rFallAt = (t: number) => (y: number) => { if (y < Y0) return { dz: 0 }; const d = FALL0 + ((y - Y0) / (SPAN - Y0)) * ZD, a = Math.max(0, t - d); return { dz: -0.5 * G * a * a, dx: 0 }; };
export const S11 = ({ t }: { t: number }) => {
  const c = CAM.w2, ys = [70, 85, 100, 115, 130, 145];
  return <Z t={t} a={31.15} b={32.85} z0={1.0} z1={1.08} fx={300} fy={700}>
    <Wide cam="w2" tod="gale" t={t} showR rFall={rFallAt(t)} rDeckTo={SPAN} />
    <Svg><Streaks t={t} n={16} a={0.6} w={4} sp={1800} y0={60} y1={900} len={220} seed={2} />
      {ys.map((y, i) => { const d = FALL0 + ((y - Y0) / (SPAN - Y0)) * ZD, hit = d + Math.sqrt((2 * 26) / G), a = t - hit; if (a < 0 || a > 0.9) return null; const q = proj(c, [RS.x + (i % 2 ? 3 : -3), y, 0.3]), s = 30 + a * 160 * (1.6 - y / 300);
        return <g key={i} opacity={1 - a / 0.9}><ellipse cx={q[0]} cy={q[1]} rx={s} ry={s * 0.28} fill="none" stroke="#fff" strokeWidth={6} />{[-0.7, -0.3, 0.1, 0.5, 0.8].map((o, j) => <path key={j} d={`M${q[0] + o * s * 0.5},${q[1]} q${o * 18},${-(70 - j * 8) * (1 - a)} ${o * 40},${-(20 + 90 * Math.sin(a * 3.2)) * (1 - a * 0.6)}`} stroke="#fff" strokeWidth={6} fill="none" strokeLinecap="round" />)}</g>; })}
    </Svg>
  </Z>;
};

/* ---- S12 32.85-35.65 "At sixty-five the wind slams the towers sideways": gauge to 65, the hero's tower sways, cables flex but hold ---- */
export const S12 = ({ t }: { t: number }) => {
  const sw = Math.sin(t * 4.6) * 7.5 * k(t, 33.94, 34.7) * (1 - 0.15 * k(t, 35.0, 35.65)), sk = swaySkew("w1", sw), v = L(55, 65, k(t, 33.0, 33.7, Easing.out(Easing.cubic))) + Math.sin(t * 29) * 0.9;
  void sk;
  return <Z t={t} a={32.85} b={35.65} z0={1.0} z1={1.08} fx={360} fy={560}>
    <Wide cam="w1" tod="gale" t={t} hSway={sw} />
    <Svg><Streaks t={t} n={30} a={0.8} w={5} sp={2200} y0={60} y1={1100} len={300} seed={6} />
      <Gauge x={100} y={640} s={0.62} v={v} shake={0.8} t={t} /></Svg>
  </Z>;
};

/* ---- bar/reeds bending macro helpers (top-down bench) ---- */
const BendBar: React.FC<{ b: number; n: number; w: number; col: string; hi: string; len?: number; y?: number }> = ({ b, n, w, col, hi, len = 470, y = 740 }) => {
  const ch = len * (1 - 0.23 * b), A = 360 - ch / 2, B = 360 + ch / 2, h = 175 * b;
  return <g>{Array.from({ length: n }, (_, i) => { const o = (i - (n - 1) / 2) * (w / Math.max(1, n - 1)) * (n > 1 ? 1 : 0), d = `M${A},${y + o} Q360,${y + o - 2 * h} ${B},${y + o}`; return <g key={i}><path d={d} stroke={INK} strokeWidth={n > 1 ? 11 : w + 12} fill="none" strokeLinecap="round" /><path d={d} stroke={i % 2 ? hi : col} strokeWidth={n > 1 ? 7 : w} fill="none" strokeLinecap="round" /></g>; })}</g>;
};
const Tabletop: React.FC<{ children: React.ReactNode; t: number; a: number; b: number }> = ({ children, t, a, b }) => <Z t={t} a={a} b={b} z0={1.0} z1={1.05} fx={360} fy={760}><IM n="m_day.jpg" /><Svg>{children}</Svg></Z>;

/* ---- S13 35.65-38.20 "Ever try bending a thick wooden broomstick until it snaps": bends, snaps at 37.72 ---- */
export const S13 = ({ t }: { t: number }) => {
  const b = k(t, 36.3, 37.7, Easing.in(Easing.quad)) * (t < 37.72 ? 1 : 0), a = Math.max(0, t - 37.72), A: [number, number] = [360 - 470 * (1 - 0.23 * b) / 2, 740], B: [number, number] = [360 + 470 * (1 - 0.23 * b) / 2, 740];
  const wL: [number, number] = t < 37.72 ? [A[0] - 6, A[1] + 4] : [A[0] - 6 + a * 40, A[1] + 4 + a * 120], wR: [number, number] = t < 37.72 ? [B[0] + 6, B[1] + 4] : [B[0] + 6 - a * 40, B[1] + 4 + a * 120];
  const stick = (s: 1 | -1) => { const o = a * 60, rot = s * Math.min(1, a * 4) * 34, x0 = s < 0 ? A[0] : B[0], x1 = 360 + s * 8; return <g transform={`translate(${s * o * 0.5} ${a * a * 260}) rotate(${rot} ${x0} 740)`}><path d={`M${x0},740 L${x1},740`} stroke={INK} strokeWidth={58} strokeLinecap="butt" /><path d={`M${x0},740 L${x1},740`} stroke="#c99a5b" strokeWidth={46} strokeLinecap="butt" /><path d={`M${x1},715 l${-s * 16},10 l${s * 10},12 l${-s * 14},10 l${s * 12},12 l${-s * 8},10 L${x1},765 Z`} fill="#e8c88a" stroke={INK} strokeWidth={5} strokeLinejoin="round" /></g>; };
  return <Tabletop t={t} a={35.65} b={38.2}>
    {t < 37.72 ? <BendBar b={b} n={1} w={46} col="#c99a5b" hi="#c99a5b" /> : <>{stick(-1)}{stick(1)}{Array.from({ length: 9 }, (_, i) => <path key={i} d={`M360,${740 + (rnd(i) - 0.5) * 30} l${(rnd(i + 3) - 0.5) * 220 * a * 3},${-(rnd(i + 5)) * 160 * a * 3 + a * a * 700}`} stroke="#e8c88a" strokeWidth={6} strokeLinecap="round" opacity={Math.max(0, 1 - a * 1.7)} />)}</>}
    <MacroArm elbow={[-40, 1500]} wrist={wL} grip="fist" u={14} side="l" /><MacroArm elbow={[760, 1500]} wrist={wR} grip="fist" u={14} side="r" />
    {a > 0 && a < 0.35 ? <g opacity={1 - a / 0.35}><path d="M360,690 l-40,-50 M360,690 l40,-50 M360,690 l0,-70" stroke="#ffd23a" strokeWidth={9} strokeLinecap="round" /></g> : null}
  </Tabletop>;
};

/* ---- S14 38.20-40.70 "versus bundling thin reeds together so they flex": the reed bundle bends far and springs back ---- */
export const S14 = ({ t }: { t: number }) => {
  const bend = k(t, 38.8, 39.9, Easing.inOut(Easing.cubic)) * (1 - k(t, 40.15, 40.55, Easing.out(Easing.back(2.4)))), wob = Math.sin(t * 22) * 0.04 * k(t, 40.15, 40.7) * (1 - k(t, 40.5, 40.7));
  const b = bend * 1.15 + wob, ch = 470 * (1 - 0.23 * b), A = 360 - ch / 2, B = 360 + ch / 2;
  return <Tabletop t={t} a={38.2} b={40.7}>
    <BendBar b={b} n={9} w={58} col="#9bb04a" hi="#c7d068" y={740} />
    <path d={`M${A - 4},${724} l0,34 M${B + 4},${724} l0,34`} stroke="#c02a2a" strokeWidth={10} strokeLinecap="round" />
    <MacroArm elbow={[-40, 1500]} wrist={[A - 6, 744]} grip="fist" u={14} side="l" /><MacroArm elbow={[760, 1500]} wrist={[B + 6, 744]} grip="fist" u={14} side="r" />
    {t > 39.2 && t < 39.9 ? <g opacity={Math.sin(((t - 39.2) / 0.7) * Math.PI)}><path d="M360,520 q-30,-26 0,-52 M300,540 q-24,-20 -4,-44 M420,540 q24,-20 4,-44" stroke="#fff" strokeWidth={7} fill="none" strokeLinecap="round" /></g> : null}
  </Tabletop>;
};
void Fade; void Glints;
