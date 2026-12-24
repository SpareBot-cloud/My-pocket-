// Shared helpers for the suspension-bridge Short scenes (cameras, placement, layers, small utilities).
import React from "react";
import { AbsoluteFill, Img, staticFile, Easing } from "remotion";
import { proj, Cam, P3, reachArm, Pose, Outfit, Stick2D } from "../style/flat2d";
import { SHOTS, camOf } from "./BridgeCams";
import { k, L } from "./SkyParts";

export const CAM: Record<string, Cam> = Object.fromEntries(Object.entries(SHOTS).map(([n, s]) => [n, camOf(s)]));
export const pp = (c: string, p: P3) => proj(CAM[c], p);
export type Who = { x: number; y: number; h: number };
/** person standing at world (x,y,z) with height hm (m), as feet point + pixel height in camera c */
export const who = (c: string, x: number, y: number, z: number, hm = 1.72): Who => { const a = pp(c, [x, y, z]), b = pp(c, [x, y, z + hm]); return { x: a[0], y: a[1], h: a[1] - b[1] }; };
export const SKIN = "#f4d8bc";
export const lin = Easing.linear;
export const talk = (t: number, a: number, b: number, hz = 7) => t > a && t < b && Math.floor(t * hz * 2) % 2 === 0;
export const blink = (t: number, o = 0) => Math.floor(t * 30 + o) % 83 < 3;
/** true = the film-effects version: stills from br_fx/ (tools/still_fx.py) plus overlays */
export const Fx = React.createContext(false);
/** other stills folder (the Blender renders, public/br_blfx); "" = the three.js ones */
export const BgDir = React.createContext("");
export const IM: React.FC<{ n: string; style?: React.CSSProperties }> = ({ n, style }) => <Img src={staticFile(`${React.useContext(BgDir) || (React.useContext(Fx) ? "br_fx" : "br")}/${n}`)} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280, ...style }} />;
/** slow push-in / pull-out around a focus point */
export const Z: React.FC<{ t: number; a: number; b: number; z0?: number; z1?: number; fx?: number; fy?: number; children: React.ReactNode }> = ({ t, a, b, z0 = 1, z1 = 1.08, fx = 360, fy = 640, children }) => (
  <AbsoluteFill style={{ transform: `scale(${L(z0, z1, k(t, a, b, lin))})`, transformOrigin: `${fx}px ${fy}px` }}>{children}</AbsoluteFill>);
export const Svg: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0, ...style }}>{children}</svg>;
export const Roll: React.FC<{ deg: number; children: React.ReactNode; fx?: number; fy?: number }> = ({ deg, children, fx = 360, fy = 640 }) => <AbsoluteFill style={{ transform: `rotate(${deg}deg) scale(${1 + Math.abs(deg) * 0.035})`, transformOrigin: `${fx}px ${fy}px` }}>{children}</AbsoluteFill>;
export const Fade: React.FC<{ o: number; children: React.ReactNode }> = ({ o, children }) => <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
export const arm = (p: Who, side: "l" | "r", tx: number, ty: number, bob = 0, elbow: "down" | "up" = "down") => reachArm(p, side, tx, ty, "v2.2", bob, elbow);
export const person = (p: Who, o: Outfit, pose: Pose, key?: React.Key) => <Stick2D key={key} x={p.x} y={p.y} h={p.h} o={o} pose={pose} />;
export { k, L };
