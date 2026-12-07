# Graph Report - My-pocket-  (2026-12-07)

## Corpus Check
- 74 files · ~52,598 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 443 nodes · 1613 edges · 30 communities (11 shown, 19 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 26 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7636d13e`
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
- RomanianBox.tsx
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

## God Nodes (most connected - your core abstractions)
1. `Box()` - 70 edges
2. `Cyl()` - 51 edges
3. `lerp()` - 42 edges
4. `seg()` - 41 edges
5. `S1()` - 40 edges
6. `Person()` - 39 edges
7. `Glow()` - 37 edges
8. `Ball()` - 35 edges
9. `Floor()` - 34 edges
10. `CanvasPlane()` - 33 edges

## Surprising Connections (you probably didn't know these)
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `Cam()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in romanian-box (engine/src/style/money.tsx)` --references--> `toWorld()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/videos/NvidiaV4.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `camAt()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `FaceGroup()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `hand()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx

## Import Cycles
- None detected.

## Communities (30 total, 19 thin omitted)

### Community 0 - "NvidiaV4.tsx"
Cohesion: 0.06
Nodes (70): Arrow3D(), Barrier(), Building(), camAt(), v(), Card(), ChipStack(), cr() (+62 more)

### Community 1 - "sys"
Cohesion: 0.07
Nodes (5): note(), save(), t(), circle_logo(), square_crop()

### Community 2 - "NvidiaDemo.tsx"
Cohesion: 0.07
Nodes (44): analyst, Captions(), ceo, ceoPos(), crowdLooks, Ctx, CUTS, G (+36 more)

### Community 3 - "package.json"
Cohesion: 0.06
Nodes (38): @fontsource/inter, lucide-react, react-dom, @react-three/fiber, @remotion/cli, @remotion/layout-utils, @remotion/media-utils, @remotion/paths (+30 more)

### Community 4 - "NvidiaDemo.tsx"
Cohesion: 0.19
Nodes (67): S1(), S2(), S4(), S5(), Demo(), Cam(), HangLamp(), Mug() (+59 more)

### Community 5 - "StainlessSteel.tsx"
Cohesion: 0.06
Nodes (39): react, remotion, react@^18.3.1, Captions(), Ctx, FPS, G, groups (+31 more)

### Community 6 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowJs, esModuleInterop, jsx, module, moduleResolution, noEmit, resolveJsonModule (+4 more)

### Community 7 - "RomanianBox.tsx"
Cohesion: 0.09
Nodes (34): Bench(), Bin(), Hydrant(), StreetLamp(), Taxi(), V3, Bill(), CashBrick() (+26 more)

### Community 8 - "MASTER PROMPT — "Stick-in-3D" video factory (9:16, locked)"
Cohesion: 0.20
Nodes (9): 0. FIRST MESSAGE BEHAVIOUR (do this immediately, no questions first), 1. LOCKED SPEC, 2. WHAT "TOP TIER" MEANS HERE (non-negotiable quality), 3. CREATIVE FREEDOM (anti-template), 4. WHAT EXISTS (reuse, do not rewrite), 5. PUPPET / ENGINE FACTS LEARNED (avoid these bugs), 6. PIPELINE PER VIDEO, 7. HONEST LIMITS (state them, never over-promise) (+1 more)

### Community 9 - "Ponytail"
Cohesion: 0.40
Nodes (4): Before you write, Levels, Ponytail, The smallest complete change

### Community 27 - "ENV-REPORT.md"
Cohesion: 0.33
Nodes (5): Chromium, GPU, Network (HTTP status; 000 = blocked/unreachable), Python libs, Tools

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `StainlessSteel.tsx` to `NvidiaV4.tsx`, `NvidiaDemo.tsx`, `package.json`, `NvidiaDemo.tsx`, `RomanianBox.tsx`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `NvidiaV4.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.06202435312024353 - nodes in this community are weakly interconnected._
- **Why does `remotion` connect `StainlessSteel.tsx` to `NvidiaV4.tsx`, `NvidiaDemo.tsx`, `package.json`, `RomanianBox.tsx`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.07312925170068027 - nodes in this community are weakly interconnected._
- **Should `NvidiaDemo.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.07372549019607844 - nodes in this community are weakly interconnected._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.05858585858585859 - nodes in this community are weakly interconnected._
- **Should `StainlessSteel.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.05603864734299517 - nodes in this community are weakly interconnected._