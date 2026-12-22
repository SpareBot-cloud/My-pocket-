// Leaf drawings shared by the 2D layer (SVG) and the three.js backgrounds (canvas textures via Path2D).
// Chestnut = one long toothed leaf. Lacquer (urushi) = compound leaf: a stalk with paired smooth leaflets. Both point along +x, 100 units long.
import React from "react";

export const chestnutPath = (() => {
  const top: string[] = [], bot: string[] = [], n = 14;
  for (let i = 0; i <= n; i++) { const t = i / n, w = 15 * Math.sin(Math.PI * Math.pow(t, 0.8)) + 0.4, x = 4 + t * 92, tooth = i % 2 ? 2.2 : 0; top.push(`${x.toFixed(1)},${(-w - tooth).toFixed(1)}`); bot.push(`${x.toFixed(1)},${(w + tooth).toFixed(1)}`); }
  return `M2,0 L${top.join(" L")} L98,0 L${bot.reverse().join(" L")} Z`;
})();
export const CHESTNUT = { fill: "#3f7a2e", vein: "#9acd6a" };
export const LACQUER = { fill: "#86b83a", vein: "#d8ee9a", stalk: "#a83a2a" };
const leaflet = "M0,0 Q9,-8 22,0 Q9,8 0,0 Z";
/** SVG leaf (drawn at origin, pointing +x, scale s). kind: "chestnut" | "lacquer" */
export const Leaf: React.FC<{ kind: "chestnut" | "lacquer"; s?: number; ink?: string }> = ({ kind, s = 1, ink = "#141210" }) => kind === "chestnut" ? (
  <g transform={`scale(${s})`} strokeLinejoin="round">
    <path d={chestnutPath} fill={CHESTNUT.fill} stroke={ink} strokeWidth={1.6} />
    <path d="M2,0 L96,0" stroke={CHESTNUT.vein} strokeWidth={1.4} />
    {[16, 30, 44, 58, 72].map((x) => <path key={x} d={`M${x},0 L${x + 9},-9 M${x},0 L${x + 9},9`} stroke={CHESTNUT.vein} strokeWidth={0.9} fill="none" />)}
  </g>) : (
  <g transform={`scale(${s})`} strokeLinejoin="round" strokeLinecap="round">
    <path d="M0,0 L100,0" stroke={ink} strokeWidth={4.4} /><path d="M0,0 L100,0" stroke={LACQUER.stalk} strokeWidth={2.2} />
    {[26, 42, 58, 74].flatMap((x) => [-1, 1].map((sd) => <g key={`${x}${sd}`} transform={`translate(${x} 0) rotate(${sd * 50}) scale(${1 + (x - 26) * 0.004})`}><path d={leaflet} fill={LACQUER.fill} stroke={ink} strokeWidth={1.4} /><path d="M0,0 L21,0" stroke={LACQUER.vein} strokeWidth={0.9} /></g>))}
    <g transform="translate(88 0) scale(1.15)"><path d={leaflet} fill={LACQUER.fill} stroke={ink} strokeWidth={1.4} /><path d="M0,0 L21,0" stroke={LACQUER.vein} strokeWidth={0.9} /></g>
  </g>);
/** paint a leaf on a canvas (for 3D decals); (x,y) origin, rot radians, size = pixels per 100 units */
export const paintLeaf = (c: CanvasRenderingContext2D, kind: "chestnut" | "lacquer", x: number, y: number, rot: number, size: number) => {
  c.save(); c.translate(x, y); c.rotate(rot); c.scale(size / 100, size / 100); c.lineJoin = "round"; c.lineCap = "round";
  if (kind === "chestnut") { const p = new Path2D(chestnutPath); c.fillStyle = CHESTNUT.fill; c.fill(p); c.strokeStyle = "#141210"; c.lineWidth = 1.6; c.stroke(p); c.strokeStyle = CHESTNUT.vein; c.lineWidth = 1.4; c.beginPath(); c.moveTo(2, 0); c.lineTo(96, 0); c.stroke(); }
  else {
    c.strokeStyle = LACQUER.stalk; c.lineWidth = 2.2; c.beginPath(); c.moveTo(0, 0); c.lineTo(100, 0); c.stroke();
    const lf = (tx: number, r: number, sc: number) => { c.save(); c.translate(tx, 0); c.rotate(r); c.scale(sc, sc); const p = new Path2D(leaflet); c.fillStyle = LACQUER.fill; c.fill(p); c.strokeStyle = "#141210"; c.lineWidth = 1.4; c.stroke(p); c.restore(); };
    [26, 42, 58, 74].forEach((tx) => [-1, 1].forEach((sd) => lf(tx, (sd * 50 * Math.PI) / 180, 1 + (tx - 26) * 0.004))); lf(88, 0, 1.15);
  }
  c.restore();
};
