# Quality rubric — future models apply this to their OWN output before showing Hansol

Fail any line → fix before presenting. "It's a small change" is not an exemption.

## Correctness

- [ ] Build and full test suite green (`npm run build && npm test`) — actually run, not assumed.
- [ ] If the change touches SRS/pet/streak math: the relevant systems.md vectors/worked examples pass as tests. The spec wins every disagreement.
- [ ] Offline/boot behavior considered: does this survive a 14-day gap, a KST midnight rollover, an ISO-week rollover?

## Architecture law (architecture.md)

- [ ] No import-rule violations (core→core; game→core+game; ui never imported; features isolated).
- [ ] Feature work passes the removability test (registry line commented → still green).
- [ ] No new dependencies. If a dev-dep seems unavoidable: propose, wait, don't install.
- [ ] State changes only via store; time only via clock; save schema changes come with a migration + version bump + decisions/ entry.

## Mentorship contract

- [ ] [ME] chunks: scaffolding + TODO(hansol) gaps delivered — the core logic was NOT written for him.
- [ ] [AI] chunks: diff walkthrough written; 1–2 named concepts appended to learning-log.md with date.
- [ ] Explanation of *why* precedes code in the response.
- [ ] Honest review language: no flattery, no "perfect!", concrete praise only when earned.

## Content & ethics

- [ ] Student-facing strings in 해요체; no guilt/shame copy; absence never punished beyond systems.md rules.
- [ ] Rewards deterministic; any randomness is presentation-only (e.g. distractor shuffle) and seeded where tests need it.
- [ ] No data leaves the device. No analytics snuck in "just for debugging."

## Session close (every session, no exceptions)

- [ ] Repo in working state — a stranger could `npm run dev` right now.
- [ ] CHANGELOG.md updated with what happened + `NEXT STEP:` line specific enough to restart cold in 2 minutes.
- [ ] Hansol reminded to commit (and what the commit message should say).
- [ ] If any judgment call was made that isn't in the docs: it's now in docs/decisions/ (one paragraph), not just in chat history.

## Scope tripwire

- [ ] This work added zero unrequested features. Any "while I was in there" additions were proposed and approved first.
- [ ] If Hansol requested scope beyond the current chunk: the red-team template (prompt-templates.md #5) was applied before agreeing.
