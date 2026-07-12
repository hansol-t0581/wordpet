# v1 Backlog — 30–60 min chunks, dependency-ordered

Rules of use: work top-to-bottom within a band; a chunk is DONE only when its acceptance line is true AND the repo builds/tests green. `after:` names hard dependencies. **[ME]** = Hansol implements (learning value), any model reviews. **[AI]** = delegable; Hansol reads the diff and can explain it back (rubric requires a walkthrough). Content band (D) runs in parallel with anything.

Budget reality: 2–3 h/week ⇒ 2–3 chunks/week ⇒ **~50 chunks ≈ 5–7 months to pilot.** ASSUMPTION: exam seasons will null some weeks; that's planned, not failure.

## Band A — Design close-out (docs only, current phase)

- **A1 [ME]** Fill docs/concept.md from ADRs + interview. *Done when: all 5 sections filled; "NOT in v1" lists ≥8 items (server, accounts, push, audio, mini-games, multiple pets, branching, store release).* 
- **A2 [ME]** Student survey (HW2): draft 10 questions in Korean (해요체) — device model/OS version, home internet, current games, realistic play windows, exam calendar. *Done when: survey ready to hand out.* 
- **A3 [ME]** Run survey; record results + 2 personas in docs/players.md. *Done when: device-split ASSUMPTION in ADR-001 confirmed or corrected.* after: A2
- **A4 [ME]** curriculum-map.md: choose grade + textbook publisher; list units + grammar points for one semester. *Done when: unit list exists and 300-word target is scoped to it.*
- **A5 [ME]** First 60 words as CSV (`id,en,kr,pos,unit`). *Done when: file in docs/content-drafts/, ids follow architecture §3.2.* after: A4

## Band B — Environment & kernel (fundamentals live here)

BASELINE NOTE (revised 2026-07-05): Hansol's C/MATLAB has regressed further than first assumed — treat as motivated beginner (see learning-log.md). Therefore: B0 exists, and **B3–B5 carry a 2-session budget without guilt**. [ME] tags stay — converting them to [AI] would starve the learning goal. Contingency only if B0 and B3 both overrun their doubled budgets: make B5 [AI] with a line-by-line guided-reading review instead.

- **B1 [ME]** Install Node LTS + VS Code + git; `npm create vite@latest` hello-TS runs; first commit. *Done when: `npm run dev` shows a page you edited.* 
- **B2 [AI]** Scaffold repo per architecture.md §1 (empty modules, strict tsconfig, vitest configured, `npm test` green with 1 sample test). NOTE: vitest is a proposed dev-dep — **get Hansol's explicit OK first** (ADR-002). *Done when: tree matches blueprint; CI-less local gate `npm run build && npm test` passes.* after: B1
- **B0 [ME]** Fundamentals warm-up (placed here because it needs B1's environment; numbered 0 because it's the conceptual ground floor): variables, functions, arrays/objects, loops/conditionals as small TS exercises in a scratch folder, tutor-style with any model. *Done when: you can write a function that counts vowels in a string and explain every line unprompted.* after: B1 (2 sessions expected; 3 is fine)
- **B3 [ME]** Write `src/types.ts`: TS interfaces for the full save schema from architecture §3.1. *Done when: compiles strict; review confirms field-for-field match.* after: B0, B2
- **B4 [ME]** Hand-roll `core/events.ts` typed pub/sub (~30 lines) + tests. *Done when: on/off/emit tests pass; you can explain why handlers survive via closure.* after: B2
- **B5 [ME]** `core/store.ts` get/update/subscribe (uses events). *Done when: update triggers exactly one change event per slice; tests prove it.* after: B4
- **B6 [AI]** `core/save.ts`: load/save/export/import + schemaVersion + migration runner + backup blob. *Done when: round-trip test + fake v0→v1 migration test pass.* after: B3, B5
- **B7 [ME]** `core/clock.ts` + first use: injectable now() in tests. *Done when: a test freezes time.* after: B2

## Band C — SRS engine (the heart; test vectors are law)

- **C1 [ME]** `game/srs/schedule.ts`: transition rules 1–4 (systems §4), TDD against vectors 1–5. *Done when: vectors 1–5 pass.* after: B7
- **C2 [ME]** FAIL path (rules 5, ease floor, cap), vectors 6–10. *Done when: all 10 vectors pass in one suite.* after: C1
- **C3 [AI]** Deck builder (due-first, ≤10, ≤5 new, overflow, practice fallback, seeded PRNG). *Done when: property tests for caps + determinism pass.* after: C2
- **C4 [ME]** In-session requeue + XP awards (10/5, practice cap). *Done when: session simulation test matches systems §3 table.* after: C3

## Band D — Content pipeline (parallel; never blocks code)

- **D1 [AI]** Content JSON schema validator script (dup ids, missing fields, format list sanity) wired into `npm test`. *Done when: bad fixture fails loudly.* after: B2
- **D2 [ME]** CSV→JSON converter (node script). *Done when: A5's CSV emits valid content file.* after: D1, A5
- **D3 [ME]** Cards 1–60 in game format. after: D2 · **D4 [ME]** → 150. · **D5 [ME]** → 300. *Each done when: validator green + spot-check vs textbook.*
- **D6 [ME]** 30 cloze items for grammar points. *Done when: validator green; maps to curriculum-map grammar list.* after: D3 (SCOPE-WATCH: first candidate to cut — see risks.md #1)

## Band E — Review UI

- **E1 [AI]** `ui/router.ts` + screen shells + boot sequence per architecture §4. *Done when: home/review/settings navigate; offline tick runs on boot (logged).* after: B6
- **E2 [ME]** Format plug-in `mc-ek` (EN→KR multiple choice) incl. distractor picker. *Done when: plays a full fake deck by hand; format passes removability test.* after: C4, D2, E1
- **E3 [AI]** `mc-ke` mirror format. *Done when: same gates as E2.* after: E2
- **E4 [ME]** `tile-speller` format plug-in — Korean prompt; tap letter tiles (answer letters + seeded distractors) to spell `en`; PASS on exact ordered match. Replaces `typed` per ADR 003. *Done when: plays a full fake deck by hand; distractors are seeded/deterministic; passes removability test.* after: E2
  - **Deferred (later/optional, ADR 003):** `typed` free-entry format with normalization (trim/lower/NFC/whitespace, Korean IME edges). Not built in v1.
- **E5 [AI]** Session flow: progress bar, PASS/FAIL feedback, end summary (XP earned, food +2). *Done when: full session start→summary works on phone browser.* after: E2
- **E6 [ME]** `cloze` format plug-in. *Done when: removability test passes — delete it, app still builds.* after: E4, D6 (SCOPE-WATCH pair with D6)

## Band F — Pet

- **F1 [ME]** `game/pet/`: offline tick math (decay, dormancy, idle food) to systems §2. *Done when: the three worked examples are passing tests.* after: B7, B5
- **F2 [AI]** Choose CC pixel pet pack (license check logged in decisions/), build sprite-sheet loader + `pet-canvas.ts` (4 stages × 5 moods). *Done when: all sprites render at 3 zoom levels on a phone.* after: E1
- **F3 [ME]** Mood derivation + dormant/wake state machine. *Done when: mood table in systems §2 is a passing parameterized test.* after: F1
- **F4 [AI]** Home screen wiring: pet + fullness bar + food inventory + feed button + wake celebration. *Done when: feed → fullness/mood/sprite update live.* after: F2, F3
- **F5 [ME]** XP/level/stage progression + evolution moment (sprite swap + flash). *Done when: growth-curve test (2390 XP ⇒ L10) passes; evolution visible in UI.* after: C4, F4

## Band G — Rewards

- **G1 [ME]** Streak + grace + ISO-week reconciliation (systems §5). Hardest date-math in the project — budget 2 chunks. *Done when: weekend-grace, week-rollover, and long-gap tests pass.* after: B7, C4
- **G2 [AI]** Exam mode: settings UI + coverage logic + auto-expiry. *Done when: covered days neither consume grace nor break streak (tests).* after: G1
- **G3 [AI]** Milestone evaluator + unlock toast (table systems §6). *Done when: each row unlocks exactly once (tests).* after: G1, F5
- **G4 [ME]** Wardrobe as a removable feature module: equip/unequip, renders on pet. *Done when: architecture §5 procedure followed to the letter — this chunk is the modularity proof.* after: G3

## Band H — Ship & pilot

- **H1 [AI]** PWA manifest + service worker (offline app shell, cache-busting on deploy). *Done when: airplane-mode relaunch works after first visit.* after: F4
- **H2 [ME]** First-run install flow screen (iOS/Android instructions, 해요체) + pet naming. *Done when: a non-technical adult installs it unaided from the QR.* after: H1
- **H3 [AI]** GitHub Pages deploy workflow. *Done when: push to main → live URL; school-network access confirmed.* after: H1
- **H4 [ME]** Save export/import UI (VP1. string). *Done when: wipe browser → import → identical state.* after: B6, E1
- **H5 [ME]** Self-test week: play daily on own phone 7 days; log bugs. *Done when: 7 entries + fix list triaged.* after: E5, F5, G3, H2, H3, H4
- **H6 [ME]** Fix list from H5 (1–3 chunks as found).
- **H7 [ME]** Pilot protocol: 10 volunteers, 2 weeks, consent note home (it's a link, no data leaves device — still tell parents), success bar = **≥8/10 still playing unprompted in week 2** (interview-locked). *Done when: protocol doc in docs/pilot.md.* after: H5
- **H8 [ME]** Run pilot; tally against the bar; write verdict + next-phase decision in decisions/003. after: H7, D5

Deliberately absent from v1 (do not add without killing something else): audio/TTS, mini-games, push, multiple pets, teacher dashboard, store builds, vacation mode.
