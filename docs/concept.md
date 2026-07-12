# Concept (HW1)

> **Status — 2026-07-12:** Agrees with the July 5 blueprint. One deliberate change was adopted today via ADR 003 — the **letter-tile speller replaces the typed format** as v1's spelling format (free typing deferred to later). Other divergences from that morning's fresh interview (extra care actions, two growth stages, a pet-stat/tournament system) were walked back to the blueprint. See `CHANGELOG.md` (2026-07-12).

## Pitch

A free, offline mobile game where Korean middle-school students (ages 13–16, beginner to lower-intermediate) raise a virtual pet that grows only through English practice. The pet is a living progress bar — every word a student learns makes their companion visibly stronger and closer to evolving — turning invisible study effort into something they can see, care for, and show off.

## Core loop: care → study → earn → grow

A short daily cycle, a few minutes at a time, safe to leave for days or weeks.

- **Care** — One simple need. The pet slowly gets hungry, and the student feeds it with a tap; a single fullness meter is the whole care system — no grooming, no mess to clean up. Neglect is never punished: if the pet goes unfed too long it just curls up asleep under a leaf blanket — a resting state, not sickness or death — and one feed wakes it with zero loss of levels, streak, or accessories.
- **Study** — The heart of the game: short daily review sessions built on spaced repetition, meaning the app reschedules each word by how well the student remembered it, concentrating effort on the words about to slip away. Answers are checked automatically, right or wrong, with no self-grading. Version one plans four simple question types: multiple choice in each direction (English to Korean, Korean to English), a letter-tile speller (tap the letters to spell the English word, with a few extra letters mixed in), and fill-in-the-blank sentences — the last is a "watch-this" item, the first thing to cut if time runs short.
- **Earn** — Finishing a session pays out two things on fully predictable rules: experience, earned only from learning (never from idle time or feeding), and a little pet food that the care step uses. No randomness and no loot boxes — a student can always predict what their effort buys. Extra rewards (accessories) unlock on visible, fixed milestones listed openly in the app.
- **Grow** — Experience fills levels, and levels carry the pet through four life stages: egg, baby, teen, and adult (reached around level ten, the version-one ceiling). Growth shows as visible change — the pet hatches, then plainly matures — not as numbers to manage. A single evolution line for now; branching species come later.

The loop feeds itself: studying earns both the food that keeps the pet happy and the experience that makes it grow, and a growing, well-fed companion is worth coming back to study for. A gentle daily streak — with a couple of grace days each week and an exam-time pause — nudges the habit, but it only ever affects mood and milestones, never the learning schedule, and it never shames a student for a gap.

## Design pillars

Three tie-breakers. Any feature that breaks one is cut.

1. **Do no harm.** The game never punishes, pressures, manipulates, or charges a student; consequences are gentle and reversible, rewards honest. *(Rules out: a pet that can die, random paid draws, guilt over broken streaks, any paid mechanic.)*
2. **Choose the basic version.** When unsure, ship the simpler build; add depth through the learning system, not extra surface. *(Rules out: extra care meters beyond hunger, branching evolution in version one, pet mini-games, in-app social.)*
3. **Built to stick.** Every mechanic serves lasting memory; active recall and spaced repetition come first, and anything that doesn't help words stay learned is decoration. *(Rules out: passive "just read it" content, streaks or rewards that chase engagement instead of memory.)*

## NOT in v1

Deliberately deferred to keep the first release shippable by one part-time developer:

- Any backend server, user accounts, or cloud save — the game runs entirely on the phone.
- In-app social of any kind — friends, leaderboards, sharing. Social motivation lives in the classroom, not the app.
- Push notifications.
- Sound, voice, or read-aloud (listening practice) — deferred, not rejected.
- Mini-games of any kind — including a pet tournament and the pet-stat system (speed, stamina, health) that would feed it.
- Multiple pets.
- Branching or multi-species evolution — version one is one line, four stages.
- A teacher dashboard.
- Vacation mode for long planned breaks — the exam-time pause (up to two weeks) is the only break handling for now.
- Any public app-store release — version one is a private pilot for Hansol's own students.
