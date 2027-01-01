---
name: render-effects
description: Realism render effects for Once Animated 3D videos (HDRI sky, PBR materials, color grading, motion blur, eroded terrain, wave water). Use when planning or building a 3D scene.
---
# Render effects

## Before every render (standard rule)
Check each effect against the script and the user's style.
- Fits, even a little: use it.
- Full strength would hurt the scene: use only a little.
- Full strength does not hurt the scene: use it without limit.
- Does not fit at all: leave it out.

Status: saved from reference reels, NOT yet tested in Stick3D-Pack. Test on one scene, show the user a still, then use.

Rules: daytime only (no night scenes). Keep stick figures and their acting. Animate from useCurrentFrame(), never a clock, so renders repeat exactly.

## HDRI sky
- Get a daytime HDRI from polyhaven.com (CC0), 1k or 2k, into engine/public/.
- Load with RGBELoader (three/examples/jsm/loaders/RGBELoader.js) inside delayRender/continueRender.
- Set texture.mapping = THREE.EquirectangularReflectionMapping, then scene.background and scene.environment.

## PBR materials
- The engine uses meshToonMaterial, which the HDRI does not light. Use meshStandardMaterial (roughness, metalness, normal map) on props, ground, buildings.
- CC0 textures: polyhaven.com.

## Color grading
- Start from Grade in engine/src/style/kit.tsx: warm highlights, cool shadows, a little more saturation and contrast.
- Set tone mapping once (ACESFilmic) and adjust exposure so the sky does not burn out.

## Motion blur
- Fast moments only; render time grows with the sample count.
- See ../remotion-best-practices/remotion-markup/motion-blur.md. Check it works with ThreeCanvas before using it on a whole scene.

## Erosion noise (mountains)
- Displace a subdivided plane with seeded, layered ridged noise; flatten valleys; color by height and slope.
- This imitates erosion, it is not a simulation.

## Wave shader (water)
- Vertex shader summing a few sine/Gerstner waves, time uniform = frame / fps.
- Reflective material so the HDRI shows on the surface.
