// "Sheet" character (Arghya's character sheet, 2026-12-25): big round cream head, solid dot eyes, thin black stick
// arms with dark gloves, filled trousers, laced boots, hi-vis vest and ribbed bobble beanie.
// Same placement as Stick2D: feet point (x,y), pixel height h (top of head, hat not counted).
import React from "react";
import { Hand, INK, Outfit, Pose } from "./flat2d";

type P = [number, number];
type Seg = [number, number];
export const SHEET_SHX = 8.5, SHEET_SHY = 66, ARM_A = 15, ARM_B = 14;
const GLOVE = "#38383e", ARM = "#19171a", SKIN = "#f8d9b9";
const rad = (d: number) => (d * Math.PI) / 180;
const pt = (x: number, y: number, a: number, l: number): P => [x + Math.sin(rad(a)) * l, y + Math.cos(rad(a)) * l];
export const mixHex = (hex: string, k: number) => { // k>0 toward white, k<0 toward black
  const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.round(k >= 0 ? v + (255 - v) * k : v * (1 + k)));
  return `#${c.map((v) => v.toString(16).padStart(2, "0")).join("")}`;
};

/** arm angles that put the WRIST at screen point (tx,ty) on a sheet character */
export const sheetReach = (p: { x: number; y: number; h: number }, side: "l" | "r", tx: number, ty: number, bob = 0, elbow: "down" | "up" = "down"): Seg => {
  const u = p.h / 100, sd = side === "l" ? -1 : 1, sx = p.x + sd * SHEET_SHX * u, sy = p.y - SHEET_SHY * u + bob * u;
  const len = (ARM_A + ARM_B) * u, dx = tx - sx, dy = ty - sy, d = Math.hypot(dx, dy), a = (Math.atan2(dx, dy) * 180) / Math.PI;
  const b = (d >= len ? 0 : (Math.acos(Math.min(1, d / len)) * 180) / Math.PI) * (elbow === "down" ? -(Math.sign(a) || 1) : 1);
  return [sd * (a + b), sd * (a - b)];
};

export const Sheet2D: React.FC<{ x: number; y: number; h: number; o: Outfit; pose?: Pose }> = ({ x, y, h, o, pose = {} }) => {
  const u = h / 100, bob = pose.bob ?? 0, ink = Math.max(1.6, 0.95 * u), id = React.useId().replace(/[^a-zA-Z0-9]/g, "");
  const Y = (v: number) => y - v * u + bob * u; // height above the feet, in u
  const X = (v: number) => x + v * u;
  const R = 13.8 * u, hy = Y(86), lean = pose.lean ?? 0;
  const S = { stroke: INK, strokeWidth: ink, strokeLinejoin: "round" as const, strokeLinecap: "round" as const };
  const skin = o.skin ?? SKIN;
  const mood = pose.mood ?? "smile", [lx, ly] = pose.look ?? [0, 0];

  /* ---------- legs + boots ---------- */
  const ll = pose.ll ?? [2, 0], rl = pose.rl ?? [2, 0], LG = 20.5 * u;
  const lh: P = [X(-4.6), Y(41)], rh: P = [X(4.6), Y(41)];
  const sq = pose.rigid ? 0 : bob * u * 0.5, [fl, fr] = pose.lift ?? [0, 0];
  const lk = pt(lh[0], lh[1], -ll[0], LG), lf = pt(lk[0], lk[1], -ll[1], LG - sq - fl * u);
  const rk = pt(rh[0], rh[1], rl[0], LG), rf = pt(rk[0], rk[1], rl[1], LG - sq - fr * u);
  const leg = (a: P, b: P, c: P) => { const d = `M${a[0]},${a[1]} L${b[0]},${b[1]} L${c[0]},${c[1] - 5 * u}`;
    if (o.dress) return <path d={d} stroke={ARM} strokeWidth={3 * u} fill="none" strokeLinejoin="round" />;
    return <><path d={d} stroke={INK} strokeWidth={6.6 * u + ink * 1.6} fill="none" strokeLinejoin="round" /><path d={d} stroke={o.pants} strokeWidth={6.6 * u} fill="none" strokeLinejoin="round" />
      <path d={d} stroke="rgba(0,0,0,.16)" strokeWidth={1.8 * u} fill="none" transform={`translate(${2 * u} 0)`} /></>; };
  const low = (f: P, dir: number) => <g transform={`translate(${f[0]} ${f[1] - 2.4 * u}) scale(${(dir < 0 ? -1 : 1) * u} ${u})`} strokeLinejoin="round" strokeLinecap="round">
    {o.dress ? null : <><path d="M-3.4,-11 L-3.4,-2.6 L3.5,-2.6 L3.4,-11 Z" fill={o.pants} /><path d="M-3.5,-10.4 L-3.5,-2.6 L3.7,-2.6 L3.5,-10.4" fill="none" stroke={INK} strokeWidth={ink / u * 0.8} /></>}
    <path d="M-4,2 L-4.1,-2.4 Q-3.9,-4 -2.4,-3.9 L1.6,-3.9 Q4.4,-3.4 6.6,-1.9 Q9,-0.6 9,2 Z" fill={o.shoes} stroke={INK} strokeWidth={ink / u} /><path d="M-4.3,1.6 L9.2,1.6 L9.2,3.4 L-2.2,3.4 L-2.2,2.9 L-4.3,3.4 Z" fill={mixHex(o.shoes, -0.5)} stroke={INK} strokeWidth={ink / u * 0.8} />
    <path d="M4.6,-2.6 Q3.8,-0.6 5,1.2 M0.4,-3 l1.8,1 M1.8,-3.2 l1.8,1" stroke={mixHex(o.shoes, 0.35)} strokeWidth={0.55} fill="none" /></g>;
  const boot = (f: P, dir: number) => o.low ? low(f, dir) : <g transform={`translate(${f[0]} ${f[1] - 2.4 * u}) scale(${(dir < 0 ? -1 : 1) * u} ${u})`} strokeLinejoin="round" strokeLinecap="round">
    <path d="M-4,2 L-3.8,-8.8 Q-3.8,-10 -2.6,-10 L2.6,-10 Q3.8,-10 3.8,-8.8 L3.9,-4.4 Q8,-3.6 8.4,-0.2 L8.4,2 Z" fill={o.shoes} stroke={INK} strokeWidth={ink / u} />
    <path d="M-4.3,1.4 L8.6,1.4 Q9.2,1.6 9.1,2.6 Q9,3.6 8,3.6 L-3.6,3.6 Q-4.6,3.6 -4.3,1.4 Z" fill={mixHex(o.shoes, -0.45)} stroke={INK} strokeWidth={ink / u} />
    <path d="M-3.6,-8 L3.6,-8" stroke={mixHex(o.shoes, -0.4)} strokeWidth={0.8} fill="none" />
    {[-6.4, -4.6, -2.8, -1].map((v) => <path key={v} d={`M-0.6,${v} L3.4,${v - 0.3}`} stroke={INK} strokeWidth={0.65} />)}
    <path d="M-2.5,-6.8 L-2.5,-0.8" stroke="rgba(255,255,255,.25)" strokeWidth={1.1} />
    <path d="M5,-3 Q3.8,-0.8 5.6,1.2" stroke={mixHex(o.shoes, -0.4)} strokeWidth={0.6} fill="none" /></g>;

  /* ---------- torso ---------- */
  const coat = o.dress ? undefined : o.coat ?? o.jacket, front = !o.back, hiVis = !!o.stripe && !!o.vest, overall = !!o.vest && !o.stripe && !coat;
  const botU = o.gown ? 4.5 : o.dress ? 21 : o.trench ? 24 : o.coat ? 29 : 40, wb = o.gown ? 18 : o.dress ? 15 : o.trench ? 13.6 : o.coat ? 12.5 : 10.6;
  const torso = `M${X(-4.8)},${Y(71.5)} Q${X(-8.8)},${Y(70.6)} ${X(-9.1)},${Y(65.5)} L${X(-wb)},${Y(botU)} Q${x},${Y(botU - 1.6)} ${X(wb)},${Y(botU)} L${X(9.1)},${Y(65.5)} Q${X(8.8)},${Y(70.6)} ${X(4.8)},${Y(71.5)} Z`;
  const base = o.dress ?? coat ?? o.shirt;
  const PIN = (cx: number, cy: number, w: number) => { const hh = w * 0.66, a = X(cx), b = Y(cy), q = w * u, r = hh * u, id2 = `f${id}`; const R4 = (c: string, x0: number, y0: number, w0: number, h0: number) => <rect x={a + x0 * q} y={b + y0 * r} width={w0 * q} height={h0 * r} fill={c} />;
    const star = (sx: number, sy: number, rr: number) => <circle key={`${sx}${sy}`} cx={a + sx * q} cy={b + sy * r} r={rr * q} fill="#fff" />;
    return <g><clipPath id={id2}><rect x={a} y={b} width={q} height={r} rx={0.4 * u} /></clipPath><rect x={a - 0.5 * u} y={b - 0.5 * u} width={q + u} height={r + u} rx={0.7 * u} fill="#e3b64a" stroke={INK} strokeWidth={ink * 0.55} /><g clipPath={`url(#${id2})`}>
      {o.flag === "NG" ? <>{R4("#fff", 0, 0, 1, 1)}{R4("#0a8a4a", 0, 0, 1 / 3, 1)}{R4("#0a8a4a", 2 / 3, 0, 1 / 3, 1)}</> : null}
      {o.flag === "CH" ? <>{R4("#d8232a", 0, 0, 1, 1)}{R4("#fff", 0.42, 0.18, 0.16, 0.64)}{R4("#fff", 0.29, 0.39, 0.42, 0.22)}</> : null}
      {o.flag === "BR" ? <>{R4("#119b46", 0, 0, 1, 1)}<path d={`M${a + 0.5 * q},${b + 0.1 * r} L${a + 0.92 * q},${b + 0.5 * r} L${a + 0.5 * q},${b + 0.9 * r} L${a + 0.08 * q},${b + 0.5 * r} Z`} fill="#fedf00" /><circle cx={a + 0.5 * q} cy={b + 0.5 * r} r={0.17 * q} fill="#17307f" /><path d={`M${a + 0.34 * q},${b + 0.47 * r} Q${a + 0.52 * q},${b + 0.42 * r} ${a + 0.66 * q},${b + 0.58 * r}`} stroke="#fff" strokeWidth={0.035 * q} fill="none" /></> : null}
      {o.flag === "US" ? <>{R4("#fff", 0, 0, 1, 1)}{[0, 2, 4, 6].map((i) => <rect key={i} x={a} y={b + (i / 7) * r} width={q} height={r / 7} fill="#c0202f" />)}{R4("#26386e", 0, 0, 0.44, 4 / 7)}{[0.07, 0.17, 0.27, 0.37].flatMap((sx) => [0.1, 0.28, 0.46].map((sy) => star(sx, sy, 0.02)))}</> : null}
      {o.flag === "GB" ? <>{R4("#1d2f6f", 0, 0, 1, 1)}<path d={`M${a},${b} l${q},${r} M${a + q},${b} l${-q},${r}`} stroke="#fff" strokeWidth={0.15 * q} /><path d={`M${a},${b} l${q},${r} M${a + q},${b} l${-q},${r}`} stroke="#c8202f" strokeWidth={0.055 * q} />{R4("#fff", 0.38, 0, 0.24, 1)}{R4("#fff", 0, 0.32, 1, 0.36)}{R4("#c8202f", 0.43, 0, 0.14, 1)}{R4("#c8202f", 0, 0.4, 1, 0.2)}</> : null}
    </g></g>; };
  const clothes = <g>
    <path d={torso} fill={base} stroke="none" />
    <g clipPath={`url(#t${id})`}>
      {hiVis ? <>
        <rect x={X(-14)} y={Y(73)} width={28 * u} height={18 * u} fill={o.vest} />
        <rect x={X(-14)} y={Y(55.5)} width={28 * u} height={18 * u} fill={mixHex(o.shirt, 0.04)} />
        {[-6.6, 4.7].map((v) => <rect key={v} x={X(v)} y={Y(73)} width={1.9 * u} height={18 * u} fill={o.stripe} stroke={INK} strokeWidth={ink * 0.4} />)}
        <rect x={X(-14)} y={Y(56.8)} width={28 * u} height={2.7 * u} fill={o.stripe} stroke={INK} strokeWidth={ink * 0.45} />
        {/* open front: the dark shirt shows between the two halves */}
        <path d={`M${X(-3.8)},${Y(72)} L${X(3.8)},${Y(72)} L${X(1.7)},${Y(61)} L${X(2.1)},${Y(37)} L${X(-2.1)},${Y(37)} L${X(-1.7)},${Y(61)} Z`} fill={o.shirt} {...S} strokeWidth={ink * 0.7} />
      </> : null}
      {o.work && !coat ? (o.back ? <><path d={`M${X(-9)},${Y(63.4)} Q${x},${Y(60.6)} ${X(9)},${Y(63.4)}`} stroke="rgba(0,0,0,.35)" strokeWidth={ink * 0.6} fill="none" /><path d={`M${X(-4.8)},${Y(73)} Q${x},${Y(67.4)} ${X(4.8)},${Y(73)} L${X(4.8)},${Y(76)} L${X(-4.8)},${Y(76)} Z`} fill={mixHex(o.shirt, 0.1)} {...S} strokeWidth={ink * 0.6} /></>
        : <><path d={`M${x},${Y(67)} L${x},${Y(40)}`} stroke="rgba(0,0,0,.45)" strokeWidth={ink * 0.7} />{[62, 56, 50].map((v) => <circle key={v} cx={X(0)} cy={Y(v)} r={0.62 * u} fill={mixHex(o.shirt, -0.45)} />)}
          {[-1, 1].map((k) => <g key={k}><path d={`M${X(k * 2.4)},${Y(61)} h${k * 5 * u} v${6.4 * u} l${-k * 2.5 * u},${1.0 * u} l${-k * 2.5 * u},${-1.0 * u} Z`} fill={mixHex(o.shirt, -0.07)} {...S} strokeWidth={ink * 0.45} /><path d={`M${X(k * 2.2)},${Y(61.3)} h${k * 5.4 * u} v${2.0 * u} l${-k * 2.7 * u},${0.9 * u} l${-k * 2.7 * u},${-0.9 * u} Z`} fill={mixHex(o.shirt, 0.06)} {...S} strokeWidth={ink * 0.45} /></g>)}
          <path d={`M${X(-2.6)},${Y(73)} L${x},${Y(67)} L${X(2.6)},${Y(73)} Z`} fill={skin} {...S} strokeWidth={ink * 0.5} />{[-1, 1].map((k) => <path key={k} d={`M${X(k * 2.4)},${Y(73)} L${X(k * 6.6)},${Y(70.4)} L${X(k * 4.6)},${Y(65.6)} L${X(k * 0.1)},${Y(67.6)} Z`} fill={mixHex(o.shirt, 0.14)} {...S} strokeWidth={ink * 0.6} />)}</>) : null}
      {overall ? <>
        <path d={`M${X(-6.4)},${Y(60)} L${X(6.4)},${Y(60)} L${X(6.8)},${Y(52)} L${X(14)},${Y(51)} L${X(14)},${Y(36)} L${X(-14)},${Y(36)} L${X(-14)},${Y(51)} L${X(-6.8)},${Y(52)} Z`} fill={o.vest} {...S} strokeWidth={ink * 0.7} />
        {[-1, 1].map((s) => <g key={s}><path d={`M${X(s * 5.6)},${Y(60)} L${X(s * 6.6)},${Y(72)}`} stroke={o.vest} strokeWidth={2.4 * u} /><circle cx={X(s * 5.4)} cy={Y(58)} r={1 * u} fill="#d8b860" stroke={INK} strokeWidth={ink * 0.4} /></g>)}
        <path d={`M${x},${Y(71)} L${x},${Y(61)}`} stroke="rgba(0,0,0,.3)" strokeWidth={ink * 0.7} />
      </> : null}
      {o.stripes ? [-12.5, -9.9, -7.3, -4.7, -2.1, 2.1, 4.7, 7.3, 9.9, 12.5].map((v) => <path key={v} d={`M${X(v * 0.78)},${Y(72)} L${X(v)},${Y(botU - 2)}`} stroke={o.stripes} strokeWidth={0.42 * u} />) : null}
      {coat && o.back ? <>
        <path d={`M${x},${Y(69)} L${x},${Y(botU - 2)}`} stroke="rgba(0,0,0,.4)" strokeWidth={ink * 0.7} />
        <path d={`M${X(-5.4)},${Y(73)} Q${x},${Y(64.6)} ${X(5.4)},${Y(73)} L${X(5.4)},${Y(76)} L${X(-5.4)},${Y(76)} Z`} fill={mixHex(coat, 0.1)} {...S} strokeWidth={ink * 0.6} />
        {[-1, 1].map((s) => <path key={s} d={`M${X(s * 8.6)},${Y(63)} Q${X(s * 6.6)},${Y(54)} ${X(s * 7.4)},${Y(44)}`} stroke="rgba(0,0,0,.25)" strokeWidth={ink * 0.6} fill="none" />)}
      </> : null}
      {coat && front ? <>
        <path d={`M${X(-4)},${Y(72)} L${x},${Y(65)} L${X(4)},${Y(72)} Z`} fill={o.shirt} {...S} strokeWidth={ink * 0.7} />
        <path d={`M${x},${Y(65)} L${x},${Y(botU - 2)}`} stroke="rgba(0,0,0,.45)" strokeWidth={ink * 0.7} />
        {(o.robe || o.apron || o.trench ? [] : o.suit ? [47, 41] : [59, 51, 43]).map((v) => <circle key={v} cx={X(1.8)} cy={Y(v)} r={1 * u} fill="#e8e2d4" stroke={INK} strokeWidth={ink * 0.4} />)}
      </> : null}
      {o.suit && coat && front ? <>
        <path d={`M${X(-3.4)},${Y(72.5)} L${x},${Y(52)} L${X(3.4)},${Y(72.5)} Z`} fill={o.shirt} {...S} strokeWidth={ink * 0.6} />
        {o.tie ? <path d={`M${X(-1.4)},${Y(70.4)} L${X(1.4)},${Y(70.4)} L${X(0.9)},${Y(68)} L${X(1.7)},${Y(56)} L${x},${Y(52.8)} L${X(-1.7)},${Y(56)} L${X(-0.9)},${Y(68)} Z`} fill={o.tie} {...S} strokeWidth={ink * 0.55} /> : null}
        {[-1, 1].map((s) => <path key={s} d={`M${X(s * 3.2)},${Y(72.6)} L${X(s * 7.4)},${Y(67.4)} L${X(s * 5.2)},${Y(65.6)} L${X(s * 6.2)},${Y(63.8)} L${x},${Y(51)} L${X(s * 0.3)},${Y(53.5)} Z`} fill={mixHex(coat, 0.1)} {...S} strokeWidth={ink * 0.6} />)}
        {o.badge ? null : <path d={`M${X(4.6)},${Y(60)} l${3.4 * u},${-0.5 * u}`} stroke="#f3efe6" strokeWidth={1.1 * u} />}
        {[-1, 1].map((s) => <path key={s} d={`M${X(s * 4.2)},${Y(46.4)} l${s * 4.6 * u},${-0.5 * u}`} stroke="rgba(0,0,0,.5)" strokeWidth={ink * 0.7} />)}
      </> : null}
      {o.trench && coat ? <>
        {[-1, 1].map((s) => <path key={`w${s}`} d={`M${X(s * 5.2)},${Y(70.4)} L${X(s * 10.5)},${Y(66)} L${X(s * 10)},${Y(58.5)} Q${X(s * 7)},${Y(57.6)} ${X(s * 4.4)},${Y(60)} Z`} fill={mixHex(coat, 0.06)} {...S} strokeWidth={ink * 0.45} />)}
        <path d={`M${X(-3.6)},${Y(72.5)} L${x},${Y(59)} L${X(3.6)},${Y(72.5)} Z`} fill={o.shirt} {...S} strokeWidth={ink * 0.6} />
        {o.tie ? <path d={`M${X(-1.3)},${Y(70.4)} L${X(1.3)},${Y(70.4)} L${X(0.8)},${Y(68.2)} L${X(1.3)},${Y(62)} L${x},${Y(59.4)} L${X(-1.3)},${Y(62)} L${X(-0.8)},${Y(68.2)} Z`} fill={o.tie} {...S} strokeWidth={ink * 0.5} /> : null}
        {[-1, 1].map((s) => <path key={s} d={`M${X(s * 3.2)},${Y(73)} L${X(s * 8.4)},${Y(67.6)} L${X(s * 5.9)},${Y(64.6)} L${X(s * 6.6)},${Y(62.6)} L${X(s * 0.4)},${Y(55)} L${X(s * -0.6)},${Y(58.4)} Z`} fill={mixHex(coat, 0.14)} {...S} strokeWidth={ink * 0.6} />)}
        <path d={`M${X(-3)},${Y(54)} L${X(-3.6)},${Y(botU - 2)}`} stroke="rgba(0,0,0,.45)" strokeWidth={ink * 0.7} />
        {[52.4, 37.6, 31.4].flatMap((v) => [-5.6, 2.6].map((h2) => <circle key={`${v}${h2}`} cx={X(h2)} cy={Y(v)} r={0.95 * u} fill="#6b4a2a" stroke={INK} strokeWidth={ink * 0.4} />))}
        <rect x={X(-15)} y={Y(47.4)} width={30 * u} height={4 * u} fill={mixHex(coat, -0.18)} {...S} strokeWidth={ink * 0.6} /><rect x={X(-2.6)} y={Y(48)} width={4.6 * u} height={5.2 * u} rx={0.6 * u} fill="none" stroke={INK} strokeWidth={2 * u} /><rect x={X(-2.6)} y={Y(48)} width={4.6 * u} height={5.2 * u} rx={0.6 * u} fill="none" stroke="#c89a4a" strokeWidth={1.1 * u} />
        {[-1, 1].map((s) => <path key={s} d={`M${X(s * 7)},${Y(40.5)} l${s * 3.6 * u},${3.6 * u}`} stroke="rgba(0,0,0,.5)" strokeWidth={ink * 0.9} />)}
      </> : null}
      {o.dress ? <>
        <path d={`M${X(-3.6)},${Y(73)} Q${x},${Y(63.5)} ${X(3.6)},${Y(73)} Z`} fill={front ? skin : o.dress} {...S} strokeWidth={ink * 0.6} />
        <path d={`M${X(-12)},${Y(50)} Q${x},${Y(46.6)} ${X(12)},${Y(50)} L${X(12)},${Y(46.6)} Q${x},${Y(43.2)} ${X(-12)},${Y(46.6)} Z`} fill={mixHex(o.dress, -0.16)} {...S} strokeWidth={ink * 0.5} />
        {[-8.4, -4.2, 0.4, 4.6, 8.6].map((v) => <path key={v} d={`M${X(v * 0.62)},${Y(44.6)} Q${X(v * 0.9)},${Y(34)} ${X(v * 1.25)},${Y(botU - 1)}`} stroke="rgba(90,60,20,.28)" strokeWidth={ink * 0.7} fill="none" />)}
      </> : null}
      {o.patches ? <g>{([[-7.4, 50, 6, 6.4, -8, "#8d5a34"], [3.6, 40, 5.6, 5.2, 7, "#5f6b4a"], [4.6, 58, 4.4, 4.2, -10, "#a7763f"]] as [number, number, number, number, number, string][]).map(([a, b, w, hh, r, c]) =>
        <g key={b} transform={`rotate(${r} ${X(a)} ${Y(b)})`}><rect x={X(a)} y={Y(b)} width={w * u} height={hh * u} fill={c} {...S} strokeWidth={ink * 0.5} /><rect x={X(a + 0.6)} y={Y(b - 0.6)} width={(w - 1.2) * u} height={(hh - 1.2) * u} fill="none" stroke="#f0e2c4" strokeWidth={ink * 0.5} strokeDasharray={`${1.1 * u} ${0.8 * u}`} /></g>)}</g> : null}
      {o.robe && coat ? <>{[-7, -3.6, 3.6, 7].map((v) => <path key={v} d={`M${X(v * 0.75)},${Y(69)} Q${X(v)},${Y(52)} ${X(v * 1.35)},${Y(botU - 2)}`} stroke="rgba(255,255,255,.14)" strokeWidth={1.1 * u} fill="none" />)}
        <path d={`M${X(-2.6)},${Y(71.5)} L${x},${Y(68)} L${X(2.6)},${Y(71.5)} L${X(1.8)},${Y(62)} L${x},${Y(60.8)} L${X(-1.8)},${Y(62)} Z`} fill="#f7f4ec" {...S} strokeWidth={ink * 0.6} /></> : null}
      {o.hoops && !coat ? [68, 63.6, 59.2, 54.8, 50.4, 46, 41.6].map((v) => <path key={v} d={`M${X(-14)},${Y(v)} Q${x},${Y(v - 1.6)} ${X(14)},${Y(v)}`} stroke={o.hoops} strokeWidth={1.9 * u} fill="none" />) : null}
      {o.jersey && !coat ? <>{[-7.5, -5, -2.5, 0, 2.5, 5, 7.5].map((v) => <path key={v} d={`M${X(v)},${Y(44.6)} L${X(v * 1.06)},${Y(40)}`} stroke="rgba(0,0,0,.35)" strokeWidth={ink * 0.5} />)}<path d={`M${X(-12)},${Y(45)} Q${x},${Y(43.4)} ${X(12)},${Y(45)}`} stroke="rgba(0,0,0,.4)" strokeWidth={ink * 0.6} fill="none" /><path d={`M${X(-5)},${Y(74)} L${X(-4.9)},${Y(70.6)} Q${x},${Y(67)} ${X(4.9)},${Y(70.6)} L${X(5)},${Y(74)} Z`} fill={mixHex(o.shirt, 0.1)} {...S} strokeWidth={ink * 0.6} /></> : null}
      {o.mark && front && !coat ? <g><circle cx={x} cy={Y(56)} r={4.3 * u} fill="none" stroke={o.mark} strokeWidth={1.35 * u} /><rect x={X(-7)} y={Y(56.7)} width={14 * u} height={1.4 * u} fill={o.mark} /></g> : null}
      {o.apron ? <><path d={`M${X(-5)},${Y(66)} L${X(5)},${Y(66)} L${X(6)},${Y(55)} L${X(14)},${Y(52)} L${X(14)},${Y(26)} L${X(-14)},${Y(26)} L${X(-14)},${Y(52)} L${X(-6)},${Y(55)} Z`} fill={o.apron} {...S} strokeWidth={ink * 0.7} />
        {[-1, 1].map((s) => <path key={s} d={`M${X(s * 4.6)},${Y(66)} L${X(s * 4)},${Y(73)}`} stroke={o.apron} strokeWidth={1.7 * u} />)}<path d={`M${X(-3)},${Y(49)} h${6 * u} v${5 * u} h${-6 * u} Z`} fill="none" stroke="rgba(0,0,0,.35)" strokeWidth={ink * 0.6} /></> : null}
      {o.turnout ? [62, 47, 34].map((v) => <g key={v}><rect x={X(-15)} y={Y(v)} width={30 * u} height={2.7 * u} fill={o.turnout} stroke={INK} strokeWidth={ink * 0.4} /></g>) : null}
      <path d={`M${X(5.6)},${Y(73)} L${X(14)},${Y(73)} L${X(14)},${Y(botU - 3)} L${X(7.4)},${Y(botU - 3)} Z`} fill="rgba(0,0,0,.14)" />
    </g>
    <path d={torso} fill="none" {...S} strokeWidth={ink * 1.15} />
    {o.work && !coat ? <g><rect x={X(-10.4)} y={Y(43)} width={20.8 * u} height={3.1 * u} fill="#4a3320" {...S} strokeWidth={ink * 0.6} />{o.back ? null : <rect x={X(-1.9)} y={Y(43.4)} width={3.8 * u} height={3.9 * u} rx={0.5 * u} fill="#d2b36a" {...S} strokeWidth={ink * 0.5} />}</g> : null}
    {o.police ? <g><rect x={X(-11)} y={Y(49.6)} width={22 * u} height={3.4 * u} fill="#15161b" {...S} strokeWidth={ink * 0.6} />{front ? <rect x={X(-2.1)} y={Y(50.1)} width={4.2 * u} height={4.3 * u} rx={0.5 * u} fill="#cfd3d8" {...S} strokeWidth={ink * 0.5} /> : null}<path d={`M${X(-4.9)},${Y(74)} L${X(-5)},${Y(69.8)} Q${x},${Y(66.6)} ${X(5)},${Y(69.8)} L${X(4.9)},${Y(74)} Z`} fill={mixHex(base, 0.1)} {...S} strokeWidth={ink * 0.6} />{front ? [-3, 3].map((v) => <circle key={v} cx={X(v)} cy={Y(70.6)} r={0.6 * u} fill="#dfe3e8" />) : null}</g> : null}
    {o.shawl ? <g><path d={front ? `M${X(-4.4)},${Y(73)} Q${X(-10.6)},${Y(70.6)} ${X(-12.2)},${Y(58)} L${X(-3)},${Y(50)} L${x},${Y(60)} L${X(3)},${Y(50)} L${X(12.2)},${Y(58)} Q${X(10.6)},${Y(70.6)} ${X(4.4)},${Y(73)} L${x},${Y(64)} Z` : `M${X(-4.8)},${Y(74)} Q${X(-11)},${Y(71)} ${X(-12.6)},${Y(58)} L${x},${Y(41)} L${X(12.6)},${Y(58)} Q${X(11)},${Y(71)} ${X(4.8)},${Y(74)} Q${x},${Y(70)} ${X(-4.8)},${Y(74)} Z`} fill={o.shawl} {...S} strokeWidth={ink * 0.9} />
      {[-0.78, -0.5, -0.2, 0.2, 0.5, 0.78].map((v) => { const yy = front ? 58 - 8 * (1 - Math.abs(v)) * 1.05 : 58 - 17 * (1 - Math.abs(v)); return <path key={v} d={`M${X(v * 12.2)},${Y(yy)} l${v * 0.9 * u},${3 * u}`} stroke={mixHex(o.shawl!, 0.25)} strokeWidth={ink * 0.7} strokeLinecap="round" />; })}<path d={front ? `M${X(-8.6)},${Y(68)} Q${X(-8)},${Y(60)} ${X(-3.4)},${Y(53)} M${X(8.6)},${Y(68)} Q${X(8)},${Y(60)} ${X(3.4)},${Y(53)}` : `M${X(-9)},${Y(67)} L${x},${Y(48)} L${X(9)},${Y(67)}`} stroke={mixHex(o.shawl!, 0.18)} strokeWidth={ink * 0.7} fill="none" /></g> : null}
    {o.pack ? (o.back ? <g><path d={`M${X(-8.6)},${Y(72)} Q${X(-10.6)},${Y(70)} ${X(-10.6)},${Y(64)} L${X(-11)},${Y(47.5)} Q${X(-11)},${Y(44.6)} ${X(-8)},${Y(44.6)} L${X(8)},${Y(44.6)} Q${X(11)},${Y(44.6)} ${X(11)},${Y(47.5)} L${X(10.6)},${Y(64)} Q${X(10.6)},${Y(70)} ${X(8.6)},${Y(72)} Z`} fill={o.pack} {...S} />
        <path d={`M${X(-10.4)},${Y(70)} Q${x},${Y(74.6)} ${X(10.4)},${Y(70)} L${X(10.2)},${Y(60)} Q${x},${Y(56.6)} ${X(-10.2)},${Y(60)} Z`} fill={mixHex(o.pack, 0.1)} {...S} strokeWidth={ink * 0.8} /><rect x={X(-6)} y={Y(55)} width={12 * u} height={8 * u} rx={1 * u} fill={mixHex(o.pack, -0.08)} {...S} strokeWidth={ink * 0.6} />
        {[-4.4, 4.4].map((v) => <g key={v}><path d={`M${X(v)},${Y(66)} L${X(v)},${Y(53)}`} stroke="#5b3d22" strokeWidth={1.5 * u} /><rect x={X(v - 1.1)} y={Y(58.4)} width={2.2 * u} height={1.9 * u} fill="#cfae62" {...S} strokeWidth={ink * 0.35} /></g>)}
        <g><rect x={X(-11.6)} y={Y(76.4)} width={23.2 * u} height={5.6 * u} rx={2.8 * u} fill={mixHex(o.pack, -0.22)} {...S} strokeWidth={ink * 0.9} />{[-6, 6].map((v) => <path key={v} d={`M${X(v)},${Y(76.2)} v${5.2 * u}`} stroke="#5b3d22" strokeWidth={1.4 * u} />)}</g></g>
      : <g>{[-1, 1].map((k) => <g key={k}><path d={`M${X(k * 6.2)},${Y(71.6)} Q${X(k * 7.0)},${Y(60)} ${X(k * 8.6)},${Y(50)}`} stroke={INK} strokeWidth={2.5 * u + ink * 0.9} fill="none" /><path d={`M${X(k * 6.2)},${Y(71.6)} Q${X(k * 7.0)},${Y(60)} ${X(k * 8.6)},${Y(50)}`} stroke={mixHex(o.pack, 0.02)} strokeWidth={2.5 * u} fill="none" /><rect x={X(k * 7.0) - 1.5 * u} y={Y(61.4)} width={3 * u} height={2 * u} fill="#cfae62" {...S} strokeWidth={ink * 0.35} /></g>)}</g>) : null}
    {o.trench ? [-1, 1].map((s) => <path key={s} d={`M${X(s * 5)},${Y(71.6)} L${X(s * 9.4)},${Y(68.4)} L${X(s * 9)},${Y(66)} L${X(s * 4.6)},${Y(69)} Z`} fill={mixHex(base, 0.1)} {...S} strokeWidth={ink * 0.5} />) : null}
    {o.flag && front ? PIN(3.0, 64.6, 6.2) : null}
    {o.pearls && front ? [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5].map((i) => { const q = i / 5; return <circle key={i} cx={X(q * 5)} cy={Y(65.2 + 6.4 * q * q)} r={1.05 * u} fill="#fffdf4" stroke={INK} strokeWidth={ink * 0.42} />; }) : null}
    {o.badge && front && !pose.noBadge ? (() => { const [bx, by, br] = pose.badgeAt ?? [4.4, 60.6, -3]; return <g transform={`translate(${X(bx)} ${Y(by)}) rotate(${br}) scale(${u})`}>
      <rect x={-6.1} y={-3.1} width={12.2} height={6.2} rx={0.9} fill={INK} /><rect x={-5.7} y={-2.7} width={11.4} height={5.4} rx={0.7} fill="#f2c544" /><path d="M-5.7,-2 Q-5.7,-2.7 -5,-2.7 L5,-2.7 Q5.7,-2.7 5.7,-2 L5.7,-1.5 L-5.7,-1.9 Z" fill="#fff0b0" opacity={0.8} /><rect x={-5.2} y={-2.2} width={10.4} height={4.4} rx={0.4} fill="none" stroke="#9a6a14" strokeWidth={0.22} />
      <text x={0} y={-0.28} fontFamily="Inter, Arial" fontWeight={900} fontSize={1.62} textAnchor="middle" fill="#2a1a06" textLength={9.2} lengthAdjust="spacingAndGlyphs">{o.badge[0]}</text><text x={0} y={1.62} fontFamily="Inter, Arial" fontWeight={900} fontSize={1.62} textAnchor="middle" fill="#2a1a06" textLength={9.6} lengthAdjust="spacingAndGlyphs">{o.badge[1]}</text></g>; })() : null}
  </g>;

  /* ---------- arms ---------- */
  const la = pose.la ?? [9, 4], ra = pose.ra ?? [9, 4];
  const armParts = ([["l", -1, la, pose.lh], ["r", 1, ra, pose.rh]] as const).map(([side, d, seg, grip]) => {
    const s: P = [X(d * SHEET_SHX), Y(SHEET_SHY)];
    let e = pt(s[0], s[1], d * seg[0], ARM_A * u);
    const w = pt(e[0], e[1], d * seg[1], ARM_B * u);
    // an elbow that bends in across the chest reads as a broken arm: bend it outward instead
    const out: P = [(s[0] + w[0]) / 2 + d * 5 * u, (s[1] + w[1]) / 2 + 3 * u], inw = Math.min((s[0] - e[0]) * d, (w[0] - e[0]) * d) / u;
    if (pose.softElbow) { const k = Math.min(1, Math.max(0, inw / 3)), q = k * k * (3 - 2 * k); e = [e[0] + (out[0] - e[0]) * q, e[1] + (out[1] - e[1]) * q]; }   // blends over, so a hand never flips within one frame
    else if (inw > 1) e = out;
    const m1: P = [s[0] + (e[0] - s[0]) * 0.7, s[1] + (e[1] - s[1]) * 0.7], m2: P = [e[0] + (w[0] - e[0]) * 0.3, e[1] + (w[1] - e[1]) * 0.3];
    const ang = (Math.atan2(w[0] - e[0], w[1] - e[1]) * 180) / Math.PI;
    const node = <g key={side}>
      <path d={`M${s[0]},${s[1]} L${m1[0]},${m1[1]} Q${e[0]},${e[1]} ${m2[0]},${m2[1]} L${w[0]},${w[1]}`} stroke={ARM} strokeWidth={2.9 * u} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      {o.armCloth ? (() => { const full = o.armCloth === "long", k = 0.72, q: P = [s[0] + (e[0] - s[0]) * k, s[1] + (e[1] - s[1]) * k], f: P = [e[0] + (w[0] - e[0]) * 0.8, e[1] + (w[1] - e[1]) * 0.8], d2 = full ? `M${s[0]},${s[1]} L${m1[0]},${m1[1]} Q${e[0]},${e[1]} ${m2[0]},${m2[1]} L${f[0]},${f[1]}` : `M${s[0]},${s[1]} L${q[0]},${q[1]}`, c = coat ?? o.shirt, z: P = full ? f : q, n = full ? [w[0] - e[0], w[1] - e[1]] : [e[0] - s[0], e[1] - s[1]], l = Math.hypot(n[0], n[1]) || 1, v: P = [n[0] / l, n[1] / l], a: P = [z[0] - v[0] * 1.3 * u, z[1] - v[1] * 1.3 * u], b: P = [z[0] + v[0] * 1.3 * u, z[1] + v[1] * 1.3 * u];
        return <><path d={d2} stroke={INK} strokeWidth={4.9 * u + ink * 1.7} fill="none" strokeLinecap="butt" strokeLinejoin="round" /><path d={d2} stroke={mixHex(c, -0.06)} strokeWidth={4.9 * u} fill="none" strokeLinecap="butt" strokeLinejoin="round" /><circle cx={s[0]} cy={s[1]} r={2.4 * u} fill={mixHex(c, -0.06)} />
          <path d={`M${a[0]},${a[1]} L${b[0]},${b[1]}`} stroke={INK} strokeWidth={6.1 * u + ink * 1.6} strokeLinecap="butt" /><path d={`M${a[0] + v[0] * ink * 0.5},${a[1] + v[1] * ink * 0.5} L${b[0] - v[0] * ink * 0.5},${b[1] - v[1] * ink * 0.5}`} stroke={mixHex(c, 0.12)} strokeWidth={6.1 * u} strokeLinecap="butt" /></>; })() : null}
      {pose.tool?.side === side ? <g transform={`translate(${w[0]} ${w[1]}) rotate(${pose.tool.a}) scale(${u})`} strokeLinejoin="round" strokeLinecap="round">
        <path d="M0,26 L0,-34" stroke={INK} strokeWidth={3.0} /><path d="M0,26 L0,-34" stroke="#b98a52" strokeWidth={1.7} /><path d="M0.4,24 L0.4,-32" stroke="#dcb27a" strokeWidth={0.4} />
        {pose.tool.kind === "shovel" ? <><path d="M-4.4,-33 L4.4,-33 L4.6,-43 Q3.6,-48.5 0,-51.5 Q-3.6,-48.5 -4.6,-43 Z" fill="#7d8287" stroke={INK} strokeWidth={1} /><path d="M-1.3,-31 L1.3,-31 L0.8,-42 L-0.8,-42 Z" fill="#5d6166" /><path d="M-3.1,-35 L-3.2,-42.5" stroke="rgba(255,255,255,.5)" strokeWidth={0.7} /></>
          : <><path d="M-1.8,-36.5 L1.8,-36.5 L8.6,-39.2 Q10.4,-34.4 8.6,-29.8 L1.8,-31.5 L-1.8,-31.5 L-9.6,-30 L-10.2,-32 L-1.8,-35.4 Z" fill="#7d8287" stroke={INK} strokeWidth={1} /><path d="M8.3,-38.2 Q9.6,-34.4 8.3,-30.8" stroke="#e6eaee" strokeWidth={0.9} fill="none" /></>}</g> : null}
      {o.pen === side ? <g transform={`translate(${w[0]} ${w[1]}) rotate(${-ang}) scale(${u * 1.2})`}><g transform="translate(1.2 5.4) rotate(-118)"><path d="M0,-7 L0,4.4 L0.5,6.6 L1,4.4 L1,-7 Z" transform="translate(-0.5 0)" fill="#16203c" stroke={INK} strokeWidth={0.5} strokeLinejoin="round" /><path d="M-0.45,4.2 L0,6.8 L0.45,4.2 Z" fill="#e6b840" stroke={INK} strokeWidth={0.25} /><path d="M-0.62,-1 h1.24 M0.62,-6.4 v3.4" stroke="#e6b840" strokeWidth={0.5} /></g></g> : null}
      <Hand x={w[0]} y={w[1]} ang={ang} side={side} u={u * 1.2} ink={ink} skin={o.gloves ?? GLOVE} grip={grip ?? "relaxed"} />
      {o.watch && side === "l" ? <g transform={`translate(${w[0]} ${w[1]}) rotate(${-ang}) scale(${u})`}><rect x={-2.1} y={-2.6} width={4.2} height={2.4} rx={0.5} fill={o.watch} stroke={INK} strokeWidth={0.5} /><circle cx={0} cy={-1.4} r={2.1} fill={o.watch} stroke={INK} strokeWidth={0.5} /><circle cx={0} cy={-1.4} r={1.35} fill="#fffbe8" /><path d="M0,-1.4 L0,-2.3 M0,-1.4 L0.6,-1.1" stroke={INK} strokeWidth={0.28} /></g> : null}
    </g>;
    // hanging or stretched-out arms start behind the vest; arms reaching across the body or up go in front
    return { node, front: (e[0] - w[0]) * d > u || (w[0] - x) * d < 9 * u || w[1] < Y(72) };
  });

  /* ---------- face ---------- */
  const ex = R * 0.37, ey = hy + R * 0.06, my = hy + R * (o.bushy || o.full ? 0.62 : o.mustache ? 0.57 : 0.48); // mouth sits below a moustache
  const wide = mood === "shock" || mood === "scared";
  const tf = pose.turn ? `translate(${pose.turn * R},0)` : undefined; // turned head: the whole face slides to that side (share of the head radius)
  const eyes = [-1, 1].map((s) => {
    const cx = x + s * ex;
    if (pose.blink) return <path key={s} d={`M${cx - R * 0.12},${ey} Q${cx},${ey + R * 0.08} ${cx + R * 0.12},${ey}`} {...S} fill="none" />;
    if (mood === "laugh") return <path key={s} d={`M${cx - R * 0.15},${ey + R * 0.05} Q${cx},${ey - R * 0.15} ${cx + R * 0.15},${ey + R * 0.05}`} {...S} fill="none" />;
    if (wide) return <g key={s}><circle cx={cx} cy={ey} r={R * 0.22} fill="#fff" {...S} /><circle cx={cx + lx * R * 0.08} cy={ey + ly * R * 0.08} r={R * 0.085} fill={INK} />
      <path d={`M${cx - R * 0.16},${ey + R * 0.27} Q${cx},${ey + R * 0.33} ${cx + R * 0.16},${ey + R * 0.27}`} stroke="rgba(120,60,30,.55)" strokeWidth={ink * 0.6} fill="none" /></g>;
    return <React.Fragment key={s}>{o.eyeWhite ? <ellipse cx={cx} cy={ey} rx={R * 0.165} ry={R * 0.195} fill="#fffaf0" {...S} strokeWidth={ink * 0.7} /> : null}<ellipse cx={cx + lx * R * 0.09} cy={ey + ly * R * 0.08} rx={R * 0.095} ry={R * (mood === "angry" ? 0.11 : 0.14)} fill={INK} /></React.Fragment>;
  });
  // brows: [inner lift, outer lift, arch] in head radii; positive = lower
  const BR: Record<string, Seg | [number, number, number]> = { smile: [0, 0, -0.08], grin: [-0.04, -0.04, -0.1], laugh: [-0.08, -0.06, -0.12], o: [-0.12, -0.12, -0.1], shock: [-0.2, -0.19, -0.1], scared: [-0.22, -0.13, -0.06], frown: [0.08, -0.03, 0], angry: [0.15, -0.07, 0], worry: [-0.13, 0.04, 0], sad: [-0.13, 0.06, -0.02], smirk: [0, 0, -0.06], flat: [0, 0, 0] };
  const brows = [-1, 1].map((s) => {
    let [bi, bo, ar] = BR[mood] as [number, number, number];
    if (mood === "smirk" && s > 0) { bi = -0.1; bo = -0.1; }
    const by = ey - R * (wide ? 0.38 : 0.3), ix = x + s * (ex - R * 0.14), ox = x + s * (ex + R * 0.15);
    return <path key={s} d={`M${ix},${by + bi * R} Q${(ix + ox) / 2},${by + ((bi + bo) / 2 + ar) * R} ${ox},${by + bo * R}`} stroke={o.brows ?? INK} strokeWidth={ink * (mood === "angry" ? 1.5 : 1.05)} fill="none" strokeLinecap="round" />;
  });
  const openMouth = (w: number, d: number, key = "m") => <g key={key}>
    <clipPath id={`m${id}`}><path d={`M${x - w * R},${my - R * 0.08} Q${x},${my - R * 0.02} ${x + w * R},${my - R * 0.08} Q${x + w * R * 0.7},${my + d * R} ${x},${my + d * R} Q${x - w * R * 0.7},${my + d * R} ${x - w * R},${my - R * 0.08} Z`} /></clipPath>
    <g clipPath={`url(#m${id})`}><rect x={x - R} y={my - R * 0.3} width={2 * R} height={R * 1.2} fill="#4a1614" />
      <rect x={x - R} y={my - R * 0.3} width={2 * R} height={R * 0.33} fill="#fff" /><ellipse cx={x} cy={my + d * R * 0.95} rx={w * R * 0.72} ry={d * R * 0.45} fill="#e0665c" /></g>
    <path d={`M${x - w * R},${my - R * 0.08} Q${x},${my - R * 0.02} ${x + w * R},${my - R * 0.08} Q${x + w * R * 0.7},${my + d * R} ${x},${my + d * R} Q${x - w * R * 0.7},${my + d * R} ${x - w * R},${my - R * 0.08} Z`} fill="none" {...S} /></g>;
  const line = (d: string) => <path d={d} {...S} fill="none" />;
  // a laughing or grinning mouth only narrows a little when "talking": swapping shapes reads as a jumping face
  const fearMouth = (k: number) => { const w = 0.27 * R * Math.sqrt(k), a = my - 0.12 * R * k, b = my + 0.17 * R * k, d = `M${x - w},${b} Q${x - w * 1.02},${a} ${x},${a} Q${x + w * 1.02},${a} ${x + w},${b} Q${x + w * 0.5},${b - R * 0.07} ${x},${b - R * 0.05} Q${x - w * 0.5},${b - R * 0.07} ${x - w},${b} Z`; return <g><clipPath id={`f${id}`}><path d={d} /></clipPath><g clipPath={`url(#f${id})`}><rect x={x - R} y={my - R} width={2 * R} height={2 * R} fill="#4a1614" /><rect x={x - R} y={a - R * 0.02} width={2 * R} height={R * 0.11} fill="#fff" /><ellipse cx={x} cy={b - R * 0.01} rx={w * 0.6} ry={R * 0.11 * k} fill="#e0665c" /></g><path d={d} fill="none" {...S} /></g>; };
  const mouth = pose.fear ? fearMouth(pose.fear) : pose.talk && (mood === "laugh" || mood === "grin") ? openMouth(0.3, 0.25)
    : pose.talk ? <g><ellipse cx={x} cy={my + R * 0.05} rx={R * 0.14} ry={R * 0.09} fill="#4a1614" {...S} /><ellipse cx={x} cy={my + R * 0.09} rx={R * 0.08} ry={R * 0.035} fill="#e0665c" /></g>
    : mood === "grin" ? openMouth(0.3, 0.26)
    : mood === "laugh" ? openMouth(0.36, 0.34)
    : wide ? openMouth(0.2, 0.3)
    : mood === "o" ? <ellipse cx={x} cy={my + R * 0.03} rx={R * 0.11} ry={R * 0.14} fill="#4a1614" {...S} />
    : mood === "frown" || mood === "angry" || mood === "sad" ? line(`M${x - R * 0.24},${my + R * 0.1} Q${x},${my - R * 0.1} ${x + R * 0.24},${my + R * 0.1}`)
    : mood === "worry" ? line(`M${x - R * 0.24},${my + R * 0.06} q${R * 0.12},${-R * 0.1} ${R * 0.24},0 t${R * 0.24},0`)
    : mood === "smirk" ? line(`M${x - R * 0.2},${my + R * 0.04} Q${x + R * 0.08},${my + R * 0.1} ${x + R * 0.3},${my - R * 0.09}`)
    : mood === "flat" ? line(`M${x - R * 0.2},${my} L${x + R * 0.2},${my}`)
    : line(`M${x - R * 0.25},${my - R * 0.03} Q${x},${my + R * 0.19} ${x + R * 0.25},${my - R * 0.03}`);

  /* ---------- hats ---------- */
  const hc = o.hatColor ?? "#e8a836";
  const beanie = <g>
    <path d={`M${x - R * 1.03},${hy - R * 0.76} C${x - R * 1.0},${hy - R * 1.66} ${x + R * 1.0},${hy - R * 1.66} ${x + R * 1.03},${hy - R * 0.76} Z`} fill={hc} {...S} />
    {[-0.62, -0.31, 0, 0.31, 0.62].map((k) => <path key={k} d={`M${x + R * k * 0.45},${hy - R * (1.42 - k * k * 0.25)} Q${x + R * k * 0.95},${hy - R * (1.22 - k * k * 0.15)} ${x + R * k * 1.05},${hy - R * (0.97 - k * k * 0.12)}`} stroke={mixHex(hc, -0.35)} strokeWidth={ink * 0.6} fill="none" strokeLinecap="round" />)}
    {[0, 1].map((pass) => <g key={pass} fill={pass ? mixHex(hc, 0.06) : INK} stroke={pass ? "none" : INK} strokeWidth={pass ? 0 : ink * 1.8}>
      <circle cx={x} cy={hy - R * 1.55} r={R * 0.19} />{[0, 1, 2, 3, 4, 5, 6].map((i) => <circle key={i} cx={x + Math.cos(i * 0.9) * R * 0.16} cy={hy - R * 1.55 + Math.sin(i * 0.9) * R * 0.13} r={R * 0.085} />)}</g>)}
    <path d={`M${x - R * 1.1},${hy - R * 0.83} Q${x},${hy - R * 1.17} ${x + R * 1.1},${hy - R * 0.83} L${x + R * 1.08},${hy - R * 0.34} Q${x},${hy - R * 0.68} ${x - R * 1.08},${hy - R * 0.34} Z`} fill={mixHex(hc, -0.08)} {...S} />
    {[-0.86, -0.62, -0.38, -0.14, 0.36, 0.62, 0.86].map((k) => <path key={k} d={`M${x + R * k},${hy - R * (0.99 - k * k * 0.16)} l${R * k * 0.04},${R * 0.42}`} stroke={mixHex(hc, -0.35)} strokeWidth={ink * 0.6} strokeLinecap="round" />)}
    <ellipse cx={x + R * 0.12} cy={hy - R * 0.76} rx={R * 0.17} ry={R * 0.11} fill="#ffcf45" {...S} strokeWidth={ink * 0.55} />
  </g>;
  const FUR = "#e9e2d2", FURD = "#bfb6a2";
  const trapper = <g>
    <path d={`M${x - R * 1.05},${hy - R * 0.5} C${x - R * 1.12},${hy - R * 1.72} ${x + R * 1.12},${hy - R * 1.72} ${x + R * 1.05},${hy - R * 0.5} Z`} fill={hc} {...S} />
    {[-0.5, 0, 0.5].map((k) => <path key={k} d={`M${x + R * k * 0.4},${hy - R * 1.36} Q${x + R * k * 0.9},${hy - R * 1.12} ${x + R * k},${hy - R * 0.8}`} stroke={mixHex(hc, -0.3)} strokeWidth={ink * 0.6} fill="none" strokeLinecap="round" />)}
    {[-1, 1].map((sd) => <path key={sd} d={`M${x + sd * R * 0.96},${hy - R * 0.6} Q${x + sd * R * 1.36},${hy - R * 0.25} ${x + sd * R * 1.22},${hy + R * 0.5} Q${x + sd * R * 1.04},${hy + R * 0.68} ${x + sd * R * 0.9},${hy + R * 0.18} Z`} fill={FUR} {...S} />)}
    {[-1, 1].map((sd) => [0.1, 0.3, 0.5].map((q) => <path key={`${sd}${q}`} d={`M${x + sd * R * (1.1 + q * 0.04)},${hy + R * (q - 0.35)} l${sd * R * 0.1},${R * 0.1}`} stroke={FURD} strokeWidth={ink * 0.6} strokeLinecap="round" />))}
    <path d={`M${x - R * 1.1},${hy - R * 0.46} Q${x},${hy - R * 0.92} ${x + R * 1.1},${hy - R * 0.46} L${x + R * 1.05},${hy - R * 0.2} Q${x},${hy - R * 0.62} ${x - R * 1.05},${hy - R * 0.2} Z`} fill={FUR} {...S} />
    {[-0.9, -0.6, -0.3, 0, 0.3, 0.6, 0.9].map((k) => <path key={k} d={`M${x + R * k},${hy - R * (0.78 - k * k * 0.2)} l${R * 0.03 * (k < 0 ? -1 : 1)},${R * 0.16}`} stroke={FURD} strokeWidth={ink * 0.6} strokeLinecap="round" />)}
  </g>;
  const cap = <g><path d={`M${x - R * 1.08},${hy - R * 0.4} C${x - R * 1.25},${hy - R * 1.45} ${x + R * 1.25},${hy - R * 1.45} ${x + R * 1.08},${hy - R * 0.4} Q${x},${hy - R * 0.62} ${x - R * 1.08},${hy - R * 0.4} Z`} fill={hc} {...S} />
    <path d={`M${x - R * 0.85},${hy - R * 0.52} Q${x},${hy - R * 0.74} ${x + R * 0.85},${hy - R * 0.52} Q${x},${hy - R * 0.22} ${x - R * 0.85},${hy - R * 0.52} Z`} fill={mixHex(hc, -0.12)} {...S} />
    <path d={`M${x - R * 0.68},${hy - R * 0.98} Q${x},${hy - R * 1.18} ${x + R * 0.68},${hy - R * 0.98}`} stroke="rgba(0,0,0,.25)" strokeWidth={ink * 0.8} fill="none" /></g>;
  const hard = <g><path d={`M${x - R * 1.1},${hy - R * 0.42} C${x - R * 1.16},${hy - R * 1.5} ${x + R * 1.16},${hy - R * 1.5} ${x + R * 1.1},${hy - R * 0.42} Z`} fill={hc} {...S} />
    <path d={`M${x - R * 0.2},${hy - R * 0.55} L${x - R * 0.2},${hy - R * 1.22} Q${x},${hy - R * 1.42} ${x + R * 0.2},${hy - R * 1.22} L${x + R * 0.2},${hy - R * 0.55} Z`} fill={mixHex(hc, 0.1)} {...S} strokeWidth={ink * 0.7} />
    <path d={`M${x - R * 1.32},${hy - R * 0.4} Q${x},${hy - R * 0.72} ${x + R * 1.32},${hy - R * 0.4} Q${x},${hy - R * 0.5} ${x - R * 1.32},${hy - R * 0.4} Z`} fill={mixHex(hc, -0.12)} {...S} />
    <path d={`M${x - R * 0.84},${hy - R * 0.78} Q${x - R * 0.74},${hy - R * 1.0} ${x - R * 0.44},${hy - R * 1.1}`} stroke="rgba(255,255,255,.5)" strokeWidth={ink * 0.9} fill="none" strokeLinecap="round" /></g>;
  const fedora = <g><ellipse cx={x} cy={hy - R * 0.68} rx={R * 1.45} ry={R * 0.22} fill={hc} {...S} />
    <path d={`M${x - R * 0.86},${hy - R * 0.72} L${x - R * 0.74},${hy - R * 1.45} Q${x},${hy - R * 1.24} ${x + R * 0.74},${hy - R * 1.45} L${x + R * 0.86},${hy - R * 0.72} Z`} fill={hc} {...S} />
    <path d={`M${x - R * 0.83},${hy - R * 0.9} L${x + R * 0.83},${hy - R * 0.9}`} stroke={o.suit ? "#17181c" : "#7a1a1a"} strokeWidth={2.2 * u} /></g>;

  /** 1890s bowler: round hard dome, narrow curled brim, silk band */
  const bowler = <g><ellipse cx={x} cy={hy - R * 0.6} rx={R * 1.2} ry={R * 0.17} fill={mixHex(hc, -0.1)} {...S} />
    <path d={`M${x - R * 0.86},${hy - R * 0.66} C${x - R * 0.92},${hy - R * 1.66} ${x + R * 0.92},${hy - R * 1.66} ${x + R * 0.86},${hy - R * 0.66} Q${x},${hy - R * 0.46} ${x - R * 0.86},${hy - R * 0.66} Z`} fill={hc} {...S} />
    <path d={`M${x - R * 0.87},${hy - R * 0.86} Q${x},${hy - R * 0.62} ${x + R * 0.87},${hy - R * 0.86} L${x + R * 0.86},${hy - R * 0.7} Q${x},${hy - R * 0.46} ${x - R * 0.86},${hy - R * 0.7} Z`} fill="#15161a" {...S} strokeWidth={ink * 0.6} />
    <path d={`M${x - R * 0.55},${hy - R * 1.32} Q${x - R * 0.4},${hy - R * 1.5} ${x - R * 0.12},${hy - R * 1.52}`} stroke="rgba(255,255,255,.35)" strokeWidth={ink * 0.9} fill="none" strokeLinecap="round" /></g>;
  /** peaked naval officer's cap: flat wide crown, black band with gold badge, black peak */
  const naval = <g><path d={`M${x - R * 1.0},${hy - R * 0.5} C${x - R * 1.14},${hy - R * 1.1} ${x - R * 1.16},${hy - R * 1.2} ${x - R * 1.14},${hy - R * 1.24} L${x + R * 1.14},${hy - R * 1.24} C${x + R * 1.16},${hy - R * 1.2} ${x + R * 1.14},${hy - R * 1.1} ${x + R * 1.0},${hy - R * 0.5} Q${x},${hy - R * 0.3} ${x - R * 1.0},${hy - R * 0.5} Z`} fill={hc} {...S} />
    <ellipse cx={x} cy={hy - R * 1.24} rx={R * 1.14} ry={R * 0.17} fill={mixHex(hc, 0.1)} {...S} />
    <path d={`M${x - R * 1.0},${hy - R * 0.74} Q${x},${hy - R * 0.5} ${x + R * 1.0},${hy - R * 0.74} L${x + R * 1.0},${hy - R * 0.5} Q${x},${hy - R * 0.28} ${x - R * 1.0},${hy - R * 0.5} Z`} fill="#14161b" {...S} strokeWidth={ink * 0.7} />
    <path d={`M${x - R * 1.0},${hy - R * 0.62} Q${x},${hy - R * 0.4} ${x + R * 1.0},${hy - R * 0.62}`} stroke="#d8b24a" strokeWidth={ink * 0.7} fill="none" />
    <ellipse cx={x} cy={hy - R * 0.46} rx={R * 0.16} ry={R * 0.13} fill="#e0bb4e" {...S} strokeWidth={ink * 0.6} />
    <path d={`M${x - R * 0.82},${hy - R * 0.44} Q${x},${hy - R * 0.08} ${x + R * 0.82},${hy - R * 0.44} Q${x},${hy - R * 0.3} ${x - R * 0.82},${hy - R * 0.44} Z`} fill="#0d0f12" {...S} strokeWidth={ink * 0.7} /></g>;

  /** 1940s flat cap: wide soft crown pulled forward over a short peak, tweed lines */
  const flat = <g><path d={`M${x - R * 1.1},${hy - R * 0.44} C${x - R * 1.44},${hy - R * 0.92} ${x - R * 0.96},${hy - R * 1.42} ${x - R * 0.1},${hy - R * 1.36} C${x + R * 0.98},${hy - R * 1.42} ${x + R * 1.44},${hy - R * 0.96} ${x + R * 1.1},${hy - R * 0.44} Q${x},${hy - R * 0.72} ${x - R * 1.1},${hy - R * 0.44} Z`} fill={hc} {...S} />
    {[-0.66, -0.34, 0, 0.34, 0.66].map((q) => <path key={q} d={`M${x + q * R * 0.55},${hy - R * 1.32} Q${x + q * R * 1.1},${hy - R} ${x + q * R * 1.24},${hy - R * 0.62}`} stroke={mixHex(hc, -0.28)} strokeWidth={ink * 0.45} fill="none" />)}
    {[-1.12, -0.88].map((q) => <path key={q} d={`M${x - R * 1.02},${hy + R * q} Q${x},${hy + R * (q - 0.16)} ${x + R * 1.02},${hy + R * q}`} stroke={mixHex(hc, 0.24)} strokeWidth={ink * 0.4} fill="none" />)}
    <path d={`M${x - R * 0.94},${hy - R * 0.56} Q${x},${hy - R * 0.84} ${x + R * 0.94},${hy - R * 0.56} Q${x + R * 0.86},${hy - R * 0.24} ${x},${hy - R * 0.33} Q${x - R * 0.86},${hy - R * 0.24} ${x - R * 0.94},${hy - R * 0.56} Z`} fill={mixHex(hc, -0.16)} {...S} /><circle cx={x} cy={hy - R * 1.36} r={R * 0.08} fill={mixHex(hc, -0.2)} {...S} strokeWidth={ink * 0.6} /></g>;
  /** leather fire helmet: high crown with ribs, wide swept brim, front shield */
  const fire = <g><ellipse cx={x} cy={hy - R * 0.5} rx={R * 1.5} ry={R * 0.24} fill={mixHex(hc, -0.2)} {...S} />
    <path d={`M${x - R * 1.0},${hy - R * 0.56} C${x - R * 1.06},${hy - R * 1.72} ${x + R * 1.06},${hy - R * 1.72} ${x + R * 1.0},${hy - R * 0.56} Q${x},${hy - R * 0.36} ${x - R * 1.0},${hy - R * 0.56} Z`} fill={hc} {...S} />
    {[-0.6, 0.6].map((q) => <path key={q} d={`M${x + q * R * 0.4},${hy - R * 1.4} Q${x + q * R * 1.15},${hy - R * 1.1} ${x + q * R * 1.2},${hy - R * 0.56}`} stroke={mixHex(hc, 0.3)} strokeWidth={ink * 0.7} fill="none" />)}
    <path d={`M${x - R * 0.32},${hy - R * 1.52} Q${x},${hy - R * 1.72} ${x + R * 0.32},${hy - R * 1.52} L${x + R * 0.4},${hy - R * 0.62} L${x},${hy - R * 0.44} L${x - R * 0.4},${hy - R * 0.62} Z`} fill="#c62f22" {...S} strokeWidth={ink * 0.8} /><circle cx={x} cy={hy - R * 0.98} r={R * 0.2} fill="#f0d27a" {...S} strokeWidth={ink * 0.6} /></g>;

  /** 1870s silk top hat */
  const topHat = <g><path d={`M${x - R * 1.34},${hy - R * 0.74} Q${x},${hy - R * 0.36} ${x + R * 1.34},${hy - R * 0.74} Q${x + R * 1.2},${hy - R * 0.44} ${x},${hy - R * 0.38} Q${x - R * 1.2},${hy - R * 0.44} ${x - R * 1.34},${hy - R * 0.74} Z`} fill={mixHex(hc, 0.08)} {...S} />
    <path d={`M${x - R * 0.84},${hy - R * 0.62} Q${x - R * 0.74},${hy - R * 1.3} ${x - R * 0.9},${hy - R * 1.98} Q${x},${hy - R * 2.14} ${x + R * 0.9},${hy - R * 1.98} Q${x + R * 0.74},${hy - R * 1.3} ${x + R * 0.84},${hy - R * 0.62} Q${x},${hy - R * 0.38} ${x - R * 0.84},${hy - R * 0.62} Z`} fill={hc} {...S} />
    <path d={`M${x - R * 0.835},${hy - R * 0.94} Q${x},${hy - R * 0.72} ${x + R * 0.835},${hy - R * 0.94} L${x + R * 0.84},${hy - R * 0.62} Q${x},${hy - R * 0.38} ${x - R * 0.84},${hy - R * 0.62} Z`} fill={mixHex(hc, -0.45)} {...S} strokeWidth={ink * 0.5} />
    <path d={`M${x - R * 0.58},${hy - R * 1.88} Q${x - R * 0.46},${hy - R * 1.4} ${x - R * 0.56},${hy - R * 0.96}`} stroke="rgba(255,255,255,.30)" strokeWidth={ink * 2.2} fill="none" strokeLinecap="round" /></g>;
  /** Victorian constable's helmet */
  const helmet = <g><path d={`M${x - R * 1.0},${hy - R * 0.5} C${x - R * 1.06},${hy - R * 1.2} ${x - R * 0.62},${hy - R * 1.86} ${x},${hy - R * 1.9} C${x + R * 0.62},${hy - R * 1.86} ${x + R * 1.06},${hy - R * 1.2} ${x + R * 1.0},${hy - R * 0.5} Q${x},${hy - R * 0.26} ${x - R * 1.0},${hy - R * 0.5} Z`} fill={hc} {...S} />
    <path d={`M${x - R * 1.02},${hy - R * 0.74} Q${x},${hy - R * 0.5} ${x + R * 1.02},${hy - R * 0.74} L${x + R * 1.0},${hy - R * 0.52} Q${x},${hy - R * 0.28} ${x - R * 1.0},${hy - R * 0.52} Z`} fill="#0f1116" {...S} strokeWidth={ink * 0.5} />
    <path d={`M${x - R * 1.16},${hy - R * 0.5} Q${x},${hy - R * 0.26} ${x + R * 1.16},${hy - R * 0.5} Q${x + R * 0.9},${hy - R * 0.2} ${x},${hy - R * 0.12} Q${x - R * 0.9},${hy - R * 0.2} ${x - R * 1.16},${hy - R * 0.5} Z`} fill={mixHex(hc, 0.06)} {...S} /><circle cx={x} cy={hy - R * 1.92} r={R * 0.13} fill="#cfd3d8" {...S} strokeWidth={ink * 0.6} />
    {front ? <g>{[...Array(8)].map((_, i) => <path key={i} d={`M${x},${hy - R * 1.08} L${x + Math.cos(i * Math.PI / 4 - 0.2) * R * 0.34},${hy - R * 1.08 + Math.sin(i * Math.PI / 4 - 0.2) * R * 0.34} L${x + Math.cos(i * Math.PI / 4 + 0.2) * R * 0.34},${hy - R * 1.08 + Math.sin(i * Math.PI / 4 + 0.2) * R * 0.34} Z`} fill="#dfe3e8" {...S} strokeWidth={ink * 0.45} />)}<circle cx={x} cy={hy - R * 1.08} r={R * 0.17} fill="#eef1f4" {...S} strokeWidth={ink * 0.5} /></g> : <path d={`M${x},${hy - R * 1.8} L${x},${hy - R * 0.56}`} stroke="rgba(0,0,0,.35)" strokeWidth={ink * 0.7} />}</g>;
  /** knitted sailor's cap with a rolled edge */
  const knit = <g><path d={`M${x - R * 1.0},${hy - R * 0.62} C${x - R * 1.02},${hy - R * 1.56} ${x + R * 1.02},${hy - R * 1.56} ${x + R * 1.0},${hy - R * 0.62} Z`} fill={hc} {...S} />
    {[-0.7, -0.42, -0.14, 0.14, 0.42, 0.7].map((k) => <path key={k} d={`M${x + R * k * 0.45},${hy - R * (1.32 - k * k * 0.25)} Q${x + R * k * 0.95},${hy - R * (1.16 - k * k * 0.15)} ${x + R * k * 1.1},${hy - R * (0.92 - k * k * 0.12)}`} stroke={mixHex(hc, -0.35)} strokeWidth={ink * 0.5} fill="none" strokeLinecap="round" />)}
    <path d={`M${x - R * 1.08},${hy - R * 0.76} Q${x},${hy - R * 1.06} ${x + R * 1.08},${hy - R * 0.76} Q${x + R * 1.16},${hy - R * 0.56} ${x + R * 1.05},${hy - R * 0.4} Q${x},${hy - R * 0.68} ${x - R * 1.05},${hy - R * 0.4} Q${x - R * 1.16},${hy - R * 0.56} ${x - R * 1.08},${hy - R * 0.76} Z`} fill={mixHex(hc, 0.12)} {...S} />
    {[-0.9, -0.7, -0.5, -0.3, -0.1, 0.1, 0.3, 0.5, 0.7, 0.9].map((k) => <path key={k} d={`M${x + R * k * 1.04},${hy - R * (0.88 - k * k * 0.13)} l${R * k * 0.02},${R * 0.26}`} stroke={mixHex(hc, -0.28)} strokeWidth={ink * 0.5} strokeLinecap="round" />)}</g>;
  /** printer's square hat folded from a newspaper */
  const paperHat = <g><path d={`M${x - R * 0.98},${hy - R * 0.5} L${x - R * 0.86},${hy - R * 1.34} Q${x},${hy - R * 1.5} ${x + R * 0.86},${hy - R * 1.34} L${x + R * 0.98},${hy - R * 0.5} Q${x},${hy - R * 0.72} ${x - R * 0.98},${hy - R * 0.5} Z`} fill="#efe7d2" {...S} />{[-1.2, -1.08, -0.96].map((q) => <path key={q} d={`M${x - R * 0.68},${hy + R * q} Q${x},${hy + R * (q - 0.13)} ${x + R * 0.68},${hy + R * q}`} stroke="#6a6254" strokeWidth={ink * 0.5} fill="none" strokeDasharray={`${3 * u} ${0.8 * u}`} />)}<path d={`M${x - R * 0.96},${hy - R * 0.72} Q${x},${hy - R * 0.94} ${x + R * 0.96},${hy - R * 0.72}`} stroke={INK} strokeWidth={ink * 0.6} fill="none" /></g>;
  /** lady's bonnet: brim round the face, ribbon under the chin; gathered cloth from behind */
  const bonnet = front ? <g><path d={`M${x - R * 0.92},${hy + R * 0.62} C${x - R * 1.62},${hy - R * 0.2} ${x - R * 1.3},${hy - R * 1.52} ${x},${hy - R * 1.54} C${x + R * 1.3},${hy - R * 1.52} ${x + R * 1.62},${hy - R * 0.2} ${x + R * 0.92},${hy + R * 0.62} C${x + R * 1.12},${hy - R * 0.1} ${x + R * 0.86},${hy - R * 0.72} ${x},${hy - R * 0.76} C${x - R * 0.86},${hy - R * 0.72} ${x - R * 1.12},${hy - R * 0.1} ${x - R * 0.92},${hy + R * 0.62} Z`} fill={hc} {...S} />
      <path d={`M${x - R * 1.14},${hy + R * 0.1} C${x - R * 1.24},${hy - R * 0.5} ${x - R * 0.9},${hy - R * 1.06} ${x},${hy - R * 1.08} C${x + R * 0.9},${hy - R * 1.06} ${x + R * 1.24},${hy - R * 0.5} ${x + R * 1.14},${hy + R * 0.1}`} stroke={mixHex(hc, 0.3)} strokeWidth={ink * 0.9} fill="none" />
      <path d={`M${x - R * 0.9},${hy + R * 0.58} Q${x},${hy + R * 1.2} ${x + R * 0.9},${hy + R * 0.58}`} stroke={mixHex(hc, 0.2)} strokeWidth={R * 0.13} fill="none" />{[-1, 1].map((q) => <path key={q} d={`M${x},${hy + R * 1.02} Q${x + q * R * 0.3},${hy + R * 0.8} ${x + q * R * 0.42},${hy + R * 1.04} Q${x + q * R * 0.3},${hy + R * 1.24} ${x},${hy + R * 1.02} Z`} fill={mixHex(hc, 0.24)} {...S} strokeWidth={ink * 0.6} />)}</g>
    : <g><path d={`M${x - R * 0.72},${hy + R * 0.5} L${x + R * 0.72},${hy + R * 0.5} L${x + R * 0.5},${hy + R * 1.24} L${x - R * 0.5},${hy + R * 1.24} Z`} fill={mixHex(hc, 0.05)} {...S} strokeWidth={ink * 0.8} /><path d={`M${x - R * 1.0},${hy + R * 0.66} C${x - R * 1.66},${hy - R * 0.1} ${x - R * 1.3},${hy - R * 1.5} ${x},${hy - R * 1.52} C${x + R * 1.3},${hy - R * 1.5} ${x + R * 1.66},${hy - R * 0.1} ${x + R * 1.0},${hy + R * 0.66} Z`} fill={hc} {...S} /><path d={`M${x - R * 1.16},${hy + R * 0.2} C${x - R * 1.26},${hy - R * 0.5} ${x - R * 0.94},${hy - R * 1.1} ${x},${hy - R * 1.12} C${x + R * 0.94},${hy - R * 1.1} ${x + R * 1.26},${hy - R * 0.5} ${x + R * 1.16},${hy + R * 0.2}`} stroke={mixHex(hc, 0.3)} strokeWidth={ink * 0.9} fill="none" />
      {[-1, -0.5, 0, 0.5, 1].map((k) => <path key={k} d={`M${x + k * R * 0.5},${hy + R * 0.6} Q${x + k * R * 0.98},${hy - R * 0.1} ${x + k * R * 0.72},${hy - R * (0.72 - 0.14 * Math.abs(k))}`} stroke={mixHex(hc, 0.2)} strokeWidth={ink * 0.7} strokeLinecap="round" fill="none" />)}<path d={`M${x - R * 1.02},${hy + R * 0.52} Q${x},${hy + R * 0.86} ${x + R * 1.02},${hy + R * 0.52} L${x + R * 0.9},${hy + R * 0.8} Q${x},${hy + R * 1.14} ${x - R * 0.9},${hy + R * 0.8} Z`} fill={mixHex(hc, 0.2)} {...S} strokeWidth={ink * 0.8} />{[-1, 1].map((q) => <g key={q}><path d={`M${x},${hy + R * 0.84} L${x + q * R * 0.34},${hy + R * 1.62} L${x + q * R * 0.12},${hy + R * 1.6} Z`} fill={mixHex(hc, 0.3)} {...S} strokeWidth={ink * 0.6} /><path d={`M${x},${hy + R * 0.84} Q${x + q * R * 0.34},${hy + R * 0.48} ${x + q * R * 0.52},${hy + R * 0.82} Q${x + q * R * 0.34},${hy + R * 1.14} ${x},${hy + R * 0.84} Z`} fill={mixHex(hc, 0.36)} {...S} strokeWidth={ink * 0.6} /></g>)}<circle cx={x} cy={hy + R * 0.84} r={R * 0.11} fill={mixHex(hc, 0.3)} {...S} strokeWidth={ink * 0.6} /></g>;
  /** the Speaker's long curled wig */
  const wig = <g fill="#e9e6dc" {...S} strokeWidth={ink * 0.8}>{[-1, 1].map((q) => <g key={q}>{[1.5, 1.14, 0.78, 0.42, 0.06, -0.3].map((v, i) => <ellipse key={v} cx={x + q * R * (1.06 + 0.05 * (i % 2))} cy={hy + R * v} rx={R * 0.27} ry={R * 0.22} />)}{[1.5, 1.14, 0.78, 0.42, 0.06, -0.3].map((v, i) => <path key={v} d={`M${x + q * R * (0.96 + 0.05 * (i % 2))},${hy + R * (v + 0.02)} q${q * R * 0.1},${-R * 0.1} ${q * R * 0.2},0`} fill="none" stroke="#aaa698" strokeWidth={ink * 0.6} />)}</g>)}
    <path d={`M${x - R * 1.16},${hy - R * 0.1} C${x - R * 1.3},${hy - R * 1.3} ${x - R * 0.6},${hy - R * 1.42} ${x},${hy - R * 1.16} C${x + R * 0.6},${hy - R * 1.42} ${x + R * 1.3},${hy - R * 1.3} ${x + R * 1.16},${hy - R * 0.1} Q${x + R * 0.86},${hy - R * 0.62} ${x},${hy - R * 0.72} Q${x - R * 0.86},${hy - R * 0.62} ${x - R * 1.16},${hy - R * 0.1} Z`} /><path d={`M${x},${hy - R * 1.16} L${x},${hy - R * 0.74} M${x - R * 0.3},${hy - R * 1.2} Q${x - R * 0.56},${hy - R * 0.96} ${x - R * 0.64},${hy - R * 0.62} M${x + R * 0.3},${hy - R * 1.2} Q${x + R * 0.56},${hy - R * 0.96} ${x + R * 0.64},${hy - R * 0.62}`} fill="none" stroke="#aaa698" strokeWidth={ink * 0.6} /></g>;
  const strands = (c: string, L: [number, number, number, number][]) => L.map(([a, b, c2, d], i) => <path key={i} d={`M${x + a * R},${hy + b * R} Q${x + (a * 0.6 + c2 * 0.4) * R},${hy + (b * 0.45 + d * 0.55) * R} ${x + c2 * R},${hy + d * R}`} stroke={mixHex(c, 0.22)} strokeWidth={ink * 0.55} fill="none" strokeLinecap="round" />);
  const fullBeard = o.full ? <g><path d={`M${x - R * 1.02},${hy + R * 0.02} C${x - R * 1.16},${hy + R * 0.7} ${x - R * 0.96},${hy + R * 1.5} ${x - R * 0.36},${hy + R * 1.74} Q${x},${hy + R * 1.94} ${x + R * 0.36},${hy + R * 1.74} C${x + R * 0.96},${hy + R * 1.5} ${x + R * 1.16},${hy + R * 0.7} ${x + R * 1.02},${hy + R * 0.02} Q${x + R * 0.86},${hy + R * 0.3} ${x + R * 0.6},${hy + R * 0.36} Q${x + R * 0.3},${hy + R * 0.3} ${x},${hy + R * 0.34} Q${x - R * 0.3},${hy + R * 0.3} ${x - R * 0.6},${hy + R * 0.36} Q${x - R * 0.86},${hy + R * 0.3} ${x - R * 1.02},${hy + R * 0.02} Z`} fill={o.full} {...S} strokeWidth={ink * 0.9} />
    {strands(o.full, [[-0.86, 0.5, -0.56, 1.4], [-0.6, 0.74, -0.3, 1.58], [-0.3, 0.96, -0.1, 1.7], [0.3, 0.96, 0.1, 1.7], [0.6, 0.74, 0.3, 1.58], [0.86, 0.5, 0.56, 1.4]])}</g> : null;
  const lips = o.full ? <ellipse cx={x} cy={my + R * 0.04} rx={R * 0.3} ry={R * (pose.talk || pose.fear ? 0.21 : 0.13)} fill={mixHex(skin, -0.06)} /> : null;
  const fullMo = o.full ? <path d={`M${x},${my - R * 0.3} C${x - R * 0.16},${my - R * 0.42} ${x - R * 0.5},${my - R * 0.36} ${x - R * 0.66},${my + R * 0.1} Q${x - R * 0.44},${my + R * 0.06} ${x - R * 0.3},${my - R * 0.02} Q${x - R * 0.14},${my - R * 0.12} ${x},${my - R * 0.1} Q${x + R * 0.14},${my - R * 0.12} ${x + R * 0.3},${my - R * 0.02} Q${x + R * 0.44},${my + R * 0.06} ${x + R * 0.66},${my + R * 0.1} C${x + R * 0.5},${my - R * 0.36} ${x + R * 0.16},${my - R * 0.42} ${x},${my - R * 0.3} Z`} fill={mixHex(o.full, 0.05)} {...S} strokeWidth={ink * 0.7} /> : null;
  const chops = o.chops ? [-1, 1].map((q) => <g key={q}><path d={`M${x + q * R * 0.98},${hy - R * 0.28} C${x + q * R * 1.36},${hy + R * 0.1} ${x + q * R * 1.3},${hy + R * 0.86} ${x + q * R * 0.74},${hy + R * 0.96} Q${x + q * R * 0.5},${hy + R * 0.92} ${x + q * R * 0.44},${hy + R * 0.66} Q${x + q * R * 0.74},${hy + R * 0.44} ${x + q * R * 0.8},${hy - R * 0.06} Z`} fill={o.chops} {...S} strokeWidth={ink * 0.8} />{[[0.98, 0.02, 1.06, 0.4], [0.9, 0.3, 0.9, 0.72], [0.72, 0.56, 0.66, 0.84]].map(([a, b, c2, d], i) => <path key={i} d={`M${x + q * a * R},${hy + b * R} L${x + q * c2 * R},${hy + d * R}`} stroke={mixHex(o.chops!, -0.25)} strokeWidth={ink * 0.5} strokeLinecap="round" />)}</g>) : null;

  return (
    <g transform={lean ? `rotate(${lean} ${x} ${y})` : undefined}>
      <defs><clipPath id={`t${id}`}><path d={torso} /></clipPath><clipPath id={`h${id}`}><circle cx={x} cy={hy} r={R} /></clipPath></defs>
      {o.pack && !o.back ? <g><path d={`M${X(-10.8)},${Y(72)} Q${X(-13.6)},${Y(70)} ${X(-13.6)},${Y(62)} L${X(-13.2)},${Y(47)} L${X(13.2)},${Y(47)} L${X(13.6)},${Y(62)} Q${X(13.6)},${Y(70)} ${X(10.8)},${Y(72)} Z`} fill={mixHex(o.pack, -0.16)} {...S} /><rect x={X(-12.6)} y={Y(75.6)} width={25.2 * u} height={5.4 * u} rx={2.7 * u} fill={mixHex(o.pack, -0.28)} {...S} strokeWidth={ink * 0.9} /></g> : null}
      {armParts.map((a) => (a.front ? null : a.node))}
      {leg(lh, lk, lf)}{leg(rh, rk, rf)}
      {/* waist: joins the two legs */}
      <path d={`M${X(-7.9)},${Y(44)} L${X(7.9)},${Y(44)} L${X(7.9)},${Y(38.6)} L${x},${Y(37.6)} L${X(-7.9)},${Y(38.6)} Z`} fill={o.pants} />
      <path d={`M${x},${Y(40.5)} L${x},${Y(37)}`} stroke={INK} strokeWidth={ink * 0.8} />
      {boot(lf, pose.feet ?? -1)}{boot(rf, pose.feet ?? 1)}
      {/* neck */}
      <rect x={X(-2.1)} y={hy + R * 0.82} width={4.2 * u} height={Y(69.5) - (hy + R * 0.82)} fill={mixHex(skin, -0.1)} {...S} />
      {clothes}
      {o.scarf ? <g><path d={`M${X(-6.2)},${Y(73)} Q${x},${Y(66.2)} ${X(6.2)},${Y(73)} L${X(5.6)},${Y(68.6)} Q${x},${Y(62.8)} ${X(-5.6)},${Y(68.6)} Z`} fill={o.scarf} {...S} strokeWidth={ink * 0.9} />
        {o.back ? null : <path d={`M${X(2.2)},${Y(65.6)} L${X(8.2)},${Y(57)} L${X(4.2)},${Y(55.6)} L${X(0.8)},${Y(63.6)} Z`} fill={mixHex(o.scarf, -0.22)} {...S} strokeWidth={ink * 0.8} />}</g> : null}
      <g transform={lean ? `rotate(${-lean * 0.3} ${x} ${hy})` : undefined}>
        {o.hair === "whiteSides" || o.hair === "slick" ? [-1, 1].map((s) => <path key={s} d={`M${x + s * R * 0.88},${hy - R * 0.5} q${s * R * 0.38},${R * 0.3} ${s * R * 0.24},${R * 0.74} q${s * -R * 0.12},${R * 0.12} ${s * -R * 0.26},${R * 0.06} Z`} fill={o.hairColor ?? "#e8e8e4"} {...S} />) : null}
        {/* head with the soft shadow down one side */}
        <circle cx={x} cy={hy} r={R} fill={mixHex(skin, -0.13)} />
        <g clipPath={`url(#h${id})`}><circle cx={x - R * 0.17} cy={hy - R * 0.09} r={R} fill={skin} /></g>
        <circle cx={x} cy={hy} r={R} fill="none" {...S} strokeWidth={ink * 1.2} />
        {o.back && (o.crop || o.top || o.hair) ? <g clipPath={`url(#h${id})`}>{o.hair === "whiteSides" ? <path d={`M${x - R * 1.1},${hy - R * 0.3} Q${x},${hy - R * 0.02} ${x + R * 1.1},${hy - R * 0.3} L${x + R * 1.1},${hy + R * 0.5} Q${x},${hy + R * 1.22} ${x - R * 1.1},${hy + R * 0.5} Z`} fill={o.hairColor ?? "#e8e8e4"} {...S} strokeWidth={ink * 0.8} />
          : <path d={`M${x - R * 1.1},${hy - R * 1.2} L${x + R * 1.1},${hy - R * 1.2} L${x + R * 1.1},${hy + R * (o.hairLow ? 0.52 : 0.3)} Q${x + R * 0.7},${hy + R * (o.hairLow ? 0.92 : 0.66)} ${x},${hy + R * (o.hairLow ? 0.92 : 0.66)} Q${x - R * 0.7},${hy + R * (o.hairLow ? 0.92 : 0.66)} ${x - R * 1.1},${hy + R * (o.hairLow ? 0.52 : 0.3)} Z`} fill={o.crop ?? o.top} {...S} strokeWidth={ink * 0.8} />}</g> : null}
        {o.back && o.hairLow ? <g strokeLinecap="round">{[-1, 1].map((d) => <g key={d}><ellipse cx={x + d * R * 1.0} cy={hy + R * 0.22} rx={R * 0.17} ry={R * 0.24} fill={mixHex(skin, -0.08)} {...S} strokeWidth={ink * 0.9} /><path d={`M${x + d * R * 1.02},${hy + R * 0.1} q${d * R * 0.08},${R * 0.1} 0,${R * 0.22}`} stroke="rgba(0,0,0,.25)" strokeWidth={ink * 0.5} fill="none" /></g>)}<path d={`M${x - R * 0.55},${hy - R * 0.62} Q${x},${hy - R * 0.86} ${x + R * 0.5},${hy - R * 0.64}`} stroke="rgba(255,255,255,.22)" strokeWidth={R * 0.13} fill="none" />{[-0.62, -0.28, 0.08, 0.42].map((k, i) => <path key={i} d={`M${x + R * k},${hy + R * (0.1 + 0.08 * (i % 2))} q${R * 0.14},${R * 0.22} ${R * 0.08},${R * 0.46}`} stroke="rgba(0,0,0,.28)" strokeWidth={ink * 0.7} fill="none" />)}</g> : null}
        {o.back && o.hair === "whiteSides" ? <g stroke="rgba(0,0,0,.28)" strokeWidth={ink * 0.6} fill="none" strokeLinecap="round">{[-0.72, -0.44, -0.16, 0.12, 0.4, 0.68].map((k, i) => <path key={i} d={`M${x + R * k},${hy + R * (0.02 + 0.10 * (1 - k * k))} q${R * 0.04 * (i % 2 ? 1 : -1)},${R * 0.16} ${-R * 0.08 * k},${R * (0.40 + 0.12 * (i % 2))}`} />)}</g> : null}
        {o.back ? <circle cx={x} cy={hy} r={R} fill="none" {...S} strokeWidth={ink * 1.2} /> : null}
        {o.crop && front ? <><g clipPath={`url(#h${id})`}><path d={`M${x - R * 1.1},${hy + R * 0.02} L${x - R * 1.1},${hy - R * 1.2} L${x + R * 1.1},${hy - R * 1.2} L${x + R * 1.1},${hy + R * 0.02} L${x + R * 0.9},${hy - R * 0.08} Q${x + R * 0.86},${hy - R * 0.5} ${x + R * 0.52},${hy - R * 0.56} L${x - R * 0.52},${hy - R * 0.56} Q${x - R * 0.86},${hy - R * 0.5} ${x - R * 0.9},${hy - R * 0.08} Z`} fill={o.crop} /></g><circle cx={x} cy={hy} r={R} fill="none" {...S} strokeWidth={ink * 1.2} /></> : null}
        {o.bun ? <><circle cx={x} cy={hy - R * 1.16} r={R * 0.42} fill={o.bun} {...S} /><path d={`M${x - R * 0.24},${hy - R * 1.3} q${R * 0.24},${-R * 0.16} ${R * 0.46},${R * 0.06}`} stroke="rgba(0,0,0,.25)" strokeWidth={ink * 0.7} fill="none" />
          {front ? <path d={`M${x - R * 1.02},${hy + R * 0.34} C${x - R * 1.34},${hy - R * 0.4} ${x - R * 0.96},${hy - R * 1.16} ${x},${hy - R * 1.14} C${x + R * 0.96},${hy - R * 1.16} ${x + R * 1.34},${hy - R * 0.4} ${x + R * 1.02},${hy + R * 0.34} Q${x + R * 0.98},${hy - R * 0.2} ${x + R * 0.6},${hy - R * 0.5} Q${x + R * 0.1},${hy - R * 0.34} ${x - R * 0.34},${hy - R * 0.66} Q${x - R * 0.9},${hy - R * 0.34} ${x - R * 1.02},${hy + R * 0.34} Z`} fill={o.bun} {...S} />
            : <path d={`M${x - R * 1.04},${hy + R * 0.3} C${x - R * 1.3},${hy - R * 0.4} ${x - R * 0.96},${hy - R * 1.16} ${x},${hy - R * 1.14} C${x + R * 0.96},${hy - R * 1.16} ${x + R * 1.3},${hy - R * 0.4} ${x + R * 1.04},${hy + R * 0.3} Q${x},${hy + R * 0.95} ${x - R * 1.04},${hy + R * 0.3} Z`} fill={o.bun} {...S} />}
          {front ? null : <g stroke="rgba(0,0,0,.28)" strokeWidth={ink * 0.6} fill="none" strokeLinecap="round">{[-0.78, -0.5, -0.24, 0.24, 0.5, 0.78].map((k, i) => <path key={i} d={`M${x + R * k * 1.06},${hy + R * (0.42 - 0.3 * k * k)} Q${x + R * k * 1.15},${hy - R * 0.45} ${x + R * k * 0.34},${hy - R * 0.86}`} />)}</g>}</> : null}
        {o.pearls && front ? [-1, 1].map((q) => <circle key={q} cx={x + q * R * 1.0} cy={hy + R * 0.42} r={R * 0.1} fill="#fffdf4" {...S} strokeWidth={ink * 0.6} />) : null}
        {o.top && front ? <path d={`M${x - R * 1.03},${hy + R * 0.12} C${x - R * 1.42},${hy - R * 0.5} ${x - R * 0.98},${hy - R * 1.34} ${x - R * 0.3},${hy - R * 1.22} C${x + R * 0.1},${hy - R * 1.44} ${x + R * 1.12},${hy - R * 1.3} ${x + R * 1.1},${hy - R * 0.55} C${x + R * 1.24},${hy - R * 0.3} ${x + R * 1.14},${hy + R * 0.06} ${x + R * 1.03},${hy + R * 0.12} Q${x + R * 0.98},${hy - R * 0.38} ${x + R * 0.62},${hy - R * 0.56} Q${x - R * 0.1},${hy - R * 0.46} ${x - R * 0.42},${hy - R * 0.74} Q${x - R * 0.92},${hy - R * 0.42} ${x - R * 1.03},${hy + R * 0.12} Z`} fill={o.top} {...S} /> : null}
        {front ? fullBeard : null}{front ? chops : null}{o.wig ? wig : null}
        {o.beard ? <path d={`M${x - R * 1.0},${hy + R * 0.1} Q${x - R * 0.98},${hy + R * 0.95} ${x},${hy + R * 1.06} Q${x + R * 0.98},${hy + R * 0.95} ${x + R * 1.0},${hy + R * 0.1} Q${x + R * 0.8},${hy + R * 0.34} ${x + R * 0.5},${hy + R * 0.58} Q${x},${hy + R * 0.76} ${x - R * 0.5},${hy + R * 0.58} Q${x - R * 0.8},${hy + R * 0.34} ${x - R * 1.0},${hy + R * 0.1} Z`} fill={o.beard} {...S} strokeWidth={ink * 0.9} /> : null}
        <g transform={tf}>
        {front ? eyes : null}{front ? lips : null}{front ? mouth : null}{front ? fullMo : null}
        {o.monocle && front ? <g><circle cx={x + ex} cy={ey} r={R * 0.27} fill="rgba(230,242,250,.28)" stroke={INK} strokeWidth={ink * 1.5} /><circle cx={x + ex} cy={ey} r={R * 0.27} fill="none" stroke="#e0b44a" strokeWidth={ink * 0.8} /><path d={`M${x + ex + R * 0.2},${ey + R * 0.2} Q${x + R * 0.86},${hy + R * 0.8} ${x + R * 0.5},${hy + R * 1.3}`} stroke="#e0b44a" strokeWidth={ink * 0.6} fill="none" /></g> : null}
        {o.round && front ? <g>{[-1, 1].map((q) => <g key={q}><circle cx={x + q * ex} cy={ey} r={R * 0.3} fill={`rgba(236,244,250,${0.16 + 0.8 * (pose.fog ?? 0)})`} stroke={INK} strokeWidth={ink * 1.9} /><circle cx={x + q * ex} cy={ey} r={R * 0.3} fill="none" stroke={o.round} strokeWidth={ink * 0.9} />
            {(pose.fog ?? 0) < 0.5 ? <path d={`M${x + q * ex - R * 0.16},${ey - R * 0.1} l${R * 0.1},${-R * 0.1}`} stroke="rgba(255,255,255,.85)" strokeWidth={ink * 0.7} /> : <path d={`M${x + q * ex + R * 0.1},${ey + R * 0.02} v${R * 0.17}`} stroke="rgba(150,185,205,.9)" strokeWidth={ink * 0.6} />}</g>)}<path d={`M${x - ex + R * 0.3},${ey} Q${x},${ey - R * 0.07} ${x + ex - R * 0.3},${ey}`} fill="none" stroke={INK} strokeWidth={ink * 1.3} /></g> : null}
        {o.glasses ? <g fill="rgba(210,235,255,.18)" stroke="#5a4630" strokeWidth={ink * 0.7}>{[-1, 1].map((q) => <circle key={q} cx={x + q * ex} cy={ey} r={R * 0.27} />)}<path d={`M${x - ex + R * 0.27},${ey} L${x + ex - R * 0.27},${ey}`} fill="none" /></g> : null}
        {o.shades ? <g fill="#17181c" {...S} strokeWidth={ink * 0.7}>{[-1, 1].map((q) => <path key={q} d={`M${x + q * ex - R * 0.3},${ey - R * 0.17} h${R * 0.6} q${R * 0.02},${R * 0.42} ${-R * 0.3},${R * 0.42} q${-R * 0.32},0 ${-R * 0.3},${-R * 0.42} Z`} />)}<path d={`M${x - R * 0.12},${ey - R * 0.1} h${R * 0.24}`} fill="none" /><path d={`M${x - ex - R * 0.14},${ey - R * 0.05} l${R * 0.16},${R * 0.16}`} stroke="rgba(255,255,255,.7)" strokeWidth={ink * 0.7} fill="none" /></g> : null}
        {o.mustache && o.bushy ? <g><path d={`M${x},${my - R * 0.36} C${x - R * 0.2},${my - R * 0.5} ${x - R * 0.62},${my - R * 0.42} ${x - R * 0.72},${my + R * 0.06} Q${x - R * 0.6},${my + R * 0.2} ${x - R * 0.44},${my + R * 0.08} Q${x - R * 0.3},${my + R * 0.16} ${x - R * 0.17},${my + R * 0.03} Q${x},${my + R * 0.12} ${x + R * 0.17},${my + R * 0.03} Q${x + R * 0.3},${my + R * 0.16} ${x + R * 0.44},${my + R * 0.08} Q${x + R * 0.6},${my + R * 0.2} ${x + R * 0.72},${my + R * 0.06} C${x + R * 0.62},${my - R * 0.42} ${x + R * 0.2},${my - R * 0.5} ${x},${my - R * 0.36} Z`} fill={o.mustache} {...S} strokeWidth={ink * 0.8} />
          {[-0.5, -0.32, -0.15, 0.15, 0.32, 0.5].map((q) => <path key={q} d={`M${x + q * R * 0.75},${my - R * 0.3} Q${x + q * R},${my - R * 0.14} ${x + q * R * 1.08},${my}`} stroke="#a9a59b" strokeWidth={ink * 0.5} fill="none" />)}</g>
        : o.mustache ? <path d={`M${x},${my - R * 0.24} c${-R * 0.14},${-R * 0.12} ${-R * 0.42},${-R * 0.09} ${-R * 0.5},${R * 0.13} c${R * 0.14},${-R * 0.06} ${R * 0.28},${R * 0.03} ${R * 0.5},${-R * 0.01} c${R * 0.22},${R * 0.04} ${R * 0.36},${-R * 0.05} ${R * 0.5},${R * 0.01} c${-R * 0.08},${-R * 0.22} ${-R * 0.36},${-R * 0.25} ${-R * 0.5},${-R * 0.13} Z`} fill={o.mustache} {...S} strokeWidth={ink * 0.75} /> : null}
        </g>
        {o.hat === "beanie" ? beanie : o.hat === "cap" ? cap : o.hat === "fedora" ? fedora : o.hat === "hard" ? hard : o.hat === "trapper" ? trapper : o.hat === "bowler" ? bowler : o.hat === "naval" ? naval : o.hat === "flat" ? flat : o.hat === "fire" ? fire : o.hat === "top" ? topHat : o.hat === "helmet" ? helmet : o.hat === "knit" ? knit : o.hat === "paper" ? paperHat : o.hat === "bonnet" ? bonnet : null}
        {front ? <g transform={tf}>{brows}</g> : null}
        {pose.sweat ? <path d={`M${x + R * 0.8},${hy - R * 0.45} q${R * 0.18},${R * 0.27} 0,${R * 0.38} q${-R * 0.18},${-R * 0.11} 0,${-R * 0.38} Z`} fill="#9fd8ff" {...S} strokeWidth={ink * 0.6} /> : null}
      </g>
      {armParts.map((a) => (a.front ? a.node : null))}
    </g>
  );
};
