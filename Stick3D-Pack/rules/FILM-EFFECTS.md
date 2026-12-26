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

Skip: radial blur (except one very fast moment), strong grain (file size).
Order: render stills, run `still_fx.py` BEFORE rendering (outputs `br_fx/`, not committed, originals kept), add the overlays under the captions.
Worked example: `engine/src/videos/Bridge.tsx` (`fxLayer`) + `02-videos/suspension-bridge/fx.json`; render comp `BridgeFx`.
Full notes: project file `reference/17-film-effects/page.md`.
