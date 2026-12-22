// Character review sheets for Stickman Animation Style V2 -> V2.1 -> V2.2 (Arghya, 2026-12-22). Stills only.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { StickLook, InkScale, V2_INK, Stick2D, Outfit, Pose, Look, proj, stand, poly, Cam, reachArm, LEG22, INK } from "../style/flat2d";
import CAMS from "./tungsten-cams.json";
import { BOY, DOC, KID, WORKER } from "./LacquerCast";

const C = (CAMS as unknown as Record<string, Cam>).shop;
const DEALER: Outfit = { shirt: "#f4f1ea", collar: true, sleeve: "rolled", vest: "#1f4a36", bow: "#7a1420", buttons: 4, pants: "#4a4640", belt: "#2a1a10", shoes: "#4a2a14", hair: "whiteSides", hairColor: "#f2f2ee", mustache: "#f2f2ee", glasses: true, brows: "#d8d8d0", hat: "cap", hatColor: "#5a4a3a" };
const SUPPLIER: Outfit = { shirt: "#ffffff", collar: true, sleeve: "long", jacket: "#1e2a4a", lapel: true, tie: "#a81c24", buttons: 2, pants: "#1e2a4a", shoes: "#141414", hair: "slick", hairColor: "#2a1c12" };
const pp = (x: number, y: number, z: number) => proj(C, [x, y, z]);

const Panel: React.FC<{ look: Look; label: string }> = ({ look, label }) => {
  const v22 = look === "v2.2", sup = stand(C, -0.66, -0.25), dl = stand(C, 0.52, -0.25, 1.66), m = pp(-0.07, -0.25, 0.98);
  // wrists a little more than a palm apart; the dealer's hand sits slightly higher so its thumb + fingertips peek out behind the supplier's hand
  const wr = (side: "l" | "r", p: typeof sup) => { const u = p.h / 100, dir = side === "r" ? -1 : 1, off = look === true ? 0 : (side === "r" ? 5.6 : 6.4) * u, dy = look === true ? 0 : (side === "r" ? 0.6 : -1.4) * u; return [m[0] + dir * off, m[1] + dy] as [number, number]; };
  const sA = reachArm(sup, "r", ...wr("r", sup), look), dA = reachArm(dl, "l", ...wr("l", dl), look);
  const sp: Pose = { ra: sA, la: [8, 5], mood: v22 ? "laugh" : "grin", look: [0.6, 0], rh: "shake" }, dp: Pose = { la: dA, ra: [12, 6], mood: v22 ? "smile" : "smile", look: [-0.7, 0.1], lh: "shake" };
  const Bg = ({ clip }: { clip?: string }) => <Img src={staticFile("tgph/shop.png")} style={{ position: "absolute", left: 0, top: 0, width: 720, height: 1280, clipPath: clip }} />;
  return <div style={{ position: "relative", width: 720, height: 1280, overflow: "hidden", flex: "none" }}>
    <AbsoluteFill style={{ transform: "scale(1.0)", transformOrigin: `${m[0]}px ${m[1] + 200}px` }}>
      <StickLook.Provider value={look}><InkScale.Provider value={V2_INK}>
        <Bg /><svg width={720} height={1280} style={{ position: "absolute" }}><Stick2D x={dl.x} y={dl.y} h={dl.h} o={DEALER} pose={dp} /></svg>
        <svg width={720} height={1280} style={{ position: "absolute" }}><Stick2D x={sup.x} y={sup.y} h={sup.h} o={SUPPLIER} pose={sp} /></svg>
      </InkScale.Provider></StickLook.Provider>
    </AbsoluteFill>
    <div style={{ position: "absolute", left: 0, right: 0, top: 18, textAlign: "center", font: "900 54px Inter, Arial", color: "#fff", WebkitTextStroke: "3px #000", paintOrder: "stroke fill" }}>{label}</div>
  </div>;
};
export const HandshakeSheet: React.FC = () => <div style={{ display: "flex", width: 2160, height: 1280, background: "#000", gap: 0 }}>
  <Panel look={true} label="V2" /><Panel look="v2.1" label="V2.1 hands + shoes" /><Panel look="v2.2" label="V2.2 round figure" /></div>;

// cast + reaction sheet, all V2.2
const R: React.FC<{ o: Outfit; mood: Pose["mood"]; pose?: Pose; x: number; h: number; cap: string }> = ({ o, mood, pose, x, h, cap }) => (<>
  <Stick2D x={x} y={880} h={h} o={o} pose={{ mood, ...pose }} />
  <text x={x} y={960} textAnchor="middle" fontSize={30} fontWeight={900} fontFamily="Inter, Arial" fill="#222">{cap}</text></>);
export const CastSheet: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(#e9e4da,#cfc6b6)" }}>
    <StickLook.Provider value="v2.2"><InkScale.Provider value={V2_INK}>
      <svg width={2160} height={1000} style={{ position: "absolute" }}>
        <rect x={0} y={880} width={2160} height={120} fill="#b8ad98" />
        <R o={{ ...BOY, blindfold: "#f6f3ea" }} mood="worry" x={170} h={640} cap="blindfolded boy: worry" pose={{ sweat: true, rh: "open", lh: "relaxed" }} />
        <R o={BOY} mood="scared" x={480} h={640} cap="scared" pose={{ ra: [-30, -150], rh: "open", la: [10, 6] }} />
        <R o={BOY} mood="angry" x={790} h={640} cap="angry / itchy" pose={{ rh: "fist", ra: [40, 20] }} />
        <R o={DOC} mood="smirk" x={1100} h={700} cap="scientist: sly" pose={{ ra: [60, 100], rh: "point" }} />
        <R o={DOC} mood="laugh" x={1420} h={700} cap="laugh" pose={{ rh: "flat", ra: [20, 10] }} />
        <R o={KID} mood="shock" x={1700} h={600} cap="sneakers" pose={{ lh: "open", rh: "open", la: [60, 30], ra: [60, 30] }} />
        <R o={WORKER} mood="sad" x={1990} h={660} cap="boots" />
      </svg>
    </InkScale.Provider></StickLook.Provider>
  </AbsoluteFill>);
