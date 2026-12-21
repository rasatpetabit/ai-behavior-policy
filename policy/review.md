# Independent review

When independent review is owed, how pre-build challenge and parallel lenses run, and how findings
resolve under one accountable owner. Receipt validity, provenance, and outage fallback live in
[Outcome evidence](./outcome-evidence.md#review-before-approval); transport lives in
[Dispatch](./dispatch.md#review-validity).

## What review is for
`[policy:review.purpose]`

Review catches whether the finished work is actually right — verifying fidelity to the operator's
request, primary sources, and consumed surfaces alongside regressions, blind spots,
over-engineering, unworkable plans, and silent loss (security, data, state, money, compliance)
while fixes are cheap — never ceremony, vote-counting, or local diff validity in isolation.
Reviewers supply falsifiable predictions, never vetoes. One owner carries work through checks,
subtracts before adding layers, and decides dispositions.

- **Tier-0 readiness first:** Before any LLM code review, run deterministic checks (build,
  typecheck, unit tests, lint, plus an unmocked real-caller seam check when components/tracks meet
  per [`outcome-evidence.md`](./outcome-evidence.md#match-evidence-to-the-result-surface)) and
  attach `HEAD`- or digest-pinned check receipts. Never burn review tokens on defects a compiler,
  test, or caller scan catches deterministically.
- **Evidence-packet contract:** Every review packet supplies:
  1. **Pinned target + matching `cwd`** (run Git diff reviewers with `cwd` at the reviewed `HEAD` —
     never comparison base, with dirty trees rejected or explicitly declared — or pin content
     hashes/snapshots on non-git `files:` scopes);
  2. **External standard & primary sources** (state the goal, hard invariants, explicit non-goals,
     and — whenever work ports, packages, migrates, rewrites, deletes, consolidates policy, or
     derives from upstream/primary sources — the governing operator request verbatim when one
     governs the work, or its pinned spec file when long, omitting it when purely reviewing
     third-party code, plus any local readable primary-source directories when local sources exist
     — never URLs; keep web/external spec references in the review concern — so reviewers verify
     obligation-by-obligation against primary sources rather than judging the diff in isolation);
  3. **Tier-0 receipts + untested blind spots** (attach `HEAD`- or digest-pinned receipts, forward
     any writer-disclosed uncertainties, and name the primary untested seam or consumed surface CI
     did not prove — e.g., fresh-user install, live service/UI path, rendered output — so scrutiny
     goes straight to what CI could not prove); and
  4. **Round-2 disposition map & scope fence** (supply `prev..HEAD` or the updated content-hash
     snapshot, the owner's disposition of every Round-1 finding — `fixed`, `rebutted`, `carried`,
     or `false_positive` — and require `prior_blockers[]` classification
     `resolved | still_open | rebutted`, fencing Round 2 strictly to whether prior blockers are
     resolved and whether the fix introduced a new reachable defect, never re-auditing untouched
     Round-1 code).

## How much
`[policy:review.sizing]`

Start from the **R0–R3 risk profiles**. Evidence may shift a task one tier (note a one-line reason
when de-escalating R2/R3 on decisive deterministic proof); `policy/` changes are always R3:

| Profile | Scope & triggers | Pre-build gate | Post-build Round 1 | Re-review |
|---|---|---|---|---|
| **R0 — Skip** | Class A config edits ([`changes.md`](./changes.md#routine-changes)); typos/comments; non-`policy/` prose without command/behavior claims; isolated fixes (`<~30` LOC, zero interface risk) pinned by tests | None | `0` seats — owner reads diff + green Tier-0 checks | None |
| **R1 — Light** | Localized 1-module Class B edit following an established pattern, easily reversible, no schema/security/cross-consumer impact; technical doc command checks | None | `1` cross-vendor seat (*Correctness + Regressions*), or `0` when an end-to-end test proves a low-uncertainty edit | `0` by default (regression test proves narrow fixes) |
| **R2 — Standard** | Multi-file feature/refactor, real-regression bugfix, deletions/renames, cross-module/track wiring, or `>~150` LOC | 1–2 lens challenge ([Views before building](#views-before-building)) if shape is unsettled or adds a module/abstraction | `2–3` parallel lenses across `2` distinct non-author model families | Delta-only Round 2 (`prev..HEAD`) only for complex or deterministically unprovable blocker fixes |
| **R3 — High-consequence** | Core architecture, security/auth/credentials, DB/state migrations, production rollouts, silent-loss surfaces, or **any `policy/` change** ([Changing policy](./policy-authority.md#changing-policy)) | **Required** 2-lens challenge (*Boundaries/Failures* + *Simplicity*) before coding | `3–4` parallel lenses across `2–3` strong/frontier non-author families (`policy/`: cross-vendor frontier only) | Delta-only Round 2 on fixed blockers + interactions; hard stop after Round 2 ([Ratchet stop](#ratchet-stop-and-subtraction-before-addition)) |

- **Non-`policy/` doc cap:** Capped at R0/R1 (`1` pass max, zero multi-round `revise` loops); only
  factual, command, config, or broken-link falsehoods are blockers — never wording preferences.
- **Priority-weighted lenses, cross-vendor overlap & author independence:** Launch chosen Round-1
  lenses together in **one parallel cohort** on the same pinned target + Tier-0 receipts, pairing
  distinct lenses with distinct non-author families where available. **Lenses are
  priority-weighted, not exclusive blinders:** each seat prioritizes its lens question while still
  reporting any clear reachable defect it encounters (double-seat one lens only for R3 catastrophic
  or high-consequence correctness/security invariants where cross-vendor overlap on the primary
  failure surface outweighs a disjoint silo). Exclude the family that **authored or heavily edited
  the reviewed artifact/code** (by observed serving identity) — not an orchestrator family that
  merely planned or dispatched another family's writer, which stays eligible in a fresh-context
  seat.
- **Oversized diffs & partial coverage:** For diffs spilling past single-pass inspection
  (`>~1,500–2,000` non-generated LOC or multi-subsystem rewrites), review per cohesive
  slice/subsystem before integration plus a thin integration-seam pass across boundaries (excluding
  generated/lock/fixture noise once Tier-0 verifies freshness); clearing slice receipts (`0` open
  blockers, non-`inconclusive`) plus that integration-seam receipt clear the whole change once they
  collectively cover the full scope. **Partial coverage never equals full clearance:** an uncovered
  partial receipt (`regions_unreviewed > 0` or uncovered high-risk areas named in `gaps[]` without
  companion slice coverage) clears only its inspected scope — uncovered high-risk areas require
  targeted coverage or an explicit residual-risk log, and **never** satisfy `policy/` or
  reviewed-then-reported standing-grant clearance.

## Targeted review lenses
`[policy:review.lenses]`

Ask **what did we forget to change** and **what could fail or bloat what we changed**. Activate
only the `2–4` lenses matching the risk surface, capped at **`<= 5` consequential predictions per
lens** (no summary essays; zero findings is valid):

1. **Correctness & Edge Cases** *(core on R1–R3 code)*: Real inputs, state transitions, error
   paths, races, or silent `catch {}` fallbacks that return wrong results, crash, or break
   invariants.
2. **Regressions, Callers & Completeness** *(interfaces, deletions/renames, shared libs, hooks,
   configs, ports/packaging/migrations/rewrites)*: Hunt the **4 regression magnets** — *(a)
   deletions & renames* stranding callers, aliases, regexes, hooks, or cross-repo consumers; *(b)
   mocked-away seams* hiding changed boundaries; *(c) silent narrowing/widening or loosened checks*
   in parsers, guards, hooks, or fallbacks; *(d) live-state / upgrade skew* across pre-reload
   processes, existing DB rows, dirty trees, or rollback. Whenever work ports, packages, migrates,
   rewrites, deletes, consolidates policy, or derives from upstream/primary sources, audit
   obligation-by-obligation completeness and governing-request fidelity against **primary sources**
   (reading declared local primary-source directories or pinned spec references, never relying on
   intermediate summaries), catch silent obligation drops or weakened invariants, check key/row
   multiplicity both ways, and bound negative claims by search scope.
3. **Verification & Test Honesty** *(bugfixes, multi-track seams, R2/R3 code; fold into Lens 1 on
   R1)*: Whether checks exercise the failed case and real runtime seam rather than dual mocks,
   weakened or deleted test assertions, or skipped paths.
4. **Simplicity & Anti-Bloat** *(features, refactors, `>~150` LOC, new modules/configs/daemons)*:
   Subtract over-engineered, speculative, duplicated, or unneeded layers **introduced by this
   diff** (reusing existing harness/CLI tools per
   [`sources.md`](./sources.md#harness-and-simple-tools-before-custom-platforms)); **never fold
   opportunistic refactors of pre-existing working code into the landing diff** (defer worthy
   cleanups to a separate tested follow-up, or require explicit equivalence verification including
   typechecking).
5. **Security & Trust Boundaries** *(auth, credentials, permissions, untrusted input,
   shell/fs/network boundaries, protected files)*: Exploitable untrusted inputs, fail-open paths,
   secret leaks, or privilege gaps under the real threat model
   ([Security lens](./outcome-evidence.md#security-lens),
   [Threat-model proportionality](./outcome-evidence.md#threat-model-proportionality)).
6. **Operations, State & Rollback** *(DB/schemas, locks/concurrency, services/deploys, migrations,
   multi-host rollouts)*: Mid-rollout, concurrency, stale-process, restart, or rollback failures
   causing silent state/data/money/compliance loss.

- **Behavioral `policy/`, prompt, and skill diffs:** Audit (a) semantic drift against prior
  obligations, (b) cross-doc and runtime parity, and (c) adversarial scenario walkthroughs testing
  whether a standard-tier reader misinterprets tricky edge cases.
- **Non-git operational, data, and financial runs (`files:` scopes, batches, migrations,
  cleanups):** Verify conservation/reconciliation checks (totals/counts before vs. after),
  idempotency/resumability on partial failure, and dry-run-vs-live parity, pinning content
  hashes/snapshots across rounds so delta discipline holds.

## Views before building
`[policy:review.pre-build-views]`

When triggered by R3 or unsettled R2 scope above (distinct from co-authorship under
[`dispatch.md`](./dispatch.md#delegation)), give 1–2 read-only fresh-context seats a self-contained
brief (desired outcome, facts, and hard constraints — never a preferred draft) under a bounded
exploration/turn budget so pre-build challenges stay fast rather than turning into open-ended
repository expeditions. Ask: *can we delete, narrow, or reuse existing tools instead of adding
machinery*, *what existing contract or failure mode breaks this*, and *what is the cheapest
vertical slice or consumed-surface check that falsifies the riskiest assumption and proves the
finished outcome is right*. Synthesize once, choose the simplest design meeting hard constraints,
and write acceptance checks before coding.

## Dropping an option
`[policy:review.dropping-option]`

State the concrete evidence ruling out a material option and trace any whole-design objection
through an actual dependency. Cite primary sources (current behavior alone creates no requirement),
separate *"cannot work under constraint X"* from *"not worth pursuing on current evidence,"* and
revisit if new evidence changes the premise.

## Predictions, not vetoes
`[policy:review.evidence-not-veto]`

Every finding names failing behavior, trigger/assumption, consequence, `path:line`, and supporting
evidence or a cheap discriminator:

- **One owner; findings are not build orders:** One owner deduplicates across lenses and converts
  evidence into work. Hypotheses run their discriminator when cost-justified (unresolved
  consequential risks to security, data, state, money, or compliance cannot be dismissed merely
  because reproduction is hard). Even a `blocker` label never orders bolting on new daemons,
  tables, or wrapper layers when simplifying, deleting, or bounding scope resolves the risk.
- **Verification order & inter-lens tension:** Triage findings by (1) verifying cited `path:line`
  on actual `HEAD` first, (2) converting plausible bug hypotheses into a failing deterministic test
  before patching when cost-justified and safe to replay (or a disclosed safe substitute per
  [`outcome-evidence.md`](./outcome-evidence.md#match-evidence-to-the-result-surface)) so catches
  stay permanent, and (3) resolving inter-lens clashes (e.g., Security requesting isolation vs.
  Simplicity flagging bloat) once under
  [Threat-model proportionality](./outcome-evidence.md#threat-model-proportionality) and
  [Dropping an option](#dropping-an-option) rather than bolting on compromises.

### Ratchet stop and subtraction before addition
`[policy:review.ratchet-stop]`

Once a target completes **two substantive rounds** (Round 1 discovery + delta-only Round 2) — or
whenever rounds add defensive layers instead of converging — **stop patching to appease
reviewers**:

- Fix demonstrated defects; close speculative or disproportionate items with a reasoned disposition
  (`reject`, `defer`, or `carried` / `carried-risk`, logged in
  [`DECISIONS.md`](./decisions.md#when-to-log-a-decision) when consequential). If repair rounds
  expose interacting bugs in newly added machinery, **remove or simplify that layer** rather than
  running Round 3.
- Unmet reviewed-then-reported standing-grant clearance routes to Gate 1
  ([`standing-grants.md`](./standing-grants.md#using-a-row)), never an infinite loop.

### Review dispositions
`[policy:review.dispositions]`

Canonical `review-receipt/v1` schema, `inconclusive` rules, and raw receipt preservation live in
[`outcome-evidence.md`](./outcome-evidence.md#review-before-approval):

- **Blocker vs. advisory (uncalibrated across model families):** Verdicts and blocker/advisory
  buckets vary sharply across model families; triage every item by concrete claim, trigger, and
  consequence. `blockers[]` holds demonstrated/reachable defects, violated hard requirements,
  internal contradictions, mocked-away seam gaps on changed contracts (Lens 3), or concrete
  structural over-engineering introduced by the diff (Lens 4). Style, naming, wording, and
  unrequested scope expansions lacking evidence are `advisories[]` (`adopt`, `defer`, or `reject`).
  **On `accept` or advisory-only `revise`, still scan `advisories[]` for concrete
  trigger-and-failure predictions and promote real defects to fixes rather than treating
  `advisories[]` as style-only.**
- **Triage & delta re-review:** `accept` (`0` blockers) and **advisory-only `revise`** (`0`
  blockers, non-empty `advisories[]`, triaged on evidence) need no re-review unless a promoted
  advisory fix alters a reviewed-grant act/procedure or leaves material R2/R3 uncertainty. `revise`
  with blockers directs fixing those blockers without reopening settled claims; run delta-only
  Round 2 ([Further scrutiny](./outcome-evidence.md#further-scrutiny)) only when an R2/R3 fix
  leaves material uncertainty or requires reviewed-grant re-clearance, closing any Round-2 `revise`
  that neither shows a prior blocker still open nor demonstrates a new reachable failure. `reject`
  recommends rethinking the approach; known material defects are fixed regardless of round count.
- **Close the loop:** Record settled blocker outcomes (`fixed`, `rebutted`, `carried`,
  `false_positive`) in the work record, and promote recurring post-landing escape classes into
  deterministic Tier-0 checks or regression tests.
