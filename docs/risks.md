# Risks — the five most likely ways this project dies

Written 2026-07-05, same session as the ADRs, so it can be honest about them. Review at every phase change and after the pilot.

## 1. Content authoring quietly becomes the second job (most likely killer)

300 vocabulary cards plus 30 cloze items, authored solo at 2–3 h/week, competes directly with coding time — and unlike code, an AI can't verify it against the textbook. The cloze items are the expensive part: I (Claude, this session) accepted grammar/cloze into v1 because Hansol chose it in the interview, but **that acceptance is this plan's most criticizable decision** — it adds the highest authoring-cost-per-item content type to a schedule that has no slack. **Mitigation:** D-band runs parallel and never blocks code; pilot can run on 150 words (H8 needs D5, but a 150-word pilot is a legitimate descope — decide at H7); D6/E6 are pre-marked SCOPE-WATCH and are the designated first cut. **Early warning:** D-band is ≥4 weeks behind E-band, or authoring a 30-word batch takes >2 sessions two batches in a row.

## 2. The plumbing tax stalls the project in Band B/E (the vanilla-TS bet fails)

ADR-002 chose hand-rolled store/events/router for learning value. The honest cost: Hansol pays it during his weakest phase (zero web experience), and a stalled hobby project doesn't send a warning — it just stops. **Mitigation:** B4/B5 are deliberately tiny with tests as guardrails; [AI] chunks absorb the boring plumbing (B6, E1); the resume template makes cold restarts cheap. **Early warning:** the same UI/kernel chunk exceeds its budget 3 times running — ADR-002's own revisit trigger; take it seriously rather than heroically grinding. *Amendment (2026-07-05, later same day):* Hansol corrected his Q11 answer downward — even C/MATLAB has gone foreign. This risk is now MORE likely; mitigations added: chunk B0 (fundamentals warm-up) and official 2-session budgets for B3–B5. The tripwire counts from those enlarged budgets.

## 3. Retention flops with real students (the success bar is missed)

The pet is charming to its builder by definition; 14-year-olds owe it nothing. Duolingo-class products miss voluntary retention constantly. **Mitigation:** the loop was tuned for the actual constraint (evenings-only, no punishment for school absence, evolution lands inside the 2-week pilot window ≈ day 9); exam-aligned vocab is the moat no store app has; H5 self-test week exists to catch "even I don't open it." **Early warning:** during H5, Hansol skips a day out of boredom (not busyness) — if the builder bounces, students will; treat that as a design alarm, not a personal failing.

## 4. iOS save eviction deletes pets and torches trust

On-device-only saves + Safari's eviction of non-installed web-app storage = a student's month-old pet can vanish. One vanished pet, told to friends, ends adoption in a middle-school class. **Mitigation:** forced home-screen install in first-run flow (H2); export/import backup ships BEFORE the pilot (H4 is a hard pilot gate); pilot protocol tells students the backup ritual. **Early warning:** any tester reports a reset pet — treat as sev-1, accelerate the Capacitor wrap (ADR-001 trigger).

## 5. Solo-maintainer bus factor: the plan lives in one head and one model tier

Hansol's availability swings; the model tier that designed this disappears in days. If future sessions re-decide instead of executing, every restart costs the budget of a chunk. This document set is itself the mitigation — but only if it stays authoritative. **Mitigation:** CLAUDE.md forces doc-first re-orientation; rubric forces judgment calls into decisions/ instead of chat; NEXT STEP ritual; systems.md vectors make correctness portable across any model. **Early warning:** a session ends without a CHANGELOG entry, or a future model proposes "improving" the architecture before Band C is done — both mean the handoff kit is being ignored; re-read it aloud, then proceed.

---

**Standing criticism noted for the record (self-red-team of this session):** two decisions were made on Hansol's preference where the data doesn't exist yet — "genuinely mixed" devices (unsurveyed; ADR-001 flags it) and cloze-in-v1 (risk #1). Both have named tripwires. If A3's survey or the D-band early warning fires, revisiting them is following the plan, not breaking it.
