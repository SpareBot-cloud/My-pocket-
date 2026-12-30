# Film-effects audit (gravel railroad Short, V1.2). Every effect from rules/FILM-EFFECTS.md; shots in PLAN.md and blender-bg/grvshots*.py. X = used, - = not used / subject not in the shot.
| Effect | S1 | S2-S4 | S5-S6 | S7 | S8 | S9a | S9b, S13 | S10-S11 | S12 | S14 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bloom + halation (lamps, headlights, tail lights) | X | X | X | X | X | X | X | X | X | X |
| Film grade (cold night, warm day, rosy dawn) | X | X | X | X | X | X | X | X | X | X |
| Depth of field (Cycles, background/foreground blur) | X | S3-S4 | S5 | X | X | - | X | S11b - | X | - |
| Haze + fake light beams (no volumetric fog) | X | haze | X | X | haze | X | haze | - | X | haze |
| Dust motes in the air | - | - | - | - | - | - | - | X | - | X |
| Lens flare (small round ghosts only) | - | - | - | - | - | - | - | - | - | - |
| Reflection (wet rails, wet ballast, puddles, flood) | X | - | X | X | X | X | - | - | X | X (river) |
| Water caustics | - | - | - | - | - | - | - | - | - | - |
| Rim light (dark trains and people against the dark) | X | - | X | X | X | X | X | X | X | - |
| Alpha-cut foliage (real fir/pine/shrub cards, 3D grass tufts) | X | X | X | X | - | X | - | - | X | X |
| Roughness + normal maps, displacement (granite, concrete slab, soil, ties) | X | X | X | X | X | X | X | X | X | X |
| Scattering (instanced granite stones, grass tufts, concrete chips) | X | X | X | X | X | X | - | X | X | X |
| Weathering (grimy paint, stained concrete, rusty rail) | X | X | X | X | X | X | X | X | X | X |
| Real glass (cab windows, glass hidden only where a card sits behind it) | X | X | X | X | - | X | X | - | X | X |
| Glossy clearcoat paint (silver express, green loco) | X | X | X | X | - | X | X | X | X | X |
| Painted lettering | - | - | - | - | - | - | - | - | - | - |
| Character inside the object (rival and crew in the cab window, engineer in the cab) | - | S4 | S6 | - | - | - | X | - | X | - |
| Motion blur (Cycles true blur; trains, wheels, sparks, stones) | X | X | X | X | X | X | X | X | X | X |
| Falling debris / sparks / dust puffs (stone pour, concrete chips, brake sparks, drops) | X (hopping stones) | S3 | - | X | X | - | X | X | - | - |
| Rain streaks + drops on the glass (video overlay) | X | - | X | X | X | X | X | - | X | - |
| Radial blur (very light, corners) | X | X | X | X | X | X | X | X | X | X |
| Film grain (faint, last step of tools/grv_assemble.sh) | X | X | X | X | X | X | X | X | X | X |
Not used on purpose: lens flare and water caustics (no sun in a rain night, no clear water surface in view), painted lettering (no numbers or names in the plan), subsurface scattering (foliage is flat alpha cards, lit from the front).
