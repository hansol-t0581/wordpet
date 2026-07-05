# ADR 002: Architecture Style — Zero-dependency modular monolith, hand-rolled core

**Status:** Accepted 2026-07-05 (interview with Hansol)

## Decision

Vanilla **TypeScript + Vite, no UI framework**. The app is a **modular monolith** with three rings:

1. **`core/`** — kernel: clock, typed event bus, state store with save/load + schema migrations. Imports nothing above it.
2. **`game/`** — permanent domain logic: pet, SRS scheduler, content loader, rewards. Pure functions, no DOM, fully unit-tested.
3. **`features/`** — optional plug-ins (wardrobe, card formats, future mini-games) registered in one registry file; each removable by deleting its folder + one registry line. **Card question formats (MC, typed, cloze) are themselves plug-ins** — this is the modularity requirement made concrete.

State flows one way: UI calls domain functions → domain updates the store → store emits events → UI re-renders. UI never mutates state directly. Persistence is a **versioned JSON save in localStorage** with sequential migrations. **Zero runtime dependencies**; dev dependencies limited to `typescript`, `vite`, `vitest` (PROPOSED per no-silent-deps rule — Hansol approved Vite in interview; **vitest awaits his explicit OK**, see backlog B2).

## Why

- **Learning goal:** hand-rolling the event bus, store, and render loop teaches closures, pub/sub, immutability, and the DOM — the exact fundamentals a C-era engineer is missing. A framework would teach the framework.
- **Longevity:** a years-long, sometimes-dormant solo project survives better with no dependency churn. Vanilla TS from 2026 still builds in 2030.
- **Enforceable modularity:** our own registry + import rules (no feature→feature imports, no game→ui imports) are simple enough to check by eye and by the quality rubric.
- **Fit:** the whole v1 state is ~25 KB of JSON; Redux/IndexedDB/Phaser would be scaffolding around nothing.

## Alternatives considered

- **React SPA** — most marketable, but layers JSX/hooks on unformed fundamentals and bloats a tiny app. Rejected for v1; fundamentals-first transfers *to* React later.
- **Phaser/PixiJS** — rendering power the pet doesn't need; Canvas 2D suffices.
- **IndexedDB (Dexie)** — deferred; localStorage handles ≤1 MB saves. Trigger below.
- **Svelte** — gentlest framework, smallest market; same abstraction objection.

## Tradeoffs accepted (honestly)

- We pay a **plumbing tax**: state wiring, screen routing, and re-render logic that a framework gives free. Budgeted as explicit learning chunks (B4–B6, E1).
- Hand-rolled patterns risk **idiosyncrasy**; the handoff rubric forces future models to keep them boring and documented.
- No component ecosystem: every widget is ours. Acceptable at this UI size (4 screens).

## Revisit this decision if…

- UI chunks **blow their 60-min budget 3+ times in a row** (framework tax reassessment — see risks.md #5-adjacent criticism).
- Save exceeds **~1 MB** or needs binary assets → move persistence adapter to IndexedDB (adapter interface already isolates this).
- Pilot data shows **leech cards** cycling at interval 1 → add a third SRS grade (see systems.md).
- A second developer joins → framework + lint-enforced boundaries.
