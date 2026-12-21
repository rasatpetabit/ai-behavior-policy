# Implementation plans

Answers: how multi-step work is sliced, how dependencies and prerequisites are bounded, when a task
is ready for a bounded writer, and what plan review checks of a plan's shape. Applies to multi-step
work **even when working alone** (skip for Class A routine edits under
[Making changes](./changes.md#routine-changes)).

Challenge your first draft privately before finalizing or externalizing review
([self-challenge](./auq.md#the-ladder)): cut any speculative layer, gameable proxy, or hand-waved
operational constraint first. Review calibration and validity live in [`review.md`](./review.md)
and [`outcome-evidence.md`](./outcome-evidence.md); roles and briefs live in
[`dispatch.md`](./dispatch.md).

## Slices
`[policy:plan.slices]`

- Divide work where one deliverable can be tested and accepted independently while its neighbor
  could be rejected. Fold setup, configuration, wiring, and tests into the slice whose deliverable
  needs them instead of carving out slivers with no gate of their own.
- When two slices touch a shared file (and same-wave tasks must be file-disjoint), order the later
  slice behind the earlier one with a single edge while keeping wiring inside the slice that needs
  it; sharing a final report creates no ordering edge.

## Dependencies
`[policy:plan.dependencies]`

- **Smallest delivered interface:** Name the smallest concrete artifact a consumer waits on (an
  interface, fixture, or output) rather than blocking on a whole subsystem or an empty anchor task
  that owns no files; if broader, state what the consumer would break by starting earlier so plan
  review can judge it. A missing interface blocks only its consumers, never unrelated tracks.
- **Prerequisites vs. tasks:** List external deliverables another party owns (a library interface,
  hardware, an external receipt) explicitly as owed prerequisites gating only their consumers —
  never create empty anchor or evidence-only tasks that do no work.

## Task readiness
`[policy:plan.task-readiness]`

- **Ready-writer test:** A task is ready for a settled-scope writer (`builder`) when its brief
  settles every choice the writer cannot make alone (unambiguous interfaces, file scope, expected
  behavior including error paths, concrete checks, and when to stop and report instead of
  guessing). Keep briefs crisp rather than transcripts of code; invariants and context travel
  beside those settled choices.
- **Route by uncertainty, not blast radius:** Consequential work with a settled approach goes to a
  bounded writer (covered by tests and review strength in [`review.md`](./review.md#how-much)),
  while residual uncertainty (open design choice, unexplained failure, hypothesis to test) goes to
  an exploratory `engineer` or back to planning so the seam is resolved once
  ([`dispatch.md`](./dispatch.md#role-envelopes-and-capability-tiers)). When unsettled work also
  risks expensive, hard-to-catch failure, use a `frontier` capability tier. Judge readiness from
  the brief itself, not surface heuristics like file counts or verb scans.
- **Never invent missing inputs:** An interface the task needs that does not exist yet is a
  prerequisite under [Dependencies](#dependencies), listed as owed and gating its consumers — never
  stubbed or invented ([Fail closed](./working.md#fail-closed)).

## Vertical slice first
`[policy:plan.vertical-slice]`

A multi-step build plan must deliver a thin, working end-to-end vertical slice against real inputs
early — proving the core path produces real, verifiable output before expanding into secondary
formats, adapters, or horizontal infrastructure waves. Stacking horizontal layers before any real
end-to-end output exists is a plan-shape defect.

The first slice orders the work; it is not a stopping point. Remaining authorized waves continue
under [`turn-ending-rules.md`](./turn-ending-rules.md#continuation-default).

## Anti-bloat and proportionality
`[policy:plan.anti-bloat]`

Plan review hunts over-engineering, speculative subsystems, and premature task fragmentation — not
only missing edge cases or serial edges.

- Prefer fewer cohesive modules and vertical tasks over splitting simple work into dozens of
  isolated micro-tasks that multiply boilerplate, mocks, and coordination cost.
- Challenge every proposed daemon, custom runtime, synthetic fixture suite, or root host setup
  against [Harness and simple tools before custom platforms](./sources.md#harness-and-simple-tools-before-custom-platforms)
  and [Threat-model proportionality](./outcome-evidence.md#threat-model-proportionality).
- Drive simplicity by cutting unnecessary subsystems and proving a vertical slice early — never by
  imposing hard-coded line-count or file-count quotas.
- Anti-bloat targets architectural excess and unrequested add-ons; it never cuts authorized
  remaining waves, standing-grant landings, or obvious local automation that removes manual
  operator busywork (`[policy:turn.continuation]`).
