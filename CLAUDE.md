# WordPet (단어펫)

Zero-build vanilla JS PWA: an English-vocabulary virtual pet for a middle-school
class. No Node, no bundler — ES modules served as-is. Dev server:
`python3 scripts/serve.py 5180` (preview name `wordpet`). Tests: open
`tests.html`. Deployed via GitHub Pages.

## Design pipeline (IMPORTANT)

`MASTER-DESIGN.pptx` at the project root is the **design source of truth** the
teacher edits in PowerPoint. Full protocol: `design/PROTOCOL.md`. Standing
rules for every session:

1. **"Sync the master design"** (or any mention the deck was edited) → follow
   Direction A in the protocol: `python3 design/tools/extract_design.py --diff`,
   apply each reported change via its `binds`/`sync` fields, verify in the live
   game, then `--update-baselines`.
2. **Any feature or change that adds/alters game graphics or UI** → also update
   `MASTER-DESIGN.pptx` in the same session (Direction B): surgical
   python-pptx edits, matching art exported to `design/assets/`, manifest
   baselines updated. The deck must never drift from the game.
3. **Never regenerate the deck** (`design/tools/build_master_deck.py` was
   one-time) and never rename/delete teacher-created shapes uninvited.

## Pet sprites are generated

The pet is one species — "Chico" — across four stages (egg → baby → teen →
adult), built like a chocobo by the adult stage. The body maps in
`js/ui/sprites.js` are **generated output, not source**: edit the blob geometry
in `design/tools/gen_pet_sprites.py`, then run
`python3 design/tools/sync_sprites.py` (`--check` fails when they've drifted).
Hand-edited pixel maps get silently overwritten by the next run.

Look at sprite work through `design/tools/sprite-preview.html` — it renders
every stage and state through the game's own `renderPetBuffer`, so it can't
disagree with what the game draws.

## Other conventions

- App files changed → bump `CACHE` version in `sw.js`; new runtime files also
  join its `ASSETS` list. `MASTER-DESIGN.pptx` and `design/**` never do.
- UI strings live in `js/core/i18n.js` with `en` and `ko` blocks — change both.
  `{species}` fills itself from `species.name`; don't hardcode "Chico".
- The game must stay playable fully offline once loaded.
