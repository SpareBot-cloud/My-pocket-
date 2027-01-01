# Film effects per shot (rules/FILM-EFFECTS.md, V1.2 look + the "RENDER EFFECTS" line of Arghya's plan)
Asked for: volumetric fog (morning mist, shots 1 and 10), emissive bloom (golden airport, shot 1), planar reflection (boardroom and vault table, 7 and 11), soft shadows + ambient occlusion (3, 4, 5, 7, 11), ACES tone mapping (all).

| effect | where |
|---|---|
| ACES 2.0 view transform, path-traced soft shadows + natural occlusion | every shot |
| Morning mist from the depth picture, lying low over the grass | S1, S10 |
| Emissive gold hologram + bloom, flicker, pop ring, sparks | S1 |
| Mirror reflections that are really traced | S3 mirror, S7 boardroom table, S11 vault table, S5 desk |
| Real 3D grass (blades, moved by a travelling wind wave) | S1, S10, S12 |
| Alpha-cut / real-geometry trees and plants | S1, S4, S6, S9, S10, S12; palms S8b |
| Depth of field | every shot (strong S3, S5) |
| Light shafts + floating dust | S2, S3, S4, S7, S11 |
| Glass and window sky reflection | S2, S4, S6, S7 |
| Water: colour by depth, moving ripples, foam line, sun glitter | S8b |
| Paper and notes that let light through (translucent) | S4 blueprint, S5, S8b, S11 |
| Physics: falling bundles that land and stack (Bullet), bags that settle on the belt, cage bounce, badge flip | S2, S9, S11 |
| Fogged glasses, glowing LED digits, screen glow | S4, S5, S8a |
| Aerial haze | S4 city, S8b far sea, S10, S12 |
| Motion blur | fast moves: zoom S8, rush S9 (true 30 pictures a second + blur) |
| Grade (warm light, cool shadow), vignette, corner lens blur, fine grain | every shot (air_post + Remotion FilmLook) |

Left out: rain, night looks, fire, caustics (no such subject; daytime only).
