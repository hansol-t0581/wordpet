# Architecture Blueprint

Authoritative module map, data schemas, and change procedures. Written 2026-07-05 during pre-production; implementation must match this or amend it via a decisions/ entry first. Companion: ADR-001 (platform), ADR-002 (style), systems.md (math).

## 1. Module map

```
src/
├── core/                     # KERNEL — imports nothing outside core/
│   ├── clock.ts              # now(): ms. Single time source, injectable for tests.
│   ├── events.ts             # Typed pub/sub bus (~30 lines, hand-rolled).
│   ├── store.ts              # State container: get/update/subscribe.
│   └── save.ts               # Persistence adapter: localStorage JSON,
│                             #   schemaVersion + sequential migrations, export/import.
├── game/                     # DOMAIN — pure logic, no DOM. Imports core/ only.
│   ├── pet/                  # Stats, offline tick, mood derivation, levels/stages.
│   ├── srs/                  # Scheduler (systems.md vectors are LAW), deck builder.
│   ├── content/              # Loads/validates content JSON, exposes card lookups.
│   └── rewards/              # Streak, grace, exam mode, milestone evaluation.
├── ui/                       # PRESENTATION — imports core/ + game/. Never imported by them.
│   ├── app.ts                # Boot: load save, run offline tick, mount screens.
│   ├── router.ts             # Tiny screen switcher.
│   ├── pet-canvas.ts         # Canvas 2D sprite renderer (stages × moods).
│   └── screens/              # home, review, wardrobe, settings (one folder each).
├── features/                 # PLUG-INS — removable. Import core/ + declared game/ APIs only.
│   ├── registry.ts           # THE single list of active features.
│   ├── formats/              # Card format plug-ins: mc-ek, mc-ke, tile-speller, cloze (typed deferred, ADR 003).
│   └── wardrobe/             # Accessory equip UI (v1's removability exemplar).
└── content/                  # Static JSON card data (shipped, never mutated at runtime).
```

**Import rules (the law):**

1. `core/` imports only `core/`.
2. `game/` imports `core/` and `game/` siblings via their `index.ts` only.
3. `ui/` imports downward; nothing imports `ui/`.
4. `features/*` NEVER import each other. They receive an `AppContext` at registration.
5. No runtime dependencies, ever, without an ADR.

Violating an import rule is a build-review failure per the handoff rubric — there is no "just this once."

## 2. How modules communicate

- **Commands:** UI calls exported domain functions (`srs.answerCard(...)`, `pet.feed()`). These are the only state mutators.
- **State:** domain functions mutate via `store.update(slice, fn)`; store emits `state:<slice>` change events; UI subscribes and re-renders its screen.
- **Events:** cross-cutting notifications on the bus, typed, past-tense: `review:completed`, `pet:evolved`, `reward:unlocked`, `pet:woke`. Rewards listens to review events; pet listens for XP; UI listens for toasts/confetti. Emitters never know listeners.
- **Feature contract:** each feature exports `register(ctx: AppContext): void` where `AppContext = { store, events, clock, content }`. Features own their save slice under `featureSlices.<id>` and may not touch other slices.
- Card format plug-ins implement:

```ts
interface CardFormat {
  id: string;                          // "mc-ek" | "mc-ke" | "tile-speller" | "cloze" (v1); "typed" reserved, deferred — ADR 003
  canHandle(card: Card): boolean;
  mount(el: HTMLElement, card: Card, seed: number,
        onAnswer: (result: "PASS" | "FAIL") => void): () => void; // returns unmount
}
```

Formats judge PASS/FAIL objectively (binary — rationale in systems.md §4) and report; the SRS module never knows how a question was rendered.

## 3. Data schemas

### 3.1 Save file (localStorage key `vp.save`, one JSON object)

```jsonc
{
  "schemaVersion": 1,
  "player": {
    "createdAt": 1780000000000,          // ms epoch
    "lastSeenAt": 1780000000000,         // set on every app close/visibilitychange
    "settings": { "examModeUntil": null, // "YYYY-MM-DD" | null, max today+14
                   "sound": true }
  },
  "pet": {
    "name": "콩이",
    "speciesId": "v1-default",           // reserved for future species
    "branchId": null,                    // reserved for future branching evolution
    "xp": 0, "level": 0,                 // level derived but cached; xp is source of truth
    "fullness": 100.0,                   // 0–100
    "fullnessZeroAt": null,              // ms | null — when fullness hit 0 (dormancy timer)
    "dormant": false,
    "food": 0,                           // inventory 0–6
    "lastIdleFoodAt": 1780000000000,     // idle-accrual anchor
    "equipped": ["scarf"]                // accessory ids currently worn
  },
  "srs": {
    "cards": {
      "m2-u3-001": { "reps": 2, "interval": 3, "ease": 2.5,
                      "due": "2026-07-08", "lapses": 0 }
      // NEW cards are simply absent until first PASS
    },
    "newToday": 2, "practiceXpToday": 0, "lastSessionDate": "2026-07-05"
  },
  "rewards": {
    "streak": { "current": 5, "best": 12, "lastStudyDate": "2026-07-05",
                 "graceUsedThisWeek": 1, "weekId": "2026-W27" },
    "unlocked": ["nametag", "scarf"],
    "totals": { "correctAllTime": 143, "sessionsAllTime": 18 }
  },
  "featureSlices": { }                   // e.g. "wardrobe": { ... }, versioned per-feature
}
```

Rules: all timestamps ms epoch UTC; all "days" are **KST calendar dates** as `YYYY-MM-DD` strings (systems.md §1). Unknown top-level keys and unknown `featureSlices` are **preserved untouched** on load (forward compatibility). `totals` is deliberately the only aggregate — it is the future v2 "progress card" source (reviews/streak/stage only; never behavioral logs — interview commitment 2026-07-05).

### 3.2 Content file (`content/<grade>-<unit>.json`, shipped static)

```jsonc
{
  "contentVersion": 1,
  "grade": "M2", "unit": 3,
  "cards": [{
    "id": "m2-u3-001",                   // stable forever; NEVER reuse or renumber
    "en": "borrow", "kr": "빌리다", "pos": "v",
    "formats": ["mc-ek", "mc-ke", "tile-speller"],
    "cloze": { "text": "Can I ___ your pencil?", "answer": "borrow",
                "kr": "내가 네 연필을 빌려도 될까?" }   // optional
  }]
}
```

Content rules: ids stable across versions (removing a card orphans its SRS entry — orphans are ignored, prunable by a dev tool); every card maps to docs/curriculum-map.md; student-facing Korean uses 해요체 in UI copy (card `kr` glosses are dictionary-form where natural).

### 3.3 Export/backup format

`btoa(JSON.stringify(save))` prefixed `VP1.` — copy-paste string for manual backup/restore (backlog I5). ASSUMPTION: ~25 KB at 300 cards, verified fine for clipboard. A checksum/tamper-evidence scheme is a **v2 problem** (needed only when progress cards earn candy).

## 4. Boot sequence (offline progression lives here)

1. `save.load()` → migrate if `schemaVersion` old (run migrations sequentially, back up prior blob to `vp.backup.<version>` first).
2. `pet.offlineTick(now)` → apply fullness decay, dormancy check, idle food accrual (formulas: systems.md §2).
3. `rewards.reconcile(today)` → walk missed days, consume grace, break/keep streak (systems.md §5).
4. Reset daily counters if date changed (`newToday`, `practiceXpToday`).
5. Mount UI; features register from `registry.ts`.

## 5. Procedure: adding a feature module

1. Branch `feature/<name>`.
2. Create `src/features/<name>/` with `index.ts` (exports `register`), `README.md` (what it owns, which events it uses), `<name>.test.ts`.
3. State only under `featureSlices.<name>`, with its own `sliceVersion` field.
4. Wire via events/AppContext; zero imports from other features or ui/.
5. Add ONE line to `features/registry.ts`.
6. Pass the rubric (docs/handoff/quality-rubric.md), incl. unit tests for logic.
7. **The removability test (mandatory):** comment out the registry line → `npm run build && npm test` must pass and the app must run normally minus the feature. If anything else breaks, the module is not done.
8. Session close: CHANGELOG + decisions/ entry if any shared contract changed.

**Removing a module:** delete the registry line, delete the folder, run the same build/test gate. Orphaned save slices stay (harmless, forward-compatible).

## 6. Deliberately NOT in this architecture (v1)

Server/accounts/analytics; push notifications; IndexedDB; state-management or UI libraries; multiple pets/branching (schema-reserved only); audio engine; teacher dashboard. Each has a named trigger in the ADRs or systems.md before it may enter.
