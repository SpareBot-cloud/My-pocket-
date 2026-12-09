# Graph Report - My-pocket-  (2026-12-09)

## Corpus Check
- 96 files · ~82,079 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 614 nodes · 2665 edges · 38 communities (15 shown, 23 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 59 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fdee582a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- sys
- Person
- package.json
- MitBlackjack.tsx
- StainlessSteel.tsx
- compilerOptions
- Genesis.tsx
- MASTER PROMPT — "Stick-in-3D" video factory (9:16, locked)
- Ponytail
- stainless-steel/_ledger.md
- bench_render.sh
- README.md
- setup.sh
- _ledger.md
- CLAUDE.md
- CREATIVE-FREEDOM.md
- LEDGER.template.md
- QUALITY-CHECKLIST.md
- RULES.md
- STYLE-RULES-v2.md
- STYLE-SPEC.md
- START-HERE.md
- bootstrap_remotion.sh
- env_report.sh
- forensics.sh
- ENV-REPORT.md
- CLAUDE.md
- romanian-box/_ledger.md
- ACTION LIBRARY (what exists; extend and log new entries)
- genesis-crash/_ledger.md
- Stockholm.tsx
- solid_check.mjs
- NvidiaDemo.tsx
- Box
- stockholm-syndrome/_ledger.md
- mit-blackjack/_ledger.md
- solid_check.sh

## God Nodes (most connected - your core abstractions)
1. `Box()` - 117 edges
2. `Cyl()` - 84 edges
3. `seg()` - 79 edges
4. `Person()` - 72 edges
5. `lerp()` - 71 edges
6. `Glow()` - 70 edges
7. `Cam()` - 68 edges
8. `Ball()` - 62 edges
9. `Floor()` - 55 edges
10. `Sign()` - 53 edges

## Surprising Connections (you probably didn't know these)
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `camAt()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `Cam()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in romanian-box (engine/src/style/money.tsx)` --references--> `toWorld()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/videos/NvidiaV4.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `FaceGroup()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `hand()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx

## Import Cycles
- None detected.

## Communities (38 total, 23 thin omitted)

### Community 1 - "sys"
Cohesion: 0.07
Nodes (5): note(), save(), t(), circle_logo(), square_crop()

### Community 2 - "Person"
Cohesion: 0.17
Nodes (64): S1(), S2(), S3(), S4(), S5(), Ctx, Demo(), FPS (+56 more)

### Community 3 - "package.json"
Cohesion: 0.07
Nodes (37): @fontsource/inter, lucide-react, react-dom, @react-three/fiber, remotion, @remotion/cli, @remotion/layout-utils, @remotion/media-utils (+29 more)

### Community 4 - "MitBlackjack.tsx"
Cohesion: 0.09
Nodes (50): BJTable(), Briefcase(), CctvWall(), Chalkboard(), Cocktail(), CountBubble(), OddsScale(), Ping() (+42 more)

### Community 5 - "StainlessSteel.tsx"
Cohesion: 0.10
Nodes (37): Glow(), Knife(), R(), Rain(), ScrapHeap(), Sparkle(), SteelBar(), add() (+29 more)

### Community 6 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowJs, esModuleInterop, jsx, module, moduleResolution, noEmit, resolveJsonModule (+4 more)

### Community 7 - "Genesis.tsx"
Cohesion: 0.09
Nodes (49): Arrow3D(), Crown(), Key, Capsule(), Dial(), GhostFoil(), GSwitch(), Heli() (+41 more)

### Community 8 - "MASTER PROMPT — "Stick-in-3D" video factory (9:16, locked)"
Cohesion: 0.20
Nodes (9): 0. FIRST MESSAGE BEHAVIOUR (do this immediately, no questions first), 1. LOCKED SPEC, 2. WHAT "TOP TIER" MEANS HERE (non-negotiable quality), 3. CREATIVE FREEDOM (anti-template), 4. WHAT EXISTS (reuse, do not rewrite), 5. PUPPET / ENGINE FACTS LEARNED (avoid these bugs), 6. PIPELINE PER VIDEO, 7. HONEST LIMITS (state them, never over-promise) (+1 more)

### Community 9 - "Ponytail"
Cohesion: 0.40
Nodes (4): Before you write, Levels, Ponytail, The smallest complete change

### Community 27 - "ENV-REPORT.md"
Cohesion: 0.33
Nodes (5): Chromium, GPU, Network (HTTP status; 000 = blocked/unreachable), Python libs, Tools

### Community 30 - "ACTION LIBRARY (what exists; extend and log new entries)"
Cohesion: 0.25
Nodes (7): ACTION LIBRARY (what exists; extend and log new entries), Added in genesis-crash (engine/src/style/genesis.tsx), Added in stainless-steel (engine/src/style/steel.tsx), Added in stockholm (engine/src/style/stockholm.tsx, videos/Stockholm.tsx), Implemented in engine/src/style/puppet.ts, Implemented patterns in examples/NvidiaDemo.tsx (copy, then adapt), To build the first time they are needed (recipe)

### Community 32 - "Stockholm.tsx"
Cohesion: 0.08
Nodes (50): Extrude(), seg(), CaseBoard(), DepositWall(), Drill(), GasCloud(), HEART, Heart() (+42 more)

### Community 33 - "solid_check.mjs"
Cohesion: 0.15
Nodes (8): cands, found, [eng, id, nth = "10", range], gl, hits, out, [eng, id, out, scale, list], gl

### Community 34 - "NvidiaDemo.tsx"
Cohesion: 0.06
Nodes (42): react, analyst, Captions(), ceo, ceoPos(), crowdLooks, Ctx, CUTS (+34 more)

### Community 35 - "Box"
Cohesion: 0.05
Nodes (102): Captions(), Inner(), Barrier(), Bench(), Bin(), Building(), camAt(), v() (+94 more)

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `NvidiaDemo.tsx` to `Stockholm.tsx`, `Person`, `Box`, `package.json`, `MitBlackjack.tsx`, `StainlessSteel.tsx`, `Genesis.tsx`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.07312925170068027 - nodes in this community are weakly interconnected._
- **Why does `remotion` connect `package.json` to `Stockholm.tsx`, `NvidiaDemo.tsx`, `Box`, `Person`, `MitBlackjack.tsx`, `StainlessSteel.tsx`, `Genesis.tsx`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.07307692307692308 - nodes in this community are weakly interconnected._
- **Why does `@remotion/cli` connect `package.json` to `solid_check.mjs`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `MitBlackjack.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.08974358974358974 - nodes in this community are weakly interconnected._
- **Should `StainlessSteel.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.09615384615384616 - nodes in this community are weakly interconnected._