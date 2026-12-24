// Suspension-bridge Short, scenes 15-23: chalkboard explanation, night fishing for scrap iron, dawn deck, the tug finale.
import React from "react";
import { Easing, AbsoluteFill } from "remotion";
import { INK, Pose, proj } from "../style/flat2d";
import { Wide } from "./BridgeWide";
import { HERO, RIVAL, CREW } from "./BridgeCast";
import { CAM, pp, who, talk, blink, IM, Z, Svg, arm, person, k, L, Fx } from "./BridgeKit";
import { Spool, Rope, Chalk, ChalkDefs, ChalkText, ChalkHand, crackPath } from "./BridgeParts";
import { DECK_Z } from "./BridgeCams";
import { rnd } from "./SkyParts";
import { Caustics } from "../style/filmfx";

/* ---------- chalkboard (board interior x 30-690, y 215-1060) ---------- */
type Wp = [number, number, number]; // time, x, y
const cursor = (t: number, w: Wp[]): [number, number] | null => { if (t < w[0][0] || t > w[w.length - 1][0]) return null; for (let i = 0; i < w.length - 1; i++) if (t <= w[i + 1][0]) { const s = (t - w[i][0]) / (w[i + 1][0] - w[i][0] || 1); return [L(w[i][1], w[i + 1][1], s), L(w[i][2], w[i + 1][2], s)]; } return null; };
const Board: React.FC<{ t: number; a: number; b: number; hand: Wp[]; children: React.ReactNode }> = ({ t, a, b, hand, children }) => {
  const c = cursor(t, hand), on = k(t, hand[0][0], hand[0][0] + 0.3) * (1 - k(t, hand[hand.length - 1][0] - 0.25, hand[hand.length - 1][0]));
  return <Z t={t} a={a} b={b} z0={1.0} z1={1.05} fx={360} fy={640}><IM n="cb_day.jpg" /><Svg><ChalkDefs />{children}{c ? <ChalkHand x={c[0]} y={c[1]} on={on} /> : null}</Svg></Z>;
};
const OR = "#ffcf5a", RED = "#ff7b7b", GRN = "#9be37a";
const BAR = "M150,520 H570 V640 H150 Z";
const Arrows: React.FC<{ p: number; y?: number; col?: string }> = ({ p, y = 580, col = "#f4f1e6" }) => <g><Chalk d={`M150,${y} H66 M92,${y - 20} L66,${y} L92,${y + 20}`} len={150} p={p} col={col} w={9} /><Chalk d={`M570,${y} H654 M628,${y - 20} L654,${y} L628,${y + 20}`} len={150} p={p} col={col} w={9} /></g>;

/* ---- S15 40.70-44.45 "A thick solid bar concentrates every ounce of tension at its weakest hidden defect." ---- */
const lines15 = ["M165,528 Q260,545 350,576", "M165,632 Q260,615 350,584", "M280,522 Q320,550 354,574", "M280,638 Q320,610 354,586", "M450,522 Q410,550 366,574", "M450,638 Q410,610 366,586", "M555,528 Q460,545 370,576", "M555,632 Q460,615 370,584"];
export const S15 = ({ t }: { t: number }) => <Board t={t} a={40.7} b={44.45} hand={[[40.8, 150, 520], [41.0, 570, 520], [41.3, 570, 640], [41.6, 150, 640], [41.9, 90, 580], [42.3, 90, 580], [42.9, 354, 576], [43.2, 380, 620], [43.3, 360, 580], [43.9, 372, 470]]}>
  <Chalk d={BAR} len={1080} p={k(t, 40.8, 41.6)} w={8} fill="#c9d0d8" />
  <Arrows p={k(t, 41.7, 42.4)} />
  {lines15.map((d, i) => <Chalk key={i} d={d} len={230} p={k(t, 42.0 + i * 0.1, 42.9 + i * 0.05)} col={OR} w={6} />)}
  <Chalk d="M360,566 a14,14 0 1,0 0.1,0" len={90} p={k(t, 43.3, 43.8)} col={RED} w={8} fill={RED} />
  <ChalkText x={372} y={470} text="?" p={k(t, 43.5, 43.9)} size={92} col={RED} />
</Board>;

/* ---- S16 44.45-46.20 "One crack ruins the whole beam." ---- */
export const S16 = ({ t }: { t: number }) => {
  const c = k(t, 44.6, 45.4), sp = k(t, 45.45, 45.9, Easing.out(Easing.cubic)), a = Math.max(0, t - 45.45);
  const half = (s: 1 | -1) => { const x0 = s < 0 ? 150 : 570, x1 = 360, j = (y: number, d: number) => `L${x1 + s * -d},${y}`; return <g transform={`translate(${s * sp * 46} ${a * a * 90}) rotate(${s * sp * 7} ${x0} 580)`}><Chalk d={`M${x0},520 H${x1 - s * 0} ${j(545, -10)} ${j(572, 10)} ${j(598, -8)} ${j(620, 8)} L${x1},640 H${x0} Z`} len={760} p={1} w={8} fill="#c9d0d8" /></g>; };
  return <Board t={t} a={44.45} b={46.2} hand={[[44.5, 360, 580], [45.0, 352, 520], [45.4, 360, 640], [45.8, 360, 640]]}>
    {t < 45.45 ? <><Chalk d={BAR} len={1080} p={1} w={8} fill="#c9d0d8" /><Arrows p={1} /><Chalk d="M360,566 a14,14 0 1,0 0.1,0" len={90} p={1} col={RED} w={8} fill={RED} />
      <Chalk d={crackPath([360, 580], [352, 520], 6, 8, 2)} len={80} p={c} col="#222" w={9} /><Chalk d={crackPath([360, 580], [362, 640], 6, 8, 9)} len={80} p={c} col="#222" w={9} /></> : <>{half(-1)}{half(1)}
      <Chalk d="M90,580 H30" len={60} p={1 - sp} w={8} /></>}
    <ChalkText x={360} y={800} text="CRACK!" p={k(t, 45.05, 45.5)} size={110} col={RED} />
  </Board>;
};

/* ---- S17 46.20-49.85 "Spun parallel wires spread the load across thousands of independent strands." ---- */
export const S17 = ({ t }: { t: number }) => {
  const rowsA = Array.from({ length: 11 }, (_, i) => 470 + i * 20), rowsB = Array.from({ length: 10 }, (_, i) => 480 + i * 20);
  return <Board t={t} a={46.2} b={49.85} hand={[[46.3, 130, 470], [46.9, 130, 670], [47.5, 150, 480], [48.2, 540, 490], [48.9, 560, 670], [49.2, 360, 760], [49.7, 450, 760]]}>
    {rowsA.map((y, i) => <Chalk key={y} d={`M130,${y} H590`} len={460} p={k(t, 46.35 + i * 0.05, 47.0 + i * 0.05)} w={6} />)}
    {rowsA.map((y, i) => <g key={`a${y}`}><Chalk d={`M130,${y} H88 M102,${y - 8} L88,${y} L102,${y + 8}`} len={60} p={k(t, 47.5 + i * 0.03, 47.9 + i * 0.03)} col={OR} w={5} /><Chalk d={`M590,${y} H632 M618,${y - 8} L632,${y} L618,${y + 8}`} len={60} p={k(t, 47.5 + i * 0.03, 47.9 + i * 0.03)} col={OR} w={5} /></g>)}
    {rowsB.map((y, i) => <Chalk key={`b${y}`} d={`M130,${y} H590`} len={460} p={k(t, 48.25 + i * 0.04, 48.8 + i * 0.04)} w={4} col="#d8e8ff" />)}
    {rowsA.map((y, i) => t > 49.15 ? <circle key={`g${i}`} cx={L(130, 590, ((t * 0.9 + i * 0.13) % 1))} cy={y} r={6} fill="#fff" opacity={0.9} /> : null)}
    <Chalk d="M130,452 Q360,418 590,452" len={480} p={k(t, 49.2, 49.7)} col={GRN} w={7} dash="14 14" />
  </Board>;
};

/* ---- S18 49.85-54.40 "Even if a dozen wires carry a flaw, the other 9,988 hold the line." cross-section of the cable ---- */
const DOTS = (() => { const o: [number, number][] = []; for (let r = -6; r <= 6; r++) for (let c = -7; c <= 7; c++) { const x = 360 + c * 26 + (r % 2 ? 13 : 0), y = 520 + r * 22; if (Math.hypot(x - 360, (y - 520) * 1.12) < 172) o.push([x, y]); } return o; })();
const BAD = new Set([6, 19, 31, 44, 52, 63, 77, 88, 97, 109, 118, 127].map((i) => i % DOTS.length));
export const S18 = ({ t }: { t: number }) => {
  const f = k(t, 49.9, 50.7), bad = k(t, 50.7, 51.8), good = k(t, 52.5, 53.7), n = Math.floor(DOTS.length * f);
  return <Board t={t} a={49.85} b={54.4} hand={[[49.9, 360, 330], [50.6, 520, 520], [51.0, 380, 580], [51.9, 150, 330], [52.6, 250, 800], [53.7, 520, 800], [54.0, 200, 830], [54.3, 520, 830]]}>
    <Chalk d="M360,324 a196,196 0 1,0 0.1,0" len={1230} p={k(t, 49.9, 50.5)} w={7} />
    {DOTS.map(([x, y], i) => i < n ? (BAD.has(i) ? <g key={i}><circle cx={x} cy={y} r={9} fill={RED} opacity={bad > 0 ? 1 : 0.9} stroke="none" /><g opacity={bad}><path d={`M${x - 9},${y - 9} l18,18 M${x + 9},${y - 9} l-18,18`} stroke="#fff" strokeWidth={4} strokeLinecap="round" /></g></g> :
      <circle key={i} cx={x} cy={y} r={9} fill={good > 0 ? `rgb(${Math.round(244)},${Math.round(241)},${Math.round(230 - 80 * good)})` : "#f4f1e6"} opacity={0.88} />) : null)}
    <ChalkText x={140} y={310} text="12" p={k(t, 51.2, 51.8)} size={96} col={RED} />
    <Chalk d="M195,300 Q250,310 290,345" len={120} p={k(t, 51.5, 51.95)} col={RED} w={6} />
    <ChalkText x={360} y={800} text="9,988" p={k(t, 52.5, 53.6)} size={112} col={GRN} />
    <Chalk d="M180,826 Q360,832 540,826" len={360} p={k(t, 53.95, 54.3)} col={GRN} w={9} />
  </Board>;
};

/* ---- S19 54.40-57.70 "thin steel can bend around the anchor shoes without turning brittle" ---- */
export const S19 = ({ t }: { t: number }) => <Board t={t} a={54.4} b={57.7} hand={[[54.5, 200, 560], [55.4, 430, 560], [55.7, 70, 440], [56.5, 440, 790], [56.9, 500, 640], [57.2, 540, 690], [57.6, 600, 640]]}>
  <Chalk d="M300,442 a118,118 0 1,0 0.1,0" len={740} p={k(t, 54.5, 55.4)} w={8} fill="#c9d0d8" />
  <Chalk d="M300,500 l-50,60 M300,470 l-90,110 M300,560 l-70,60" len={220} p={k(t, 55.0, 55.5)} w={4} col="#b8c0c8" />
  <ChalkText x={300} y={405} text="SHOE" p={k(t, 55.1, 55.6)} size={44} col="#e8efe9" />
  <Chalk d="M70,440 H300 A130,130 0 0 1 430,570 V800" len={760} p={k(t, 55.65, 56.5)} col="#d8e8ff" w={10} />
  <Chalk d="M470,670 l36,44 l74,-96" len={180} p={k(t, 56.8, 57.3)} col={GRN} w={14} />
  <g opacity={k(t, 57.29, 57.45)}><Chalk d="M520,380 H640 V440 H520 Z" len={360} p={1} w={7} fill="#c9d0d8" /><Chalk d={crackPath([580, 380], [584, 440], 5, 8, 3)} len={70} p={1} col="#222" w={6} /><Chalk d="M510,370 L650,450 M650,370 L510,450" len={330} p={k(t, 57.35, 57.6)} col={RED} w={10} /></g>
</Board>;

/* ---- S20 57.70-60.70 "The rival's crew spends the night fishing scrap iron out of the strait." ---- */
const Sack: React.FC<{ x: number; y: number; t: number; drip: number }> = ({ x, y, t, drip }) => <g transform={`translate(${x} ${y + Math.sin(t * 5) * 2})`}>
  <path d="M-96,0 Q-110,-90 -40,-120 Q0,-140 40,-120 Q110,-90 96,0 Q90,40 0,44 Q-90,40 -96,0 Z" fill="#2a2e34" stroke={INK} strokeWidth={6} />
  {[[-46, -52, 40, 18, -20], [30, -70, 46, 14, 30], [0, -20, 54, 20, 8], [-62, 0, 32, 16, 50], [58, -14, 30, 14, -35]].map(([cx, cy, w, h, r], i) => <rect key={i} x={cx - w / 2} y={cy - h / 2} width={w} height={h} rx={4} transform={`rotate(${r} ${cx} ${cy})`} fill={["#6a6f78", "#7a4a2a", "#58606a", "#8a5030", "#4a525c"][i]} stroke={INK} strokeWidth={3.5} />)}
  <circle cx={14} cy={-30} r={20} fill="none" stroke="#5a606a" strokeWidth={9} /><circle cx={14} cy={-30} r={7} fill="#2a2e34" /><path d="M-96,-40 Q0,-60 96,-40 M-80,-80 Q0,-100 80,-80" stroke="#0e1014" strokeWidth={3} fill="none" opacity={0.7} />
  {[-60, -10, 40, 80].map((o, i) => <circle key={i} cx={o} cy={50 + ((t * 120 + i * 40) % 90) * drip} r={4} fill="#9fd0e8" opacity={drip * 0.8} />)}</g>;
export const S20 = ({ t }: { t: number }) => {
  const P = (x: number, y: number, hm: number) => who("b1", x, y, 1.5, hm), rv = P(-29.6, -3.7, 1.95), c1 = P(-27.6, -3.2, 1.72), c2 = P(-26.2, -2.4, 1.66), pull = k(t, 58.9, 60.3), sx = L(860, 470, pull), sy = 960 - pull * 130, hb = Math.sin(t * 6) * 3 * (pull > 0 && pull < 1 ? 1 : 0);
  const u = rv.h / 100, u1 = c1.h / 100, u2 = c2.h / 100;
  const rp: Pose = { la: arm(rv, "l", rv.x - 12 * u, rv.y - 30 * u), ra: arm(rv, "r", rv.x + 12 * u, rv.y - 30 * u), lh: "relaxed", rh: "relaxed", mood: "sad", look: [0.1, 0.9], lean: 4, bob: 0.2, blink: blink(t, 3) };
  const hold = (p: typeof c1, uu: number, o: number): Pose => ({ la: arm(p, "l", sx - 90 - o * 14, p.y - 20 * uu + hb), ra: arm(p, "r", sx - 70 - o * 24, p.y - 34 * uu + hb), lh: "fist", rh: "fist", mood: "worry", look: [0.9, 0.3], lean: -9 - pull * 4, blink: blink(t, 7 + o) });
  return <Z t={t} a={57.7} b={60.7} z0={1.0} z1={1.05} fx={360} fy={760}><IM n="b1_night.jpg" />
    <Svg><rect width={720} height={1280} fill="#06122e" opacity={0.4} />
      {person(rv, RIVAL, rp)}
      <Rope a={[sx - 100, sy - 70]} b={[c1.x + 60 * u1, c1.y - 30 * u1]} slack={0.12} t={t} tremble={pull} w={9} /><Rope a={[sx - 100, sy - 70]} b={[c2.x + 60 * u2, c2.y - 34 * u2]} slack={0.12} t={t} tremble={pull} w={9} />
      {person(c1, CREW[0], hold(c1, u1, 0))}{person(c2, CREW[1], hold(c2, u2, 1))}
      <Sack x={sx} y={sy} t={t} drip={pull < 1 ? 1 : 0.2} />
    </Svg></Z>;
};

/* ---- S21 60.70-62.95 "The wire-spun deck locks into place at dawn." last section lowered into the gap, then sunrise ---- */
const GA = 112, GB = 150;
export const S21 = ({ t }: { t: number }) => {
  const c = CAM.w4, down = k(t, 60.95, 61.7, Easing.in(Easing.quad)), fall = () => ({ dz: 16 * (1 - down) }), a = Math.max(0, t - 61.7), sun = k(t, 61.9, 62.7);
  const p1 = proj(c, [28 - 6, GA, DECK_Z]), p2 = proj(c, [28 + 6, GA, DECK_Z]), p3 = proj(c, [28 - 6, GB, DECK_Z]), p4 = proj(c, [28 + 6, GB, DECK_Z]);
  return <Z t={t} a={60.7} b={62.95} z0={1.0} z1={1.06} fx={360} fy={560}>
    <Wide cam="w4" tod="dawn" t={t} hSection={{ a: GA, b: GB, fall }} reflect={false} />
    <Svg>
      <rect width={720} height={1280} fill="#0a1a3a" opacity={0.5 * (1 - sun)} />
      <radialGradient id="rise" cx="50%" cy="46%" r="60%"><stop offset="0" stopColor="#ffd9a0" stopOpacity={0.55 * sun} /><stop offset="1" stopColor="#ffb070" stopOpacity={0} /></radialGradient><rect width={720} height={1280} fill="url(#rise)" />
      {a > 0 && a < 0.6 ? <g opacity={1 - a / 0.6}>{[p1, p2, p3, p4].map((p, i) => <g key={i}><circle cx={p[0]} cy={p[1]} r={20 + a * 110} fill="none" stroke="#fff" strokeWidth={5} />{[-1, 1].map((s) => <path key={s} d={`M${p[0]},${p[1]} l${s * (34 + a * 130)},${-(40 + a * 80)}`} stroke="#ffd23a" strokeWidth={6} strokeLinecap="round" />)}</g>)}</g> : null}
      {a > 0 && a < 0.5 ? <g opacity={0.8 - a * 1.6}>{[-1, 1].map((s) => <path key={s} d={`M${(p1[0] + p2[0]) / 2},${p1[1] + 30} q${s * 90},${-14} ${s * (140 + a * 160)},${22}`} stroke="#fff" strokeWidth={7} fill="none" strokeLinecap="round" />)}</g> : null}
    </Svg>
  </Z>;
};

/* ---- S22 62.95-67.40 + S23 67.40-69.17: the launch passes the tug; hero leans over the rail, drops the spool at the rival's feet; "bring a thinner bar" ---- */
const Fin: React.FC<{ t: number; a: number; b: number; z0: number; z1: number; fx: number; fy: number }> = ({ t, a, b, z0, z1, fx, fy }) => {
  const glint = React.useContext(Fx), h = who("l1", -0.3, -1.5, 1.1, 1.72), rv = who("l1", -1.9, 1.9, 2.4, 1.95), uh = h.h / 100, ur = rv.h / 100;
  const slide = (1 - Easing.out(Easing.cubic)(k(t, 62.95, 64.7))) * 760, lean = k(t, 65.0, 65.55) * (1 - k(t, 66.1, 66.6)), toss = k(t, 66.02, 66.58, Easing.linear), grab = k(t, 66.85, 67.35, Easing.inOut(Easing.cubic));
  const hand: [number, number] = [h.x - (70 + lean * 40) * uh, h.y - (66 - lean * 6) * uh + Math.sin(t * 2) * 1], feet: [number, number] = [rv.x + 24 * ur, rv.y - 4 * ur], hold: [number, number] = [rv.x - 30 * ur, rv.y - 50 * ur];
  const fly: [number, number] = [L(hand[0], feet[0], toss), L(hand[1], feet[1], toss) - 4 * 110 * toss * (1 - toss)];
  const sp: [number, number] = t < 66.02 ? hand : toss < 1 ? fly : [L(feet[0], hold[0], grab), L(feet[1] - 6, hold[1], grab) - Math.sin(grab * Math.PI) * 14];
  const mouthH = talk(t, 67.5, 69.1, 4), hp: Pose = { la: t < 66.02 ? arm(h, "l", hand[0], hand[1]) : arm(h, "l", h.x - (60 - toss * 14) * uh, h.y - 58 * uh), ra: arm(h, "r", h.x + 24 * uh, h.y - 50 * uh), lh: t < 66.02 ? "fist" : "open", rh: "fist", mood: t < 66.0 ? "smile" : "grin", look: [-0.9, 0.3], lean: -lean * 10 - 2, bob: 0.3 * Math.abs(Math.sin(t * 3)), blink: blink(t, 5) };
  const stoop = k(t, 66.6, 66.95) * (1 - grab), rp: Pose = { la: arm(rv, "l", rv.x - 22 * ur, rv.y - 46 * ur), ra: grab > 0 || t > 67.35 ? arm(rv, "r", L(feet[0], hold[0], Math.max(grab, t > 67.35 ? 1 : 0)), L(feet[1] - 10, hold[1], Math.max(grab, t > 67.35 ? 1 : 0))) : stoop > 0.05 ? arm(rv, "r", feet[0], feet[1]) : arm(rv, "r", rv.x + 24 * ur, rv.y - 48 * ur), lh: "fist", rh: "fist", mood: t < 66.0 ? "smirk" : t < 66.6 ? "o" : t < 67.4 ? "frown" : "angry", look: [0.6, t < 66.0 ? 0 : 0.9], lean: stoop * 12, sweat: t > 66.6, bob: 0.2, blink: blink(t, 9) };
  const rail = (z: number) => `M${pp("l1", [-1.4, -0.7, z])[0]},${pp("l1", [-1.4, -0.7, z])[1]} L${pp("l1", [0.8, -0.7, z])[0]},${pp("l1", [0.8, -0.7, z])[1]}`;
  return <Z t={t} a={a} b={b} z0={z0} z1={z1} fx={fx} fy={fy}><IM n="l1_dawn.jpg" />
    {glint ? <Caustics t={t} x={0} y={780} w={720} h={130} /> : null}
    <Svg>{person(rv, RIVAL, rp)}</Svg>
    <div style={{ position: "absolute", inset: 0, transform: `translateX(${slide}px)` }}>
      <IM n="l1_dawn_launch.png" />
      <Svg><path d={rail(2.05)} stroke={INK} strokeWidth={13} strokeLinecap="round" /><path d={rail(2.05)} stroke="#b98a3a" strokeWidth={8} strokeLinecap="round" /><path d={rail(1.6)} stroke={INK} strokeWidth={11} strokeLinecap="round" /><path d={rail(1.6)} stroke="#b98a3a" strokeWidth={6} strokeLinecap="round" />
        {[-1.4, -0.3, 0.8].map((x) => { const p0 = pp("l1", [x, -0.7, 1.1]), p1 = pp("l1", [x, -0.7, 2.05]); return <g key={x}><line x1={p0[0]} y1={p0[1]} x2={p1[0]} y2={p1[1]} stroke={INK} strokeWidth={12} /><line x1={p0[0]} y1={p0[1]} x2={p1[0]} y2={p1[1]} stroke="#b98a3a" strokeWidth={7} /></g>; })}
        {person(h, HERO, { ...hp, talk: mouthH })}
        {t < 66.58 ? <Spool x={sp[0]} y={sp[1]} u={0.68 * L(uh, ur, toss)} rot={t < 66.02 ? 0 : toss * 540} /> : null}</Svg>
    </div>
    {t >= 66.58 ? <Svg><Spool x={sp[0]} y={sp[1]} u={0.68 * ur} rot={grab * 20} /></Svg> : null}
  </Z>;
};
export const S22 = ({ t }: { t: number }) => <Fin t={t} a={62.95} b={67.4} z0={1.0} z1={1.05} fx={360} fy={760} />;
export const S23 = ({ t }: { t: number }) => <Fin t={t} a={67.4} b={69.17} z0={1.12} z1={1.22} fx={300} fy={700} />;
void rnd; void AbsoluteFill;
