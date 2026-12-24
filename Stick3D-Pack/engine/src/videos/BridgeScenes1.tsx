// Scenes 1-8 of the suspension-bridge Short (voice times from 02-videos/suspension-bridge/words.json).
import React from "react";
import { Easing, AbsoluteFill } from "remotion";
import { Wide } from "./BridgeWide";
import { Spark } from "./Sucralose";
import { INK, Pose, Stick2D, walk, LEG22, shoulderAt, armGeom, ArmOver, Hand } from "../style/flat2d";
import { QUAY_Z } from "./BridgeCams";
import { HERO, RIVAL, DOCK, CREW } from "./BridgeCast";
import { CAM, pp, who, Who, SKIN, lin, talk, blink, IM, Z, Svg, Fade, arm, person, k, L } from "./BridgeKit";
import { Cables, DeckSegs, HS, RS, cableZ, Glints, Spool, Rope, Gauge, MacroArm, crackPath } from "./BridgeParts";
import { Streaks, rnd } from "./SkyParts";

const sh = (t: number, f: number, a = 1) => Math.sin(t * f) * a;

/* ---- S1a 0.00-2.06 "He refused to cast a single solid steel cable" : hero on the dock shakes his head, thought bubble: solid cable, red X ---- */
export const S1a = ({ t }: { t: number }) => {
  const p = who("k1", 0.5, -1.5, QUAY_Z, 1.7), u = p.h / 100, no = Math.sin(t * 9) * 4 * k(t, 0.1, 0.3) * (1 - k(t, 1.6, 2.0));
  const pose: Pose = { la: arm(p, "l", p.x + 12 * u, p.y - 52 * u), ra: arm(p, "r", p.x - 12 * u, p.y - 54 * u, 0, "down"), lh: "fist", rh: "fist", mood: "angry", look: [Math.sin(t * 9) * 0.8, 0], lean: no * 0.5, blink: blink(t) };
  const on = k(t, 0.5, 0.8), sc = Easing.out(Easing.back(2))(Math.min(1, on)), x = k(t, 1.75, 1.95, Easing.out(Easing.back(3))), bx = p.x + 215, by = p.y - p.h * 1.28;
  return <Z t={t} a={0} b={2.06} z0={1.0} z1={1.07} fx={p.x} fy={p.y - p.h * 0.6}>
    <IM n="k1_day.jpg" /><Svg>
      {person(p, HERO, pose)}
      {on > 0 ? <g transform={`translate(${bx} ${by}) scale(${sc})`}>
        <circle cx={-96} cy={134} r={9} fill="#fff" stroke={INK} strokeWidth={4} /><circle cx={-70} cy={100} r={14} fill="#fff" stroke={INK} strokeWidth={4} />
        <ellipse cx={0} cy={0} rx={150} ry={92} fill="#fff" stroke={INK} strokeWidth={6} />
        <g transform="rotate(-14)"><rect x={-112} y={-26} width={224} height={52} rx={26} fill="#6a7280" stroke={INK} strokeWidth={6} /><rect x={-100} y={-17} width={200} height={14} rx={7} fill="#b9c0cb" opacity={0.85} />
          {[-80, -40, 0, 40, 80].map((o) => <line key={o} x1={o} y1={-22} x2={o} y2={22} stroke="#4a515c" strokeWidth={3} opacity={0.5} />)}</g>
        {x > 0 ? <g transform={`scale(${x})`}><path d="M-86,-64 L86,64 M86,-64 L-86,64" stroke="#d81c2c" strokeWidth={22} strokeLinecap="round" /><path d="M-86,-64 L86,64 M86,-64 L-86,64" stroke="#ff6a6a" strokeWidth={8} strokeLinecap="round" opacity={0.6} /></g> : null}
      </g> : null}
    </Svg>
  </Z>;
};

/* ---- S1b 2.06-5.72 "for the biggest suspension bridge on earth, and instead spun it out of ten thousand thin wires" ---- */
export const S1b = ({ t }: { t: number }) => {
  const cam = CAM.w1, n = Math.round(L(1, 34, k(t, 3.7, 5.6))), lines = Math.round(L(1, 11, k(t, 3.7, 5.6))), yw = L(48, 96, k(t, 3.6, 5.5, Easing.inOut(Easing.quad))), x = HS.x - 8.4;
  const wp = pp("w1", [x, yw, cableZ(HS, yw)]), r = Math.max(9, (cam.f * 0.9) / wp[2]), spin = t * 260;
  const wheel = t > 3.5 ? <g transform={`translate(${wp[0]} ${wp[1] + r * 0.2})`}>
    <circle r={r} fill="#d8dce2" stroke={INK} strokeWidth={4} />{[0, 60, 120].map((a) => <line key={a} x1={0} y1={-r} x2={0} y2={r} stroke="#4a515c" strokeWidth={3} transform={`rotate(${a + spin})`} />)}<circle r={r * 0.22} fill="#e8b020" stroke={INK} strokeWidth={3} />
    <path d={`M${-r * 0.6},${r * 0.7} q${-r * 0.3},${r * 1.0} ${-r * 0.2},${r * 1.7} M${r * 0.6},${r * 0.7} q${r * 0.3},${r * 1.0} ${r * 0.2},${r * 1.7}`} stroke="#5a6470" strokeWidth={2.6} fill="none" /></g> : null;
  return <Z t={t} a={2.06} b={5.72} z0={1.0} z1={1.22} fx={360} fy={470}>
    <IM n="w1_day_bg.jpg" />
    <Svg><DeckSegs cam={cam} sp={HS} a={HS.y1 + 5} b={430} /><Cables cam={cam} sp={HS} ya={HS.y1} yb={430} kind="wire" diam={1.4} lines={lines} hangers={[HS.y1 + 8, 428]} /></Svg>
    <IM n="w1_day_twH.png" />
    <Svg><DeckSegs cam={cam} sp={HS} a={-40} b={HS.y1 - 5} /><Cables cam={cam} sp={HS} ya={-40} yb={HS.y1} kind="wire" diam={1.4} lines={lines} hangers={[-30, 95]} />{wheel}
      <Glints t={t} y0={760} y1={1180} /></Svg>
  </Z>;
};

/* ---- S2 5.72-7.95 "Everyone on the dock called him a madman." crowd taps temples, hero stands calm ---- */
export const S2 = ({ t }: { t: number }) => {
  const spots: [number, number, number, number][] = [[-1.25, -1.9, 1.75, 0], [-0.55, -0.2, 1.62, 1], [1.45, -1.7, 1.68, 2], [1.95, -0.4, 1.6, 3], [-2.1, -0.5, 1.7, 4]];
  const hero = who("k1", 0.4, -1.3, QUAY_Z, 1.7), lau = k(t, 7.2, 7.4);
  const draw = spots.map(([x, y, hm, i]) => {
    const p = who("k1", x, y, QUAY_Z, hm), u = p.h / 100, ph = t * 2.2 + i, b = lau * Math.abs(Math.sin(t * 11 + i * 1.7)) * 1.1, tap = k(t, 6.15 + i * 0.12, 6.4 + i * 0.12) * (1 - k(t, 7.0, 7.2));
    const head: [number, number] = [p.x + (i % 2 ? 10 : -10) * u, p.y - 88 * u];
    const circ: [number, number] = [head[0] + Math.cos(ph * 5) * 5 * u, head[1] + Math.sin(ph * 5) * 5 * u];
    const side = i % 2 ? "r" : "l", other = i % 2 ? "l" : "r";
    const pose: Pose = { [side === "l" ? "la" : "ra"]: tap > 0.2 ? arm(p, side as "l" | "r", circ[0], circ[1], b, "up") : arm(p, side as "l" | "r", p.x + (side === "l" ? -16 : 16) * u, p.y - 46 * u, b),
      [other === "l" ? "la" : "ra"]: arm(p, other as "l" | "r", p.x + (other === "l" ? -15 : 15) * u, p.y - 48 * u - lau * 6 * u * Math.abs(Math.sin(t * 11)), b),
      [side === "l" ? "lh" : "rh"]: tap > 0.2 ? "point" : "relaxed", mood: lau > 0.2 ? "laugh" : "smirk", look: [i % 2 ? -0.7 : 0.7, 0], bob: b, lean: lau * Math.sin(t * 9 + i) * 3, blink: blink(t, i * 9) };
    return person(p, DOCK[i], pose, i);
  });
  const u = hero.h / 100, hp: Pose = { la: arm(hero, "l", hero.x - 14 * u, hero.y - 46 * u), ra: arm(hero, "r", hero.x + 14 * u, hero.y - 46 * u), lh: "relaxed", rh: "relaxed", mood: t > 7.3 ? "worry" : "flat", look: [0, 0.1], blink: blink(t, 5) };
  const order = spots.map((s, i) => ({ y: s[1], el: draw[i] })).concat([{ y: -1.3, el: person(hero, HERO, hp, "h") }]).sort((a, b) => b.y - a.y);
  return <Z t={t} a={5.72} b={7.95} z0={1.0} z1={1.08} fx={360} fy={800}><IM n="k1_day.jpg" /><Svg>{order.map((o) => o.el)}</Svg></Z>;
};

/* ================= macro hands on the bench (still "m_day.jpg", top-down) ================= */
const BarDraw: React.FC<{ y: number; len?: number; th?: number; shine?: number; x?: number }> = ({ y, len = 580, th = 124, shine = 0, x = 360 }) => <g>
  <defs><linearGradient id="barg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#e6eaf0" /><stop offset="0.28" stopColor="#aab2be" /><stop offset="0.62" stopColor="#5a626e" /><stop offset="1" stopColor="#262b33" /></linearGradient>
    <clipPath id="barclip"><rect x={x - len / 2} y={y - th / 2} width={len} height={th} rx={th / 2} /></clipPath></defs>
  <rect x={x - len / 2 + 6} y={y - th / 2 + 18} width={len} height={th} rx={th / 2} fill="rgba(0,0,0,.28)" />
  <rect x={x - len / 2} y={y - th / 2} width={len} height={th} rx={th / 2} fill="url(#barg)" stroke={INK} strokeWidth={9} />
  <g clipPath="url(#barclip)"><rect x={x - len / 2 + 30} y={y - th / 2 + 14} width={len - 60} height={14} rx={7} fill="#fff" opacity={0.55} />
    {[0.18, 0.4, 0.66, 0.83].map((o, i) => <ellipse key={i} cx={x - len / 2 + len * o} cy={y + 22 + (i % 2) * 8} rx={26} ry={9} fill="#7a4a2a" opacity={0.28} />)}
    {shine > 0 ? <path d={`M${x - len / 2 + len * shine - 70},${y - th} l60,0 l-40,${th * 2} l-60,0 z`} fill="#fff" opacity={0.65 * Math.sin(Math.min(1, shine) * Math.PI)} /> : null}</g>
</g>;
// S3 7.95-9.95 "A solid iron bar looks unbreakable." fist knocks on the bar: clang x3
export const S3 = ({ t }: { t: number }) => {
  const hits = [8.62, 9.02, 9.38], pr = Math.max(0, ...hits.map((h) => { const d = t - h; return d >= -0.15 && d < 0 ? 1 - Math.abs(d) / 0.15 : d >= 0 && d < 0.35 ? 1 - d / 0.35 : 0; }));
  const wrist: [number, number] = [470, L(1150, 900, k(t, 8.0, 8.4)) - 140 * pr], elbow: [number, number] = [650, 1500];
  const ring = hits.map((h, i) => ({ a: t - h, i })).filter((r) => r.a > 0 && r.a < 0.5);
  return <Z t={t} a={7.95} b={9.95} z0={1.0} z1={1.06} fx={360} fy={640}><IM n="m_day.jpg" /><Svg>
    <BarDraw y={600} shine={k(t, 9.15, 9.9, lin)} />
    {ring.map((r) => <g key={r.i} opacity={1 - r.a * 2}><ellipse cx={470} cy={664} rx={30 + r.a * 330} ry={10 + r.a * 90} fill="none" stroke="#fff" strokeWidth={6} /><path d="M426,664 l-26,-30 M514,664 l26,-30 M470,634 l0,-50" stroke="#ffd23a" strokeWidth={8} strokeLinecap="round" /></g>)}
    <MacroArm elbow={elbow} wrist={wrist} grip="fist" />
  </Svg></Z>;
};

// S4 9.95-11.9 "Thin wire snaps in your bare hands." pull, SNAP (10.55), open palms
export const S4 = ({ t }: { t: number }) => {
  const pull = k(t, 10.0, 10.5, Easing.in(Easing.quad)), snap = k(t, 10.55, 10.75, Easing.out(Easing.cubic)), open = k(t, 11.0, 11.35);
  const lw: [number, number] = [L(L(220, 190, pull), 270, snap) + open * 10, L(800, 870, snap) - open * 20], rw: [number, number] = [L(L(500, 530, pull), 450, snap) - open * 10, L(800, 870, snap) - open * 20];
  const trem = pull * (1 - snap) * Math.sin(t * 70) * 2.4, lt: [number, number] = [lw[0] + 8, lw[1] - 80], rt: [number, number] = [rw[0] - 8, rw[1] - 80];
  const piece = (a: [number, number], dir: 1 | -1) => { const dr = L(60, 120, snap), d = `M${a[0]},${a[1]} q${dir * dr * 0.6},${-70 * (1 - open * 0.6)} ${dir * dr},${L(0, 50, open)}`; return <g><path d={d} stroke={INK} strokeWidth={9} strokeLinecap="round" fill="none" /><path d={d} stroke="#dfe4ea" strokeWidth={4.5} strokeLinecap="round" fill="none" /></g>; };
  return <Z t={t} a={9.95} b={11.9} z0={1.04} z1={1.0} fx={360} fy={700}><IM n="m_day.jpg" /><Svg>
    {snap < 0.01 ? <g><path d={`M${lt[0]},${lt[1]} L${rt[0]},${rt[1] + trem}`} stroke={INK} strokeWidth={9} strokeLinecap="round" /><path d={`M${lt[0]},${lt[1]} L${rt[0]},${rt[1] + trem}`} stroke="#dfe4ea" strokeWidth={4.5} strokeLinecap="round" /></g> : <g>{piece(lt, 1)}{piece(rt, -1)}</g>}
    {t > 10.55 && t < 10.9 ? <g opacity={1 - (t - 10.55) * 3}><path d={`M${(lt[0] + rt[0]) / 2 - 70},${lt[1]} l140,0 m-100,-50 l60,100 m0,-100 l-60,100`} stroke="#ffd23a" strokeWidth={9} strokeLinecap="round" /><circle cx={(lt[0] + rt[0]) / 2} cy={lt[1]} r={26 + (t - 10.55) * 160} fill="none" stroke="#fff" strokeWidth={6} /></g> : null}
    <MacroArm elbow={[-150, 1560]} wrist={lw} grip={open > 0.5 ? "open" : "fist"} side="l" /><MacroArm elbow={[870, 1560]} wrist={rw} grip={open > 0.5 ? "open" : "fist"} side="r" />
  </Svg></Z>;
};

/* ---- S5 11.9-15.15 "Keep your birdcage," the rival chief engineer sneered from the tugboat. ---- */
const Birdcage: React.FC<{ s?: number }> = ({ s = 1 }) => <g transform={`scale(${s})`}>
  <path d="M-46,40 Q-58,-30 0,-60 Q58,-30 46,40 Z" fill="rgba(255,255,255,.4)" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
  {[-30, -15, 0, 15, 30].map((o) => <path key={o} d={`M${o * 1.45},40 Q${o * 1.7},-20 0,-60`} fill="none" stroke={INK} strokeWidth={3.2} />)}
  <ellipse cx={0} cy={44} rx={52} ry={9} fill="#b98a3a" stroke={INK} strokeWidth={5} /><circle cx={0} cy={-66} r={9} fill="none" stroke={INK} strokeWidth={5} />
  <g transform="translate(0 16)"><ellipse rx={15} ry={11} fill="#ffd23a" stroke={INK} strokeWidth={3.4} /><circle cx={9} cy={-8} r={7} fill="#ffd23a" stroke={INK} strokeWidth={3.4} /><path d="M14,-8 l9,3 l-9,3 z" fill="#f08a2a" stroke={INK} strokeWidth={2} /><circle cx={11} cy={-9} r={1.6} fill={INK} /></g></g>;
export const S5 = ({ t }: { t: number }) => {
  const p = who("k2", 5.4, 4.45, 4.95, 1.95), u = p.h / 100, say = talk(t, 12.0, 13.2, 6), pt2 = k(t, 12.4, 12.8) * (1 - k(t, 13.8, 14.1)), b = Math.abs(Math.sin(t * 5)) * 0.4 * (1 - pt2);
  const sr = shoulderAt(p, "r"), tgt: [number, number] = [p.x - 120 * u, p.y - 10 * u];
  const pose: Pose = { ra: pt2 > 0.05 ? arm(p, "r", L(sr[0] + 10 * u, tgt[0], pt2), L(sr[1] + 30 * u, tgt[1], pt2)) : arm(p, "r", p.x + 18 * u, p.y - 56 * u), la: arm(p, "l", p.x - 16 * u, p.y - 52 * u), rh: pt2 > 0.3 ? "point" : "fist", lh: "fist", mood: t > 14.0 ? "smirk" : say ? "laugh" : "smirk", look: [-0.9, 0.5], bob: b, lean: -2 + Math.sin(t * 3) * 1.2, blink: blink(t, 4) };
  const on = k(t, 12.35, 12.6), bx = p.x + 215, by = p.y - p.h * 0.72;
  return <Z t={t} a={11.9} b={15.15} z0={1.0} z1={1.12} fx={p.x} fy={p.y - p.h * 0.5}><IM n="k2_day.jpg" /><Svg>{person(p, RIVAL, pose)}</Svg><IM n="k2_day_fg.png" />
    <Svg>{on > 0 ? <g transform={`translate(${bx} ${by}) scale(${Easing.out(Easing.back(2))(Math.min(1, on))})`}><path d="M-120,40 L-190,150 L-60,90 Z" fill="#fff" stroke={INK} strokeWidth={6} strokeLinejoin="round" /><ellipse rx={150} ry={118} fill="#fff" stroke={INK} strokeWidth={6} /><g transform="translate(0 8)"><Birdcage s={1.25} /></g>
      {t > 13.2 ? <g transform="translate(0 0)" opacity={k(t, 13.2, 13.4)}><circle r={0} /></g> : null}</g> : null}</Svg>
  </Z>;
};

/* ---- S6a 15.15-17.30 "My crew is pouring one-piece forged links." rival proud, crew pours a ladle of molten iron into the mold ---- */
export const S6a = ({ t }: { t: number }) => {
  const P = (x: number, y: number, hm: number) => who("b1", x, y, 1.5, hm);
  const rv = P(-30.2, -3.9, 1.95), cr1 = P(-28.3, -3.6, 1.72), cr2 = P(-26.9, -2.6, 1.66), u = rv.h / 100, u1 = cr1.h / 100;
  const pour = k(t, 15.7, 16.2) * (1 - k(t, 17.0, 17.25)), tilt = pour * 52;
  const mouth: [number, number] = [cr1.x + 84 * u1, cr1.y - 60 * u1 - pour * 10 * u1], mold = pp("b1", [-27.6, -4.2, 2.05]);
  const rp: Pose = { la: arm(rv, "l", rv.x - 20 * u, rv.y - 50 * u), ra: arm(rv, "r", rv.x + 22 * u, rv.y - 52 * u), lh: "fist", rh: "fist", mood: talk(t, 15.3, 17.1, 6) ? "grin" : "smirk", look: [0.8, 0], bob: 0.3 * Math.abs(Math.sin(t * 4)), blink: blink(t, 3) };
  const cp: Pose = { la: arm(cr1, "l", cr1.x + 44 * u1, cr1.y - 56 * u1), ra: arm(cr1, "r", mouth[0] - 16 * u1, mouth[1] + 6 * u1), lh: "fist", rh: "fist", mood: "grin", look: [0.9, 0.3], lean: 4 + pour * 6, blink: blink(t, 9) };
  const u2 = cr2.h / 100, c2: Pose = { la: arm(cr2, "l", cr2.x - 10 * u2, cr2.y - 40 * u2), ra: arm(cr2, "r", cr2.x + 40 * u2, cr2.y - 60 * u2 - Math.abs(Math.sin(t * 6)) * 4 * u2), lh: "fist", rh: "fist", mood: "flat", look: [0.5, 0.2], blink: blink(t, 14) };
  const sparks = Array.from({ length: 16 }, (_, i) => { const a = (t - 15.9 - rnd(i) * 1.0) % 0.7; if (a < 0 || pour < 0.5) return null; return <circle key={i} cx={mold[0] + (rnd(i + 3) - 0.5) * 120 + a * (rnd(i + 9) - 0.5) * 220} cy={mold[1] - a * 260 + a * a * 420} r={3.2} fill={i % 2 ? "#ffd23a" : "#ff7a22"} opacity={1 - a / 0.7} />; });
  return <Z t={t} a={15.15} b={17.3} z0={1.0} z1={1.1} fx={360} fy={800}><IM n="b1_day.jpg" /><Svg>
    {person(rv, RIVAL, rp)}{person(cr2, CREW[1], c2)}{person(cr1, CREW[0], cp)}
    {/* ladle on a pole */}
    <g transform={`translate(${mouth[0]} ${mouth[1]}) rotate(${tilt})`}><path d={`M${-130 * u1},${40 * u1} L0,0`} stroke={INK} strokeWidth={9 * u1 + 4} strokeLinecap="round" /><path d={`M${-130 * u1},${40 * u1} L0,0`} stroke="#6a4a2a" strokeWidth={9 * u1} strokeLinecap="round" />
      <path d={`M-18,-6 Q-4,34 26,22 L30,-6 Z`} transform={`scale(${u1 * 1.6})`} fill="#2e3036" stroke={INK} strokeWidth={4} strokeLinejoin="round" /><ellipse cx={4 * u1 * 1.6} cy={-6 * u1 * 1.6} rx={22 * u1 * 1.6} ry={5 * u1 * 1.6} fill="#ff9a2a" stroke={INK} strokeWidth={3} /></g>
    {pour > 0.4 ? <path d={`M${mouth[0] + 26 * u1 * 1.6 * Math.cos(tilt / 57)},${mouth[1] + 10} Q${mouth[0] + 40},${(mouth[1] + mold[1]) / 2} ${mold[0]},${mold[1] - 6}`} stroke="#ff8a22" strokeWidth={12 * pour} strokeLinecap="round" fill="none" /> : null}
    {sparks}
  </Svg></Z>;
};

/* ---- S6b 17.30-19.62 "First span across the strait wins the contract." wide, both bridges; contract scroll with a red seal pops up at "contract" ---- */
const Scroll: React.FC<{ on: number; t: number }> = ({ on, t }) => on <= 0 ? null : <g transform={`translate(360 430) rotate(${-6 + Math.sin(t * 5) * 2}) scale(${Easing.out(Easing.back(2.2))(Math.min(1, on)) * 1.7})`}>
  <rect x={-90} y={-46} width={180} height={92} rx={5} fill="#f4ecd4" stroke={INK} strokeWidth={5} /><ellipse cx={-90} cy={0} rx={14} ry={48} fill="#e0d4b0" stroke={INK} strokeWidth={5} /><ellipse cx={90} cy={0} rx={14} ry={48} fill="#e0d4b0" stroke={INK} strokeWidth={5} />
  {[-24, -6, 12, 28].map((o, i) => <line key={o} x1={-64} y1={o} x2={i === 3 ? 20 : 64} y2={o} stroke="#9a8a62" strokeWidth={4} strokeLinecap="round" />)}
  <rect x={-6} y={-48} width={18} height={96} fill="#c02030" stroke={INK} strokeWidth={3} /><circle cx={56} cy={26} r={20} fill="#c02030" stroke={INK} strokeWidth={4} /><path d="M56,14 l4,9 l10,1 l-8,6 l2,10 l-8,-5 l-8,5 l2,-10 l-8,-6 l10,-1 z" fill="#f2c64a" stroke={INK} strokeWidth={1.6} /></g>;
export const S6b = ({ t }: { t: number }) => <Z t={t} a={17.3} b={19.62} z0={1.0} z1={1.06} fx={360} fy={560}><Wide cam="w2" tod="day" t={t} showR /><Svg><Glints t={t} y0={760} y1={1220} /><Scroll on={k(t, 18.85, 19.1)} t={t} /><Spark x={360} y={430} t={t} t0={19.0} n={10} r={150} /></Svg></Z>;

/* ---- S7 19.62-21.7 "By noon, winter gales hit the channel." time-lapse: day dissolves into the grey gale, wind streaks build ---- */
export const S7 = ({ t }: { t: number }) => {
  const g = k(t, 19.9, 20.9), w = k(t, 20.2, 21.2);
  return <Z t={t} a={19.62} b={21.7} z0={1.06} z1={1.1} fx={360} fy={560}>
    <Wide cam="w2" tod="day" t={t} showR /><Fade o={g}><Wide cam="w2" tod="gale" t={t} showR /></Fade>
    <Svg><Streaks t={t} n={30} a={w * 0.8} w={3 + w * 3} sp={700 + w * 1800} y0={80} y1={1000} len={120 + w * 220} seed={5} /></Svg>
  </Z>;
};

/* ---- S8 21.7-24.7 "At forty knots, the rival's barge strains against the current." barge rocks, ropes go taut, gauge 40, crew brace ---- */
export const S8 = ({ t }: { t: number }) => {
  const g = k(t, 21.95, 22.7), strain = k(t, 22.2, 23.6), rock = Math.sin(t * 5.2) * (0.5 + strain * 1.4), cr = (i: number) => [[-29.9, -3.6, 1.95], [-28.1, -3.2, 1.7], [-26.7, -2.5, 1.66]][i];
  const mk = (i: number, o: any) => { const [x, y, hm] = cr(i), p = who("b1", x, y, 1.5, hm), u = p.h / 100, lean = 7 + strain * 6 + Math.sin(t * 7 + i) * 1.4;
    const pose: Pose = { la: arm(p, "l", p.x - 30 * u, p.y - 62 * u), ra: arm(p, "r", p.x + 26 * u, p.y - 52 * u), lh: "fist", rh: "fist", mood: "scared", look: [-0.8, 0], lean: -lean, bob: Math.abs(Math.sin(t * 9 + i)) * 0.6, sweat: strain > 0.5, blink: blink(t, i * 7) };
    return person(p, o, pose, i); };
  const a1 = pp("b1", [-31.5, -5.6, 2.4]), a2 = pp("b1", [-27.5, -5.6, 2.4]);
  return <Z t={t} a={21.7} b={24.7} z0={1.0} z1={1.1} fx={360} fy={760}><AbsoluteFill style={{ transform: `rotate(${rock * 0.45}deg)`, transformOrigin: "360px 900px" }}><IM n="b1_gale.jpg" />
    <Svg><Rope a={[a1[0], a1[1]]} b={[a1[0] - 160, 1320]} slack={0.25 * (1 - strain)} t={t} tremble={strain} w={14} /><Rope a={[a2[0], a2[1]]} b={[a2[0] + 150, 1320]} slack={0.25 * (1 - strain)} t={t} tremble={strain} w={14} />
      {mk(0, RIVAL)}{mk(1, CREW[1])}{mk(2, CREW[0])}
      <Gauge x={112} y={760} s={0.7} v={L(0, 40, g) + Math.sin(t * 25) * 1.2 * g} shake={g} t={t} />
      <Streaks t={t} n={26} a={0.8} w={4} sp={1800} y0={100} y1={1000} len={260} seed={9} /></Svg></AbsoluteFill></Z>;
};
