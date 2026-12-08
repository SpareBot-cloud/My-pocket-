# Graph Report - My-pocket-  (2026-12-08)

## Corpus Check
- 82 files · ~62,667 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 493 nodes · 1914 edges · 32 communities (12 shown, 20 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 37 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6be6d619`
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

## God Nodes (most connected - your core abstractions)
1. `Box()` - 82 edges
2. `Cyl()` - 66 edges
3. `seg()` - 53 edges
4. `lerp()` - 49 edges
5. `Glow()` - 48 edges
6. `Person()` - 47 edges
7. `Ball()` - 47 edges
8. `Cam()` - 44 edges
9. `Floor()` - 40 edges
10. `S1()` - 40 edges

## Surprising Connections (you probably didn't know these)
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `camAt()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in romanian-box (engine/src/style/money.tsx)` --references--> `toWorld()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/videos/NvidiaV4.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `Cam()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `FaceGroup()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `hand()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx

## Import Cycles
- None detected.

## Communities (32 total, 20 thin omitted)

### Community 0 - "NvidiaV4.tsx"
Cohesion: 0.06
Nodes (91): Arrow3D(), Barrier(), Bench(), Bin(), Building(), camAt(), v(), Card() (+83 more)

### Community 1 - "sys"
Cohesion: 0.07
Nodes (5): note(), save(), t(), circle_logo(), square_crop()

### Community 2 - "NvidiaDemo.tsx"
Cohesion: 0.08
Nodes (61): @remotion/three, analyst, Captions(), ceo, ceoPos(), crowdLooks, Ctx, CUTS (+53 more)

### Community 3 - "package.json"
Cohesion: 0.06
Nodes (41): @fontsource/inter, lucide-react, react, react-dom, @react-three/fiber, remotion, @remotion/cli, @remotion/layout-utils (+33 more)

### Community 4 - "NvidiaDemo.tsx"
Cohesion: 0.16
Nodes (66): Cam(), FaceGroup(), hand(), HangLamp(), Mug(), Capsule(), GhostFoil(), GSwitch() (+58 more)

### Community 5 - "StainlessSteel.tsx"
Cohesion: 0.08
Nodes (24): Key, Ctx, cutA, cutB, CUTS, harry, io, K1 (+16 more)

### Community 6 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowJs, esModuleInterop, jsx, module, moduleResolution, noEmit, resolveJsonModule (+4 more)

### Community 7 - "Genesis.tsx"
Cohesion: 0.06
Nodes (45): Captions(), Mesa(), R(), Rock(), Sage(), Calendar(), Grade(), Room() (+37 more)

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
Cohesion: 0.20
Nodes (9): toWorld(), yawTo(), ACTION LIBRARY (what exists; extend and log new entries), Added in genesis-crash (engine/src/style/genesis.tsx), Added in romanian-box (engine/src/style/money.tsx), Added in stainless-steel (engine/src/style/steel.tsx), Implemented in engine/src/style/puppet.ts, Implemented patterns in examples/NvidiaDemo.tsx (copy, then adapt) (+1 more)

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `package.json` to `NvidiaV4.tsx`, `NvidiaDemo.tsx`, `NvidiaDemo.tsx`, `StainlessSteel.tsx`, `Genesis.tsx`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `NvidiaV4.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.05921052631578947 - nodes in this community are weakly interconnected._
- **Why does `remotion` connect `package.json` to `NvidiaV4.tsx`, `NvidiaDemo.tsx`, `StainlessSteel.tsx`, `Genesis.tsx`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.07312925170068027 - nodes in this community are weakly interconnected._
- **Should `NvidiaDemo.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.08484848484848485 - nodes in this community are weakly interconnected._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.05551020408163265 - nodes in this community are weakly interconnected._
- **Should `StainlessSteel.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.07692307692307693 - nodes in this community are weakly interconnected._