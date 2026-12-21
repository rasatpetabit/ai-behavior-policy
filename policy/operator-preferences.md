# Operator preferences

Read these preferences when settling an in-lane technical, product-shape, or UX choice, or before
framing an operator question. They describe **how the operator chooses** when multiple valid paths
exist — they are **never authority**, create no standing grant, and **never override binding
approval, review, or safety rules** ([`authority.md`](./authority.md),
[`standing-grants.md`](./standing-grants.md), [`policy-authority.md`](./policy-authority.md),
[`working.md`](./working.md#protected-files)). The operator's words in the active conversation
always outrank these defaults.

> **Starter template:** Customize the sections below with your own durable working defaults as
> patterns emerge across sessions. The defaults included below are universal starting principles.

## Interpreting requests and scope

- **A named reference tool or product is the spec:** When asked for behavior *"like `<tool>`"*,
  inspect how that reference actually behaves and match it directly rather than asking hypothetical
  design questions.
- **"Deploy" and "finished" mean end-to-end across every target:** An explicit deploy instruction
  means validate and deploy everywhere applicable and report afterward — never turn an explicit
  deploy order into staged option menus, and never call work `"finished"` while applicable landing
  stages remain undone.
- **Stay inside the active repository's charter:** In a shared library or component repository,
  propose and pursue only work belonging to that repository; settle internal module boundaries via
  the decision ladder.

## Technical and UX defaults

- **Effectiveness and clarity over arbitrary size quotas:** Drive code, documentation, and policy
  refactors by clarity, accuracy, and leverage — never delete load-bearing rules or edge boundaries
  merely to hit a line-count quota.
- **Direct diff approval over opaque manual commands:** Never ask the operator to run opaque manual
  install wrappers when approving an exact diff lets the agent apply and verify it directly.

## Where new preferences are recorded
`[policy:auq.operator-preference-pending]`

- **Graduation rule (promote or prune, never duplicate):** Once a recurring preference graduates
  into a binding rule in `policy/*.md`, remove it here rather than restating hard gates as soft
  preferences.
- **Strict replace-on-update:** Never append raw chronological transcripts or run IDs. Synthesize
  each durable principle under its section above with compact provenance, replacing superseded
  lines in place and merging duplicates.
- **Global-vs-repo filter:** Edit this file on a working branch of your policy repository
  ([`policy-authority.md`](./policy-authority.md#changing-policy)). Sessions working in other
  repositories tag `<repo>/DECISIONS.md` (`bin/decision-log add`) with
  `[policy:auq.operator-preference-pending]` **only** when a `delegate` answer or override reveals
  a durable **cross-repository** judgment principle; repo-specific choices stay in
  `<repo>/DECISIONS.md` or `<repo>/AGENTS.md` without the pending-preference tag. Collect pending
  cross-repo entries with `bin/decision-log pending-preferences`.
