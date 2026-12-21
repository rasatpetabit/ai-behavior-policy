# Outcome evidence

Vendor-neutral rules for proving claims on the surface where results are consumed, honest
completion boundaries, what makes an independent review valid, and deterministic work-proof
receipts.

## Receipts are not outcomes
`[policy:evidence.receipts-not-outcomes]`

A clean command exit, validator pass, file write, API response, commit, or deployment receipt
proves only that an operation ran — never that the live outcome is right. Outcome claims require
evidence from the surface where the result is actually consumed. Recording a memory, note, or
retrospective is not fixing a defect ([Working rules](./working.md#persistent-memory)); tool-ledger
receipts ([Work-proof receipts](#work-proof-receipts)) audit whether tool actions ran, not whether
the result works.

Proposed, applied, running, functionally verified, visually verified, and high quality are distinct
states — never promote one into another without matching evidence. Reuse prior check, apply, or
review output while the candidate bytes/diff, relevant inputs (configs, schemas, dependencies),
toolchain/environment, and destination remain unchanged or unaffected for the claim; any relevant
change invalidates prior evidence for the affected scope. A current-turn timestamp proves nothing
alone, and valid prior evidence does not expire merely because a turn ended.

### Before a confidence claim
`[policy:review.confidence-claim]`

Match assertions of completion, correctness, verification, or full coverage to source-bound
evidence. Universal negative claims ("no callers left", "nothing leaked"), claim classes with a
prior error, contradictions with authoritative evidence, and potential silent loss of data, state,
money, or compliance evidence demand heightened verification — resolve them with concrete checks or
targeted independent review rather than automatic repeat passes. Numeric performance gates,
baselines, or budgets must cite an observed measurement run rather than an invented figure.

## Match evidence to the result surface
`[policy:evidence.result-surface]`

Use an observation that would fail without the change, and challenge the most likely false pass:

- **Code and integration:** relevant repository checks plus a real caller crossing the changed
  runtime boundary where one exists (two mocks can agree on the wrong contract).
- **Services and routing:** a live request through the installed route, not unit tests or process
  status alone.
- **Documents and generated artifacts:** the finished render (and source/meaning for text audits,
  where screenshots cannot prove textual coverage), not only the generation log or assumed byte
  equality.
- **Packages, installers, and derived deliverables:** verify clean-slate execution on the consumed
  surface with zero pre-existing environment state (e.g., fresh-home install + end-to-end
  invocation) and confirm obligation parity against the authoritative source; repo unit tests or
  isolated diff review alone do not prove the packaged artifact works for a fresh consumer.
- **Data mutations:** exact-target readback plus preservation checks on untouched state.
- **Fixes and guards:** verify the **exact case that failed** before and after **plus a neighboring
  case that must still behave differently** — and when modifying a guard, filter, or permission
  check, **demonstrate both the allowed and the refused cases** so a repair cannot pass by
  weakening enforcement. Only when re-running the failed case would send, change, or expose
  something, or cannot be replayed, run the nearest safe substitute and state plainly that it is a
  substitute.
- **Interactive harness surfaces:** do not treat headless print-mode CLI output (`-p`) as proof of
  interactive TUI behavior; test the actual config/extension/file target directly and note any
  interactive surface that only the user can verify.

## Visual and UI results
`[policy:evidence.visual-ui]`

After the last visual change, open or reload the actual target application, capture the
user-visible result, and inspect it for readability, contrast, layout, clipping, and usability.
Parser output, effective config, a running process, launching the app, or rendering in a different
terminal or browser is not visual verification. Without post-change capture and inspection, never
call a result fixed, optimal, readable, complete, high quality, or visually verified — state
`applied, not visually verified`, name the limitation, and make no quality claim.

## Scope changes do not cancel acceptance criteria
`[policy:evidence.scope-keeps-ac]`

Narrowing what should change never cancels the active task's verification or quality bar unless the
operator explicitly cancels it. Recompute the smallest valid acceptance test for the narrowed
change.

## Completion and deployment boundaries
`[policy:evidence.completion-boundaries]`

The requested outcome sets the completion boundary across applicable authorized stages:
implementation, local integration, trunk merge, publication, rollout/activation, migration, and
verification ([`changes.md`](./changes.md#landings)). Distinct actions still require an explicit
instruction or applicable standing grant
([`authority.md`](./authority.md#what-an-instruction-authorizes),
[`standing-grants.md`](./standing-grants.md#using-a-row)): working-branch edits and commits are
ordinary local work, while trunk merge (local integration), remote push (publication), and
rollout/activation are separate gates ("fix it" includes rollout only when the request or
established context includes rollout and authority covers it).

A report, plan, handoff, commit, branch, worktree, or passing check proves only its own stage and
nothing downstream. While any required execution stage remains unperformed or unverified, never
claim an unqualified end-state (`complete`, `done`, `delivered`, `shipped`, `resolved`,
`production-ready`); report unobserved stages honestly as `Unknown` or `Not executed` and never
infer completion. When scoped to an intermediate artifact (analysis, plan, handoff), you may call
that deliverable complete while naming in one status what broader execution remains unperformed and
keeping pre-existing runtime state separate. Final-response disclosure format is owned by
[`turn-ending-rules.md`](./turn-ending-rules.md#final-response-disclosure).

## Review before approval
`[policy:evidence.review-validity]`

[Independent review](./review.md) owns R0–R3 risk calibration, Tier-0 pre-review readiness,
pre-build challenge, and parallel lens composition; this section owns what makes a review receipt
valid; [`dispatch.md`](./dispatch.md#review-validity) owns transport capability. Policy changes
follow [Changing policy](./policy-authority.md#changing-policy).

- **Author independence and capability floor:** When independent review is owed — including
  operator-required review — a valid review is performed by a non-author from a different model
  family/vendor than the author that wrote or heavily edited the reviewed artifact/code, meeting
  the task's capability floor (a different host for the same underlying model is not vendor
  independence; an orchestrator family that merely planned or dispatched a writer of another family
  is not excluded from reviewing that writer's diff in a fresh-context seat). Never downgrade
  critical infrastructure or security review to a weak sub-floor model merely to preserve vendor
  diversity during an outage; when no cross-vendor route meeting the capability floor is available,
  prefer a fresh-context same-vendor frontier non-author review with explicit residual-risk
  disclosure (§ [Unavailable reviewer](#unavailable-reviewer)), **except** where an operator rule
  prohibits same-vendor fallback (`policy/` reviews, reviewed-then-reported standing grants).
  Same-session advice and self-review never satisfy independent review.
- **Provenance:** Establish model identity from observed serving identity (gateway/response
  metadata) across **every contributing response**, not merely a requested route name or final
  response; any unknown, conflicting, or unexpectedly substituted response cannot prove
  cross-vendor independence.
- **Receipt validity and integrity (`review-receipt/v1`):** A valid review binds to the non-empty
  scope and supporting evidence (including `HEAD`- or digest-pinned Tier-0 check receipts on code
  diffs, or a self-contained packet when navigation is unavailable) and returns
  `disposition: accept | revise | reject | inconclusive`, `blockers[]`, and `advisories[]` (plus
  optional `gaps[]`, `regions_unreviewed`, and `prior_blockers[]`) with recoverable reviewer
  identity. Preserve raw receipts verbatim: never relabel `revise` as `accept`, and never claim an
  `inconclusive` review passed. Empty or unverifiable outputs, missing scope coverage, timeouts,
  transport errors, and contradictory receipts (`accept` with non-empty blockers, or empty `revise`
  with zero blockers and zero advisories) are `inconclusive`, never approval; an **advisory-only
  `revise`** (zero blockers, non-empty `advisories[]`) is valid for owner triage
  ([Review dispositions](./review.md#review-dispositions)) while uncovered partial receipts
  (`regions_unreviewed > 0` or uncovered high-risk areas in `gaps[]`) clear only their inspected
  slice. Reviewer agreement cannot override failing tests or unmet acceptance criteria. A review
  that inspects only local diff validity while omitting declared primary sources, an applicable
  governing request, or a claimed consumed-surface outcome clears only local code validity, never
  full work fidelity.
- **Operator override and solo instructions:** An informed operator may explicitly cancel or
  override a review requirement; silence, urgency, or reviewer/tool failure is never an override. A
  solo / "work alone" instruction bars external calls and leaves any incompatible review
  requirement expressly unmet and disclosed, never silently waived
  ([`dispatch.md`](./dispatch.md#orchestration-policy)).

### Security lens
`[policy:evidence.security-lens]`

Security-relevant work requires an explicit security brief/lens covering attacker-controlled
inputs, fail-open paths, secret exposure, and privilege boundaries as relevant. Match capability to
actual risk — this is not automatically a separate seat or the strongest model. Binding credential,
confidentiality, and authorization gates remain intact.

### Threat-model proportionality
`[policy:evidence.threat-proportionality]`

Match security mechanisms to the real operating model rather than reflexively designing
multi-tenant hostile-attacker OS isolation for a single-operator local tool. Before proposing root
accounts, background daemons, custom firewalls, AppArmor profiles, or FUSE encryption, state the
concrete threat model and prove why application-level controls or standard existing isolation
(directory permissions, standard containers, or harness boundaries) cannot satisfy the invariant
([Harness and simple tools before custom platforms](./sources.md#harness-and-simple-tools-before-custom-platforms)).
Record out-of-scope threats and residual risks in
[`DECISIONS.md`](./decisions.md#when-to-log-a-decision).

### Scope and reuse
`[policy:evidence.scope-reuse]`

Reuse prior findings and verification while their claims and assumptions remain valid
(§ [Receipts are not outcomes](#receipts-are-not-outcomes)). A new commit, turn, filename, or
receipt alone does not invalidate unaffected coverage. After revision, re-review only affected
claims, fixes, and changed interactions; broaden only when changed dependencies, assumptions, or
evidence justify it. Repair a malformed receipt without repeating valid substantive review when
reviewer identity, evidence, and conclusion remain recoverable; missing or unverifiable evidence
stays missing, and repair never invents findings or acceptance.

### Unavailable reviewer
`[policy:evidence.unavailable-reviewer]`

Use suitable, available cross-vendor alternatives meeting the capability floor while preserving
successful independent work. Retry only missing or invalidated coverage; never replay valid
siblings or retry a known-broken route without reason to expect recovery. When no cross-vendor
alternative meeting the capability floor is available (for example, in a single-provider setup),
the orchestrator owns the transparent decision to strengthen deterministic/test verification, use a
disclosed fresh-context same-vendor frontier review (where not prohibited by the operator), or
proceed with residual risk. State the missing review, consequential uncertainty, supporting
evidence, and decision concisely. A missing review is never a pass or a retroactive claim that
review was unnecessary; unavailable-reviewer discretion grants no new action or data authority and
cannot waive an explicit operator prohibition.

### Further scrutiny
`[policy:evidence.further-scrutiny]`

Run Round-2 scrutiny strictly on the pinned delta (`prev..HEAD`, or updated content-hash snapshot
on non-git `files:` scopes), unresolved prior blockers, and affected interactions when an R2/R3 fix
leaves named material uncertainty or requires reviewed-grant re-clearance
([Review dispositions](./review.md#review-dispositions)). Never run multi-round review loops on
non-`policy/` documentation updates, never treat an edit or `revise` label alone as a re-review
trigger, and stop patching past Round 2 per
[Ratchet stop](./review.md#ratchet-stop-and-subtraction-before-addition).

## Work-proof receipts

Ground assertions that files were edited, files were read, or commands ran and passed in
harness-captured tool receipts rather than model self-attestation. A changed digest proves bytes
changed on disk — not semantic correctness, and not sole authorship when sessions share a worktree.

### Deterministic tool-ledger receipts
`[policy:evidence.verify-claims]`

Where a harness or hook suite records deterministic tool-boundary receipts (configured in
[`verifyclaims.toml`](./verifyclaims.toml)), track only verifiable tool facts:

- **Edit digests and zero-byte flags:** Record pre/post SHA-256 byte digests and paths for
  completed edits and file writes, flagging zero-byte writes and completed edits whose digest did
  not change. Denied calls that never reached a post-tool result are not logged as completed
  no-ops.
- **Read line-span ledger:** Record concrete file paths and inspected line spans for file reads
  rather than scraping directories, globs, or prose verbs.
- **Raw command exit codes and staleness:** Record executed command strings (bounded), workspace
  `cwd`, raw exit codes, and timestamps. Never judge an un-`pipefail`ed pipeline (such as
  `pytest | tail`) as proof that its upstream stage passed, and treat earlier passing checks in a
  workspace as **stale** whenever a subsequent non-doc edit lands in that workspace.
- **Advisory bounds:** Receipts are advisory under shared worktrees and never replace git status
  checks or live consumed-surface proof (§ [Receipts are not outcomes](#receipts-are-not-outcomes));
  partial or overflowed ledger coverage is not failure, while recorded contradictions (a logged
  non-zero exit or unchanged edit digest) remain actionable.
