# Graph Report - My-pocket-  (2026-12-08)

## Corpus Check
- 88 files · ~72,071 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 551 nodes · 2302 edges · 38 communities (17 shown, 21 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 49 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `290eb07a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- NvidiaV4.tsx
- sys
- NvidiaDemo.tsx
- package.json
- NvidiaDemo.tsx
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
- kit.tsx
- Main.tsx
- stills.mjs
- react
- stockholm-syndrome/_ledger.md

## God Nodes (most connected - your core abstractions)
1. `Box()` - 103 edges
2. `Cyl()` - 77 edges
3. `seg()` - 66 edges
4. `lerp()` - 60 edges
5. `Person()` - 60 edges
6. `Glow()` - 59 edges
7. `Cam()` - 57 edges
8. `Ball()` - 57 edges
9. `Floor()` - 48 edges
10. `Lights()` - 46 edges

## Surprising Connections (you probably didn't know these)
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `Cam()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `FaceGroup()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `hand()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in romanian-box (engine/src/style/money.tsx)` --references--> `toWorld()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/videos/NvidiaV4.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `camAt()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx

## Import Cycles
- None detected.

## Communities (38 total, 21 thin omitted)

### Community 0 - "NvidiaV4.tsx"
Cohesion: 0.06
Nodes (89): Barrier(), Bench(), Bin(), Building(), Card(), ChipStack(), Curtain(), Dice() (+81 more)

### Community 1 - "sys"
Cohesion: 0.07
Nodes (5): note(), save(), t(), circle_logo(), square_crop()

### Community 2 - "NvidiaDemo.tsx"
Cohesion: 0.12
Nodes (58): analyst, Captions(), ceo, ceoPos(), crowdLooks, Ctx, CUTS, G (+50 more)

### Community 3 - "package.json"
Cohesion: 0.09
Nodes (30): @fontsource/inter, lucide-react, react-dom, @remotion/cli, @remotion/layout-utils, @remotion/media-utils, @remotion/paths, @remotion/three (+22 more)

### Community 4 - "NvidiaDemo.tsx"
Cohesion: 0.17
Nodes (63): Cam(), Crown(), hand(), HangLamp(), Mug(), SpotCone(), Capsule(), GSwitch() (+55 more)

### Community 5 - "StainlessSteel.tsx"
Cohesion: 0.08
Nodes (22): Ctx, cutA, cutB, CUTS, harry, io, K1, K10 (+14 more)

### Community 6 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowJs, esModuleInterop, jsx, module, moduleResolution, noEmit, resolveJsonModule (+4 more)

### Community 7 - "Genesis.tsx"
Cohesion: 0.09
Nodes (29): Key, Dial(), Mesa(), R(), Rock(), Sage(), V3, Ctx (+21 more)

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
Cohesion: 0.15
Nodes (12): camAt(), v(), cr(), smooth(), ACTION LIBRARY (what exists; extend and log new entries), Added in genesis-crash (engine/src/style/genesis.tsx), Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts), Added in stainless-steel (engine/src/style/steel.tsx) (+4 more)

### Community 32 - "Stockholm.tsx"
Cohesion: 0.08
Nodes (49): Arrow3D(), Extrude(), FaceGroup(), CaseBoard(), DepositWall(), Drill(), GasCloud(), HEART (+41 more)

### Community 33 - "kit.tsx"
Cohesion: 0.11
Nodes (19): @react-three/fiber, three, @react-three/fiber@^8.17.10, three@^0.170.0, Calendar(), Room(), Arms, drawPuppet() (+11 more)

### Community 34 - "Main.tsx"
Cohesion: 0.16
Nodes (12): Captions(), Ctx, FPS, G, groups, hero, Inner(), LEAD (+4 more)

### Community 35 - "stills.mjs"
Cohesion: 0.20
Nodes (4): cands, found, [eng, id, out, scale, list], gl

### Community 36 - "react"
Cohesion: 0.47
Nodes (4): react, remotion, react@^18.3.1, Root()

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `react` to `NvidiaV4.tsx`, `kit.tsx`, `NvidiaDemo.tsx`, `package.json`, `Main.tsx`, `NvidiaDemo.tsx`, `Stockholm.tsx`, `Genesis.tsx`, `StainlessSteel.tsx`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `NvidiaV4.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.05811027224891329 - nodes in this community are weakly interconnected._
- **Why does `remotion` connect `react` to `NvidiaV4.tsx`, `kit.tsx`, `NvidiaDemo.tsx`, `package.json`, `Main.tsx`, `StainlessSteel.tsx`, `Stockholm.tsx`, `Genesis.tsx`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.07312925170068027 - nodes in this community are weakly interconnected._
- **Why does `Box()` connect `NvidiaV4.tsx` to `Stockholm.tsx`, `kit.tsx`, `NvidiaDemo.tsx`, `NvidiaDemo.tsx`, `StainlessSteel.tsx`, `Genesis.tsx`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `NvidiaDemo.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.11639344262295082 - nodes in this community are weakly interconnected._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.09032258064516129 - nodes in this community are weakly interconnected._