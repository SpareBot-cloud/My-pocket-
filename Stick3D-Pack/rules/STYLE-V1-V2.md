# Character styles: V1.2 (default), V1.1, V2, V2.1 and V2.2
Both use the same realistic Blender 3D backgrounds (`blender-bg/`, e.g. `tungsten.py` + `oa.py`) with flat 2D outlined characters drawn on top (`engine/src/style/flat2d.tsx`, `Stick2D`). Only the character body differs.

## Default for every new video (owner, 2026-12-25; do not ask which style)
- Characters: V1.2 (Sheet) = V1.1 with the body drawn from the owner's character sheet: big round cream head, dot eyes, thin black stick arms with dark gloves, filled trousers, laced boots, story-fit outfit. Code: `engine/src/style/sheet2d.tsx` (`Sheet2D`, same placement as `Stick2D`; arms via `sheetReach`). Example: `engine/src/videos/OreKit.tsx`.
- Scenes look filmed in real life: real sky photo (HDRI) as the light, photo textures, scanned trees (CC0 Poly Haven, `tools/ore_fetch.py`), moving vehicles as true 3D (never flat sprites sliding on 2D lines). Example: `blender-bg/orereal.py`, `ore3d.py`; it adds hours of rendering.
- Film effects on every shot while rendering: every effect in `rules/FILM-EFFECTS.md` that fits the scene. No floating label tags.
- Save new 3D models for reuse (`blender-bg/oretrain.py` is the first).
- Use V1.1, V2, V2.1 or V2.2 below only when the owner names one.

## Stickman Animation Style V1.1 (Arghya, 2026-12-24): V1 updated with the V2 to V2.2 additions. Offer it in place of V1.
- `<StickLook.Provider value="v1.1">`. Body, head and clothed thick limbs are V1's (legs 40u, plain `walk()`). Added: real hands (`pose.lh`/`rh`), story-fit shoes (`shoeStyle`, never round feet), reaction brows and eyes (laugh arcs, wide shock, angry lid), blush, cel shading, peach skin, custom outfits (uniforms, caps/hats, jackets, blindfold), age details (white hair and mustache for old men only). Shoulders match V2.2, so `arm()`/`handAt()` scenes work unchanged.
- Drawing rules: skin forearm under short or rolled sleeves; an elbow never bends inward across the chest (real folded arms excepted); no round stub under a shoe; thin eye and glasses lines.
- Backgrounds: realistic Blender (Cycles) stills rendered once, characters overlaid. Film effects (`rules/FILM-EFFECTS.md`) are applied before the video render: soft shadows, ambient occlusion, water reflections, real depth of field, rim light, normal/roughness maps, clouds, haze, weathering and clutter come from Blender; bloom, halation and grade from `tools/still_fx.py`; dust, beams and flare as overlays.
- First video: the suspension-bridge Short (composition `BridgeBl`; `blender-bg/bridge.py` + `bridge_render.sh`).

## Stickman Animation Style V1 (named by Arghya, 2026-12-20; replaced by V1.1, kept for old videos)
- Cartoon-person body: egg torso with sleeves, thick trousers, round head. Default `Stick2D` (no provider).
- First used on the tungsten fake-gold video.

## Stickman Animation Style V2 (saved by Arghya, 2026-12-20)
- TRUE stickman: egg-shaped head, thin neck, small narrow torso with real clothes (collar, vest/jacket, buttons, tie), long thin ink-black stick arms and legs, round hands, small shoes. Reference: `reference/stickman-character-reference-v1.jpg` (structure only; draw our own characters, never clone).
- Turn on by wrapping the scene: `<StickLook.Provider value={true}>...</StickLook.Provider>` (see `TungstenStick` in `engine/src/videos/Tungsten.tsx`).
- Characters wear usual everyday clothes and are decorated for their age (old man: white hair + mustache, plus cap/hat if it fits; flat cap option `hat: "cap"`).
- Same rules as always: solid objects never clipped (re-draw furniture fronts over characters), voice/visual sync, proofread in-world text.

## Walk + outline (Arghya, 2026-12-20, first used on the sucralose video; applies to ALL future videos, both styles)
- Walking: use `walk(screenDx, u, dir)` from `style/flat2d.tsx` (not the old `walkPose`). Phase comes from the screen distance travelled, so planted feet never slide; the swing knee bends back, the stance leg stays straight, hips dip when legs are apart, arms swing opposite the legs, slight lean, both feet point the way of travel. Pass `screenDx = p.x - p0.x` (feet x now minus feet x at the walk start) and `u = p.h / 100`.
- Outline: slightly thicker character outline. Wrap the video in `<InkScale.Provider value={V2_INK}>` (1.4x outline, limbs 1.16x). Arms redrawn over furniture must use the same widths (see `ArmOver` in `videos/Sucralose.tsx`).
- Old videos are NOT re-rendered (owner's rule: changes apply to the current video and future ones only).

## Versioning rule (Arghya, 2026-12-22)
Each upgrade gets the next number, keeps EVERYTHING from the version before and changes only what he asked. V1 and V2 stay in the pack, untouched. `StickLook` values: `false` = V1, `"v1.1"`, `true` = V2, `"v2.1"`, `"v2.2"`.

## Stickman Animation Style V2.1 (Arghya, 2026-12-22): V2 + real hands + shoes that fit the story
- Wrap the scene in `<StickLook.Provider value="v2.1">`. Hands are real vector hands (`Hand` in `style/flat2d.tsx`: palm, four fingers, thumb), not dots. `pose.lh` / `pose.rh` = `"relaxed" | "open" | "fist" | "point" | "shake" | "flat"`. A handshake = both hands `"shake"`, wrists about one hand apart, forearms meeting at the hands (see `HandshakeSheet` in `videos/StickSheet.tsx`, V2 | V2.1 | V2.2 side by side).
- Shoes fit the character and the story: outfit `shoeStyle` = `"leather" | "sneaker" | "boot" | "sandal" | "geta" | "barefoot"` (+ `shoeAccent` colour). Never flat or round feet.

## Stickman Animation Style V2.2 (Arghya, 2026-12-22): V2.1 + the round figure of his TalesInMotionTv reference screenshot
- Wrap the scene in `<StickLook.Provider value="v2.2">` (everything from V2.1 stays). Figure type only is copied (big egg head with ear bumps, round egg body, thin stick limbs, small dot eyes, thick expressive brows, strong reactions); clothes, faces and details are our own design for each story.
- Head is deliberately big in V2.2 (Arghya asked for the round figure); this overrides the old "head about a third of the height" note for V2.2 videos only.
- Extras: peach skin default, cel-shaded head/body, blush, sweat drop (`pose.sweat`), moods `angry | sad | laugh | scared` added, `o.blindfold`, `o.closed` jacket, `o.buttonColor`. Legs total `LEG22 = 30`: pass it as the 5th argument, `walk(dx, u, dir, base, LEG22)`. Shoulders sit at +-11u, height 62u (`shoulderAt(p, side)` handles this).
- Helpers for arms drawn over furniture: `armGeom`, `ArmOver` (whole arm + hand), `reachArm(p, side, tx, ty, look, bob, elbow)` (elbow DOWN by default), `handAt`.
- First video: `videos/Lacquer.tsx` (cast in `LacquerCast.ts`, three.js room in `LacquerBg.tsx`, leaf art in `LacquerLeaves.tsx`, camera numbers in `LacquerCams.ts`). Trick used there: a top-down macro shot of bare forearms, drawn as tubes + `Hand`, with the 2D layers on one still of a three.js table.
