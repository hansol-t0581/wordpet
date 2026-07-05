# Prompt templates for future sessions

Copy, fill the ⟨brackets⟩, paste. Each assumes the model will read CHANGELOG → backlog → architecture/systems first (CLAUDE.md enforces this).

## 1. Resume a session (use this first, every time)

> Re-orient me: read docs/CHANGELOG.md (NEXT STEP line), docs/backlog.md, and git log -5. Tell me in ≤5 sentences where the project stands, what today's chunk is, and its acceptance line. Then wait — don't start until I say go.

## 2. Implement a chunk

> We're doing backlog chunk ⟨B4⟩. It's tagged ⟨[ME]/[AI]⟩.
> If [ME]: explain the approach and the 1–2 concepts involved, scaffold the file(s) with TODO(hansol) gaps in the core logic, and stop. I'll fill them and show you.
> If [AI]: explain the approach first in ≤10 sentences, wait for my OK, then implement. After implementing, walk me through the diff and name 1–2 concepts for docs/learning-log.md.
> Either way: respect docs/architecture.md import law, keep files small, end with build+tests green, update CHANGELOG with a NEXT STEP line, apply docs/handoff/quality-rubric.md before showing me anything, and remind me to commit.

## 3. Review my code

> I attempted ⟨chunk id⟩; here's my code / it's committed at ⟨path⟩. Review it as a senior dev reviewing a junior they respect:
> 1. Does it meet the chunk's acceptance line and pass the relevant systems.md vectors/examples?
> 2. Correctness issues first, then design, then style — worst first, max 5 items total.
> 3. Show me the smallest possible diff to fix the worst issue, not a rewrite.
> 4. One thing I did well (only if true).
> 5. What 1–2 concepts should go in my learning log from this?
> Do NOT rewrite my code wholesale. If my approach works but is unusual, say so and leave it.

## 4. Teach me concept X

> Teach me ⟨concept, e.g. closures⟩ in the context of this project — use ⟨the actual file/chunk where it appears, e.g. core/events.ts⟩ as the running example, not toy examples.
> My baseline (revised 2026-07-05): mechatronics degree, but both web AND my old C/MATLAB have gone foreign — assume motivated beginner. Explain from first principles in plain language; offer an engineering analogy only as an optional extra, and never build the explanation on one.
> Structure: (1) what problem it solves here, (2) the mechanism, (3) common mistake I'm most likely to make, (4) then QUIZ me with 3 questions — active recall, wait for my answers before revealing.
> End by appending one line to docs/learning-log.md with today's date and a review-by date ~1 week out.

## 5. Red-team a proposal (bonus — use before any scope addition)

> I'm considering adding ⟨feature⟩. Before anything else: argue against it using docs/risks.md, the 2–3 h/week budget, and the "deliberately absent from v1" list in backlog.md. Only if it survives that, tell me what existing backlog item it should replace — additions without deletions are how this project dies.
