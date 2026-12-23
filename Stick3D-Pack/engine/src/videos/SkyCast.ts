// Cast for the skyscraper-with-a-hole Short. Stickman Animation Style V2.2.
import type { Outfit } from "../style/flat2d";
// the builder: yellow hard hat, blue work shirt (rolled sleeves) under an orange hi-vis vest, dark work trousers, brown work boots
export const BUILDER: Outfit = { shirt: "#4a7fc0", sleeve: "rolled", vest: "#f2891c", buttons: 3, pants: "#3b4c6b", belt: "#5a3a1c", shoes: "#6a4a2a", shoeStyle: "boot", hair: "none", hat: "hard", hatColor: "#f2c230", mustache: "#3a2a1a" };
// the rival: silver slick hair + small mustache, charcoal suit, white shirt, red power tie, black leather shoes
export const RIVAL: Outfit = { shirt: "#fafafa", collar: true, sleeve: "long", jacket: "#2c3140", lapel: true, tie: "#c02030", buttons: 2, pants: "#2c3140", shoes: "#161616", shoeStyle: "leather", hair: "slick", hairColor: "#a4a9b0", mustache: "#7a7e86" };
// office staff (top floor of the rival's tower)
export const STAFF: Outfit[] = [
  { shirt: "#e8f0fb", collar: true, sleeve: "long", tie: "#3a5a9a", pants: "#3a3a46", shoes: "#2a1a10", shoeStyle: "leather", hair: "slick", hairColor: "#2a1a10" },
  { shirt: "#f4d6de", collar: true, sleeve: "rolled", pants: "#4a3a52", shoes: "#2a2a2e", shoeStyle: "sneaker", shoeAccent: "#ffffff", hair: "slick", hairColor: "#5a3418", glasses: true },
  { shirt: "#d9ecd0", collar: true, sleeve: "short", tie: "#8a3a2a", pants: "#2e3d5a", shoes: "#3a2414", shoeStyle: "leather", hair: "none", mustache: "#3a2a1a" },
  { shirt: "#fbe9b8", collar: true, sleeve: "long", pants: "#5a4a3a", shoes: "#1a1a1a", shoeStyle: "leather", hair: "slick", hairColor: "#141414", glasses: true },
];
