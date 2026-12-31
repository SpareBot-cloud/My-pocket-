# Film effects per shot (rules/FILM-EFFECTS.md + Arghya's list for this Short)
Asked for: soft shadows + ambient occlusion (kitchen, courtroom), bloom on the fire only, volumetric fog (fire smoke, kitchen sunbeams), procedural textures (paper, snow), ACES tone mapping everywhere.

| effect | where |
|---|---|
| ACES 2.0 view transform, path-traced soft shadows + natural occlusion | every shot |
| Bloom / halation | S6 only (flames), as asked |
| Real volume (dusty air) + fake sunbeams | S2, S3, S4a, S9, S10, S11 |
| Smoke + fire: own 3D gas simulation, ray-marched, lights the wall | S6; thin smoke S7 |
| Depth of field | every shot (strong S1, S14) |
| Glass: lens that really refracts, window panes with sky reflection | S1, S14 / S2-S5, S8, S12 |
| Procedural paper, notes let light through (translucent) | S1-S5, S8, S11, S13, S14 |
| Procedural snow: drifts, light scattering inside (SSS), snow caps, falling flakes, crumbs | S8 |
| Soot, grime, worn paint, brushed metal, engraved plate relief | S3, S4, S6-S10 |
| Cloth: striped awnings and flag that let light through | S4b, S5, S11 |
| Physics: ballistic junk, landing hop, dust puffs, fluttering notes, door bounce, camera swing overshoot | S7, S9, S12, S13 |
| Leaves / plants as real geometry | S7 weeds, S8 bare tree, S13 palms |
| Emission | S1 glowing HS, S4b red X, S6 fire, S12 studio lamps |
| Motion blur | fast moves (S7 drop, S12 swing): in-between frames blended |
| Grade (warm light, cool shadow), vignette, corner lens blur, floating dust, fine grain | every shot (post + Remotion FilmLook) |

Left out: lens flare and night looks (daytime only, bloom asked for the fire only), rain, water caustics (no such subject).
