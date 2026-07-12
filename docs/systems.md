# Systems Spec (HW6) — pet math, growth, offline progression, SRS-Lite

Numbers here are LAW for implementation; any change requires a decisions/ entry. Spec only — no code. Design inputs fixed in the 2026-07-05 interview: no-death pet, ~5-min daily session, phones collected at school (10–14 h gaps are normal life, never punished), growth comes ONLY from learning, idle earns resources only.

## 1. Time rules

- All stored timestamps: ms epoch. All "days"/dates: **KST calendar dates** (`YYYY-MM-DD`).
- A **study day** = a day with ≥1 completed session (all dealt cards answered; a session has ≥5 cards unless fewer exist).
- Offline elapsed time is clamped to **14 days** for resource math (nothing accrues beyond; decay bottoms out anyway).
- The clock is read only through `core/clock` (testability). Device-clock cheating is ignored in v1 — worst case a child feeds a pet early. ASSUMPTION: acceptable; revisit if pilot shows streak-cheating culture.

## 2. Pet stats

One decaying stat. Everything else is derived. (Two+ decaying stats at 5 min/day is busywork, not depth.)

- **fullness** ∈ [0,100], starts 100.
  - Decay: **−2.0833/h** (100→0 in exactly 48 h), applied continuously incl. offline.
  - Feeding: **+25** per food item, clamped at 100. Dormant pets wake instantly when fed.
- **food inventory** ∈ [0,6]:
  - Idle accrual: **+1 per full 8 h** since `lastIdleFoodAt`, max **+3 banked** per return; anchor advances by consumed whole periods.
  - Session completion: **+2**.
- **dormant** (the no-death failure state): if fullness stays 0 for **24 h continuous** (`fullnessZeroAt` + 24 h ≤ now) → `dormant = true`. Pet sleeps under a leaf blanket. Feeding wakes it (`pet:woke`), no other penalty exists — **XP, level, streak, wardrobe are never reduced by absence** (streak has its own independent rules, §5).
- **mood** (derived, drives sprite): `dormant` → sleeping; `fullness == 0` → wilted; `< 25` → sleepy; `≥ 60 AND studied today` → happy; else → okay.

### Worked offline examples (these are test cases)

| Away | fullness 100 → | food banked | pet on return |
|---|---|---|---|
| School day, 21 h (22:00→19:00) | 100 − 43.75 = **56.25** | floor(21/8)=**2** | okay |
| Weekend, 70 h (Fri 21:00→Mon 19:00) | 0 (hit 0 Sun 21:00; 22 h ago) | **3** (cap) | **wilted, NOT yet dormant** — misses you, doesn't punish you |
| Vacation, 14 d | 0 | 3 | dormant; one feed wakes it, celebration, zero loss |

The weekend row is tuned deliberately: 2.0833/h decay + 24 h dormancy grace means a normal phone-free weekend never produces a dormant pet.

## 3. Growth (XP, levels, stages)

XP sources — **learning only** (interview-locked principle: idle/care NEVER grant XP):

| Event | XP |
|---|---|
| Due-review card answered PASS (first try) | **10** |
| Card answered correctly after in-session retry | **5** |
| Practice-mode correct (no due cards) | **5**, counted for max **10 practice cards/day** |
| Hatch (Egg→L1) | first **50 XP** total |

- Level cost: `xpToNext(n) = 60 + 40·n` for n ≥ 1. Cumulative to L10 = 50 + Σₙ₌₁⁹(60+40n) = **2390 XP**.
- Stages: **Egg L0 → Baby L1–4 → Teen L5–9 → Adult L10** (v1 cap; XP past cap still accrues in `totals` for milestones). `speciesId`/`branchId` reserved in schema; branching is v2+.
- Pacing check (ASSUMPTION to validate in pilot): ~80 XP/day realistic → Teen ≈ day 9, Adult ≈ day 30. Evolution lands inside the 2-week retention pilot; adulthood ≈ one month.

## 4. SRS-Lite scheduler

Simplified SM-2 with **binary objective grading** — formats decide PASS/FAIL mechanically (MC: chosen right option; tile-speller: tapped letters equal the answer). No self-grading for 14-year-olds, no Hard/Easy buttons to game. *Revisit trigger:* if pilot shows leech cards looping at interval 1, add a relearning-steps state — not more buttons.

**v1 formats (ADR 003):** `mc-ek`, `mc-ke`, `tile-speller`, `cloze` (cloze = scope-watch). Free-typing (`typed`) is deferred to later/optional — its normalization spec is retained below for when it returns.

### Card SRS state
`{ reps, interval (int days), ease (float, start 2.5, floor 1.3), due (KST date), lapses }`. NEW cards have no entry until first PASS.

### Transition rules (on answering a due or new card)

1. **NEW + PASS:** `reps=1, interval=1, ease=2.5, due=today+1`.
2. **NEW + FAIL:** no schedule entry; card requeues within today's session until answered correctly (that eventual correct = retry XP, still rule 1... **clarification:** the first in-session correct after a NEW-fail creates the entry per rule 1 but awards 5 XP not 10).
3. **reps=1 + PASS:** `interval=3, reps=2, due=today+3` (ease unchanged).
4. **reps≥2 + PASS:** `interval = min(180, max(interval+1, roundHalfUp(interval × ease)))`, `reps+=1`, ease unchanged, `due=today+interval`.
5. **Any scheduled card + FAIL:** `ease = max(1.3, ease − 0.2)`, `interval=1`, `reps=1`, `lapses+=1`, `due=today+1`; requeue in-session (eventual correct = 5 XP, schedule already set — the FAIL is what counts for SRS).
6. Late reviews (overdue) use the same rules — no penalty, no bonus. Early review of a not-due card is **practice**: XP per §3, **SRS state untouched** (grinding must not corrupt spacing).

Rounding is **round-half-up** (JS `Math.round`), intervals are integers ≥ 1, capped at 180 d.

### Daily deck builder

Deck = up to **10 cards**: all due cards first (earliest `due`, then id, take ≤10; overflow simply stays due), then fill remaining slots with NEW cards in content order, max **5 new/day**. If nothing due and no new available → practice mode (random 10 from seen cards, seeded PRNG `mulberry32(hash(date))` for reproducibility). MC distractors: 3 same-`pos`-preferred wrong answers from the same content file, seeded by `hash(cardId + date)` — deterministic for tests.

Tile-speller (ADR 003 — replaces typed in v1): the student taps letter tiles to spell `en`. Tiles = the answer's letters plus **extra distractor letters chosen by the same seeded rule as MC distractors** (`hash(cardId + date)`, deterministic for tests); start with the answer's letters + a fixed number of distractors, tune in pilot. PASS = tapped sequence equals `en` (case-insensitive exact match), else FAIL.

*Deferred — typed-answer (later/optional, ADR 003):* trim → lowercase → Unicode NFC → collapse inner whitespace → exact match. No fuzzy tolerance. Retained for when the harder free-typing tier returns.

### The 10 test vectors (LAW — any implementation must pass all)

All PASS/FAIL on the card's due date unless noted. Format: state before → answer → state after.

| # | Before (reps, interval, ease, lapses) | Answer | After (reps, interval, ease, lapses) | Due |
|---|---|---|---|---|
| 1 | NEW (no entry) | PASS | 1, 1, 2.50, 0 | today+1 |
| 2 | 1, 1, 2.50, 0 | PASS | 2, 3, 2.50, 0 | today+3 |
| 3 | 2, 3, 2.50, 0 | PASS | 3, **8**, 2.50, 0 (round(7.5)=8) | today+8 |
| 4 | 3, 8, 2.50, 0 | PASS | 4, **20**, 2.50, 0 | today+20 |
| 5 | 2, 3, **1.30**, 2 | PASS | 3, **4**, 1.30, 2 (max(4, round(3.9)=4)) | today+4 |
| 6 | 6, 50, 2.50, 0 | FAIL | **1, 1, 2.30, 1** | today+1 |
| 7 | 1, 1, 2.30, 1 (post-lapse) | PASS | 2, 3, 2.30, 1 | today+3 |
| 8 | 2, 5, 2.30, 1 | PASS | 3, **12**, 2.30, 1 (11.5 rounds UP) | today+12 |
| 9 | 3, 7, **1.30**, 4 | FAIL | 1, 1, **1.30** (floor holds), 5 | today+1 |
| 10 | 9, 150, 2.50, 0 | PASS | 10, **180** (cap; 375 clamped), 2.50, 0 | today+180 |

Notes: vector 3 pins round-half-up at ×.5; vector 5 pins the `max(interval+1, …)` guard at minimum ease; vector 8 re-pins rounding on a lapsed-ease card; vectors 6/9 pin ease decrement and floor; vector 10 pins the cap.

## 5. Streak, grace, exam mode

- Streak = consecutive KST study days, with **2 grace tokens per ISO week (Mon–Sun, KST)**, non-carryover.
- Reconciliation on app open: for each missed calendar day since `lastStudyDate` (exclusive) up to yesterday: if the day is exam-mode-covered → ignore; else if that day's ISO week has grace remaining → consume 1; else → streak resets to 0 (stop walking). Then studying today extends streak by 1 (and updates `best`).
- A normal weekend (2 missed days) exactly consumes the week's grace — deliberate.
- **Exam mode (시험 기간):** student sets an end date ≤ today+14 in settings. Covered days never consume grace nor break streak; study during exam mode still counts and extends. Auto-clears past the date. No cooldown in v1. ASSUMPTION: honor-system is fine for a teacher-distributed app; revisit if pilot shows permanent-exam-mode abuse.
- Streak never affects XP or SRS — it feeds milestones and mood only. Nothing in the game shames a broken streak; copy says "다시 만나서 반가워요!" (guilt-free return, interview-locked).

## 6. Milestone accessory unlocks (deterministic, visible table in-app)

| Trigger | Accessory |
|---|---|
| Hatch (L1) | 이름표 name tag |
| 7-day streak | 목도리 scarf |
| 30-day streak | 모자 hat |
| 100 correct all-time | 안경 glasses |
| 500 correct all-time | 왕관 crown |
| Reach Teen (L5) | 가방 backpack |
| Reach Adult (L10) | 금메달 gold medal |
| First cloze session completed | 연필 pencil |

Rules: no randomness anywhere in rewards; the full table is visible to students from day one (transparent-rules requirement); accessories are cosmetic only.

## 7. Open questions (parked, do not solve before pilot)

Vacation mode (방학 = planned 4+ week gaps; exam mode caps at 14 d — is that enough?); fuzzy typed matching; leech handling; whether Adult-cap boredom needs stage 5 before content expansion; audio/TTS listening format (interview: deferred, not rejected).
