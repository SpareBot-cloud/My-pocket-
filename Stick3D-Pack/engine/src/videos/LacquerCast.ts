// Cast for the lacquer / nocebo Short (Japan, 1960s school experiment). Stickman Animation Style V2.2.
import type { Outfit } from "../style/flat2d";
// teenage schoolboy: black gakuran (closed stand collar, gold buttons), black trousers, black school shoes
export const BOY: Outfit = { shirt: "#f2f2ee", sleeve: "long", jacket: "#1f2230", closed: true, collarUp: true, buttons: 5, buttonColor: "#d8b040", pants: "#1f2230", shoes: "#1a1a1c", shoeStyle: "leather", hair: "slick", hairColor: "#141414" };
// researcher: white lab coat over shirt and tie, round glasses, neat dark hair, brown leather shoes
export const DOC: Outfit = { shirt: "#ffffff", collar: true, sleeve: "long", coat: "#f7f6f1", tie: "#2a3a5c", buttons: 3, pants: "#3a3a42", shoes: "#4a2c16", shoeStyle: "leather", hair: "slick", hairColor: "#161616", glasses: true };
// other boys in the line-up (canvas sneakers, rubber boots) and a sandal/geta wearer for the style sheet
export const KID: Outfit = { ...BOY, shoes: "#2a4a8a", shoeStyle: "sneaker", shoeAccent: "#e8e4dc", hairColor: "#3a2414" };
export const WORKER: Outfit = { shirt: "#d8c890", sleeve: "rolled", vest: "#4a5a3a", buttons: 3, pants: "#4a4034", shoes: "#5a3a1c", shoeStyle: "boot", hair: "none", mustache: "#2a1a10", hat: "cap", hatColor: "#3a4a5a" };
