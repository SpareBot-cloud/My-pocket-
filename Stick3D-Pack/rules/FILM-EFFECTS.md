# Film effects (owner, 2026-12-24: use them as they fit, on EVERY video)

Pick per scene; subtle beats strong. Characters stay crisp. Gale, night and diagram shots stay mostly clean.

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

Skip: radial blur (except one very fast moment), strong grain (file size).
Order: render stills, run `still_fx.py` BEFORE rendering (outputs `br_fx/`, not committed, originals kept), add the overlays under the captions.
Worked example: `engine/src/videos/Bridge.tsx` (`fxLayer`) + `02-videos/suspension-bridge/fx.json`; render comp `BridgeFx`.
Full notes: project file `reference/17-film-effects/page.md`.
