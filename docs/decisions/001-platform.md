# ADR 001: Platform — Mobile Web (PWA) in TypeScript, Capacitor later

**Status:** Accepted 2026-07-05 (interview with Hansol; supersedes empty template)

## Decision

v1 ships as a **mobile web app (installable PWA)** written in **TypeScript**, served from free static hosting (GitHub Pages). Students reach it via a link/QR code and are walked through adding it to their home screen on first run. When store distribution is wanted, the **same codebase is wrapped with Capacitor** to produce real Android/iOS apps — no rewrite.

## Why

1. **Mixed devices.** Hansol's students are genuinely split iPhone/Android. Web is the only zero-cost path that covers both on day one (no Apple $99/yr, no store accounts for minors).
2. **Skill transfer is a project goal.** TypeScript + the web platform is the most transferable stack a lapsed mechatronics engineer can rebuild on, and has the best AI-assistance corpus for the mentoring workflow this project depends on.
3. **Distribution friction.** A classroom QR code is the lowest-friction install possible for 13–16-year-olds; store installs add parental-account hurdles.
4. **Privacy.** Static site + on-device saves = no server, no accounts, no analytics — clean under Korean minors' privacy law (see interview: no tracking in v1; only a voluntary, non-behavioral "progress card" export is contemplated for v2).
5. **The game's shape fits.** A stats-and-timers pet with card reviews needs no engine: Canvas 2D + DOM is plenty.

## Alternatives considered

- **Godot** — real-engine learning path, native exports; rejected: skill less transferable, heavier web export on low-end Android, clunkier solo store pipeline, and the game doesn't need engine features.
- **Flutter / React Native** — store-first, single codebase; rejected: largest new-learning load, least reuse of fundamentals, overkill for this UI.
- **Native (Swift/Kotlin)** — two codebases; rejected outright for a 2–3 h/week solo dev.
- **Wearables note:** watch apps (watchOS/Wear OS) require native Swift/Kotlin from *any* starting stack, so they cannot favor one option today. Explicitly out of scope until v3+.

## Tradeoffs accepted (honestly)

- **iOS PWA quirks are real:** Safari can evict site data after ~7 days of non-use for *non-installed* web apps; push notifications require install and remain flaky. Mitigations: forced home-screen-install flow, manual save export/import before pilot (backlog I5), no push in v1.
- **No store presence** = less perceived legitimacy with parents; acceptable for a teacher-distributed classroom tool.
- **Performance ceiling** of web is far above this game's needs, but heavy particle/animation ideas must stay cut.

## Revisit this decision if…

- The **HW2 student survey** (ASSUMPTION: "mixed" is Hansol's impression, not yet data) shows >85% single-platform or many outdated iOS versions (<16.4).
- Any **pilot student loses a save** to iOS eviction despite install flow → accelerate Capacitor wrap.
- School/ISP network policy blocks GitHub Pages (test before pilot, backlog I3).
- The project reaches **v2 with retention proven** and store distribution becomes worth $99/yr → Capacitor.
- Watch companion becomes a serious goal → separate native ADR.
