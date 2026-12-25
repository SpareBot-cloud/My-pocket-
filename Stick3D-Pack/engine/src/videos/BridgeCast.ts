// Cast for the suspension-bridge cable Short. Stickman Animation Style V2.2 (round figure). Heights are given per shot in metres.
import type { Outfit } from "../style/flat2d";
// hero: lean engineer, flat cap, round glasses, brown waistcoat over a cream shirt with rolled sleeves, brown boots
export const HERO: Outfit = { shirt: "#ece5d2", collar: true, sleeve: "rolled", vest: "#6a4a2e", buttons: 4, pants: "#4a4036", belt: "#2a1c10", shoes: "#4a3220", shoeStyle: "boot", hair: "slick", hairColor: "#4a3020", hat: "cap", hatColor: "#7a6a4a", glasses: true, mustache: "#4a3020" };
// rival chief engineer: tall, navy double-breasted peacoat, white shirt, red cravat, black hat, silver moustache, black leather shoes
export const RIVAL: Outfit = { shirt: "#fafafa", collar: true, sleeve: "long", jacket: "#1d2a44", lapel: true, tie: "#c02030", buttons: 4, pants: "#14161c", shoes: "#141414", shoeStyle: "leather", hair: "slick", hairColor: "#a4a9b0", hat: "fedora", hatColor: "#16181c", mustache: "#a4a9b0", buttonColor: "#d8b84a" };
// dockers (mixed heights/outfits so a crowd reads as a crowd)
export const DOCK: Outfit[] = [
  { shirt: "#7a8a5a", collar: true, sleeve: "rolled", vest: "#3a3a3a", buttons: 3, pants: "#4a4a52", shoes: "#3a2a1a", shoeStyle: "boot", hair: "none", hat: "cap", hatColor: "#2a2a2e", mustache: "#3a2a1a" },
  { shirt: "#b86a4a", sleeve: "short", pants: "#3a4a62", shoes: "#3a2a1a", shoeStyle: "boot", hair: "slick", hairColor: "#2a1a10" },
  { shirt: "#d8d4c4", collar: true, sleeve: "long", vest: "#8a6a3a", buttons: 3, pants: "#5a5242", shoes: "#2a1a10", shoeStyle: "leather", hair: "none", hat: "cap", hatColor: "#8a6a3a", mustache: "#6a4a2a" },
  { shirt: "#9aa8b0", sleeve: "rolled", pants: "#3a3a3a", shoes: "#2a2a2a", shoeStyle: "boot", hair: "whiteSides", hairColor: "#e8e8e8", mustache: "#e0e0e0", hat: "cap", hatColor: "#4a5a6a" },
  { shirt: "#c8b04a", sleeve: "short", pants: "#4a3a2a", shoes: "#3a2414", shoeStyle: "boot", hair: "none", hat: "cap", hatColor: "#c04a2a" },
];
// barge crew (rival's men): dark jackets, caps, one hard hat
export const CREW: Outfit[] = [
  { shirt: "#5a6a7a", sleeve: "long", vest: "#c8632a", buttons: 2, pants: "#2e3440", shoes: "#2a1a10", shoeStyle: "boot", hair: "none", hat: "hard", hatColor: "#e6c030" },
  { shirt: "#8a4a3a", sleeve: "rolled", pants: "#3a3a42", shoes: "#2a1a10", shoeStyle: "boot", hair: "slick", hairColor: "#1a1a1a", hat: "cap", hatColor: "#2a2e36", mustache: "#1a1a1a" },
  { shirt: "#6a7a5a", sleeve: "rolled", vest: "#4a3a2a", buttons: 3, pants: "#3e3a34", shoes: "#2a1a10", shoeStyle: "boot", hair: "none", hat: "cap", hatColor: "#6a4a2a" },
];
