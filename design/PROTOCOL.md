# WordPet design pipeline — protocol

`MASTER-DESIGN.pptx` (project root) is the **design source of truth** for the
game's graphics and UI. The teacher edits it in PowerPoint; Claude keeps the
game code and the deck in step. This document is the operating manual for both
directions. It is written for Claude sessions; the teacher only needs the
README slide inside the deck.

## Moving parts

| Path | Role |
|---|---|
| `MASTER-DESIGN.pptx` | The editable design document. Never regenerated (see Rules). |
| `design/manifest.json` | Shape name → code binding + last-synced baseline (position/size/fill/text/imageCrc). |
| `design/tools/extract_design.py` | Stdlib-only reader: `--diff` reports teacher edits vs baselines; `--update-baselines` records deck state after a sync. |
| `design/tools/gen_pet_sprites.py` | **Source of the pet body maps.** Blob geometry per stage → lit, quantized pixel maps. Edit this, never the maps in `sprites.js`. `--preview out.png` for a quick contact sheet. |
| `design/tools/sync_sprites.py` | Pastes the generator's maps + derived face coords into `js/ui/sprites.js`. `--check` fails if `sprites.js` has drifted from the generator. |
| `design/tools/sprite-preview.html` | Contact sheet of every stage × state (moods, blink, walk, mirrored, accessories) rendered through the game's own `renderPetBuffer`. `?post=<origin>` re-exports `design/assets/pet-*.png`. |
| `design/tools/apply_pet_redesign.py` | Record of the 2026-07-17 Chico redesign's deck edit (art + palette). Idempotent; kept as the worked example of a surgical Direction B change. |
| `design/tools/widescreen_refit.py` | Record of the 2026-07-17 widescreen restructure (1600×900 canvas, "Game stage" slide layout, pet dimension table, sky/belt scene split, prop slide removal). One-time; do not rerun. |
| `design/tools/uploader.html` + `upload_server.py` | Guard-railed graphic uploader (preview name `uploader`, port 5187): validates boundary/palette/labels in the browser using the game's own modules, previews accessories on the real pet, writes to `design/inbox/`. |
| `design/inbox/` | Pending uploads (`.png` + `.json` sidecar) awaiting sync ingestion; processed items move to `design/inbox/processed/`. |
| `design/assets/` | PNGs exported from the live game (deck source art; reusable for deck edits). |
| `design/measure/` | DOM geometry captured from the live game when the deck was first built. Historical reference. |
| `design/tools/build_master_deck.py` | Initial generator. **Do not run it again** — it would overwrite the teacher's edits. |

**Convention (since the 2026-07-17 widescreen refit):** the canvas is
**1600×900 (16:9)**. Every `LAYOUT-*` slide uses the **"Game stage"** slide
layout, which draws a bordered 390×844 frame centred at **(605, 28)**: inside
that frame **1 PowerPoint point = 1 CSS px** at the game's 390×844 design
viewport, and the extractor subtracts the frame origin so all reported/baselined
layout coordinates stay in game px (`manifest.json` → `stage`). The frame and
margin tint live on the slide layout — not selectable from normal editing.
Shape names (PowerPoint Selection Pane) are the sync keys, `prefix:id`.
`note:*` and `ref:*` are ignored by tooling. Scene art is split at the horizon
into `scene:<bg>.sky` (static backdrop) and `scene:<bg>.belt` (the pet's roam
arena; props are baked into it — there is no separate prop library, and the
pet is never part of scene art). `pet:<stage>` pictures carry a `bounds` entry
in the manifest (their LIB-PETS table cell, drawn at 2×) — the diff reports
`oversized` when a replacement exceeds it.

## Direction A — teacher edited the deck → sync the game

Trigger phrases: "sync the master design", "sync the design", "apply my
PowerPoint changes", or any mention that the deck was edited.

1. `python3 design/tools/extract_design.py --diff`
   - `NO CHANGES` → tell the teacher the deck already matches; stop.
   - `duplicates` listed → two shapes share a name; ask which is which before
     doing anything else.
2. For each reported change, apply it using the shape's `binds` + `sync`
   fields (they name the file and the semantic). Semantics by prefix:

   | Prefix | Edit in deck | Apply to code |
   |---|---|---|
   | `color:<var>` | swatch fill changed | set `--<var>` in `styles.css` `:root` |
   | `petcolor:<K>` | swatch fill changed | set `PALETTE.<K>` in `js/ui/sprites.js` |
   | `pet:<stage>` | picture replaced/annotated | **the body maps are generated — do not hand-edit them.** Adjust that stage's blob geometry in `design/tools/gen_pet_sprites.py`, then `python3 design/tools/sync_sprites.py` to paste the maps *and* the re-derived face coords into `sprites.js`; hand-edited pixels are silently overwritten by the next run. Check with `design/tools/sprite-preview.html` (renders every stage/state through the game's own draw code) and show the teacher a before/after. One three-quarter view per stage is all there is — the game mirrors it to walk left, so a change must still read correctly flipped: the generator's shading is tied to the pet's form (lit side = the side facing camera), never to a fixed sun. Keep that. |
   | `acc:<id>` | picture replaced | same redraw rule against `ACCESSORIES.<id>.map` |
   | `scene:<bg>.sky` | picture replaced/annotated | repaint `drawBackdrop` for that theme to match |
   | `scene:<bg>.belt` | picture replaced/annotated | repaint `drawFloor`/`FLOOR` and the baked-in props (`PROPS`/`drawProp`) to match. New decorations drawn on the belt = new props: convert slide x/y to belt (u, d) via the projection in petview.js (`colOf`, `rowOf`) and add to `PROPS[bg]`. The pet is never part of the belt image. |
   | *(any pictured art)* | reported `oversized` | the replacement exceeds its manifest `bounds` (e.g. a pet sprite outgrowing its LIB-PETS cell) — shrink it or ask the teacher which they want: fit the art or grow the game's boundary. |
   | `home:* review:* reviewIntro:* reviewDone:* collection:* gacha:* settings:* fx:*` | moved / resized / restyled / retexted | edit the bound selector in `styles.css` (or the i18n key when `binds.key` / `binds.i18n` is set). See "Translating layout deltas" below. |
3. Text changes bound to an i18n key: update **both** `en` and `ko` blocks in
   `js/core/i18n.js` — if the teacher edited only English, translate the
   Korean to match and say so in the summary.
4. Verify in the live game (preview server `wordpet`, port 5180) — screenshot
   or measure the affected elements.
5. `python3 design/tools/extract_design.py --update-baselines`
   (never skip: without it the next diff re-reports everything).
6. If any **runtime app file** changed, bump `CACHE` in `sw.js` (`wordpet-vN`).
7. Summarize per change: deck edit → code edit → verified how.

### Translating layout deltas

The game's HUD/screens are responsive CSS, not absolute pixels. A moved or
resized shape is a **design intent at the 390px reference width** — translate
it into the unit the bound rule actually uses:

- Elements positioned absolutely in CSS (`.fab`, `.badge`, `.toast`,
  `.speech-bubble`): apply the delta to their `top/right/bottom/left` offsets.
- Flow/flex/grid elements (chips, cards, grids, buttons): a position delta
  usually means a padding/margin/gap/order change on the container; a resize
  means width/height/padding/font-size on the class. Apply to the **class**,
  which restyles every instance — per-item cells (`collection:item-*`) share
  `.item-cell`, so one cell's resize restyles the whole grid; say so.
- Never write a fixed 390px-specific offset into a rule that must flex on
  other screen widths; keep the existing unit style (%, flex, gap, padding).
- Runtime-driven geometry is *not* synced from the deck: pet position on the
  stage, meter/progress fill widths, badge counts, wandering props. The deck
  labels these in `sync` notes ("width is runtime").

## Direction B — new game feature → update the deck

**Standing rule: any change that adds or visibly alters game graphics/UI must
land in `MASTER-DESIGN.pptx` in the same session**, so the deck never drifts
from the game. That includes new screens, new items/accessories, new scene
themes, new overlays, and re-themes.

1. Implement the feature in code as usual.
2. Export any new art from the live game the same way the originals were made
   (render via the game's own draw code in the browser, POST or write PNGs to
   `design/assets/`). Keep the naming style: `pet-*`, `acc-*`, `prop-*`,
   `scene-*`.
3. Edit the deck **in place** with python-pptx (installed for user):
   - New element of an existing kind → add the shape/picture to the matching
     LIB slide and to every LAYOUT slide where it appears, named per
     convention.
   - New screen/tab → add a `LAYOUT-<NAME>` slide on the **"Game stage"**
     slide layout (`slide._element.cSld.set("name", ...)`; stage shapes at
     measured geometry **offset by the stage origin (605, 28)**; title/hints
     as `note:*` text in the left margin, x≈24). Keep README as slide 1;
     append new slides at the end unless grouping next to a sibling makes
     more sense (reorder via `<p:sldIdLst>` only if needed).
   - Never touch shapes the teacher owns beyond what the feature requires.
4. Register bindings: add/adjust the `binds` + `sync` fields for the new
   shapes in `design/manifest.json`, then run
   `python3 design/tools/extract_design.py --update-baselines`.
5. Mention the deck additions in the session summary (slide + shape names).

## Direction C — teacher uploaded a graphic (design/inbox/)

The uploader (`design/tools/uploader.html`, served by
`design/tools/upload_server.py`, preview name **`uploader`**, port 5187)
validates new graphics against the game's boundaries and palette, collects the
complete labels, and writes `<name>.png` + `<name>.json` into `design/inbox/`.

**On every "sync the design", also check `design/inbox/` for pending items**
(sidecar `.json` files). For each one, apply per its `kind`, then move both
files into `design/inbox/processed/`:

- `accessory` — the sidecar `map` is finished art in the game's map-string
  format (with `dx`/`dy` anchor nudge). Wire it fully: `ACCESSORIES` +
  `ITEMS` (+ `GACHA_POOL` when gacha) in code, `item.<id>` in **both** i18n
  blocks, `ITEM_EMOJI` in collection.js and gacha.js, a LIB-ACCESSORIES cell
  plus LAYOUT-COLLECTION/LAYOUT-GACHA updates in the deck, manifest binds,
  baselines. `allowNewColors: true` → add each `newColors` hex to `PALETTE`
  under fresh keys and substitute the `?` placeholders in the map.
- `pet-reference` — reference art for one stage: re-tune
  `design/tools/gen_pet_sprites.py` to match, run `sync_sprites.py`, show the
  teacher a before/after.
- `scene-reference` — reference art for a theme's sky or belt: repaint the
  matching painters. A `newTheme` block means a brand-new theme: full wiring
  (painter branches, `FLOOR`/`PROPS`, background item + gacha pool + i18n,
  new LIB-SCENE slide with sky/belt pictures).

Uploads arrive validated but not blindly trusted — if the art or labels look
wrong or inappropriate for the classroom, ask before wiring in. Runtime files
changed by ingestion ⇒ bump `CACHE` in `sw.js` as usual.

## Rules (both directions)

- **Never run `build_master_deck.py` after the initial build** and never
  recreate the deck wholesale — the teacher's hand edits are the point of the
  system. Surgical python-pptx edits only.
- Never rename or delete a teacher-created shape without being asked; if a
  shape name is missing or duplicated, ask.
- The deck, `design/`, and all tooling stay **out of `sw.js` precache** — they
  are authoring artifacts, not app runtime files.
- If the deck file is locked/busy (PowerPoint has it open), ask the teacher to
  close it before writing to it; reading (`--diff`) is fine while open.
- If PowerPoint's "AutoSave to OneDrive" ever relocates the file, the local
  path must be restored — tooling assumes `MASTER-DESIGN.pptx` at project root.

## Rebuilding exports (only if art sources changed drastically)

`design/assets/` can be re-exported by repeating the recipe in
`design/tools/build_master_deck.py`'s header: run the `wordpet` preview
server, seed a fully-unlocked save, render sprites via
`renderPetBuffer`/`drawMap`, capture scenes via a `mountPetView` canvas with a
patched `requestAnimationFrame` (rAF is paused in the hidden preview pane),
and POST the PNGs to a local receiver. This refreshes library art but must
not overwrite deck shapes.
