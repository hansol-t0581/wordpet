# WordPet (단어펫)

A pixel pet that grows **only** when you study English words. Built for Hansol Teacher's
Korean middle-school English class — no payments, no ads, no servers, no accounts.
Every byte of student data stays in the student's own browser.

The game interface ships in **English by default** and can be switched to Korean in
Settings. Word meanings are always Korean↔English, since the learners are Korean.

**Live:** https://hansol-t0581.github.io/wordpet/ · **Guide:** [guide.html](guide.html)

## Running it

A pure static web app — no build step, no toolchain (HTML + CSS + vanilla ES modules).

```bash
python3 scripts/serve.py 5180
# → http://127.0.0.1:5180
```

- **Tests:** open `/tests.html` in a browser — ~40 tests covering the 10 SRS vectors
  (systems.md §4), pet mood, save migrations, streak/grace (§5), the deck builder,
  the coin economy, and i18n.
- **Regenerate icons:** `python3 scripts/gen_icons.py`
- **Regenerate the game guide:** `python3 scripts/gen_guide.py` → writes `guide.html`
  (a single self-contained English document; the pet sprites are inlined as SVG built
  from the same pixel maps the game uses).

## Deploying (GitHub Pages)

There is no build, so push the repo and turn Pages on: Settings → Pages → Deploy from
branch → main / root. Over HTTPS the service worker registers, the game works offline,
and it can be installed to the home screen as a PWA. Hand students the QR code.

When you add a file, add its path to `ASSETS` in `sw.js` and bump the `CACHE` version so
offline students pick it up.

## Adding words

1. Copy `js/content/m1-u1.js` to a new file such as `m1-u3.js` and fill in the cards.
2. Add an import line plus an entry in the `UNIT_FILES` array in `js/game/content.js`.
3. For deploys, add the new path to `ASSETS` in `sw.js` and bump `CACHE`.

Card shape: `{ id, en, kr, pos, formats, cloze? }`. **Never change or reuse an `id`** —
each student's review schedule is keyed to it.

## Game rules (as specified in docs)

- **Growth comes only from studying.** XP is earned by answering correctly (10 first
  try, 5 on a retry, 5 in practice mode — capped at 10 cards a day). Level 10 = Adult
  (Egg → Baby → Teen → Adult).
- **SRS-Lite spaced repetition:** simplified SM-2, binary grading, intervals capped at
  180 days. The 10 verification vectors in `tests/tests.js` are LAW.
- **Daily deck:** up to 10 due review cards first, then up to 5 new words a day. With
  neither, the session becomes practice mode.
- **No upkeep, ever** (feeding removed in v1.1): there is no food, hunger or dormancy.
  The pet is happy on days the student studied and fine otherwise, and a long break
  costs nothing.
- **Idle reward:** +2 coins per hour, up to 100 per return, counted over at most 14 days.
- **Streaks:** 2 grace days per week (Mon–Sun) keep a streak alive through a normal
  weekend. Breaking one costs nothing but the counter — no nagging.
- **Gacha is cosmetic only:** capsules are bought with coins (earned by studying and
  waiting), and the odds table (60/30/10) plus the full item list are published in-game.
  Duplicates refund 30 coins. The 8 milestone rewards are fixed conditions, never random.

## Code layout (the 3-ring structure from docs/architecture.md)

```
js/
├── core/    # kernel: clock, KST dates, rng, event bus, store, save (migrations + export), i18n
├── game/    # pure domain logic (no DOM): pet, srs, deck, rewards, economy, session
├── content/ # word data (one file per unit)
└── ui/      # screens: sprites (pixel data), petview (canvas), audio (chiptune), fx, screens/
```

Rules: `core` imports nothing, `game` imports only `core`, `ui` only imports downward.
State changes always flow domain function → `store.update()` → `state:changed` event.
All user-facing copy lives in `js/core/i18n.js` (`en` + `ko`), never in `game/`.

Save: `localStorage["vp.save"]`, schema version + sequential migrations (currently v3).
Backup: export/import a `VP1.`-prefixed base64 code from the Settings screen.
