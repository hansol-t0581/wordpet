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

## 2026-07-12 (concept.md drafted from a fresh interview — DIVERGES from blueprint)

Ran a fresh concept interview. At Hansol's explicit direction (he chose "use today's interview" over filling A1 from the blueprint), `docs/concept.md` was written from that interview rather than from the 2026-07-05 ADRs/systems/backlog. Structure follows the interview brief — two-sentence pitch, core-loop sketch, three design pillars, NOT-in-v1 — not the template's original 5 sections.

**This concept.md intentionally diverges from locked LAW and is NOT yet reconciled:**

- Care: concept = feed/groom/clean (3 actions); `systems.md` §2 = one stat (fullness), feed only.
- Study: concept = one letter-tile spelling format; `backlog.md` E2–E6 = four formats (mc-ek, mc-ke, typed, cloze).
- Growth: concept = 2 evolution stages; `systems.md` §3 = four (Egg→Baby→Teen→Adult).
- Stats/tournament: concept introduces speed/power/stamina + a T-Rex-style runner (deferred "v1.1"); blueprint has no pet stats (mini-games already NOT-in-v1).
- Consistent with blueprint: no-death/guilt-free, deterministic rewards, on-device/no social, spaced-repetition core, branching deferred.

A status banner at the top of concept.md records this. Until reconciled, `systems.md` / `backlog.md` remain the implementation source of truth; concept.md is a pitch that conflicts with them.

NEXT STEP: Reconcile concept.md with the blueprint — either (a) revise concept.md back toward `systems.md`/`backlog.md`, or (b) open `decisions/003`+ ADRs to change the locked calls (care model, study-format count, stage count, adding a stats/tournament track) and update `systems.md`/`backlog.md` to match. Also still open from the 2026-07-11 weekly note: the learning-log reviews due 2026-07-12 (this week's quiz) + their Review-By bump.

## 2026-07-12 (later — concept.md reconciled back to the blueprint)

Walked concept.md back so it agrees with `systems.md` / `backlog.md`. Reverted today's four divergences:

- Care: three actions (feed / groom / clean) → one hunger meter, feeding only, plus the no-death "resting" state (systems.md §2).
- Study: single letter-tile spelling format → the four locked question types — multiple choice both directions, typed answer, and fill-in-the-blank (the scope-watch) — on the spaced-repetition scheduler (backlog E2–E6, systems.md §4).
- Growth: two evolution stages → four life stages (egg, baby, teen, adult; around level ten; one line; branching later) (systems.md §3).
- Pet stats + tournament: removed the speed / stamina / health system entirely — the blueprint has no pet stats; growth comes only from learning. A pet tournament now appears only as a deferred mini-game, matching the backlog.

Also: removed "grammar" from NOT-in-v1 (light grammar is in version one through the fill-in-the-blank format); rebuilt NOT-in-v1 from the backlog's canonical deferred list (now ten items). Kept the three design pillars (they don't conflict) and corrected their examples to match the blueprint. Status banner updated: concept.md is now marked reconciled, not diverging. No changes to `systems.md`, `backlog.md`, or the decision records — this executed existing law rather than changing it.

Parked (not written into any doc unless Hansol asks): the letter-tile spelling format and the pet tournament, as candidate ideas for a future decision record if he wants to pursue them.

NEXT STEP: concept.md and the blueprint now agree. When ready, return to the planned Band A homework — the original chunk A1 asked for the template's five sections, while this concept.md uses the interview's four-part shape, so decide whether to keep this shape or expand it (target audience, why-now, success measure). Also still pending from 2026-07-11: this week's learning-log review quiz (due 2026-07-12).

## 2026-07-12 (later — ADR 003 accepted: letter-tile speller replaces typed)

Hansol approved decision record 003. The letter-tile speller becomes v1's spelling format; free typing (`typed`) is deferred to later/optional. Propagated across the specs (executing the accepted record, not re-deciding):

- `decisions/003-letter-tile-format.md` — status → Accepted.
- `systems.md` §4 — added the tile-speller grading + seeded-distractor rule; typed normalization kept but marked deferred. Scheduler and its ten test vectors unchanged.
- `backlog.md` Band E — chunk E4 is now the tile-speller plug-in; typed noted as deferred.
- `architecture.md` §1–3 — `tile-speller` added to the format ids and the content `formats` example; `typed` kept in the union, unused in v1 content.
- `concept.md` — Study section lists the tile-speller; status banner updated.
- `learning-log.md` — new row: format plug-ins & the removability test (review-by 2026-07-19).

NEXT STEP: Blueprint is consistent again, with the tile-speller as v1's spelling format. When ready, resume Band A homework (A1 concept sections / A2 student survey). Still pending from 2026-07-11: this week's learning-log review quiz.
