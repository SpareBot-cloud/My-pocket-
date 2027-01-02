// People of the Plimsoll line Short (Style V1.2 sheet characters, 1870s clothes): sailors, constables, the ship owner, Samuel Plimsoll, widow and child, MPs, the Speaker, printer, crowd, a man of today.
// tools/pli_scenes.py writes every pose it needs to public/plimsoll/cards.json, PliCards draws them on a clear background, tools/pli_comp.py stands them in the scene.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { StickLook, InkScale, V2_INK, Outfit, Pose, walk, Hand, INK, Grip } from "../style/flat2d";
import { Sheet2D, SHEET_SHX, SHEET_SHY, ARM_A, ARM_B } from "../style/sheet2d";
import { Who } from "./OreKit";
import { mk } from "./TunCast";
import cards from "../../public/plimsoll/cards.json";

const L = { sleeve: "long" as const, armCloth: "long" as const }, BR = "#3a281c", GR = "#b9b4a8";
const gent = (coat: string, pants: string, more: Partial<Outfit> = {}): Outfit => ({ ...L, suit: true, coat, shirt: "#f4efe2", tie: "#1a1a1f", pants, shoes: "#1d1a1a", low: true, ...more });
const lady = (dress: string, hatColor: string, more: Partial<Outfit> = {}): Outfit => ({ ...L, gown: true, shirt: dress, dress, pants: dress, shoes: "#231c1a", low: true, hat: "bonnet", hatColor, ...more });
const FRONT: Record<string, Outfit> = {
  // sailors
  sam: { ...L, shirt: "#2f4566", jersey: true, pants: "#6b6152", shoes: "#3a2a20", hat: "knit", hatColor: "#9c3b2c", beard: "#7a4526", brows: "#5b3319", crop: "#7a4526" },
  ned: { ...L, shirt: "#ece5d3", hoops: "#39547a", pants: "#3c4454", shoes: "#3a2a20", hat: "flat", hatColor: "#4a4640", mustache: "#2b1d14", brows: "#2b1d14", crop: "#2b1d14", scarf: "#a8342b" },
  old: { ...L, shirt: "#8b8877", coat: "#37445a", pants: "#57503f", shoes: "#33261d", hat: "knit", hatColor: "#2f3d50", full: GR, mustache: GR, brows: "#8d887c", crop: GR },
  tom: { ...L, shirt: "#7d8b5c", jersey: true, pants: "#4d4a45", shoes: "#3a2a20", top: "#b9762f", brows: "#8a5420" },
  jim: { ...L, shirt: "#a65a35", work: true, collar: true, pants: "#4f5663", shoes: "#3a2a20", hat: "flat", hatColor: "#6d5a3d", brows: "#2b1d14", crop: "#2b1d14", beard: "#2b1d14" },
  // the law
  bob: { ...L, shirt: "#27324d", coat: "#27324d", police: true, pants: "#232b40", shoes: "#16161a", hat: "helmet", hatColor: "#232c44", mustache: "#4a2e1a", brows: "#4a2e1a", crop: "#4a2e1a" },
  bob2: { ...L, shirt: "#27324d", coat: "#27324d", police: true, pants: "#232b40", shoes: "#16161a", hat: "helmet", hatColor: "#232c44", beard: "#a8682f", brows: "#8a5420", crop: "#a8682f" },
  // the owner
  owner: gent("#4a2338", "#58545c", { tie: "#c49a3a", hat: "top", hatColor: "#26222a", chops: "#8d857a", brows: "#5e564c", monocle: true, stripes: "rgba(255,255,255,.14)", crop: "#8d857a" }),
  // the hero
  plim: gent("#22242c", "#3b3d46", { tie: "#14151a", hair: "whiteSides", hairColor: BR, full: BR, mustache: BR, brows: BR }),
  // those who stay behind
  widow: lady("#2b2932", "#25232b", { shawl: "#4a4552", brows: "#5b3a22" }),
  child: { ...L, shirt: "#6b5a45", coat: "#7a5f43", pants: "#4b4a4a", shoes: "#3a2a20", hat: "flat", hatColor: "#565048", scarf: "#a8342b", brows: BR, crop: BR },
  // Parliament
  mp1: gent("#2b3040", "#4a4b55", { top: "#8b8a86", chops: "#9a978f", brows: "#6d6a64", tie: "#5c1f25" }), mp2: gent("#3a2e28", "#57504a", { full: "#8a5a2c", mustache: "#8a5a2c", brows: "#6b431e", top: "#8a5a2c" }), mp3: gent("#1f2a2a", "#4c5250", { hair: "whiteSides", hairColor: "#e4e2da", brows: "#bdbab0", mustache: "#e4e2da", bushy: true }), mp4: gent("#34343c", "#55555c", { hat: "top", hatColor: "#24242a", mustache: "#2b1d14", brows: "#2b1d14", tie: "#31507a" }), mp5: gent("#40323d", "#4e4a52", { top: "#2b1d14", beard: "#2b1d14", brows: "#2b1d14", round: "#c99a3c" }),
  speaker: { ...L, shirt: "#f4efe2", robe: true, coat: "#1d1c22", pants: "#1d1c22", shoes: "#16161a", wig: true, brows: "#9a968a" },
  // newspaper and street
  print: { shirt: "#e6dfcd", sleeve: "rolled", armCloth: "rolled", pants: "#4a453f", shoes: "#3a2a20", apron: "#5c6470", hat: "paper", mustache: "#5b3319", brows: "#5b3319", crop: "#5b3319" },
  boy: { shirt: "#c9b48a", sleeve: "rolled", armCloth: "rolled", collar: true, work: true, pants: "#5a4a3a", shoes: "#3a2a20", hat: "flat", hatColor: "#7a6748", brows: "#8a5420", crop: "#b9762f" },
  w1: lady("#7d2f3a", "#8d4a3a", { shawl: "#d1b98f", brows: "#5b3319" }), w2: lady("#31586b", "#3a4f63", { brows: "#2b1d14" }), w3: lady("#6a5a8a", "#584a6c", { shawl: "#a89bb8", brows: "#8a5420" }),
  m1: gent("#5a4632", "#4a4540", { hat: "bowler", hatColor: "#3b2f27", mustache: "#5b3319", brows: "#5b3319", tie: "#8a2f2a" }), m2: gent("#2f4a44", "#4b4b46", { hat: "top", hatColor: "#26282a", full: "#9a6a38", mustache: "#9a6a38", brows: "#6b431e" }), m3: { ...L, shirt: "#b9a27a", coat: "#665a48", pants: "#4d4a45", shoes: "#3a2a20", hat: "flat", hatColor: "#4f5a4a", brows: "#2b1d14", scarf: "#3d5a80" },
  // today
  now: { shirt: "#f7f5ef", sleeve: "short", mark: "#16345e", pants: "#3f5f8c", shoes: "#e9e9ea", low: true, top: "#4b2f1d", brows: "#4b2f1d" },
};
export const CAST: Record<string, Outfit> = { ...FRONT, ...Object.fromEntries(Object.entries(FRONT).map(([k, o]) => [`${k}B`, { ...o, back: true, mustache: undefined, hairLow: !o.dress && !o.wig, crop: o.hair ? undefined : o.crop ?? o.top ?? BR }])) };
type Prop = { k: "brush" | "news" | "fold" | "bucket" | "chalk" | "nail" | "cuffs" | "club" | "cane" | "deed" | "rope" | "pump"; h: "l" | "r"; a?: number; g?: Grip };
type Spec = { o: string; s?: Parameters<typeof mk>[1] & { sweat?: boolean; turn?: number; rigid?: boolean; lift?: [number, number]; feet?: 1 | -1; fear?: number }; walk?: number; dir?: 1 | -1; hold?: Prop[] };
export const N_CARDS = (cards as unknown as Spec[]).length;
const rad = Math.PI / 180;
/** where the wrist and the palm really are */
const wrist = (p: Who, side: "l" | "r", seg: [number, number]) => { const u = p.h / 100, d = side === "l" ? -1 : 1, e = [p.x + d * SHEET_SHX * u + Math.sin(d * seg[0] * rad) * ARM_A * u, p.y - SHEET_SHY * u + Math.cos(d * seg[0] * rad) * ARM_A * u], w = [e[0] + Math.sin(d * seg[1] * rad) * ARM_B * u, e[1] + Math.cos(d * seg[1] * rad) * ARM_B * u], a = d * seg[1]; return { w, a, palm: [w[0] + Math.sin(a * rad) * 3.4 * u, w[1] + Math.cos(a * rad) * 3.4 * u] }; };
const S = { stroke: INK, strokeWidth: 1, strokeLinejoin: "round" as const, strokeLinecap: "round" as const };
/** the newspaper of 1875; w, h in body parts */
const Paper: React.FC<{ w: number; h: number }> = ({ w, h }) => <g><path d={`M${-w / 2},${-h / 2} L${w / 2},${-h / 2} L${w / 2},${h / 2} L${-w / 2},${h / 2} Z`} fill="#f0e8d3" {...S} /><text x={0} y={-h * 0.36} fontFamily="Old Standard TT, serif" fontWeight={700} fontSize={h * 0.095} textAnchor="middle" fill={INK} textLength={w * 0.84} lengthAdjust="spacingAndGlyphs">THE DAILY HARBOUR</text><path d={`M${-w * 0.45},${-h * 0.325} L${w * 0.45},${-h * 0.325}`} stroke={INK} strokeWidth={0.35} />
  <text x={0} y={-h * 0.13} fontFamily="Alfa Slab One" fontSize={h * 0.185} textAnchor="middle" fill={INK} textLength={w * 0.88} lengthAdjust="spacingAndGlyphs">VILLAINS!</text><path d={`M${-w * 0.2},${h * 0.16} L${w * 0.24},${h * 0.13} L${w * 0.2},${h * 0.23} L${-w * 0.18},${h * 0.23} Z M${-w * 0.1},${h * 0.15} L${-w * 0.1},${-h * 0.05} M${w * 0.05},${h * 0.14} L${w * 0.05},${-h * 0.07} M${-w * 0.17},${h * 0.02} L${-w * 0.03},${h * 0.02} M${-w * 0.03},${h * 0.0} L${w * 0.13},${h * 0.0}`} fill={INK} stroke={INK} strokeWidth={0.45} />
  {[-1, 1].flatMap((q) => [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => <path key={`${q}${i}`} d={`M${q * w * 0.46},${-h * 0.05 + i * h * 0.055} L${q * w * 0.27},${-h * 0.05 + i * h * 0.055}`} stroke="#5b5448" strokeWidth={0.42} />))}{[0, 1, 2].map((i) => <path key={i} d={`M${-w * 0.24},${h * (0.31 + i * 0.05)} L${w * 0.24},${h * (0.31 + i * 0.05)}`} stroke="#5b5448" strokeWidth={0.42} />)}<path d={`M0,${-h / 2} L0,${h / 2}`} stroke="rgba(0,0,0,.18)" strokeWidth={0.5} /></g>;
const draw = (k: Prop["k"]) => k === "brush" ? <g><path d="M-0.9,7 Q-1.3,2 -0.8,-4 L0.8,-4 Q1.3,2 0.9,7 Z" fill="#b9773c" {...S} strokeWidth={0.8} /><path d="M-2,-4 L2,-4 L2.2,-7.6 L-2.2,-7.6 Z" fill="#c9ccd0" {...S} strokeWidth={0.8} /><path d="M-2.2,-7.6 L2.2,-7.6 Q2.9,-11 1.6,-13.6 Q0,-14.8 -1.6,-13.6 Q-2.9,-11 -2.2,-7.6 Z" fill="#8a6a42" {...S} strokeWidth={0.8} /><path d="M-2.5,-10.6 Q0,-9.4 2.5,-10.6 Q2.5,-12.4 1.6,-13.6 Q0,-14.8 -1.6,-13.6 Q-2.5,-12.4 -2.5,-10.6 Z" fill="#fbf8ee" {...S} strokeWidth={0.6} /></g>
  : k === "fold" ? <g transform="translate(0 -5)"><Paper w={15} h={19} /></g>
  : k === "bucket" ? <g><path d="M-6.4,7.4 Q0,-4.4 6.4,7.4" fill="none" stroke={INK} strokeWidth={1.5} /><path d="M-6.8,7 L6.8,7 L5.2,20 Q0,21.8 -5.2,20 Z" fill="#a8763f" {...S} />{[-3.6, 0, 3.6].map((v) => <path key={v} d={`M${v * 1.05},7.6 L${v * 0.82},20.4`} stroke="rgba(0,0,0,.45)" strokeWidth={0.5} />)}<path d="M-6.5,10 Q0,11.8 6.5,10 M-5.6,17 Q0,18.8 5.6,17" stroke="#3a3c40" strokeWidth={1.4} fill="none" /><ellipse cx={0} cy={7} rx={6.8} ry={1.7} fill="#4e7384" {...S} strokeWidth={0.9} /></g>
  : k === "chalk" ? <path d="M-0.8,1 L-0.8,-6 L0.8,-6 L0.8,1 Z" fill="#fbf9f2" {...S} strokeWidth={0.6} /> : k === "nail" ? <g><path d="M-0.6,2 L-0.45,-6.4 L0,-7.6 L0.45,-6.4 L0.6,2 Z" fill="#aeb4ba" {...S} strokeWidth={0.55} /><path d="M-1.5,2 L1.5,2" stroke={INK} strokeWidth={1.3} /></g>
  : k === "club" ? <path d="M-1.1,6 L-1.5,-15 Q0,-17 1.5,-15 L1.1,6 Z" fill="#4a2f1b" {...S} strokeWidth={0.8} /> : k === "cane" ? <g><path d="M0,0 L0,36" stroke={INK} strokeWidth={2.6} /><path d="M0,0 L0,35.4" stroke="#5a3520" strokeWidth={1.3} /><circle cx={0} cy={-2.4} r={2.5} fill="#e0b44a" {...S} strokeWidth={0.8} /></g>
  : k === "deed" ? <g transform="translate(0 -4)"><path d="M-5.6,-8 L5.6,-8 L5.2,8 L-5.2,8 Z" fill="#f0e6c8" {...S} strokeWidth={0.8} />{[-5, -2.6, -0.2, 2.2].map((v) => <path key={v} d={`M-3.8,${v} L3.8,${v}`} stroke="#6b5a40" strokeWidth={0.5} />)}<circle cx={2.4} cy={5.4} r={1.6} fill="#b3261e" {...S} strokeWidth={0.5} /></g> : null;
export const Man: React.FC<{ p: Who; c: Spec }> = ({ p, c }) => {
  let pose: Pose = mk(p, c.s ?? {}); const u = p.h / 100; pose = { ...pose, softElbow: true, sweat: !!c.s?.sweat, turn: c.s?.turn, rigid: c.s?.rigid, lift: c.s?.lift, feet: c.s?.feet, fear: c.s?.fear ?? (c.s?.mood === "scared" || c.s?.mood === "shock" ? 1 : undefined) };
  if (c.walk !== undefined) { const w = walk(c.walk * u, u, c.dir ?? 1, {}, 41); pose = { ...pose, ll: w.ll, rl: w.rl, bob: w.bob, lean: w.lean, feet: w.feet, ...(c.s?.l ? {} : { la: w.la }), ...(c.s?.r ? {} : { ra: w.ra }) }; }
  const o = CAST[c.o], H = c.hold ?? [], g = (sd: "l" | "r") => wrist(p, sd, (sd === "l" ? pose.la : pose.ra) as [number, number]), ink = Math.max(1.6, 0.95 * u) * 1.0; const two = (k: Prop["k"]) => H.find((q) => q.k === k), A = g("l"), B = g("r");
  const cuffs = two("cuffs"), news = two("news");
  return <g><Sheet2D x={p.x} y={p.y} h={p.h} o={o} pose={pose} />
    <g transform={pose.lean ? `rotate(${pose.lean} ${p.x} ${p.y})` : undefined}><g transform={`translate(0 ${(pose.bob ?? 0) * u})`}>
      {cuffs ? <g>{[A, B].map((q, i) => <g key={i} transform={`translate(${q.w[0]} ${q.w[1]}) rotate(${-q.a}) scale(${u})`}><ellipse cx={0} cy={-0.6} rx={2.9} ry={1.5} fill="none" stroke={INK} strokeWidth={2.3} /><ellipse cx={0} cy={-0.6} rx={2.9} ry={1.5} fill="none" stroke="#c6ccd2" strokeWidth={1.2} /></g>)}{[0.3, 0.5, 0.7].map((k) => { const x = A.w[0] + (B.w[0] - A.w[0]) * k, y = A.w[1] + (B.w[1] - A.w[1]) * k + Math.sin(k * Math.PI) * 1.3 * u; return <ellipse key={k} cx={x} cy={y} rx={1.25 * u} ry={0.8 * u} fill="none" stroke={INK} strokeWidth={1.5 * u} />; })}{[0.3, 0.5, 0.7].map((k) => { const x = A.w[0] + (B.w[0] - A.w[0]) * k, y = A.w[1] + (B.w[1] - A.w[1]) * k + Math.sin(k * Math.PI) * 1.3 * u; return <ellipse key={k} cx={x} cy={y} rx={1.25 * u} ry={0.8 * u} fill="none" stroke="#c6ccd2" strokeWidth={0.7 * u} />; })}</g> : null}
      {news ? <><g transform={`translate(${(A.palm[0] + B.palm[0]) / 2} ${(A.palm[1] + B.palm[1]) / 2 - 3 * u}) rotate(${news.a ?? 0}) scale(${u})`}><Paper w={Math.hypot(B.palm[0] - A.palm[0], B.palm[1] - A.palm[1]) / u} h={24} /></g>{(["l", "r"] as const).map((sd) => { const q = sd === "l" ? A : B; return <Hand key={sd} x={q.w[0]} y={q.w[1]} ang={q.a} side={sd} u={u * 1.2} ink={ink} skin={o.gloves ?? "#38383e"} grip="fist" />; })}</> : null}
      {H.filter((q) => q.k !== "cuffs" && q.k !== "news").map((q, i) => { const z = q.h === "l" ? A : B; return <g key={i}><g transform={`translate(${z.palm[0]} ${z.palm[1]}) rotate(${q.a ?? 0}) scale(${u})`}>{draw(q.k)}</g><Hand x={z.w[0]} y={z.w[1]} ang={z.a} side={q.h} u={u * 1.2} ink={ink} skin={o.gloves ?? "#38383e"} grip={q.g ?? "fist"} /></g>; })}
    </g></g></g>;
};
export const PliCards: React.FC = () => { const c = (cards as unknown as Spec[])[Math.min(useCurrentFrame(), Math.max(0, N_CARDS - 1))]; return c ? <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill><svg width={920} height={1280}><Man p={{ x: 460, y: 1235, h: 1000 }} c={c} /></svg></AbsoluteFill></InkScale.Provider></StickLook.Provider> : null; };
/** everybody side by side (check picture) */
export const PliSheet: React.FC = () => { const P: Spec[] = [
  { o: "sam", s: { mood: "sad", l: [-3, 40], r: [3, 40] }, hold: [{ k: "cuffs", h: "l" }] }, { o: "ned", s: { mood: "worry", l: [-15, 42], lh: "fist" }, hold: [{ k: "bucket", h: "l" }] }, { o: "old", s: { mood: "flat" } }, { o: "tom", s: { mood: "scared" } }, { o: "jim", s: { mood: "angry", r: [18, 88], er: "up" }, hold: [{ k: "chalk", h: "r" }] }, { o: "bob", s: { r: [16, 44] }, hold: [{ k: "club", h: "r", a: 10 }] }, { o: "bob2", walk: 20, dir: 1, s: {} },
  { o: "owner", s: { mood: "smirk", r: [17, 40] }, hold: [{ k: "cane", h: "r" }] }, { o: "plim", s: { mood: "angry" } }, { o: "plim", s: { mood: "angry", fear: 1.5, r: [30, 74], rh: "point" } }, { o: "plim", s: { look: [-.5, .2], l: [-24, 66] }, hold: [{ k: "brush", h: "l", a: -40 }] }, { o: "plimB", s: {} }, { o: "widow", s: { mood: "sad" } }, { o: "widowB", s: {} },
  { o: "childB", s: {} }, { o: "child", s: { mood: "sad" } }, { o: "mp1", s: { mood: "shock" } }, { o: "mp2", s: { mood: "angry" } }, { o: "mp3", s: { mood: "o" } }, { o: "mp4", s: {} }, { o: "mp5", s: { mood: "shock" } },
  { o: "speaker", s: { mood: "o" } }, { o: "print", s: { mood: "flat" } }, { o: "boy", s: { mood: "grin", r: [18, 90], er: "up" }, hold: [{ k: "fold", h: "r", a: 8 }] }, { o: "w1", s: { mood: "angry", l: [-13, 56], r: [13, 56] }, hold: [{ k: "news", h: "l" }] }, { o: "m1", s: { mood: "angry", l: [-14, 56], r: [14, 56] }, hold: [{ k: "news", h: "l" }] }, { o: "m2", s: {} }, { o: "now", s: { mood: "flat" } }];
  return <StickLook.Provider value="v1.1"><InkScale.Provider value={V2_INK}><AbsoluteFill style={{ background: "#b9c2c4" }}><svg width={2000} height={1800}>{P.map((c, i) => <Man key={i} c={c} p={{ x: 145 + (i % 7) * 285, y: 430 + Math.floor(i / 7) * 445, h: c.o.startsWith("child") ? 250 : 335 }} />)}</svg></AbsoluteFill></InkScale.Provider></StickLook.Provider>; };
