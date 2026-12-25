// Every character style version side by side, same person in each (owner, 2026-12-25). Still only.
// Top row = version 1 family, bottom row = version 2 family; add a tile when a new version is made.
import React from "react";
import { AbsoluteFill } from "remotion";
import { StickLook, InkScale, Stick2D, Outfit, Pose, Look } from "../style/flat2d";
import { Sheet2D } from "../style/sheet2d";

const MAN: Outfit = { shirt: "#2f4668", collar: true, sleeve: "long", vest: "#f5821f", stripe: "#d6dbe0", buttons: 0, pants: "#314a6c", shoes: "#8a5a2c", shoeStyle: "boot", hair: "none", hat: "beanie", hatColor: "#e9a737" };
const POSE: Pose = { mood: "smile", la: [16, 6], ra: [16, 6], lh: "open", rh: "open" };

/** look: a StickLook value, or "sheet" for V1.2 */
const TILES: { id: string; look: Look | "sheet"; note: string; latest?: boolean }[] = [
  { id: "V1", look: false, note: "cartoon person" },
  { id: "V1.1", look: "v1.1", note: "+ hands, shoes, hats" },
  { id: "V1.2", look: "sheet", note: "your character sheet", latest: true },
  { id: "V2", look: true, note: "true stickman" },
  { id: "V2.1", look: "v2.1", note: "+ real hands, shoes" },
  { id: "V2.2", look: "v2.2", note: "+ round figure", latest: true },
];

const txt = { textAnchor: "middle" as const, fontFamily: "Inter, Arial", fontWeight: 900 };

export const VersionSheet: React.FC = () => (
  <AbsoluteFill style={{ background: "#efe9dd" }}>
    <InkScale.Provider value={1}>
      {TILES.map((t, i) => (
        <svg key={t.id} width={360} height={640} style={{ position: "absolute", left: (i % 3) * 360, top: Math.floor(i / 3) * 640 }}>
          <rect x={6} y={6} width={348} height={628} rx={22} fill={t.latest ? "#fff6d8" : "#fbf8f1"} stroke={t.latest ? "#d99a12" : "#d8d0c0"} strokeWidth={t.latest ? 6 : 3} />
          <rect x={40} y={592} width={280} height={8} rx={4} fill="#d8d0c0" />
          {t.look === "sheet" ? <Sheet2D x={180} y={592} h={430} o={MAN} pose={POSE} />
            : <StickLook.Provider value={t.look}><Stick2D x={180} y={592} h={430} o={MAN} pose={POSE} /></StickLook.Provider>}
          <text x={180} y={66} fontSize={52} fill="#1c1a17" {...txt}>{t.id}</text>
          <text x={180} y={104} fontSize={25} fill="#5c554a" {...txt}>{t.note}</text>
        </svg>
      ))}
    </InkScale.Provider>
  </AbsoluteFill>
);
