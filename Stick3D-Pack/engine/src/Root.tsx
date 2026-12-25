import React from "react";
import { Composition } from "remotion";
import "@fontsource/inter/900.css";
import { Main } from "./Main";
import { NvidiaV4 } from "./videos/NvidiaV4";
import { RomanianBox } from "./videos/RomanianBox";
import { StainlessSteel } from "./videos/StainlessSteel";
import { Genesis } from "./videos/Genesis";
import { Stockholm } from "./videos/Stockholm";
import { MitBlackjack } from "./videos/MitBlackjack";
import { FatalInsomnia } from "./videos/FatalInsomnia";
import { Sarajevo, SJ_FRAMES } from "./videos/Sarajevo";
import { JCom, JC_FRAMES } from "./videos/JCom";
import { Vasa, VA_FRAMES } from "./videos/Vasa";
import { Zeigarnik, ZG_FRAMES } from "./videos/Zeigarnik";
import { FaceOnMars, FM_FRAMES } from "./videos/FaceOnMars";
import { RichardIII, RI_FRAMES } from "./videos/RichardIII";
import { EagleKiller, EK_FRAMES } from "./videos/EagleKiller";
import { YellowYellow, YY_FRAMES } from "./videos/YellowYellow";
import { Stratton, ST_FRAMES } from "./videos/Stratton";
import { FakeWine, KW_FRAMES } from "./videos/FakeWine";
import { Scotchgard, SG_FRAMES } from "./videos/Scotchgard";
import { Alkemade, NA_FRAMES } from "./videos/Alkemade";
import { Didius, DJ_FRAMES } from "./videos/Didius";
import { Tungsten, TungstenStick, TungstenPH, TG_FRAMES } from "./videos/Tungsten";
import { Sucralose, SQ_FRAMES } from "./videos/Sucralose";
import { TungstenPHBg } from "./videos/TungstenPH";
import { HandshakeSheet, CastSheet } from "./videos/StickSheet";
import { VersionSheet } from "./videos/VersionSheet";
import { LacquerBg } from "./videos/LacquerBg";
import { Lacquer, LQ_FRAMES } from "./videos/Lacquer";
import { SkyBg } from "./videos/SkyBg";
import { Skyscraper, SKY_FRAMES } from "./videos/Skyscraper";
import { BridgeBg } from "./videos/BridgeBg";
import { Bridge, BRIDGE_FRAMES } from "./videos/Bridge";
import { Ore, ORE_FRAMES } from "./videos/Ore";
// DURATION: set durationInFrames = ceil(voiceover_seconds * 30). Use --props or edit per video.
export const Root: React.FC = () => <>
  <Composition id="Main" component={Main} width={720} height={1280} fps={30} durationInFrames={60} />
  <Composition id="NvidiaV4" component={NvidiaV4} width={720} height={1280} fps={30} durationInFrames={661} />
  <Composition id="RomanianBox" component={RomanianBox} width={720} height={1280} fps={30} durationInFrames={1382} />
  <Composition id="StainlessSteel" component={StainlessSteel} width={720} height={1280} fps={30} durationInFrames={1373} />
  <Composition id="Genesis" component={Genesis} width={720} height={1280} fps={30} durationInFrames={1444} />
  <Composition id="Stockholm" component={Stockholm} width={720} height={1280} fps={30} durationInFrames={1316} />
  <Composition id="MitBlackjack" component={MitBlackjack} width={720} height={1280} fps={30} durationInFrames={1431} />
  <Composition id="FatalInsomnia" component={FatalInsomnia} width={720} height={1280} fps={30} durationInFrames={1386} />
  <Composition id="Sarajevo" component={Sarajevo} width={720} height={1280} fps={30} durationInFrames={SJ_FRAMES} />
  <Composition id="JCom" component={JCom} width={720} height={1280} fps={30} durationInFrames={JC_FRAMES} />
  <Composition id="Vasa" component={Vasa} width={720} height={1280} fps={30} durationInFrames={VA_FRAMES} />
  <Composition id="Zeigarnik" component={Zeigarnik} width={720} height={1280} fps={30} durationInFrames={ZG_FRAMES} />
  <Composition id="FaceOnMars" component={FaceOnMars} width={720} height={1280} fps={30} durationInFrames={FM_FRAMES} />
  <Composition id="RichardIII" component={RichardIII} width={720} height={1280} fps={30} durationInFrames={RI_FRAMES} />
  <Composition id="EagleKiller" component={EagleKiller} width={720} height={1280} fps={30} durationInFrames={EK_FRAMES} />
  <Composition id="YellowYellow" component={YellowYellow} width={720} height={1280} fps={30} durationInFrames={YY_FRAMES} />
  <Composition id="Stratton" component={Stratton} width={720} height={1280} fps={30} durationInFrames={ST_FRAMES} />
  <Composition id="FakeWine" component={FakeWine} width={720} height={1280} fps={30} durationInFrames={KW_FRAMES} />
  <Composition id="Scotchgard" component={Scotchgard} width={720} height={1280} fps={30} durationInFrames={SG_FRAMES} />
  <Composition id="Didius" component={Didius} width={720} height={1280} fps={30} durationInFrames={DJ_FRAMES} />
  <Composition id="Tungsten" component={Tungsten} width={720} height={1280} fps={30} durationInFrames={TG_FRAMES} />
  <Composition id="Sucralose" component={Sucralose} width={720} height={1280} fps={30} durationInFrames={SQ_FRAMES} />
  <Composition id="TungstenPH" component={TungstenPH} width={720} height={1280} fps={30} durationInFrames={TG_FRAMES} />
  <Composition id="Lacquer" component={Lacquer} width={720} height={1280} fps={30} durationInFrames={LQ_FRAMES} />
  <Composition id="SkyBg" component={SkyBg} width={720} height={1280} fps={30} durationInFrames={1} defaultProps={{ shot: "w1", layer: "all" }} />
  <Composition id="BridgeBg" component={BridgeBg} width={720} height={1280} fps={30} durationInFrames={1} defaultProps={{ shot: "w2", tod: "day", layer: "all" }} />
  <Composition id="Bridge" component={Bridge} width={720} height={1280} fps={30} durationInFrames={BRIDGE_FRAMES} />
  <Composition id="BridgeFx" component={Bridge} width={720} height={1280} fps={30} durationInFrames={BRIDGE_FRAMES} defaultProps={{ fx: true }} />
  <Composition id="Ore" component={Ore} width={720} height={1280} fps={30} durationInFrames={ORE_FRAMES} />
  <Composition id="BridgeBl" component={Bridge} width={720} height={1280} fps={30} durationInFrames={BRIDGE_FRAMES} defaultProps={{ fx: true, look: "v1.1" as const, bg: "br_blfx" }} />
  <Composition id="Skyscraper" component={Skyscraper} width={720} height={1280} fps={30} durationInFrames={SKY_FRAMES} />
  <Composition id="LacquerBg" component={LacquerBg} width={720} height={1280} fps={30} durationInFrames={1} defaultProps={{ shot: "room" }} />
  <Composition id="HandshakeSheet" component={HandshakeSheet} width={2160} height={1280} fps={30} durationInFrames={1} />
  <Composition id="CastSheet" component={CastSheet} width={2160} height={1000} fps={30} durationInFrames={1} />
  <Composition id="VersionSheet" component={VersionSheet} width={1080} height={1280} fps={30} durationInFrames={1} />
  <Composition id="TungstenPHBg" component={TungstenPHBg} width={720} height={1280} fps={30} durationInFrames={1} defaultProps={{ shot: "shop" }} />
  <Composition id="TungstenStick" component={TungstenStick} width={720} height={1280} fps={30} durationInFrames={TG_FRAMES} />
  <Composition id="Alkemade" component={Alkemade} width={720} height={1280} fps={30} durationInFrames={NA_FRAMES} />
</>;
