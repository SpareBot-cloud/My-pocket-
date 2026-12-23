// "He cut a hole through his skyscraper" — vortex shedding Short. Stickman Animation Style V2.2, 720x1280 30fps on Arghya's voiceover (47.1 s).
// Backgrounds: SkyBg.tsx (three.js + Poly Haven) -> public/sk/*.{jpg,png}; cameras shared via SkyCams.ts; 2D parts in SkyParts.tsx; cast in SkyCast.ts.
// In-world text (proofread): board "20/40/70 MPH", sign OFFICES / FOR RENT, banner NO / HOLES / HERE, EXIT, plan label WIND / VORTEX SHEDDING.
import React from "react";
import { AbsoluteFill, useCurrentFrame, Audio, staticFile, Img, Easing } from "remotion";
import { StickLook, InkScale, V2_INK, LEG22, walk, Stick2D, Hand, ArmOver, armGeom, reachArm, shoulderAt, proj, Pose, Cam, P3, INK } from "../style/flat2d";
import { Captions } from "../Main";
import { Bubble } from "./Sucralose";
import { SHOTS, camOf } from "./SkyCams";
import { BUILDER, RIVAL, STAFF } from "./SkyCast";
import { k, L, rnd, Streaks, Swirl, spiralPath, wall, Anemo, Mug, Phone, Clipboard, RentSign, Banner, LitWindows } from "./SkyParts";

const CAM: Record<string, Cam> = Object.fromEntries(Object.entries(SHOTS).map(([n, s]) => [n, camOf(s)]));
const pp = (c: string, p: P3) => proj(CAM[c], p);
type Who = { x: number; y: number; h: number };
const who = (c: string, x: number, y: number, z = 0, hm = 1.75): Who => { const a = pp(c, [x, y, z]), b = pp(c, [x, y, z + hm]); return { x: a[0], y: a[1], h: a[1] - b[1] }; };
const SKIN = "#f4d8bc";
const lin = Easing.linear;
const talk = (t: number, a: number, b: number, hz = 7) => t > a && t < b && Math.floor(t * hz * 2) % 2 === 0;
const blink = (t: number, o = 0) => Math.floor(t * 30 + o) % 83 < 3;

const DIM = { filter: "brightness(.86) contrast(1.06)" } as React.CSSProperties;
const IM: React.FC<{ n: string; style?: React.CSSProperties }> = ({ n, style }) => <Img src={staticFile(`sk/${n}`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280, ...style }} />;
const Z: React.FC<{ t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; children: React.ReactNode }> = ({ t, a, b, z0 = 1, z1 = 1.08, fx = 360, fy = 640, children }) => (
  <AbsoluteFill style={{ transform: `scale(${L(z0, z1, k(t, a, b, lin))})`, transformOrigin: `${fx}px ${fy}px` }}>{children}</AbsoluteFill>);
const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;
const Roll: React.FC<{ deg: number; children: React.ReactNode; fx?: number; fy?: number }> = ({ deg, children, fx = 360, fy = 640 }) => <AbsoluteFill style={{ transform: `rotate(${deg}deg) scale(${1 + Math.abs(deg) * 0.035})`, transformOrigin: `${fx}px ${fy}px` }}>{children}</AbsoluteFill>;
const Fade: React.FC<{ o: number; children: React.ReactNode }> = ({ o, children }) => <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;

/* ================= shared pieces ================= */
// rival's terrace (T): rival stands in the middle in front of the hole; the wind board stands on the left
const RP = who("t", -7.0, -15.2, 150.03), AX = 112, AY = 868;
const TBase: React.FC<{ sh?: number }> = ({ sh = 0 }) => <><IM n="t_bg.jpg" style={{ transform: `translateX(${sh}px)` }} /><IM n="t_fg.png" /></>;
const arm = (p: Who, side: "l" | "r", tx: number, ty: number, bob = 0, elbow: "down" | "up" = "down") => reachArm(p, side, tx, ty, "v2.2", bob, elbow);
const rival = (p: Who, pose: Pose, extra?: { jx?: number }) => <Stick2D x={p.x + (extra?.jx ?? 0)} y={p.y} h={p.h} o={RIVAL} pose={pose} />;
const Puddle: React.FC<{ p: Who; on: number }> = ({ p, on }) => { const u = p.h / 100; return on <= 0 ? null : <g><ellipse cx={p.x - 34 * u} cy={p.y + 2 * u} rx={L(3, 24, on) * u} ry={L(1, 5, on) * u} fill="#4a2a14" stroke={INK} strokeWidth={Math.max(1.5, 0.9 * u)} /><ellipse cx={p.x - 38 * u} cy={p.y + 1 * u} rx={L(1, 8, on) * u} ry={L(0.4, 1.6, on) * u} fill="rgba(255,255,255,.35)" /></g>; };

// S1 0–3.21 "He cut a giant hole through the top of his brand-new skyscraper." torch line traces the opening (0.1–1.2), crane lifts the glass panel away (1.2–2.8)
const S1 = ({ t }: { t: number }) => {
  const c = "w2", P = (y: number, z: number) => pp(c, [13.45, y, z]), pts = [P(17, 140), P(31, 140), P(31, 164), P(17, 164), P(17, 140)], prog = k(t, 0.1, 1.2, lin), lift = k(t, 1.25, 2.9, Easing.in(Easing.quad));
  const d = `M${pts.map((q) => `${q[0]},${q[1]}`).join(" L")}`, total = 2 * (Math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]) + Math.hypot(pts[2][0] - pts[1][0], pts[2][1] - pts[1][1]));
  // torch head position along the path
  let dist = prog * total, head = pts[0]; for (let i = 0; i < 4; i++) { const a = pts[i], b = pts[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (dist <= l) { head = [a[0] + ((b[0] - a[0]) * dist) / l, a[1] + ((b[1] - a[1]) * dist) / l, 0]; break; } dist -= l; head = b; }
  const dy = -lift * 1500, tl = P(17.6, 164), tr = P(30.4, 164), hook = [(tl[0] + tr[0]) / 2, -400 + lift * 0];
  return <Z t={t} a={0} b={3.21} z0={1.0} z1={1.1} fx={380} fy={560}>
    <IM n="w2.jpg" /><IM n="w2_panel.png" style={{ transform: `translateY(${dy}px)` }} />
    <Svg>
      <path d={d} fill="none" stroke="#ff5a1a" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={total} strokeDashoffset={total * (1 - prog)} opacity={t < 1.35 ? 1 : 0} />
      <path d={d} fill="none" stroke="#fff3b0" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={total} strokeDashoffset={total * (1 - prog)} opacity={t < 1.35 ? 1 : 0} />
      {prog > 0 && prog < 1 ? <g>{[0, 1, 2, 3, 4, 5].map((i) => { const a = (i / 6) * 6.28 + t * 30, r = 8 + ((t * 40 + i * 7) % 26); return <circle key={i} cx={head[0] + Math.cos(a) * r} cy={head[1] + Math.sin(a) * r} r={2.6} fill="#ffd23a" />; })}<circle cx={head[0]} cy={head[1]} r={13} fill="#fff6c0" stroke="#ff7a1a" strokeWidth={5} /></g> : null}
      {lift > 0 ? <g stroke={INK} strokeWidth={4} fill="none"><path d={`M${tl[0]},${tl[1] + dy} L${hook[0]},${hook[1]}`} /><path d={`M${tr[0]},${tr[1] + dy} L${hook[0]},${hook[1]}`} /><circle cx={tl[0]} cy={tl[1] + dy} r={6} fill="#c9ccd0" /><circle cx={tr[0]} cy={tr[1] + dy} r={6} fill="#c9ccd0" /></g> : null}
    </Svg>
  </Z>;
};

// S2 3.21–6.91 "Across the street, his rival laughed so hard he spilled his coffee." thumb-point at the tower (3.5), laughing (4.77), coffee tilts and spills (5.7–6.3)
const S2 = ({ t }: { t: number }) => {
  const p = RP, u = p.h / 100, lau = k(t, 4.75, 5.0), sh = lau * Math.sin(t * 27), pt = k(t, 3.35, 3.75) * (1 - k(t, 4.6, 4.9)), spill = k(t, 5.65, 6.15), b = lau * Math.abs(Math.sin(t * 13.5)) * 1.1;
  const s = shoulderAt(p, "l"), sr = shoulderAt(p, "r"), jig = lau * 1.2 * u;
  const lw: [number, number] = [p.x - 15 * u + sh * jig, p.y - 47 * u - Math.abs(sh) * jig + spill * 3 * u];
  const la = arm(p, "l", lw[0], lw[1], b), ra = pt > 0.01 ? arm(p, "r", L(sr[0] + 10 * u, p.x + 46 * u, pt), L(sr[1] + 24 * u, p.y - 66 * u, pt), b) : arm(p, "r", p.x + (lau ? 10 : 18) * u, p.y - 44 * u, b);
  const pose: Pose = { la, ra, lh: "fist", rh: pt > 0.3 ? "point" : lau ? "open" : "relaxed", mood: t > 6.3 && t < 6.6 ? "shock" : lau ? "laugh" : "smirk", look: [0.8, -0.2], bob: b, lean: -lau * 3 * Math.sin(t * 6.7), blink: blink(t) };
  const g = armGeom(p, "l", la, b), tilt = -spill * 75, mx = g.w[0] - 2 * u, my = g.w[1] - 9 * u;
  const drops = Array.from({ length: 12 }, (_, i) => { const t0 = 5.85 + i * 0.045, a = t - t0; if (a < 0 || a > 0.7) return null; const x0 = mx - 8 * u - Math.sin(i) * 2 * u, y0 = my + 2 * u, x = x0 - 55 * a * (0.6 + 0.6 * rnd(i)), y = y0 + 380 * a * a + 40 * a;
    return y < p.y + 2 * u ? <circle key={i} cx={x} cy={y} r={Math.max(2.4, 1.3 * u)} fill="#4a2a14" /> : null; });
  return <Z t={t} a={3.21} b={6.91} z0={1.0} z1={1.07} fx={p.x} fy={p.y - p.h * 0.7}>
    <TBase /><Svg><WindBoard t={t} dark />{rival(p, pose)}<Puddle p={p} on={k(t, 6.0, 6.6)} /><Mug x={mx} y={my} u={u} tilt={tilt} steam={1 - spill} t={t} level={spill < 0.95 ? 1 : 0} />{drops}</Svg>
    {/* wobble lines while laughing */}
    {lau > 0.5 ? <Svg>{[-1, 1].map((d) => <g key={d} stroke={INK} strokeWidth={4} strokeLinecap="round" fill="none"><path d={`M${p.x + d * 36 * u},${p.y - 90 * u} q${d * 7 * u},${-3 * u} ${d * 11 * u},${-10 * u}`} /><path d={`M${p.x + d * 40 * u},${p.y - 76 * u} q${d * 8 * u},0 ${d * 13 * u},${-5 * u}`} /></g>)}</Svg> : null}
  </Z>;
};
const WindBoard: React.FC<{ t: number; mph?: number | null; spin?: number; sock?: number; shake?: number; hot?: boolean; dark?: boolean }> = ({ t, mph = null, spin = 0.3, sock = 0, shake = 0, hot, dark }) =>
  <Anemo x={AX} y={AY} s={0.9} t={t} mph={dark ? null : mph} spin={spin} sock={sock} shake={shake} hot={hot} />;

// S3 6.91–9.10 "You paid millions for nothing! he shouted." cupped hands, sound arcs toward the tower, bubble: money stack -> empty hole
const S3 = ({ t }: { t: number }) => {
  const p = RP, u = p.h / 100, say = talk(t, 6.91, 8.4, 6), sh = shoulderAt(p, "l"), sr = shoulderAt(p, "r"), cup = k(t, 6.85, 7.1), fist = k(t, 8.45, 8.7);
  const pose: Pose = { la: arm(p, "l", L(sh[0] - 10 * u, p.x - 13 * u, cup), L(sh[1] + 24 * u, p.y - 70 * u, cup), 0, "up"), ra: arm(p, "r", L(sr[0] + 10 * u, p.x + 13 * u, cup), L(sr[1] + 24 * u, p.y - 70 * u, cup), 0, "up"), lh: "open", rh: "open", mood: say ? "o" : "angry", look: [0.9, -0.2], bob: say ? 0.8 : 0, lean: Math.sin(t * 9) * 1.5, blink: false };
  const fp: Pose = { ...pose, la: arm(p, "l", p.x - 30 * u, p.y - 40 * u), ra: arm(p, "r", p.x + 30 * u, p.y - 40 * u), lh: "fist", rh: "fist", mood: "angry" };
  const pz = fist > 0.5 ? fp : pose, mouth = [p.x + 14 * u, p.y - 76 * u], money = t < 7.83;
  return <Z t={t} a={6.91} b={9.1} z0={1.25} z1={1.5} fx={p.x} fy={p.y - p.h * 0.72}>
    <TBase /><Svg><WindBoard t={t} dark />{rival(p, pz)}<Puddle p={p} on={1} />
      <g transform={`translate(${p.x - 34 * u} ${p.y - 6 * u})`}><rect x={-9 * u} y={-7.5 * u} width={19 * u} height={15 * u} rx={2 * u} fill="#f4f0e6" stroke={INK} strokeWidth={Math.max(2, 1.6 * u)} /><rect x={-2 * u} y={-7.5 * u} width={3.6 * u} height={15 * u} fill="#d8302a" /><ellipse cx={-9 * u} cy={0} rx={2.6 * u} ry={7 * u} fill="#4a2a14" stroke={INK} strokeWidth={Math.max(2, 1.4 * u)} /><path d={`M${3 * u},${-2 * u} q${5 * u},0 ${5 * u},${3 * u} q0,${3 * u} ${-5 * u},${3 * u}`} fill="none" stroke={INK} strokeWidth={Math.max(2.4, 2 * u)} strokeLinecap="round" /></g>
      {say ? [0, 1, 2].map((i) => { const ph = (t * 3 + i / 3) % 1; return <path key={i} d={`M${mouth[0] + 30 * u + ph * 60 * u},${mouth[1] - (10 + ph * 14) * u} q${(7 + ph * 3) * u},${(10 + ph * 14) * u} 0,${(20 + ph * 28) * u}`} stroke={INK} strokeWidth={Math.max(3.5, 2 * u)} fill="none" strokeLinecap="round" opacity={1 - ph} />; }) : null}
    </Svg>
    {(() => { const on = k(t, 7.0, 7.2), sc = Easing.out(Easing.back(2))(Math.min(1, on)), bx = p.x + 120, by = p.y - p.h * 1.5; return on > 0 && t < 9.0 ? <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0, transform: `scale(${sc})`, transformOrigin: `${p.x + 20}px ${p.y - p.h * 1.05}px` }}>
      <path d={`M${bx - 40},${by + 90} L${p.x + 24},${p.y - p.h * 1.05} L${bx - 8},${by + 92} Z`} fill="#fff" stroke={INK} strokeWidth={5} strokeLinejoin="round" /><rect x={bx - 95} y={by - 95} width={190} height={190} rx={60} fill="#fff" stroke={INK} strokeWidth={5} />
      <g transform={`translate(${bx} ${by + 4})`}>{money ? [28, 4, -20].map((dy, i) => <g key={i} transform={`translate(${(i - 1) * 6} ${dy}) rotate(${(i - 1) * 5})`}><rect x={-50} y={-19} width={100} height={38} rx={4} fill="#5cb85c" stroke={INK} strokeWidth={4} /><circle r={11} fill="#c6efc6" stroke={INK} strokeWidth={3} /><text y={1} fontSize={16} fontWeight={900} textAnchor="middle" dominantBaseline="central" fill="#2a6a2a">$</text></g>)
        : <g><ellipse rx={62} ry={30} fill="#1a1c22" stroke={INK} strokeWidth={5} /><ellipse rx={52} ry={22} fill="#0a0b0e" /><ellipse cx={-14} cy={-8} rx={9} ry={3.4} fill="#6a6e78" /><path d="M-72,-48 L72,48" stroke="#d81c2c" strokeWidth={9} strokeLinecap="round" opacity={0} /></g>}</g></svg> : null; })()}
  </Z>;
};

// S4 9.10–10.66 "The builder didn't even look up." builder on the open deck, clipboard + pencil, eyes down (D)
const BP = who("d", -4.6, 17.5, 140);
const Builder: React.FC<{ t: number; phone?: boolean; talkOn?: boolean; smile?: boolean }> = ({ t, phone, talkOn, smile }) => {
  const p = BP, u = p.h / 100, wr = Math.sin(t * 17) * 1.6 * u;
  if (phone) {
    const ra = arm(p, "r", p.x + 14 * u, p.y - 74 * u, 0, "up"), g = armGeom(p, "r", ra), la = arm(p, "l", p.x - 12 * u, p.y - 46 * u);
    return <g><Stick2D x={p.x} y={p.y} h={p.h} o={BUILDER} pose={{ la, ra, lh: "relaxed", rh: "fist", mood: talkOn && Math.floor(t * 8) % 2 ? "grin" : "smile", look: [-0.9, 0], blink: blink(t, 5), lean: smile ? 1.5 : 0 }} />
      <Phone x={g.w[0] + 3 * u} y={g.w[1] - 4 * u} u={u} ang={8} lit={false} /></g>;
  }
  const la = arm(p, "l", p.x - 13 * u, p.y - 44 * u), ra = arm(p, "r", p.x + 3 * u + wr, p.y - 47 * u + wr * 0.4), g = armGeom(p, "l", la), gr = armGeom(p, "r", ra);
  return <g><Stick2D x={p.x} y={p.y} h={p.h} o={BUILDER} pose={{ la, ra, lh: "open", rh: "fist", mood: "flat", look: [-0.2, 0.9], blink: blink(t, 9) }} />
    <Clipboard x={g.w[0] + 10 * u} y={g.w[1] - 5 * u} u={u * 0.9} ang={-6} /><path d={`M${gr.w[0]},${gr.w[1]} l${3 * u},${5 * u}`} stroke="#e8b020" strokeWidth={Math.max(2.6, 1.3 * u)} strokeLinecap="round" />
    <ArmOver p={p} side="r" seg={ra} skin={SKIN} grip="fist" /></g>;
};
const S4 = ({ t }: { t: number }) => <Z t={t} a={9.1} b={10.66} z0={1.0} z1={1.1} fx={BP.x} fy={BP.y - BP.h * 0.6}><IM n="d.jpg" style={DIM} /><Svg><Builder t={t} /></Svg></Z>;

/* ---------- wind scenes on the towers (W1 / W2 / W3) ---------- */
const swayPx = (t: number, amp = 1) => {
  if (t < 22.64) return 0; const A = (6 + 92 * Math.pow(k(t, 22.64, 25.74, lin), 1.6)) * amp;
  return -A * Math.cos(((2 * Math.PI) * (t - 23.885)) / 0.9);
};
const RTOP = pp("w1", [13, -37, 150]), RTOPR = pp("w1", [13, -11, 150]);
const RAdorn: React.FC<{ c: string; t: number }> = ({ c, t }) => <g><LitWindows c={CAM[c]} t={t} rows={c === "w1" ? 14 : 15} /><RentSign c={CAM[c]} on1={k(t, 16.0, 16.3)} on2={k(t, 16.55, 16.8)} />
  <Banner c={CAM[c]} drop={k(t, 19.22, 19.95, Easing.out(Easing.quad))} w={[k(t, 20.12, 20.3), k(t, 20.28, 20.45), k(t, 20.59, 20.78)]} /></g>;
const W1R: React.FC<{ t: number; dx: number }> = ({ t, dx }) => <AbsoluteFill style={{ transform: `skewX(${-(Math.atan(dx / 1070) * 180) / Math.PI}deg)`, transformOrigin: "50% 100%" }}><IM n="w1_R.png" /><Svg><RAdorn c="w1" t={t} /></Svg></AbsoluteFill>;
const W1: React.FC<{ t: number; dx?: number; z?: [number, number]; a: number; b: number; wind?: number; swirls?: number }> = ({ t, dx = 0, z = [1, 1.06], a, b, wind = 0.6, swirls = 0 }) => {
  const cx = (RTOP[0] + RTOPR[0]) / 2;
  return <Z t={t} a={a} b={b} z0={z[0]} z1={z[1]} fx={420} fy={330}><IM n="w1_noR.jpg" /><W1R t={t} dx={dx} /><Svg><Streaks t={t} n={22 + Math.round(wind * 20)} a={wind} w={3 + wind * 3} sp={900 + wind * 1500} y0={100} y1={900} len={140 + wind * 140} seed={a} />
    {swirls > 0 ? [0, 1, 2, 3].map((i) => { const ph = ((t * 0.9 + i * 0.25) % 1), r = (18 + ph * 60) * swirls; return <Swirl key={i} cx={RTOP[0] - 40 + dx - 70 * ph - i * 8} cy={RTOP[1] + 60 + i * 110 + ph * 10} r={r} dir={i % 2 ? 1 : -1} t={t} w={4} o={(1 - ph) * 0.85} col="#fff" />; }) : null}</Svg></Z>;
};
void RTOP;

// S5 10.66–11.60 "Then the wind came." gust streaks across both towers
const S5 = ({ t }: { t: number }) => <W1 t={t} a={10.66} b={11.6} wind={k(t, 10.66, 11.0)} z={[1.0, 1.08]} />;
// S7 12.99–14.39 "both towers stood still" — light wind, both still
const S7 = ({ t }: { t: number }) => <W1 t={t} a={12.99} b={14.39} wind={0.28} z={[1.0, 1.07]} />;
// S8 14.39–17.12 "...the rival's solid one had more offices to rent." windows light up (15.55–16.5), sign (16.0 / 16.55)
const S8 = ({ t }: { t: number }) => <Z t={t} a={14.39} b={17.12} z0={1.0} z1={1.12} fx={400} fy={420}><IM n="w3.jpg" /><Svg><RAdorn c="w3" t={t} /><Streaks t={t} n={10} a={0.3} w={2.5} y0={150} y1={1100} sp={600} /></Svg></Z>;
// S10 18.63–21.05 "so the rival hung a banner: NO HOLES HERE." banner unrolls from the roof edge, words pop
const S10 = ({ t }: { t: number }) => <Z t={t} a={18.63} b={21.05} z0={1.0} z1={1.1} fx={380} fy={470}><IM n="w3.jpg" /><Svg><RAdorn c="w3" t={t} /><Streaks t={t} n={12} a={0.4} w={2.5} y0={150} y1={1100} sp={700} /></Svg></Z>;
// S12 21.70–25.74 "the rival's tower began to sway. Left. Right. Farther each time."
const S12 = ({ t }: { t: number }) => <W1 t={t} dx={swayPx(t)} a={21.7} b={25.74} wind={0.5 + 0.5 * k(t, 21.7, 23.0)} z={[1.0, 1.1]} swirls={k(t, 22.6, 24)} />;
// S17b 40.17–41.60 "...and weakens those tugs." rival's tower still sways big, builder's barely
const S17b = ({ t }: { t: number }) => <W1 t={t} dx={swayPx(t - 14.5, 0.8)} a={40.17} b={41.6} wind={0.8} z={[1.04, 1.1]} swirls={1.3} />;
// S17a 38.43–40.17 "But a hole lets some wind slip through" bright streaks pass through the opening, weak swirls behind
const OPN = [pp("w2", [13, 17, 140]), pp("w2", [13, 31, 164])];
const S17a = ({ t }: { t: number }) => <Z t={t} a={38.43} b={40.17} z0={1.0} z1={1.06} fx={380} fy={560}><IM n="w2.jpg" /><Svg>
  <clipPath id="opn"><rect x={Math.min(OPN[0][0], OPN[1][0]) + 6} y={OPN[1][1] + 4} width={Math.abs(OPN[1][0] - OPN[0][0]) - 12} height={OPN[0][1] - OPN[1][1] - 8} /></clipPath>
  <Streaks t={t} n={14} a={0.45} w={3} y0={420} y1={1000} sp={700} len={150} seed={3} />
  <g clipPath="url(#opn)" style={{ filter: "drop-shadow(0 0 3px rgba(20,50,100,.95))" }}><Streaks t={t} n={12} a={0.95} w={6} y0={OPN[1][1]} y1={OPN[0][1]} sp={1700} len={300} seed={9} col="#eaf7ff" /></g>
  {[0, 1, 2].map((i) => { const ph = (t * 0.8 + i / 3) % 1; return <Swirl key={i} cx={OPN[1][0] - 70 - ph * 160} cy={OPN[1][1] + 140 + i * 170} r={8 + ph * 26} dir={i % 2 ? 1 : -1} t={t} w={3} o={(1 - ph) * 0.6} />; })}</Svg></Z>;
// S21 46.60–47.10 "of nothing." calm opening, sky glint
const S21 = ({ t }: { t: number }) => { const g = pp("w2", [13, 24, 152]), a = k(t, 46.65, 46.85) * (1 - k(t, 46.85, 47.1)); return <Z t={t} a={46.6} b={47.1} z0={1.06} z1={1.12} fx={380} fy={560}><IM n="w2.jpg" /><Svg>{a > 0 ? <g transform={`translate(${g[0]} ${g[1]}) rotate(${t * 40}) scale(${a * 2.2})`}><path d="M0,-34 L7,-7 L34,0 L7,7 L0,34 L-7,7 L-34,0 L-7,-7 Z" fill="#fff" stroke="#9fd2ff" strokeWidth={3} /></g> : null}</Svg></Z>; };

/* ---------- terrace scenes with the wind board (S6, S9, S11, S18, S19) ---------- */
const smug = (p: Who, t: number, mood: Pose["mood"], arms = true): Pose => { const u = p.h / 100; return { la: arms ? arm(p, "l", p.x + 9 * u, p.y - 49 * u) : arm(p, "l", p.x - 16 * u, p.y - 40 * u), ra: arms ? arm(p, "r", p.x - 9 * u, p.y - 46 * u) : arm(p, "r", p.x + 16 * u, p.y - 40 * u), lh: "fist", rh: "fist", mood, look: [-0.9, -0.1], blink: blink(t, 3) }; };
// S6 11.60–12.99 "At twenty miles an hour..." board lights up 20, rival smirks
const S6 = ({ t }: { t: number }) => <Z t={t} a={11.6} b={12.99} z0={1.0} z1={1.12} fx={230} fy={640}><TBase /><Svg><WindBoard t={t} mph={t > 11.74 ? 20 : null} spin={1.4} sock={0.35} />{rival(RP, smug(RP, t, "smirk"))}</Svg></Z>;
// S9 17.12–18.63 "At forty, still calm" 40, cups blur, sock out
const S9 = ({ t }: { t: number }) => <Z t={t} a={17.12} b={18.63} z0={1.0} z1={1.1} fx={230} fy={640}><TBase /><Svg><WindBoard t={t} mph={40} spin={3.2} sock={0.95} shake={0.6} /><Streaks t={t} n={12} a={0.5} w={3} y0={420} y1={880} sp={1300} />{rival(RP, smug(RP, t, "smile"))}</Svg></Z>;
// S11 21.05–21.70 "At seventy" board 70 red, pole shakes, rival's smile fades
const S11 = ({ t }: { t: number }) => <Z t={t} a={21.05} b={21.7} z0={1.05} z1={1.14} fx={230} fy={640}><Roll deg={Math.sin(t * 17) * 0.8}><TBase /><Svg><WindBoard t={t} mph={70} spin={5} sock={1} shake={2.2} hot /><Streaks t={t} n={22} a={0.7} w={4} y0={380} y1={900} sp={2000} />{rival(RP, { ...smug(RP, t, t > 21.35 ? "worry" : "flat"), sweat: t > 21.4 }, { jx: Math.sin(t * 40) * 1.5 })}</Svg></Roll></Z>;
// S18 41.60–43.20 "The rival called, shaking." phone at his ear, trembling, 70 on the board, the whole terrace sways
const Call: React.FC<{ t: number; a: number; b: number; z: [number, number] }> = ({ t, a, b, z }) => {
  const p = RP, u = p.h / 100, ra = arm(p, "r", p.x + 15 * u, p.y - 72 * u, 0, "up"), g = armGeom(p, "r", ra), la = arm(p, "l", p.x - 6 * u, p.y - 48 * u), jx = Math.sin(t * 46) * 2.2;
  const sw = Math.sin(t * 5.3) * 1.6, pose: Pose = { la, ra, lh: "fist", rh: "fist", mood: Math.floor(t * 7) % 2 && t > 43.2 ? "o" : "scared", look: [0.2, 0.1], sweat: true, blink: false, lean: Math.sin(t * 30) * 1.2 };
  return <Z t={t} a={a} b={b} z0={z[0]} z1={z[1]} fx={p.x} fy={p.y - p.h * 0.8}><Roll deg={sw}><TBase sh={-sw * 14} /><Svg><WindBoard t={t} mph={70} spin={5} sock={1} shake={2} hot /><Streaks t={t} n={20} a={0.6} w={4} y0={380} y1={900} sp={1900} />
    {rival(p, pose, { jx: jx })}<Phone x={g.w[0] + 3 * u + jx} y={g.w[1] - 4 * u} u={u} ang={8} />
    {[-1, 1].map((d) => <path key={d} d={`M${p.x + d * 30 * u},${p.y - 60 * u} q${d * 6 * u},${-6 * u} ${d * 3 * u},${-12 * u}`} stroke={INK} strokeWidth={3} fill="none" strokeLinecap="round" opacity={0.7} />)}</Svg>
    {t > 43.4 && t < 44.5 ? <Bubble x={p.x - 70} y={p.y - p.h * 1.45} tx={p.x - 10} ty={p.y - p.h * 1.05} text="?" on={k(t, 43.4, 43.6)} size={78} color="#d81c2c" flip={-1} /> : null}</Roll></Z>;
};
const S18 = ({ t }: { t: number }) => <Call t={t} a={41.6} b={43.2} z={[1.0, 1.12]} />;
const S19 = ({ t }: { t: number }) => <Call t={t} a={43.2} b={44.59} z={[1.5, 1.62]} />;
// S20 44.59–46.60 "The builder smiled. Millions of dollars of nothing." builder on the phone, calm
const S20 = ({ t }: { t: number }) => <Z t={t} a={44.59} b={46.6} z0={1.15} z1={1.4} fx={BP.x} fy={BP.y - BP.h * 0.75}><IM n="d.jpg" style={DIM} /><Svg><Builder t={t} phone talkOn={t > 45.67 && t < 46.6} smile={t > 45.0} /></Svg></Z>;

/* ---------- office (S13, S14) ---------- */
const OF0 = 146.25, OXS = [4.9, 6.6, 8.0, 9.1], OY = -14.2;
const Lamp: React.FC<{ x: number; a: number }> = ({ x, a }) => <g transform={`translate(${x} 0) rotate(${a} 0 40)`}><path d="M0,0 L0,225" stroke={INK} strokeWidth={5} /><path d="M-38,262 L-14,226 L14,226 L38,262 Z" fill="#2c3440" stroke={INK} strokeWidth={5} strokeLinejoin="round" /><ellipse cx={0} cy={263} rx={34} ry={8} fill="#ffe9a8" stroke={INK} strokeWidth={3.5} /></g>;
const Jug: React.FC<{ t: number }> = ({ t }) => {
  const a = pp("o", [5.4, -13.6, OF0 + 1.12]), m = who("o", 5.4, -13.6, OF0, 1.0), u = m.h / 100, A = 4 + 8 * k(t, 25.74, 27.2), sl = Math.sin(t * 11) * A, w = 18 * u, hh = 32 * u;
  return <g transform={`translate(${a[0]} ${a[1]}) rotate(${sl * 0.35})`}>
    <clipPath id="jug"><path d={`M${-w},0 L${-w},${-hh * 0.8} Q${-w},${-hh} ${-w * 0.45},${-hh * 1.05} L${-w * 0.3},${-hh * 1.2} L${w * 0.3},${-hh * 1.2} L${w * 0.45},${-hh * 1.05} Q${w},${-hh} ${w},${-hh * 0.8} L${w},0 Z`} /></clipPath>
    <g clipPath="url(#jug)"><rect x={-w} y={-hh * 1.3} width={w * 2} height={hh * 1.4} fill="rgba(210,235,255,.55)" /><path d={`M${-w * 1.2},${-hh * 0.55 - sl * 0.5} Q0,${-hh * 0.55 + sl * 0.4} ${w * 1.2},${-hh * 0.55 + sl * 0.5} L${w * 1.2},0 L${-w * 1.2},0 Z`} fill="#6ab6ee" opacity={0.9} /></g>
    <path d={`M${-w},0 L${-w},${-hh * 0.8} Q${-w},${-hh} ${-w * 0.45},${-hh * 1.05} L${-w * 0.3},${-hh * 1.2} L${w * 0.3},${-hh * 1.2} L${w * 0.45},${-hh * 1.05} Q${w},${-hh} ${w},${-hh * 0.8} L${w},0 Z`} fill="none" stroke={INK} strokeWidth={Math.max(3, 1.2 * u)} strokeLinejoin="round" />
    {t > 26.0 ? Array.from({ length: 6 }, (_, i) => { const ph = (t * 2.2 + i / 6) % 1, sd = Math.sign(Math.sin(t * 11 + i)) || 1; return <circle key={i} cx={sd * (w * 0.4 + ph * 22 * u)} cy={-hh * 1.2 - 16 * u * Math.sin(ph * Math.PI) + ph * ph * 16 * u} r={Math.max(2, 1.2 * u)} fill="#6ab6ee" stroke={INK} strokeWidth={1.4} opacity={1 - ph} />; }) : null}</g>;
};
const stand = (i: number, wx = OXS[i], wy = OY) => who("o", wx, wy, OF0);
const OfficeBase: React.FC<{ t: number; rot: number; children: React.ReactNode }> = ({ t, rot, children }) => <Z t={t} a={25.74} b={29.14} z0={1.0} z1={1.07}><Roll deg={rot}><IM n="o_out.jpg" style={{ transform: `translateX(${-rot * 9}px)` }} /><IM n="o_in.png" />{children}</Roll></Z>;
const S13 = ({ t }: { t: number }) => {
  const A = k(t, 25.74, 27.4), rot = Math.sin(t * 5.1) * 1.8 * A, la = Math.sin(t * 4.3) * 15 * k(t, 26.4, 27.2);
  const ps = OXS.map((_, i) => stand(i)), poses = ps.map((p, i): Pose => { const u = p.h / 100, up = k(t, 26.6, 26.9); return { la: arm(p, "l", p.x - 22 * u, p.y - 46 * u - up * 20 * u), ra: arm(p, "r", p.x + 22 * u, p.y - 46 * u - up * 20 * u), lh: "open", rh: "open", mood: t > 26.0 ? "scared" : "worry", look: [0.2, -0.5 * up], sweat: t > 26.2, blink: blink(t, i * 7), lean: Math.sin(t * 5.1 + i) * 2.5 * A }; });
  return <OfficeBase t={t} rot={rot}><Svg><Lamp x={150} a={la} /><Lamp x={360} a={-la * 0.8} /><Lamp x={580} a={la * 0.9} /><Jug t={t} />{ps.map((p, i) => <Stick2D key={i} x={p.x} y={p.y} h={p.h} o={STAFF[i]} pose={poses[i]} />)}</Svg></OfficeBase>;
};
// S14 27.55–29.14 "and people ran for the stairs." four office workers run to the stair door (x 10.9, north wall), papers fly
const S14 = ({ t }: { t: number }) => {
  const rot = Math.sin(t * 5.1) * 1.8, door = { x: 10.9, y: -11.1 };
  const run = OXS.map((x0, i) => {
    const t0 = 27.66 + (3 - i) * 0.07 + i * 0.0, sp = 5.6, tx = (door.x - x0) / sp, tz = 0.4, a = t - t0;
    let wx = x0, wy = OY, mv = 0, vis = 1; if (a > 0) { wx = x0 + Math.min(a, tx) * sp; mv = (wx - x0); if (a > tx) { const b = Math.min(1, (a - tx) / tz); wy = L(OY, door.y, b); mv += (b * (OY - door.y)); vis = 1 - k(a, tx + tz * 0.75, tx + tz); } }
    return { wx, wy, mv, vis, run: a > 0 };
  });
  return <OfficeBase t={t} rot={rot}><Svg><Lamp x={150} a={Math.sin(t * 4.3) * 15} /><Lamp x={360} a={-Math.sin(t * 4.3) * 12} /><Lamp x={580} a={Math.sin(t * 4.3) * 13.5} /><Jug t={t} />
    {run.map((r, i) => { if (r.vis <= 0) return null; const p = stand(i, r.wx, r.wy), px0 = stand(i).x, u = p.h / 100;
      const pose: Pose = r.run ? { ...walk(((p.x - px0) + r.mv * 20) * 1.0, u, 1, {}, LEG22), mood: "scared", sweat: true, lean: 9 } : { la: arm(p, "l", p.x - 22 * u, p.y - 46 * u), ra: arm(p, "r", p.x + 22 * u, p.y - 46 * u), mood: "scared", lean: 0 };
      return <g key={i} opacity={r.vis}><Stick2D x={p.x} y={p.y} h={p.h} o={STAFF[i]} pose={pose} /></g>; })}
    {Array.from({ length: 14 }, (_, i) => { const t0 = 27.55 + rnd(i) * 0.5, a = t - t0; if (a < 0) return null; const x = 80 + rnd(i + 3) * 300 + a * (230 + rnd(i + 5) * 260), y = 700 + rnd(i + 1) * 140 - a * (80 + rnd(i + 8) * 120) + Math.sin(a * 9 + i) * 30;
      return x < 760 ? <g key={i} transform={`translate(${x} ${y}) rotate(${a * 260 + i * 40})`}><rect x={-13} y={-9} width={26} height={18} fill="#fff" stroke={INK} strokeWidth={2.4} /><path d="M-8,-3 L8,-3 M-8,3 L4,3" stroke="#8a96a6" strokeWidth={1.6} /></g> : null; })}
  </Svg></OfficeBase>;
};

// S15 29.14–32.76 "Ever dragged a spoon through tea and watched swirls peel off behind it?" top-down tea, spoon dragged left -> right, vortices alternate above / below
const TR = 262;
const tube = (e: [number, number], w: [number, number], we: number, ww: number) => {
  const dx = w[0] - e[0], dy = w[1] - e[1], d = Math.hypot(dx, dy), nx = -dy / d, ny = dx / d;
  return `M${e[0] + (nx * we) / 2},${e[1] + (ny * we) / 2} L${w[0] + (nx * ww) / 2},${w[1] + (ny * ww) / 2} L${w[0] - (nx * ww) / 2},${w[1] - (ny * ww) / 2} L${e[0] - (nx * we) / 2},${e[1] - (ny * we) / 2} Z`;
};
const S15 = ({ t }: { t: number }) => {
  const enter = k(t, 29.2, 29.9), drag = k(t, 30.1, 32.45, lin), sx = L(150, 575, drag), sy = 640, wrist: [number, number] = [sx + 70, L(1380, 1010, enter)], elbow: [number, number] = [sx + 190, 1560];
  const births = Array.from({ length: 8 }, (_, i) => ({ t0: 30.55 + i * 0.27, side: i % 2 ? 1 : -1 })).filter((b) => t > b.t0 && b.t0 < 32.45);
  const ang = (Math.atan2(wrist[0] - elbow[0], wrist[1] - elbow[1]) * 180) / Math.PI;
  const handleEnd: [number, number] = [wrist[0] - 8, wrist[1] - 6];
  return <Z t={t} a={29.14} b={32.76} z0={1.0} z1={1.05}><IM n="tea.jpg" /><Svg>
    <clipPath id="teaClip"><circle cx={344} cy={640} r={TR - 6} /></clipPath>
    <g clipPath="url(#teaClip)">
      {t > 30.1 ? <g fill="none" strokeLinecap="round"><path d={`M${sx - 22},${sy - 14} L${sx - 150},${sy - 52}`} stroke="rgba(255,226,170,.55)" strokeWidth={4} /><path d={`M${sx - 22},${sy + 14} L${sx - 150},${sy + 52}`} stroke="rgba(255,226,170,.55)" strokeWidth={4} /></g> : null}
      {births.map((b, i) => { const a = t - b.t0, r = 14 + 56 * Math.min(1, a / 1.4), x0 = L(150, 575, k(b.t0, 30.1, 32.45, lin)) - 60 - a * 26, y0 = sy + b.side * (58 + 18 * Math.min(1, a)), o = Math.min(1, a * 4) * (1 - k(a, 1.7, 2.6));
        return <g key={i} opacity={o}><Swirl cx={x0} cy={y0} r={r} dir={b.side as 1 | -1} t={a * 0.7} col="#f6d9a2" w={6} turns={2.2} /><Swirl cx={x0} cy={y0} r={r * 0.98} dir={b.side as 1 | -1} t={a * 0.7 + 0.5} col="#5a2a0c" w={5} turns={2.2} o={0.75} /></g>; })}
    </g>
    {/* forearm + hand + spoon (a plain grey sleeve) */}
    <path d={tube(elbow, wrist, 150, 104)} fill="#7d8794" stroke={INK} strokeWidth={10} strokeLinejoin="round" /><path d={tube([L(elbow[0], wrist[0], 0.78), L(elbow[1], wrist[1], 0.78)], wrist, 110, 100)} fill="#6a7380" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
    <path d={`M${sx},${sy + 40} L${handleEnd[0]},${handleEnd[1]}`} stroke={INK} strokeWidth={17} strokeLinecap="round" /><path d={`M${sx},${sy + 40} L${handleEnd[0]},${handleEnd[1]}`} stroke="#d4d8dd" strokeWidth={9} strokeLinecap="round" />
    <ellipse cx={sx} cy={sy} rx={44} ry={64} fill="#d9dde2" stroke={INK} strokeWidth={8} /><ellipse cx={sx - 8} cy={sy - 8} rx={24} ry={40} fill="#f4f6f8" opacity={0.7} />
    <Hand x={wrist[0]} y={wrist[1]} ang={ang} side="r" u={16.5} ink={11} skin={SKIN} grip="fist" />
  </Svg></Z>;
};

// S16 32.76–38.43 "Wind does that to a tower, one side, then the other, tugging it back and forth. It's called vortex shedding." plan view on blueprint paper
const S16 = ({ t }: { t: number }) => {
  const cx = 359, cy = 400, tw = 74, tx = t > 34.0 ? 18 * Math.cos((2 * Math.PI * (t - 34.0)) / 1.5) * k(t, 34.0, 34.4) : 0, ink = "#eaf3ff";
  const births = [34.0, 34.8, 35.55, 36.3, 37.05, 37.8].map((t0, i) => ({ t0, side: i % 2 ? 1 : -1 })).filter((b) => t > b.t0);
  const label = "VORTEX SHEDDING", n = Math.floor(label.length * k(t, 37.47, 38.3, lin));
  return <Z t={t} a={32.76} b={38.43} z0={1.0} z1={1.05}><IM n="bp.jpg" /><Svg>
    <clipPath id="paper"><rect x={48} y={120} width={624} height={1040} /></clipPath>
    <g clipPath="url(#paper)">
      {Array.from({ length: 13 }, (_, i) => <path key={i} d={`M${48 + i * 52},120 L${48 + i * 52},1160`} stroke="rgba(190,220,255,.13)" strokeWidth={2} />)}{Array.from({ length: 21 }, (_, i) => <path key={i} d={`M48,${120 + i * 52} L672,${120 + i * 52}`} stroke="rgba(190,220,255,.13)" strokeWidth={2} />)}
      {/* wind streamlines (flow downward, bending round the tower) */}
      {[-260, -190, -135, 135, 190, 260].map((o, i) => { const xx = cx + o; return <path key={i} d={`M${xx},160 C${xx},320 ${cx + o * 1.45},330 ${cx + o * 1.45},470 S${cx + o * 1.2},900 ${xx},1140`} stroke={ink} strokeWidth={4} fill="none" strokeDasharray="22 16" strokeDashoffset={-t * 300 + i * 9} opacity={0.5 * k(t, 32.8, 33.4)} strokeLinecap="round" />; })}
      {/* vortices peeled off alternate rear corners and drifting downstream */}
      {births.map((b, i) => { const a = t - b.t0, r = 12 + 62 * Math.min(1, a / 1.7), x = cx + b.side * (tw + 10 + a * 6) + tx * 0.5, y = cy + tw + 40 + a * 150, o = Math.min(1, a * 3) * (1 - k(a, 2.6, 3.8));
        return y < 1150 ? <g key={i} opacity={o}><Swirl cx={x} cy={y} r={r} dir={b.side as 1 | -1} t={a * 0.8} col="#9fd2ff" w={5} turns={2.5} /><Swirl cx={x} cy={y} r={r * 0.97} dir={b.side as 1 | -1} t={a * 0.8 + 0.5} col="#ffffff" w={3} turns={2.5} o={0.8} /></g> : null; })}
      {/* tower footprint */}
      <g transform={`translate(${tx} 0)`}><rect x={cx - tw} y={cy - tw} width={tw * 2} height={tw * 2} fill="rgba(234,243,255,.18)" stroke={ink} strokeWidth={6} />{Array.from({ length: 9 }, (_, i) => <path key={i} d={`M${cx - tw + i * 20},${cy - tw} L${cx - tw},${cy - tw + i * 20}`} stroke={ink} strokeWidth={1.8} opacity={0.6} />)}{Array.from({ length: 8 }, (_, i) => <path key={i} d={`M${cx + tw - i * 20},${cy + tw} L${cx + tw},${cy + tw - i * 20}`} stroke={ink} strokeWidth={1.8} opacity={0.6} />)}</g>
      {/* tug arrows */}
      {births.slice(-1).map((b, i) => { const a = t - b.t0, o = (1 - k(a, 0.4, 0.75)), d = -b.side; return o > 0 ? <g key={i} opacity={o} transform={`translate(${cx + d * (tw + 40)} ${cy})`}><path d={`M0,0 L${d * 70},0`} stroke="#ffd23a" strokeWidth={12} strokeLinecap="round" /><path d={`M${d * 78},0 L${d * 46},-26 L${d * 46},26 Z`} fill="#ffd23a" /></g> : null; })}
      {t > 32.9 ? <><path d={`M${cx},150 L${cx},108`} stroke={ink} strokeWidth={0} /><text x={cx} y={214} fontSize={46} fontWeight={900} textAnchor="middle" fill={ink} fontFamily="'DejaVu Sans Mono', monospace" opacity={k(t, 32.9, 33.2)}>WIND</text><path d={`M${cx - 30},236 L${cx},262 L${cx + 30},236`} stroke={ink} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={k(t, 32.9, 33.2)} /></> : null}
      {n > 0 ? <text x={cx} y={1088} fontSize={60} fontWeight={900} textAnchor="middle" fill="#ffd23a" stroke="#0b2a50" strokeWidth={2} fontFamily="'DejaVu Sans Mono', monospace" letterSpacing={2}>{label.slice(0, n)}{n < label.length ? "_" : ""}</text> : null}
    </g></Svg></Z>;
};

/* ================= timeline ================= */
export const SKY_FRAMES = 1415;
const CUTS = [0, 3.21, 6.91, 9.1, 10.66, 11.6, 12.99, 14.39, 17.12, 18.63, 21.05, 21.7, 25.74, 27.55, 29.14, 32.76, 38.43, 40.17, 41.6, 43.2, 44.59, 46.6, SKY_FRAMES / 30];
const SC: React.FC<{ t: number }>[] = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17a, S17b, S18, S19, S20, S21];
export const Skyscraper: React.FC<{ noCaps?: boolean; at?: number }> = ({ noCaps, at }) => {
  const f = useCurrentFrame(), t = at ?? f / 30, i = Math.max(0, CUTS.findIndex((c, j) => t >= c && t < CUTS[j + 1])), Sc = SC[i];
  const punch = i ? 1 - k(t, CUTS[i], CUTS[i] + 0.2, Easing.out(Easing.cubic)) : 0;
  return (
    <StickLook.Provider value="v2.2"><InkScale.Provider value={V2_INK}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        {at === undefined ? <Audio src={staticFile("mix.wav")} /> : null}
        <AbsoluteFill style={{ transform: `scale(${1 + punch * 0.05})`, filter: "contrast(1.05) saturate(1.08)" }}><Sc t={t} /></AbsoluteFill>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,.35) 100%)" }} />
        {noCaps ? null : <Captions />}
      </AbsoluteFill>
    </InkScale.Provider></StickLook.Provider>
  );
};
void spiralPath; void wall; void Clipboard;
