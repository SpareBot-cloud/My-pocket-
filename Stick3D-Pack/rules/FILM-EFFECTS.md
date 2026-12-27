# Film effects (owner: on EVERY video)

## The rule (owner, 2026-12-27, replaces "pick what fits")
Use every effect in this list that would make even a small change to a shot, in the main scene OR the background; miss none of those. Leave one out only when it is not needed there, or its subject is not in the shot.
- Before the full render, write an audit table (every shot x every effect: used / subject not in shot) and fix every gap. Check the background of each shot on its own.
- Background trees, bushes and grass are alpha-cut leaf or needle cards with light passing through (`blender-bg/treecards.py`), scattered at random sizes and angles. Never cones or blobs.
- Subtle beats strong still holds (characters stay crisp, never blur the subject); subtle does not mean skipped. Radial blur and grain: very light, but on.

| Effect | Use it | How |
|---|---|---|
| Bloom, halation, film grade | every video | `python3 tools/still_fx.py <video>/fx.json` |
| Depth of field | medium shots with a far background (never blur the characters) | same file, `"dof": [radius, y1, y2]` |
| Haze, soft shadows, clouds, ACES, normal/roughness maps | every 3D set | three.js (`PH`, `Light`) |
| Pollen / dust | sunny or indoor shots | `Pollen` (`engine/src/style/filmfx.tsx`) |
| Lens flare | sunny shots only | `Flare` |
| Fake light beams (instead of volumetric fog) | window, dawn, dusty room | `Beams` |
| Reflection | water, wet or polished floor | flipped faint copy under the base (`Wide` `mir`) |
| Water caustics | hull or wall beside sunlit water | `Caustics` |
| Rim light | dark object that gets lost in the background | light from behind (`Rim` in `BridgeBg.tsx`) |
| Subsurface scattering | leaves, ice, wax, ears against the sun | translucent material or warm edge glow |
| Ambient occlusion | indoor close shots where corners look flat | contact shadows, AO pass only if needed |
| Animated normals | water, wet ice, rain puddles, heat shimmer: the surface bumps move so still water ripples without moving geometry (added 2026-12-26 from Arghya's screenshot) | scroll or animate the normal map / bump texture (Blender: keyframe the texture mapping or noise W; SVG noise on painted water) |
| Glossy clearcoat paint | vehicles and machines | Principled coat weight, low coat roughness (added 2026-12-26 from Arghya's truck reel) |
| Painted lettering / logos | trucks, boats, crates, signs: a made-up name, never a real brand | PIL image mapped on the panel, worn like the paint (added 2026-12-26) |
| Character inside the object | cabs, cockpits, doorways | clip the body to the window opening, draw the arm over the sill (added 2026-12-26) |
| Motion blur | falling or spinning things, flying snow | average sub-frames (added 2026-12-26) |
| Falling debris | breaking, collapse, explosion | many meshes with their own speed and spin (added 2026-12-26) |
| Water spray, mist, wake foam | waterfalls, splashes, boats, slush | particles plus soft discs (added 2026-12-26) |
| Displacement | roads, snow, rock, cracked surfaces | real geometry for drifts and banks, bump for thin cracks |
| Scattering | any ground: grass, stones, snow clumps, bushes | many copies with random size and angle |
| Leaf cards and translucency | every tree, bush, grass tuft | alpha-cut cards, translucent mix |
| Weathering | anything used: vehicles, interiors, signs, posts | chips, wear on edges, dust low down |
| Real glass | windows, lamp lenses, gauge covers | glass with IOR 1.45, a little dust |
| Radial blur | camera shots with one subject | very light, frame corners only, never the subject |
| Film grain | every video | under 1%, moving, added last (`ffmpeg noise`) |

The last seven rows are the page's effects that were missing from this table.
Order: render stills, run `still_fx.py` BEFORE rendering (outputs `br_fx/`, not committed, originals kept), add the overlays under the captions.
Worked example: `engine/src/videos/Bridge.tsx` (`fxLayer`) + `02-videos/suspension-bridge/fx.json`; render comp `BridgeFx`.
Full notes: project file `reference/17-film-effects/page.md`.
