# ADR 003: Spelling format — letter-tile speller replaces typed-answer

**Status:** Accepted 2026-07-12 (approved by Hansol). Propagated the same day to systems.md §4, backlog.md Band E, architecture.md §1–3, and concept.md.

## Decision

v1's productive-spelling format is a **letter-tile speller**, not free typing. The student sees the Korean word and taps letter tiles — the target word's letters mixed with extra distractor letters — to spell the English answer in order. This **replaces the `typed` format** in the v1 set. The four formats become **`mc-ek`, `mc-ke`, `tile-speller`, `cloze`** (`cloze` stays the scope-watch). **Free typing is deferred to "later/optional"** — a candidate for v2 or a per-student toggle, not built in v1.

Grading stays binary and objective: **PASS** when the tapped letters equal the target spelling (case-insensitive exact match), else **FAIL**. The format reports the same PASS/FAIL the scheduler already consumes, so the scheduler and its ten test vectors (systems.md §4) are unchanged.

## Why

1. **Same skill, less friction.** Keeps productive recall — the student generates the spelling — but drops the phone-keyboard and input-normalization pain the typed format carries (systems.md §4; learning-log concept 13).
2. **Right scaffolding for beginners.** Handing over the letters lowers the barrier for A1–B1 students; a miss is "wrong order," not "couldn't begin."
3. **Objective grading, no self-grading.** Tapped-letter match is mechanical — fits the binary-grading rule with no Hard/Easy buttons to game.
4. **Cheap content.** Needs only the existing `en` field; distractor letters are generated, so no new authoring.
5. **Modular and reversible.** It's a format plug-in in `features/formats/`; it goes in and comes out via the removability test (architecture.md §5), touching no core.
6. **Fits the toy feel.** Tapping tiles suits a pet game on a phone better than a text field.

## Alternatives considered

- **Keep `typed` as-is.** Rejected for v1: keyboard friction, Korean input-method edge cases, and normalization complexity are high-frustration for this age group. Preserved as a deferred *harder* format.
- **Keep both `typed` and `tile-speller` (five formats).** Rejected: two productive-spelling formats is redundant surface area against the "choose the basic version" pillar and the scope-watch discipline (risks.md #1). Replace, don't stack.
- **Multiple-choice only (no production).** Rejected: recognition retains spelling worse than production; the speller is the affordable way to keep production in v1.

## Tradeoffs accepted (honestly)

- **Easier than blank typing.** Letters-provided tests spelling and ordering, not recall from nothing. Accepted as age-appropriate; free typing stays available later as a harder tier.
- **New balancing task.** Distractor count and choice need tuning — enough extras that answers aren't trivially obvious. Mitigation: choose distractors by the same seeded rule as the multiple-choice distractors (systems.md §4) for reproducible tests; start at a fixed count, tune in pilot.
- **No Korean typing practice in v1.** Input-normalization (learning-log concept 13) moves to "later" with the typed format. Accepted — one fewer hard thing in v1.
- **One-time edit cost.** Replacing a format means updating content `formats` lists and the backlog format chunk. Small.

## Revisit this decision if…

- Pilot students **pass the speller regardless of study** (near-100%) → too easy; raise distractor count or restore typed for a harder tier.
- **Tile taps prove fiddly** on small or older phones (mis-taps, tiny targets) → reassess against typed.
- A class **wants real typing**, or the teacher wants free-recall assessment → promote the deferred typed format.
- The speller and a future typed format **grade identically** in pilot data → keep only one.

## On acceptance, update

- `systems.md` §4 — add the `tile-speller` format with its PASS/FAIL and seeded-distractor rule; remove `typed` from the v1 format set (note it as deferred).
- `backlog.md` Band E — replace the typed-format chunk (E4) with a `tile-speller` chunk; move typed to a deferred/optional note.
- `architecture.md` §3.2 — add `tile-speller` as a recognized value in card `formats`; keep `typed` in the type union but unused in v1 content.
- `concept.md` — Study section: swap "typing the answer" for the tile-speller in the four-format list; refresh the status banner.
