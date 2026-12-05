# Character proportions (LOCKED, user-approved 2026-12-05)
Reference: user's screenshot (round head on a tall slim capsule body, thin legs). The head must NEVER look bigger than the body.
- Head diameter : body height : leg length ≈ 1 : 1.4 : 0.9; body width ≈ 0.8 x head diameter.
- In `pack/engine/src/style/puppet.ts` (canvas H = figure-card height): head radius 0.125H, capsule torso 0.2H wide x 0.35H tall (roundRect), legs 0.225H, small shoes; face features scale with the head (FS).
- IK heights from feet (x puppet h): head centre 0.68, mouth 0.62, cheek [±0.1, 0.64], shoulders ~0.50, chest/hold 0.30–0.45.
- Old big-head v4 puppet is NOT to be used again.
