# Policy decision log

Lightweight Architecture Decision Record (ADR) log in `DECISIONS.md` for rare, consequential
calls, policy trade-offs, carried risks, and overrides — plus an event-driven feedback loop to
prune noisy or clashing rules.

## When to log a decision
`[policy:decision.when-to-log]`

Log in `DECISIONS.md` only when a decision is consequential enough to matter if revisited or
debugged later. Do **not** log routine edits, trivial reversible details, ordinary technical
choices, or routine reviewer advisories. Log when any of these occurs:

- **Consequential trade-off or policy tension:** competing architectural constraints or
  `[policy:<domain>.<slug>]` blocks pulled apart, or machinery was subtracted/simplified instead of
  expanded.
- **Carried risk or rejected/deferred review blocker:** knowingly carrying a documented risk or
  closing a review finding without acting on it.
- **Operator override or evidenced exception:** the operator overrode a rule or reflex, or a rule
  was adapted for an evidenced reason.
- **Behavioral policy change:** adding, narrowing, or retiring a policy rule or
  `[policy:<domain>.<slug>]` block.

**Where it lives:** Cross-repo policy decisions live in your policy repository's `DECISIONS.md`;
per-repository decisions live in `<repo>/DECISIONS.md` at the repository root (created on demand on
the first qualifying entry). Never write `DECISIONS.md` inside a deployed/production checkout or
through a symlink; commit it on the development branch carrying the decision. Keep `WORKLOG.md`
(chronological shipped work and measurements), standing grants, and `operator-preferences.md`
separate.

## ADR format
`[policy:decision.format]`

Keep entries reverse-chronological (newest directly beneath the header) in a concise 4–6 line ADR
format:

```markdown
## YYYY-MM-DD — <Short decision title> (`dec:<slug>`)
- **Context:** What forced the call, and which `[policy:<domain>.<slug>]` blocks (if any) applied or pulled apart.
- **Decision:** What was chosen over rejected alternatives, and the decisive evidence or assumption.
- **Risk & ref:** Any carried risk, what signal reopens the call, and reference (commit, PR, or question).
```

Cite `[policy:<domain>.<slug>]` IDs whenever behavior rules are weighed or overridden so recurring
friction stays traceable (`../bin/policy-ids --list` lists active IDs; `../bin/decision-log`
provides CLI `add`/`list`/`check`/`pending-preferences` helpers).

## Intentional capture
`[policy:decision.automatic]`

`DECISIONS.md` is an intentional, human-curated ADR log — never a telemetry dump for routine chat
chatter or tool logs.

- **Intentional ADR writes:** Agents prepend concise 4–6 line ADRs intentionally (directly or via
  `../bin/decision-log add`) only in writable development checkouts — never in production checkouts
  or symlinks.
- **Lightweight edit check:** Validate `DECISIONS.md` structure and cited
  `[policy:<domain>.<slug>]` IDs against typos via `../bin/decision-log check`.

## Policy feedback loop
`[policy:decision.retrospective]`

Treat recurring policy friction as a defect in the upstream rule, never a reason to stack
exceptions or workarounds. Subtract or fix upstream at three concrete friction events:

1. **Annoys twice in normal work:** When a rule or guard creates repeated false-positive friction
   across normal sessions, delete or narrow it directly instead of adding escape hatches or
   caveats.
2. **Primary model upgrade:** Run a brief pruning pass to remove rules and workarounds written only
   for earlier models' quirks.
3. **Repeated override or disposition:** Whenever the same `[policy:<domain>.<slug>]` ID or
   clashing pair recurs across `DECISIONS.md` overrides or dispositions (such as repeated
   [`ratchet-stop`](./review.md#ratchet-stop-and-subtraction-before-addition) calls), treat that
   pattern as evidence that the upstream rule is over-broad or broken and simplify or delete it.
