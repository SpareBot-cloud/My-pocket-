// The invented cartoon note of the one dollar counterfeiter Short: round-headed cartoon in a wig, wobbly lines, toy seals. Never a copy of real money.
// kind "wrong" = WAHSINGTON on the ribbon, "blank" = empty portrait oval; glow = only the two swapped letters (for the red light in Blender).
import React from "react";
import { AbsoluteFill } from "remotion";
import { mixHex } from "../style/sheet2d";
const INK = "#1f3a2c", PAPER = "#dfe3c2", MID = "#5e8a63";
const Wave: React.FC<{ y: number; a: number; n: number; c: string; w: number; x0?: number; x1?: number; ph?: number }> = ({ y, a, n, c, w, x0 = 70, x1 = 1930, ph = 0 }) =>
  <path d={"M" + Array.from({ length: 241 }, (_, i) => { const u = i / 240; return `${x0 + (x1 - x0) * u},${y + a * Math.sin(u * Math.PI * 2 * n + ph)}`; }).join(" L")} stroke={c} strokeWidth={w} fill="none" />;
const Rosette: React.FC<{ x: number; y: number; r: number; children?: React.ReactNode }> = ({ x, y, r, children }) => <g>
  {[0, 1, 2, 3, 4].map((k) => <path key={k} d={"M" + Array.from({ length: 181 }, (_, i) => { const a = (i / 180) * Math.PI * 2, q = r * (0.96 - k * 0.13 + 0.07 * Math.sin(a * (12 - k) + k)); return `${x + Math.cos(a) * q},${y + Math.sin(a) * q}`; }).join(" L") + "Z"} stroke={INK} strokeWidth={3.2} fill={k === 0 ? "#c6d3a6" : "none"} />)}
  <circle cx={x} cy={y} r={r * 0.5} fill={PAPER} stroke={INK} strokeWidth={6} />{children}</g>;
const T: React.FC<{ x: number; y: number; s: number; f?: string; c?: string; k?: number; children: React.ReactNode; anchor?: "middle" | "start" }> = ({ x, y, s, f = "Rye", c = INK, k = 0, children, anchor = "middle" }) =>
  <text x={x} y={y} fontSize={s} fontFamily={f} fill={c} textAnchor={anchor} letterSpacing={k} dominantBaseline="central">{children}</text>;
/** ribbon letters on fixed cells so that the glow layer sits exactly on H and S */
const NAME = "WAHSINGTON", CW = [82, 66, 70, 56, 36, 70, 66, 62, 68, 70], TOT = CW.reduce((a, b) => a + b, 0);
const Ribbon: React.FC<{ glow?: boolean }> = ({ glow }) => { let x = 1000 - TOT / 2; return <g>{NAME.split("").map((ch, i) => { const cx = x + CW[i] / 2; x += CW[i]; const hot = i === 2 || i === 3; if (glow && !hot) return null; const dy = -9 * Math.cos(((cx - 1000) / (TOT / 2)) * 1.25) + 6; return <text key={i} x={cx} y={716 + dy} fontSize={70} fontFamily="Alfa Slab One" fill={glow ? "#ff1206" : INK} stroke={glow ? "#ff1206" : "none"} strokeWidth={glow ? 1 : 0} textAnchor="middle" dominantBaseline="central">{ch}</text>; })}</g>; };
export const Bill: React.FC<{ kind: "wrong" | "blank" | "glow" }> = ({ kind }) => <AbsoluteFill style={{ background: kind === "glow" ? "transparent" : PAPER }}><svg width={2000} height={850} viewBox="0 0 2000 850">
  {kind === "glow" ? <Ribbon glow /> : <>
    {Array.from({ length: 900 }, (_, i) => { const r = (q: number) => { const v = Math.sin(i * 127.1 + q * 311.7) * 43758.5; return v - Math.floor(v); }; return <path key={i} d={`M${r(1) * 2000},${r(2) * 850} l${(r(3) - 0.5) * 26},${(r(4) - 0.5) * 26}`} stroke={r(5) > 0.7 ? "#7a3b3b" : r(5) > 0.4 ? "#3d567d" : "#8c9470"} strokeWidth={1.4} opacity={0.35} />; })}
    {Array.from({ length: 26 }, (_, i) => <Wave key={i} y={160 + i * 22} a={13} n={9} c="#b9cba0" w={2.2} ph={i * 0.7} />)}
    <rect x={34} y={34} width={1932} height={782} rx={34} fill="none" stroke={INK} strokeWidth={13} /><rect x={60} y={60} width={1880} height={730} rx={24} fill="none" stroke={MID} strokeWidth={7} />
    {[84, 766].map((y) => [0, 1.6, 3.2].map((ph) => <Wave key={`${y}${ph}`} y={y} a={13} n={34} c={INK} w={3} ph={ph} />))}
    <rect x={320} y={112} width={1360} height={92} rx={20} fill={PAPER} stroke={INK} strokeWidth={6} /><T x={1000} y={160} s={66} k={5}>THE FUNNY MONEY BANK</T>
    {([[190, 210], [1810, 210], [190, 650], [1810, 650]] as const).map(([x, y]) => <Rosette key={`${x}${y}`} x={x} y={y} r={118}><T x={x} y={y + 4} s={104} f="Alfa Slab One">1</T></Rosette>)}
    <T x={505} y={300} s={42} f="Special Elite" c="#24407a">No. 0000880</T><T x={1500} y={600} s={42} f="Special Elite" c="#24407a">No. 0000880</T>
    <g transform="translate(505 455)"><circle r={92} fill="none" stroke="#24407a" strokeWidth={9} />{Array.from({ length: 24 }, (_, i) => <path key={i} d="M0,-92 L9,-112 L18,-90" transform={`rotate(${i * 15})`} fill="#24407a" />)}<circle r={70} fill="none" stroke="#24407a" strokeWidth={4} /><path d="M-26,-14 a10,10 0 1 0 0.1,0 M26,-14 a10,10 0 1 0 0.1,0" fill="#24407a" /><path d="M-38,14 Q0,56 38,14" stroke="#24407a" strokeWidth={9} fill="none" strokeLinecap="round" /></g>
    <T x={1500} y={420} s={150} f="Alfa Slab One" c="#8fb08a">ONE</T><T x={1500} y={520} s={54}>FUNNY DOLLAR</T><T x={505} y={630} s={40} f="Pacifico">Honest Ed</T>
    {/* portrait oval */}
    <ellipse cx={1000} cy={450} rx={226} ry={240} fill={kind === "blank" ? "#eef0da" : "#a9c09a"} stroke={INK} strokeWidth={12} /><ellipse cx={1000} cy={450} rx={204} ry={218} fill="none" stroke={INK} strokeWidth={4} />
    {Array.from({ length: 40 }, (_, i) => <path key={i} d="M0,-240 q9,-18 18,0" transform={`translate(1000 450) scale(0.945 1) rotate(${i * 9})`} fill={MID} stroke={INK} strokeWidth={3} />)}
    {kind === "blank" ? <>{Array.from({ length: 21 }, (_, i) => { const y = 248 + i * 20, w = 201 * Math.sqrt(Math.max(0, 1 - ((y - 450) / 215) ** 2)); return <path key={i} d={`M${1000 - w},${y} H${1000 + w}`} stroke="#cfd6b4" strokeWidth={2} />; })}</> : <g>
      <clipPath id="ov"><ellipse cx={1000} cy={450} rx={200} ry={214} /></clipPath><g clipPath="url(#ov)">{Array.from({ length: 34 }, (_, i) => <path key={i} d={`M780,${200 + i * 15} H1220`} stroke={mixHex(MID, 0.1)} strokeWidth={3} opacity={0.7} />)}
        <path d="M830,700 Q840,560 1000,552 Q1160,560 1170,700 Z" fill="#3e6349" stroke={INK} strokeWidth={8} /><path d="M948,556 L1000,650 L1052,556 Z" fill="#f4f3e2" stroke={INK} strokeWidth={6} /><path d="M1000,590 l-44,-20 v44 Z M1000,590 l44,-20 v44 Z" fill="#dfe3c2" stroke={INK} strokeWidth={5} />
        {[-1, 1].map((s) => [0, 1, 2].map((q) => <ellipse key={`${s}${q}`} cx={1000 + s * (118 + q * 4)} cy={400 + q * 50} rx={36} ry={29} fill="#f6f6ea" stroke={INK} strokeWidth={7} />))}
        <circle cx={1000} cy={420} r={112} fill="#f8f6e6" stroke={INK} strokeWidth={9} /><path d="M890,400 Q870,286 960,284 Q1000,250 1044,284 Q1130,286 1110,400 Q1080,330 1000,336 Q920,330 890,400 Z" fill="#f6f6ea" stroke={INK} strokeWidth={8} />
        <ellipse cx={962} cy={420} rx={11} ry={16} fill={INK} /><ellipse cx={1038} cy={420} rx={11} ry={16} fill={INK} /><path d="M940,392 q20,-12 40,-2 M1020,390 q20,-10 40,2" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" /><path d="M962,472 Q1000,494 1038,468" stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" /></g></g>}
    {/* ribbon */}
    <path d="M650,690 L585,668 L604,732 L570,776 L676,762 Z M1350,690 L1415,668 L1396,732 L1430,776 L1324,762 Z" fill="#9db78c" stroke={INK} strokeWidth={7} strokeLinejoin="round" /><path d="M646,676 Q1000,622 1354,676 L1354,766 Q1000,712 646,766 Z" fill="#f3f2dc" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    {kind === "blank" ? <T x={1000} y={700} s={62} f="Alfa Slab One" k={6}>? ? ?</T> : <Ribbon />}</>}
</svg></AbsoluteFill>;
