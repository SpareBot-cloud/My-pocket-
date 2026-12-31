// People of the blastpipe Short (Style V1.2 sheet characters, same engineer and rival as the gravel Short, with round white heads as in Arghya's plan). BlsCards renders them on a
// clear background (12 looping frames each); blender-bg/blsshots.py stands the pictures in the 3D scenes as cut-out cards, so cab light, shadows and window edges fall over them.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { StickLook, InkScale, V2_INK, Outfit, INK } from "../style/flat2d";
import { Sheet2D } from "../style/sheet2d";
import { Who } from "./OreKit";
import { mk } from "./TunCast";
import { ENG as E0, RIV as R0 } from "./GravCast";

const WHITE = "#fbf4ea", GLOVE = "#38383e";
const ENG: Outfit = { ...E0, skin: WHITE }, RIV: Outfit = { ...R0, skin: WHITE };
/** the rival's fireman: flat cap, rolled-up shirt and braces, sooty trousers */
const FIRE: Outfit = { ...R0, skin: WHITE, coat: undefined, lapel: undefined, buttons: undefined, scarf: undefined, mustache: undefined, shirt: "#c9c3b4", vest: "#2f3a4a", pants: "#23262d", hatColor: "#3a3f47", brows: "#6b4a2c" };
type P2 = [number, number]; type Sp = Parameters<typeof mk>[1] & { sweat?: boolean };
const br = (q: number, a = 0.5) => a * Math.sin(q * 2 * Math.PI), wv = br;
type Prop = (at: (v: P2) => P2, u: number, q: number) => React.ReactNode;
const ink = (u: number) => Math.max(2, 0.95 * u);
/** black hand radio held to the mouth: body and aerial, with the glove's fingers across it */
const Radio = (x: number, y: number, rot: number): Prop => (at, u) => { const [cx, cy] = at([x, y]); return <g transform={`translate(${cx} ${cy}) rotate(${rot}) scale(${u})`} strokeLinejoin="round" strokeLinecap="round" stroke={INK} strokeWidth={ink(u) / u}>
  <path d="M1.9,-8 L1.9,-17" strokeWidth={1.7} /><rect x={-3.6} y={-8.5} width={7.2} height={15} rx={1.3} fill="#22252a" /><rect x={-2.5} y={-7.2} width={5} height={4.6} rx={0.6} fill="#454b54" strokeWidth={0.4} />{[-6.2, -5, -3.8].map((v) => <path key={v} d={`M-1.7,${v} L1.7,${v}`} strokeWidth={0.45} />)}<circle cx={-2.2} cy={-9.2} r={0.9} fill="#e2452f" strokeWidth={0.4} />
  {[0, 2.2, 4.4].map((v) => <rect key={v} x={-4.6} y={-1.6 + v} width={6.6} height={2.5} rx={1.25} fill={GLOVE} strokeWidth={0.6} />)}</g>; };
/** steel spanner held in both hands; its jaw sits on the nozzle collar */
const Spanner = (a: P2, b: P2): Prop => (at, u, q) => { const A = at(a), B = at([b[0], b[1] + 1.1 * Math.sin(q * 2 * Math.PI)]), ang = (Math.atan2(B[1] - A[1], B[0] - A[0]) * 180) / Math.PI, l = Math.hypot(B[0] - A[0], B[1] - A[1]) / u; return <g transform={`translate(${A[0]} ${A[1]}) rotate(${ang}) scale(${u})`} strokeLinejoin="round" stroke={INK} strokeWidth={ink(u) / u * 0.8}>
  <path d={`M-4,-1.5 L${l - 3},-1.2 Q${l - 1.5},-4.6 ${l + 3.4},-4.4 L${l + 1.2},-1.7 L${l + 1.2},1.7 L${l + 3.4},4.4 Q${l - 1.5},4.6 ${l - 3},1.2 L-4,1.5 A2.6,2.6 0 1 1 -4,-1.5 Z`} fill="#c3cad1" /><circle cx={-5.6} cy={0} r={1.2} fill="#5c636b" strokeWidth={0.4} /><path d={`M-1,-0.3 L${l - 4},-0.2`} stroke="#eef2f5" strokeWidth={0.7} /></g>; };
const Shovel: Prop = (at, u) => { const A = at([20, 74]), B = at([22, 2]); return <g strokeLinejoin="round" strokeLinecap="round"><path d={`M${A[0]},${A[1]} L${B[0]},${B[1]}`} stroke={INK} strokeWidth={2.4 * u + ink(u) * 1.4} /><path d={`M${A[0]},${A[1]} L${B[0]},${B[1]}`} stroke="#9c7443" strokeWidth={2.4 * u} /><path d={`M${A[0] - 3 * u},${A[1]} l${6 * u},0`} stroke={INK} strokeWidth={3 * u} /></g>; };
type Card = { n: string; o: Outfit; f: (q: number) => Sp; back?: Prop; front?: Prop };
/** order = card id used by blsshots.py */
export const CARDS: Card[] = [
  { n: "eng spanner", o: ENG, f: (q) => ({ mood: "smile", look: [0.8, 0.6], bob: br(q, 0.3), lean: 2, l: [19, 53 + wv(q, 0.5)], r: [33, 50 + wv(q, 0.8)], lh: "fist", rh: "fist" }), back: Spanner([13, 54.5], [48, 47]) },
  { n: "riv laugh", o: RIV, f: (q) => ({ mood: "laugh", look: [0.8, 0], bob: br(q * 3, 0.9), r: [32, 80], er: "down", rh: "point", l: [-14, 44], talk: (q * 3) % 1 < 0.5 }) },
  { n: "riv smirk", o: RIV, f: (q) => ({ mood: "smirk", look: [0.7, 0.1], bob: br(q, 0.4), l: [-13, 42], r: [13, 42] }) },
  { n: "fire smirk", o: FIRE, f: (q) => ({ mood: "grin", look: [-0.7, 0], bob: br(q, 0.4), l: [-13, 42], r: [19, 52], rh: "fist" }), back: Shovel },
  { n: "riv sweat", o: RIV, f: (q) => ({ mood: "scared", look: [0.9, 0], bob: br(q * 2, 0.5), l: [-13, 42], r: [22, 58], rh: "open", sweat: true }) },
  { n: "riv slump", o: RIV, f: (q) => ({ mood: "worry", look: [0.4, 0.8], bob: br(q, 0.4) - 1, lean: 3, l: [-12, 40], r: [12, 40], sweat: true }) },
  { n: "riv shout", o: RIV, f: (q) => ({ mood: "angry", look: [0.6, 0], bob: br(q * 2, 0.6), r: [15, 73], er: "down", rh: "fist", l: [-15, 41], lh: "fist", talk: (q * 3) % 1 < 0.6 }), front: Radio(14.5, 75, -16) },
  { n: "eng radio", o: ENG, f: (q) => ({ mood: "grin", look: [0.5, 0], bob: br(q, 0.4), r: [15, 73], er: "down", rh: "fist", l: [-13, 41], talk: (q * 3) % 1 < 0.55 }), front: Radio(14.5, 75, -16) },
  { n: "eng calm", o: ENG, f: (q) => ({ mood: "smile", look: [0.4, 0.05], bob: br(q), l: [-13, 40], r: [13, 40] }) },
  { n: "riv calm", o: RIV, f: (q) => ({ mood: "smile", look: [0.3, 0], bob: br(q), l: [-13, 40], r: [13, 40] }) },
  { n: "eng grin", o: ENG, f: (q) => ({ mood: "grin", look: [0.5, 0], bob: br(q), l: [-13, 40], r: [13, 40] }) },
];
/** a gloved hand that squeezes the end of a garden hose between finger (above) and thumb (below); k 0 open .. 1 pinched. part back = arm, palm and far fingers, front = finger and thumb over the hose.
 *  drawn in a 720 x 1280 box: the hose runs through y = 640, its open end at x = 470 */
export const HAND0 = CARDS.length;
const PinchHand: React.FC<{ k: number; part: "back" | "front" }> = ({ k, part }) => {
  const L = (d: string, w: number, c = GLOVE) => <><path d={d} stroke={INK} strokeWidth={w + 15} fill="none" strokeLinecap="round" strokeLinejoin="round" /><path d={d} stroke={c} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" /></>;
  const g = 26 * (1 - k), hi = (d: string) => <path d={d} stroke="rgba(255,255,255,.16)" strokeWidth={12} fill="none" strokeLinecap="round" />;
  if (part === "back") return <g>
    <path d="M170,1320 L250,900" stroke="#19171a" strokeWidth={46} strokeLinecap="round" />
    <path d="M196,905 L322,935" stroke={INK} strokeWidth={62} strokeLinecap="round" /><path d="M196,905 L322,935" stroke="#4a4a52" strokeWidth={46} strokeLinecap="round" />
    {L("M150,560 Q120,640 170,720", 62)}{L("M215,520 Q175,620 215,720", 66)}{L("M285,500 Q240,600 262,720", 68)}
    <path d="M150,700 Q150,860 215,900 L315,915 Q400,860 390,760 Q380,690 300,670 Z" fill={GLOVE} stroke={INK} strokeWidth={8} strokeLinejoin="round" /></g>;
  return <g>
    {L(`M300,560 Q340,${500 - g * 0.4} 392,${548 - g} L424,${594 - g}`, 66)}{hi(`M318,540 Q345,${506 - g * 0.4} 384,${544 - g}`)}
    {L(`M318,850 Q400,820 418,${740 + g} L428,${694 + g}`, 74)}{hi(`M352,820 Q392,800 404,${744 + g}`)}</g>;
};
export const BlsCards: React.FC = () => {
  const f = useCurrentFrame(), i = Math.floor(f / 12), q = (f % 12) / 12, H = 1000, p: Who = { x: 540, y: 1235, h: H }, u = H / 100, at = (v: P2): P2 => [p.x + v[0] * u, p.y - v[1] * u];
  if (i >= HAND0) return <AbsoluteFill><svg width={1080} height={1280}><g transform="translate(180 0)"><PinchHand k={(f % 12) / 11} part={i === HAND0 ? "back" : "front"} /></g></svg></AbsoluteFill>;
  const c = CARDS[i], sp = c.f(q);
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill><svg width={1080} height={1280}>{c.back?.(at, u, q)}<Sheet2D x={p.x} y={p.y} h={p.h} o={c.o} pose={{ ...mk(p, sp), sweat: sp.sweat }} />{c.front?.(at, u, q)}</svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>;
};
