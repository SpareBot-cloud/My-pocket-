// Entry for the jet-windmill Short only: the other comps read public/words.json at import time and would throw on this script.
import { registerRoot } from "remotion";
import { RootJet } from "./RootJet";
registerRoot(RootJet);
