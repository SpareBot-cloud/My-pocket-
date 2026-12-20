# Character styles: V1 and V2 (ask the user which, per video)
Both use the same realistic Blender 3D backgrounds (`blender-bg/`, e.g. `tungsten.py` + `oa.py`) with flat 2D outlined characters drawn on top (`engine/src/style/flat2d.tsx`, `Stick2D`). Only the character body differs.

## Before every new video
After the script + voiceover arrive, ask the user ONE question: "Style V1 or V2?" and wait for the answer. (Coordinator asks; thread does not guess.)

## Stickman Animation Style V1 (named by Arghya, 2026-12-20)
- Cartoon-person body: egg torso with sleeves, thick trousers, round head. Default `Stick2D` (no provider).
- First used on the tungsten fake-gold video.

## Stickman Animation Style V2 (saved by Arghya, 2026-12-20)
- TRUE stickman: egg-shaped head, thin neck, small narrow torso with real clothes (collar, vest/jacket, buttons, tie), long thin ink-black stick arms and legs, round hands, small shoes. Reference: `reference/stickman-character-reference-v1.jpg` (structure only; draw our own characters, never clone).
- Turn on by wrapping the scene: `<StickLook.Provider value={true}>...</StickLook.Provider>` (see `TungstenStick` in `engine/src/videos/Tungsten.tsx`).
- Characters wear usual everyday clothes and are decorated for their age (old man: white hair + mustache, plus cap/hat if it fits; flat cap option `hat: "cap"`).
- Same rules as always: solid objects never clipped (re-draw furniture fronts over characters), voice/visual sync, proofread in-world text.
