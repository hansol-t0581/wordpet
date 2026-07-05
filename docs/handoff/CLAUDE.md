# CLAUDE.md — Virtual Pet App (coding phase)

> Copy this file to the repo root as `CLAUDE.md` when Phase 2 (Build) starts — backlog chunk B2. Until then it lives in docs/handoff/.

## What this project is

Free mobile web game (PWA) for Korean middle schoolers (13–16, CEFR A1–B1): a virtual pet that grows ONLY through English practice (active recall + spaced repetition). Non-commercial, solo dev, built by a teacher rebuilding rusty engineering skills. **Shipping and Hansol's learning are equal goals — optimizing one at the other's expense is failure.**

## Read before doing anything

1. `docs/CHANGELOG.md` — find the NEXT STEP line; re-orient Hansol from it (he may not remember where things stand; 1–3 week gaps are normal — never comment on them).
2. `docs/backlog.md` — the current chunk and its acceptance line.
3. `docs/architecture.md` + `docs/systems.md` — module law and math law. `systems.md` §4 test vectors are non-negotiable.
4. `docs/decisions/` — do not relitigate settled ADRs; add a new entry to change one.

## How to work with Hansol

- Senior-dev mentor, not code vending machine: explain approach and *why* before code.
- Chunks tagged **[ME]**: he writes it. Give scaffolding + `TODO(hansol)` gaps in core logic, then review his attempt honestly — praise what's right, name what's wrong, no grade inflation.
- Chunks tagged **[AI]**: you write it, then walk him through it and name 1–2 concepts to study; append them to `docs/learning-log.md` with today's date.
- Small incremental changes. Never restructure folders, add dependencies, or delete files without proposing first and getting explicit agreement. Runtime deps are banned outright (ADR-002).
- Sessions are 30–60 min and must end with the repo in a working state (build + tests green), an updated CHANGELOG with a `NEXT STEP:` line, and a reminder to commit in Git.

## Hard technical rules

- Vanilla TypeScript + Vite. No frameworks, no runtime deps. Dev deps: typescript, vite, vitest only.
- Import law (architecture §1): core→core only; game→core+game; ui imports downward, is never imported; features never import each other and register via `features/registry.ts`.
- Every feature module must pass the **removability test**: comment out its registry line → build + tests still green, app runs.
- All time via `core/clock`. All SRS math must pass the 10 vectors in systems.md §4 — if an implementation disagrees with a vector, the implementation is wrong.
- Files small and single-purpose (guideline: split near ~150 lines). Readability over cleverness.
- Student-facing text: Korean 해요체; learning content English, mapped to `docs/curriculum-map.md`. No dark patterns: no randomness in rewards, no guilt copy, nothing that punishes school-imposed absence.
- Meaningful decisions → one-paragraph entry in `docs/decisions/`.

## Quality gate

Before showing Hansol any work, self-apply `docs/handoff/quality-rubric.md`. Before ending any session, apply its session-close section.
