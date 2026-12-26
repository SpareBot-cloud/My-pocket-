// The hero's blueprint of the jet Short: a jet seen from the side with a puzzle-shaped hole ("?") in its belly.
// The same drawing is the texture of the boards in Blender (comp JetBlueprint -> public/jet_blueprint.jpg) and the live close-up,
// where the missing piece (the windmill) clicks in. viewBox 1600 x 1000, nose to the right.
import React from "react";

export const HOLE = { x: 930, y: 660 }; // centre of the hole
export const PIECE = "M-150,-130 H-46 C-60,-150 -62,-186 0,-186 C62,-186 60,-150 46,-130 H150 V-34 C170,-48 206,-50 206,12 C206,74 170,72 150,58 V150 H-150 V58 C-130,72 -94,74 -94,12 C-94,-50 -130,-48 -150,-34 Z";
const L1 = "#e6f1ff";
/** the windmill on the piece, seen from the front so everyone reads it as a windmill */
const Mill: React.FC<{ a: number; w?: number }> = ({ a, w = 9 }) => <g>
  <path d="M-14,-128 L-10,-8 H10 L14,-128" fill="none" stroke="#fff" strokeWidth={w} strokeLinejoin="round" />
  <circle cy={14} r={112} fill="none" stroke="#fff" strokeWidth={3} strokeDasharray="10 12" opacity={0.55} />
  <g transform={`translate(0 14) rotate(${a})`}>{[0, 180].map((r) => <path key={r} transform={`rotate(${r})`} d="M-9,-22 C-30,-60 -26,-100 -6,-110 C16,-100 20,-60 9,-22 Z" fill="#ffb15a" stroke="#fff" strokeWidth={w * 0.8} strokeLinejoin="round" />)}</g>
  <circle cy={14} r={27} fill="#f07a1a" stroke="#fff" strokeWidth={w} /></g>;
/** put = 0: hole with "?"; 0..1 piece flying in; 1 = clicked in. spin = blade angle, power 0..1 = current running to wings and tail, wind = time for the air lines */
export const BlueprintArt: React.FC<{ put?: number; spin?: number; power?: number; wind?: number; paper?: boolean; pulse?: number; from?: [number, number, number] }> = ({ put = 0, spin = 20, power = 0, wind, paper = true, pulse = 0, from = [420, 560, 24] }) => {
  const q = Math.min(1, put), th = 6, k = 1 - q;
  return <g>
    {paper ? <rect width={1600} height={1000} fill="#1d4f96" /> : null}
    <g stroke="#fff" opacity={0.17} strokeWidth={2}>{Array.from({ length: 31 }, (_, i) => <path key={i} d={`M${50 * (i + 1)},0 V1000`} />)}{Array.from({ length: 19 }, (_, i) => <path key={"h" + i} d={`M0,${50 * (i + 1)} H1600`} />)}</g>
    <rect x={34} y={34} width={1532} height={932} fill="none" stroke={L1} strokeWidth={5} opacity={0.85} />
    {/* jet */}
    <g fill="none" stroke={L1} strokeWidth={th} strokeLinejoin="round" strokeLinecap="round">
      <path d="M150,455 C300,440 420,432 560,430 H1150 C1290,430 1390,470 1480,560 C1420,606 1330,628 1200,630 H640 C460,628 300,560 150,455 Z" fill="#fff" fillOpacity={0.09} />
      <path d="M196,452 L120,210 H232 L372,440 M70,206 H290 L268,180 H92 Z" />
      <path d="M330,400 C350,356 380,350 470,350 H540 C560,360 566,396 548,420 H350 Z M540,350 C528,372 528,400 548,420" />
      <path d="M660,560 L520,690 H610 L900,566" />
      <path d="M1236,462 L1312,470 L1372,512 L1262,506 Z M1286,468 V508" />
      {[600, 680, 760, 840, 920, 1000, 1080].map((x) => <ellipse key={x} cx={x} cy={498} rx={19} ry={25} />)}
      <path d="M1290,622 V716 M1290,740 m-24,0 a24,24 0 1,0 48,0 a24,24 0 1,0 -48,0 M600,640 V720 M600,744 m-28,0 a28,28 0 1,0 56,0 a28,28 0 1,0 -56,0" />
      <g strokeWidth={3} opacity={0.75}><path d="M150,870 H1480 M150,846 V894 M1480,846 V894 M176,858 L150,870 L176,882 M1454,858 L1480,870 L1454,882" /><path d="M1530,430 V630 M1508,430 H1552 M1508,630 H1552" /></g>
    </g>
    {/* air rushing past */}
    {wind !== undefined ? <g stroke="#bfe6ff" strokeWidth={9} strokeLinecap="round" fill="none">{[0, 1, 2, 3, 4, 5, 6].map((i) => { const u = ((wind * 1.5 + i * 0.37) % 1), x = 1640 - u * 760, y = 640 + (i % 4) * 44; return <path key={i} d={`M${x},${y} q-60,-14 -120,0`} opacity={Math.sin(u * Math.PI) * 0.9} />; })}</g> : null}
    {/* the hole */}
    <g transform={`translate(${HOLE.x} ${HOLE.y})`}>
      <path d={PIECE} fill="#0f2f60" stroke="#fff" strokeWidth={9} strokeDasharray="26 18" opacity={1} />
      <path d={PIECE} fill="none" stroke="#ffd23a" strokeWidth={14} opacity={pulse * k} />
      <text y={112} x={26} textAnchor="middle" fontFamily="Inter, Arial" fontWeight={900} fontSize={262} fill="#ffd23a" opacity={q > 0.55 ? 0 : 1}>?</text>
    </g>
    {/* current from the windmill to the wing and the tail */}
    {power > 0 ? <g fill="none" stroke="#ffb02a" strokeWidth={15} strokeLinecap="round" strokeLinejoin="round">
      <path d="M780,600 H700 L590,672" pathLength={1} strokeDasharray={`${power} 2`} /><path d="M790,560 H420 C330,540 260,500 214,440 L160,230" pathLength={1} strokeDasharray={`${power} 2`} /></g> : null}
    {/* the missing piece */}
    {put > 0 ? <g transform={`translate(${HOLE.x + from[0] * k} ${HOLE.y + from[1] * k}) rotate(${from[2] * k}) scale(${1 + 0.5 * k})`}>
      <path d={PIECE} transform={`translate(${14 * k} ${26 * k})`} fill="#000" opacity={0.35 * k} />
      <path d={PIECE} fill="#2a66b8" stroke="#ffb02a" strokeWidth={12} strokeLinejoin="round" /><g transform="translate(26 4)"><Mill a={spin} /></g></g> : null}
  </g>;
};
export const BlueprintSheet: React.FC<{ put?: number }> = ({ put = 0 }) => <svg width={1600} height={1000} viewBox="0 0 1600 1000"><BlueprintArt put={put} /></svg>;
