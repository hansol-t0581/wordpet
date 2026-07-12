# Learning Log

Two parts: the ordered curriculum (what to learn, where in the backlog it's learned), and the running log (filled as sessions happen; the weekly check-in quizzes from it).

## Concept curriculum — ordered, mapped to backlog chunks

Baseline (REVISED 2026-07-05, later same day): mechatronics degree on paper, but Hansol reports the C/MATLAB concepts and terminology have themselves gone foreign. Treat him as a **motivated beginner**: teach from first principles in plain language. The engineering-analogy column below is now an *optional* hook — offer it, never build on it, and if a hook reads as foreign that's useful information about what regressed, not a failure. Learn each concept *inside* its chunk, not ahead of it.

| # | Concept | Learned in | Optional hook (skip freely) |
|---|---------|-----------|--------------|
| 0 | Absolute fundamentals in TS: values, variables, functions, arrays/objects, loops, conditionals | **B0** | — (this row IS the ramp; no prior knowledge assumed) |
| 1 | Terminal, git add/commit/log/branch | B1 | Makefile-era muscle memory returns fast |
| 2 | npm, Node, what Vite actually does | B1–B2 | compiler+linker toolchain, but for JS |
| 3 | TS types, interfaces, strict null checks | B3 | structs + typedef with a paranoid compiler |
| 4 | ES modules: import/export, index.ts barrels | B2–B4 | .h/.c split done right |
| 5 | **Closures** & higher-order functions | **B4 (event bus)** | function pointer + its own captured stack frame |
| 6 | Pub/sub pattern, callback lifetime | B4–B5 | interrupt handlers you register/unregister |
| 7 | Immutability, one-way data flow | B5 | why globals mutated everywhere hurt; const-correctness writ large |
| 8 | JSON, serialization, schema versioning/migration | B6, H4 | packing structs to EEPROM, with version headers |
| 9 | Unit testing & TDD with Vitest | C1–C2 | test vectors = the bench rig for your code |
| 10 | Pure functions, determinism, injectable clock | C1–C4, B7, F1 | same inputs → same outputs, like a transfer function |
| 11 | Date/time arithmetic, timezones, ISO weeks | **G1 (hardest math in project)** | unit-conversion bugs, but with calendars |
| 12 | DOM: elements, events, event delegation | E2 | memory-mapped IO for the page |
| 13 | Unicode & input normalization (NFC, Korean IME) | E4 | char encoding beyond ASCII, for real this time |
| 14 | Canvas 2D, sprite sheets, render loop | F2 (read the [AI] diff line-by-line) | framebuffer blitting |
| 15 | State machines in practice | F3 (mood/dormancy) | home turf — you know this from mechatronics |
| 16 | Seeded PRNGs, reproducibility | C3 | LFSR cousins; why tests need seeds |
| 17 | Service workers, PWA lifecycle, caching | H1–H2 | a tiny proxy server living in the browser |
| 18 | CI/CD basics, GitHub Actions deploy | H3 | the robot that runs your Makefile on every push |

Suggested rhythm: at most 1–2 new concepts per session (they arrive naturally if the backlog order is followed). After each, add a row below with a review-by date ~1 week out; the weekly check-in quiz pulls from un-reviewed rows. Chunk 5's closures row (B4) is the first big one — if the event bus makes sense, everything after it is easier.

## Running log

| Date | Concept | Notes | Review By |
|------|---------|-------|-----------|
| 2026-07-05 | ADRs & revisit triggers | A decision record isn't the choice — it's the choice + honest tradeoffs + the conditions that reopen it. Wrote 001/002 this way. Reviewed 2026-07-13: caught choice+tradeoffs, missed naming revisit triggers as the second part. | 2026-07-20 |
| 2026-07-05 | Spec-first with test vectors | systems.md fixes 10 input→output pairs BEFORE code exists; any future implementation must reproduce them. This is how correctness survives changing developers/models. Reviewed 2026-07-13: re-explained from scratch (bench-test-rig analogy). | 2026-07-20 |
| 2026-07-05 | git add/commit + staging area | Two-step save: `add` chooses what goes in the snapshot (staging), `commit` makes it permanent history. `&&` chains commands like C's short-circuit AND. Reviewed 2026-07-13: solid on add/commit split, corrected `&&` from "both must be runnable" to sequential short-circuit. | 2026-07-20 |
| 2026-07-12 | Format plug-ins & the removability test | A card format is a self-contained plug-in in `features/formats/` implementing `CardFormat` (canHandle + mount→PASS/FAIL); the scheduler never knows how a card was rendered. "Removable" is provable: comment out its registry line and `build + test` must still pass. This is the modularity pillar made concrete — and why swapping typed→tile-speller touches no core. | 2026-07-19 |
