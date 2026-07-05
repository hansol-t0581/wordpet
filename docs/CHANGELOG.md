# Changelog

What happened each session.

## 2026-07-05 (second session — pre-production blueprint)

Interviewed Hansol (16 questions) and converted the answers into the full planning set, designed so future sessions/models execute instead of re-deciding:

- decisions/001-platform.md — PWA in TypeScript, Capacitor later (ACCEPTED, with revisit triggers)
- decisions/002-architecture-style.md — zero-dep modular monolith, vanilla TS + Vite (ACCEPTED; vitest dev-dep still needs Hansol's explicit OK at B2)
- architecture.md — module map, import law, save/content schemas, add/remove-module procedure
- systems.md — pet/growth/offline math + SRS-Lite spec with 10 test vectors (verified programmatically this session)
- backlog.md — 45 chunks, A1→H8, dependency-ordered, [ME]/[AI] tagged
- handoff/ — CLAUDE.md (copy to repo root at B2), prompt-templates.md, quality-rubric.md
- risks.md — 5 kill-scenarios with tripwires, incl. self-criticism (cloze-in-v1)
- learning-log.md — 18-concept curriculum mapped to chunks

Key interview locks: no-death pet; 5-min sessions; growth ONLY from learning; one grade ~300 words; 4 formats (cloze = scope-watch); streak w/ 2 grace days + exam mode; on-device data only; success bar = 8/10 pilot students retained at 2 weeks. Open ASSUMPTIONS flagged inline in docs: device split unsurveyed, grade/textbook unchosen.

HW files (concept, players, curriculum-map, teardowns, style) deliberately left for Hansol — they're Band A learning work, not delegable.

NEXT STEP: Chunk A1 — fill docs/concept.md from the ADRs + this changelog (30 min, no code). Then A2 (student survey draft). Use handoff/prompt-templates.md #1 to start any session.

## 2026-07-05 (revision — interview Q11 corrected)

Hansol revised his skill-baseline answer: C/MATLAB concepts/terminology have regressed to foreign, not just rusty. Treat as motivated beginner. Changes: learning-log baseline note + curriculum row 0 (analogy column now optional); backlog Band B note + new chunk **B0** (fundamentals warm-up, now 46 chunks total) + B3–B5 get 2-session budgets, [ME] tags deliberately kept; prompt-template #4 baseline rewritten (first-principles teaching); risks #2 amended (risk raised, mitigations named). ADRs unchanged — a beginner baseline strengthens the no-framework call, not weakens it.

NEXT STEP: unchanged — Chunk A1 (fill docs/concept.md). No code, so the baseline change doesn't block it.
