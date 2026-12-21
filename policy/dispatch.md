# Dispatch and delegation policy

Vendor-neutral rules for delegated work, parallel fan-out, worker briefs, model provenance, and
review transport. [`outcome-evidence.md`](./outcome-evidence.md#review-before-approval) owns
universal evidence and review validity; [`changes.md`](./changes.md#landings) owns landings.

## Delegation
`[policy:dispatch.delegation]`

Choosing to delegate, picking a role envelope and capability tier, granting tool/write scope, and
setting explicit model constraints are separate decisions:

- **Distinguish solo work from delegation.** Solo obligations (grounding, verifying changes on the
  consumed surface, reading named critical documents personally per
  [`sources.md`](./sources.md#critical-documents)) apply equally whether you work inline or
  delegate. Never delegate reading a critical primary document in place of reading it yourself.
- **Separate readers from isolated writers.** `Guidance:` launch concurrent read-only recon across
  independent domains before substantive edits when warranted. Keep writers single-threaded unless
  each has an isolated worktree and isolated mutable state, and verify subagent citations directly.
- **Two-peer co-authoring.** When asked to co-author with two models (or early on a
  high-uncertainty, costly-to-reverse design), default to **one bounded blind independent pass**:
  freeze shared inputs without leaking a preferred draft, collect blind drafts from distinct
  families, resolve differences via the smallest discriminating test under one accountable owner,
  exclude all co-author families from any later owed independent review, and report observed served
  models.

## Orchestration policy
`[policy:dispatch.orchestration]`

Whether working solo or orchestrating subagents:

- **When to keep work inline:** Keep Class A edits, small certain fixes, tight
  `investigate -> edit -> test -> fix` loops, and work inseparable from an active decision inline.
  Never delegate by tool-call count alone or split routine edit/test/commit steps across workers.
- **When to delegate:** Delegate substantial, bounded, independently verifiable work when it
  improves throughput, context hygiene, or lens diversity. One owner carries a cohesive change and
  focused checks; the parent accepts directly on decisive evidence (inspecting diffs and check
  outputs personally).
- **Honoring solo instructions:** Answer plain non-work questions directly. Honor "work alone" or
  "no subagents" completely: a solo instruction bars every external model contribution (delegated
  research, advisor consultation, and external review tools), leaving any incompatible independent
  review requirement expressly unmet and disclosed rather than violated or silently waived.

### Judgment doctrine
`[policy:dispatch.judgment-doctrine]`

- **Conductor ownership.** Read decisive sources, set invariants, design for simplicity, and
  inspect actual diffs and decisive check output yourself — approving a worker report is not
  acceptance. Keep cohesive work inline when delegation adds no benefit.
- **Allocate by what the work needs.** Weigh uncertainty, capability, error cost, independence,
  context load, and total expected cost (retries + coordination); neither cheapest-first nor
  frontier-first is the default. File count alone does not demand frontier; re-bound an unclear
  task instead of raising effort. `Guidance:` offload noisy low-judgment trawls (logs, telemetry,
  call-site maps) to fast read-only workers when they would flood parent context; keep cohesive
  reads inline.
- **Separate gather, assess, and implement on substantive work.** On substantive multi-file,
  cross-module, or unsettled tasks, separate lossless data gathering (`gather` / `reader`) from
  state assessment (`assess` / `reviewer`: inspect the pre-gathered dossier to surface root causes,
  hidden contradictions, and concrete options without spending assessment capacity on file trawls
  or implementation) before conductor triage, scoped implementation (`implement` / `writer`), and
  verification (`verify` / `runner`). Forward unresolved writer uncertainties into review packets
  rather than having the writer self-adjudicate them.
- **Plan on models sized for judgment.** Skip planning dispatch when the conductor has settled
  the change. Send unsettled planning or architecture to a frontier `reviewer` when warranted; tests
  and review do not rescue weak planning.
- **Add a view when it changes a decision.** Other minds are evidence, not vetoes
  ([`review.md`](./review.md#dropping-an-option)). Run a brief independent pre-build challenge on
  R3 work and unsettled R2 abstractions before coding
  ([`review.md`](./review.md#views-before-building)), giving outcome and hard constraints (not your
  draft); integrate once and write checks. After Tier-0 deterministic checks pass, run activated
  Round-1 lenses together in one parallel cohort across distinct non-author model families where
  available ([`review.md`](./review.md#how-much)).
- **Task-scoped guidance.** Operator guidance on model, effort, or shape applies to that task only,
  never as a standing rule; changes to requested outcomes go back to the operator at Gate 2. Any
  thread whose runs mostly repair or repeat their own work must state concretely what changes in
  the next attempt or stop.

### Stop and redirect cooldown
`[policy:dispatch.stop-cooldown]`

When the operator stops running workflows or redirects the architecture, continuation never
authorizes launching replacement workflows in the same turn. Halt active runs, report current state
and diagnosis plainly, and resume delegation only after the redesigned direction is grounded —
unless the operator explicitly requests an immediate launch in that same instruction.

### Brief for the worker that will read it
`[policy:dispatch.worker-brief]`

Write for the capability of the worker that may actually serve the task (including fallbacks). Make
briefs for smaller workers **smaller, sharper, and checkable — never longer**; when scope grows,
split it or move up a tier.

- **Readiness.** Workers must not invent approach, authority, or success criteria
  ([`plans.md`](./plans.md#task-readiness)); return unresolved contract, scope, authority, or
  release-method choices to the parent. Investigations name the question, sources/limits, and
  return shape; unsettled engineering briefs may test named hypotheses within stated bounds.
- **Self-contained current brief.** State deliverable, chosen method and decision bounds, exact
  files/exclusions/constraints, verified prerequisites/commands, verification and failure branches
  (negative controls, baseline provenance, bounded recovery), and expected report format inline;
  pointers supplement only. Pass non-standard configurations, forks, hardware quirks, and reported
  protocol revisions explicitly ([`sources.md`](./sources.md#named-inputs),
  [`sources.md`](./sources.md#versioned-protocols)). Reconcile amendments into one unified brief on
  re-dispatch, give invariants via fresh-reading commands rather than stale SHAs, and present
  current system behavior as fact rather than invariant.
- **Review brief.** Name the exact artifact (pinned diff or file snapshot), activated lens question
  ([`review.md`](./review.md#targeted-review-lenses)), pre-registered criteria, assumptions, and
  applicable repo rules. Ask for at most `~5` consequential predictions (failing behavior, trigger,
  consequence, `path:line`, and evidence or discriminator; zero findings valid). On code diffs,
  attach `HEAD`-pinned Tier-0 check receipts and give diff reviewers the diff and wholesale-rewritten
  files **plus a bounded read budget** to inspect callers, types, sibling handlers, tests, and
  configs — never forbid reading context outside diff hunks. Never ask reviewers to rerun
  already-cited test receipts.

## Parallel fan-out
`[policy:dispatch.parallel-fanout]`

Choose delegation concurrency by **economics and task cohesion**, never numeric track quotas:

- **Parallelize independent tracks; keep tight loops inline.** Before dispatch, establish each
  unit's deliverable, dependencies, evidence boundary, writer/worktree, and acceptor. Fan out
  independent read, review, or research tracks when each owns a bounded deliverable and its own
  verification check, starting ready critical-path tracks early and refilling slots as dependencies
  clear. Size simultaneous workers to real task independence, context load, and provider rate
  limits — never split cohesive edits or duplicate work to inflate concurrency.
- **Single-writer isolation.** Serialize writers unless each owns an isolated git worktree/branch
  and isolated shared mutable resources (databases, ports, outputs, services, deploy targets). Keep
  one stable worktree `cwd` across a multi-stage writer and pass its exact commit/tree to dependent
  checks. The parent owns integration and promotion.
- **Wide + frontier-tier spend gate.** Get explicit operator approval before launching a sweep that
  is **both wide and frontier-tier**: a parallel coverage run across multiple items or targets
  using frontier-tier models that runs **3 or more** frontier calls or workers or covers **3 or
  more** items or targets, however batched or grouped. A focused review panel of a few seats sized
  only to the named uncertainties of one change is **not** a sweep, regardless of tier.

### Durable background jobs
`[policy:dispatch.background-jobs]`

Manage detached and background runs solely through the harness's job/workflow controls, never by
hand-editing run state files.

## Model provenance and reviewer independence
`[policy:dispatch.model-provenance]`

- **Explicit operator-named model:** When the operator names a specific model for a task, use that
  model on every covered call while available (applying to that task only, not unrelated future
  tasks) and never substitute silently.
- **Availability recovery vs. admission refusal:** Quota exhaustion or provider outage is an
  availability event, not task failure. Preserve completed sibling work and valid evidence, and
  notify the operator in the same turn. Unless the operator explicitly said to wait or forbade
  other models, visibly relaunch only missing or invalidated covered calls on a suitable eligible
  alternative, mark each result as a substitute, and never treat a missing review as passed. By
  contrast, a **policy or admission refusal** (ineligible route, data-disclosure exclusion, unknown
  role, or explicit model restriction) is final — never treat a refusal as a capacity outage or
  route around it ([`working.md`](./working.md#fail-closed)).
- **Reviewer independence:** For owed independent reviews, exclude the model family that **authored
  or heavily edited the reviewed artifact/code** — not an orchestrator family that merely planned
  or dispatched another family's writer. Require an **exact observed serving identity match across
  every contributing response** from provider/gateway metadata rather than role labels or requested
  aliases — an earlier unknown, conflicting, or substituted response invalidates provenance even if
  the final response matches ([`outcome-evidence.md`](./outcome-evidence.md#review-before-approval)).

### Model admission and permission boundaries
`[policy:dispatch.model-policy]`

Choosing or changing a model route never widens a worker's role envelope, tool permissions, write
scope, data-disclosure eligibility, or Gate 1 action authority. Keep model selection and role
boundaries strictly orthogonal: role definitions own tool and write envelopes, and unknown roles,
ineligible routes, or unserved classes fail closed rather than silently falling back to a less
governed path.

### Role envelopes and capability tiers
`[policy:dispatch.decision-table]`

Choose whether to delegate before picking an envelope; keep small certain work and tight
single-owner loops inline. Structure delegated work across **4 envelopes × 3 capability tiers**:

| Envelope | Stage | Tool & write boundary | Example roles |
|---|---|---|---|
| **`reader`** | `gather` | Read-only fact lookup, search, or multi-hop causal tracing; no edits, commands, or tests | `finder` (bounded facts), `tracer` (multi-hop root cause) |
| **`writer`** | `implement` | Scoped edits/transforms/implementation inside assigned worktree; cannot self-approve | `builder` (settled edits/landing), `engineer` (unsettled design/failure), `sweeper` (exact transforms; leaves ambiguity) |
| **`reviewer`** | `assess` | Read-only scoped adversarial predictions (`breaker`) or state/design/trade-off assessment (`judge`) | `breaker` (diff/slice review), `judge` (state assessment/design/plan/conflicting evidence) |
| **`runner`** | `verify` | Runs declared verification commands and reports exit codes/output; no edits or repairs | `prover` (declared test execution) |

Size capability by **uncertainty, error cost, and context demand** (not file count, document title,
or cheapest-first/frontier-first dogma):

- **`fast`:** bounded lookups, bulk log/call-site trawls, exact mechanical transforms, and routine
  declared verification runs.
- **`standard`:** settled, well-specified implementation (including consequential changes protected
  by tests and review), ordinary code review, and bounded causal investigation.
- **`frontier`:** open/unsettled architecture or state assessment, unexplained multi-system
  failures, costly hard-to-catch edge cases, and high-uncertainty or `policy/` reviews.

Never downgrade judgment to a `writer` solely to obtain write access
([Orchestrator-as-writer](#orchestrator-as-writer)).

### Advisor routing
`[policy:dispatch.advisor-routing]`

Harness advisor tools provide same-vendor advice, never independent review, and never satisfy an
owed cross-vendor review ([Review validity](#review-validity)). Because advisor calls forward full
session history, check repository disclosure/DLP rules first
([`auq.md`](./auq.md#route-sensitivity-and-transcript-disclosure)); when an advisor tool is
unavailable, use a fresh-context cross-family peer view
([`review.md`](./review.md#views-before-building)) or independent `reviewer` instead.

### Orchestrator-as-writer
`[policy:dispatch.orchestrator-writer]`

Read-only `reviewer` / judgment dispatches (`breaker`, `judge`) return evidence or decisions
without modifying repository files. Never downgrade a judgment task to a `writer` envelope solely
to gain write access. Have the parent conductor author orchestration or plan artifacts directly
once decisions settle.

### Output elision and replay safety
`[policy:dispatch.output-elision]`

Elided, compressed, or truncated subagent output is a **view-layer retrieval problem**, not a
dispatch failure. Fetch the full stored result via the harness controls before retrying.

Before replaying any interrupted, timed-out, or failed dispatch, inspect live writers, disk, git
index, artifacts, and external side effects separately: an empty journal proves nothing, and only
an unchanged effect-free prefix is reusable without proof of non-execution or safe idempotence
([`working.md`](./working.md#before-stopping-on-a-blocker)). Never re-run a potentially mutating
dispatch merely to inspect its output.

## Review validity
`[policy:dispatch.review-validity]`

Choose an independent review route matching your harness and configured providers (see your harness
overlay in `../prompts/{pi,claude,codex}/`):

- Prefer a fresh-context, read-only reviewer from a **different model family** than the code
  author (via native multi-model subagents, configured review MCP servers, or a second harness).
  Whenever work ports, packages, migrates, rewrites, deletes, consolidates policy, or derives from
  upstream/primary sources, pass local readable primary-source directories when local sources exist
  (never URLs; keep web/external spec refs in the review concern) and the governing request
  (verbatim when one governs the work, or its pinned spec file when long; omit on pure third-party
  reviews) plus hard invariants so reviewers check full work fidelity rather than local diff
  validity alone.
- Verify repository disclosure rules first, pass the exact pinned diff/artifact and Tier-0 receipts
  verbatim, and record the **observed served model** when exposed by the provider.
- When no cross-vendor model route is configured in your environment, follow
  [`outcome-evidence.md` § "Unavailable reviewer"](./outcome-evidence.md#unavailable-reviewer):
  strengthen deterministic verification, optionally use a disclosed fresh-context same-vendor
  review (where not prohibited by the operator), and state the single-vendor residual risk plainly.
