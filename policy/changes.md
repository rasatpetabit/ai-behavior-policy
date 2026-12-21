# Making changes

Answers: when a change uses the routine fast path (Class A) versus full development (Class B), how
operational values stay in configuration, how mechanical edits avoid hardcoded snapshots, where
rollback copies belong, how landings verify consumers and close end to end, how work records and
parked work survive, and when repeated corrections earn a mechanical check.

## Quick reference: Class A vs. Class B

| Dimension | Class A (Routine mechanical edit) | Class B (Real development) |
|---|---|---|
| **Admission** | Existing configured value identified by operator (or deterministically located) + operator-named or operator-sourced replacement + easy to undo + bounded effects + clear check/apply/verify route (in owning `AGENTS.md` or clear repo evidence) | Anything else (new field/schema/behavior, agent-selected replacement, unclear route or effects) |
| **Workflow** | Edit directly → run checks → read full diff & output → verify authority → apply → verify where consumed. No branch, worktree, plan, delegation, review, or confirming question solely for Class A (except [Changing policy](./policy-authority.md#changing-policy) and [Protected files](./working.md#protected-files)) | Follow repo isolation (branch/worktree), proportionate checks and evidence-led review (`review.md`), and trunk integration route |
| **Authority** | Check direct instruction or standing grants before apply, push, or deploy | Local integration, publication, and activation each require direct instruction or standing grant |
| **Consumers** | Owning route inputs, concurrent writers, and affected consumers | Full affected consumer chain across manifests, generators, configs, installed artifacts, and deploy targets |

## Routine changes
`[policy:change.routine]`

Proportionality separates low-risk routine configuration updates from development work without
trapping clear operational changes in heavy ceremony.

### Duties for both classes
`[policy:change.shared-duties]`

**A clean patch is not a clean apply.** Before running any apply, install, or generator operation
on shared state, compare **everything the operation will actually consume** (including generated,
untracked, and earlier unapplied files on disk, not just `HEAD`'s diff) against the last applied
state, or run from an isolated verified revision. Coordinate concurrent writers
([`concurrency.md`](./concurrency.md)); if isolation or effects cannot be established, stop, name
the gap, and do not activate unknown inputs. (Skip isolation and concurrency steps when no shared
inputs or concurrent writers exist.)

Neither Class A nor Class B grants apply, integration, publication, or activation authority. Before
acting, verify that a direct instruction or current standing grant
([`authority.md`](./authority.md#decision-table), [`standing-grants.md`](./standing-grants.md))
covers that action and its effects; ask for missing authority at Gate 1
([`auq.md`](./auq.md#the-two-gates)).

### Class A
`[policy:change.class-a]`

An edit qualifies as Class A when all four conditions hold:

1. **Existing configured value:** It changes an existing configured setting or value (a few lines
   or all matching references) identified by the operator or deterministically located from the
   request — never a new field, schema change, new behavior, or out-of-scope change.
2. **Operator-supplied or derived replacement:** The operator names the replacement or the source
   from which it is derived (record that source and derivation so it can be re-checked; an
   agent-chosen replacement without an operator-named source is Class B design work).
3. **Easy to undo and bounded:** Effects are predictable and cleanly reversible.
4. **Clear check/apply/verify route:** Declared in the owning repository's `AGENTS.md` *or* clearly
   established from authoritative repository evidence (`Makefile`, `package.json`, deploy scripts,
   service units, or repo docs). When the route, unsafe operations, or verification path is unclear
   from repo evidence, treat the edit as Class B rather than guessing.

**Workflow:** Locate the authoritative value and actual apply inputs, replace exactly, run checks,
and read the full diff and check output once. Verify action authority above, then apply and verify
the new value where it is consumed ([`outcome-evidence.md`](./outcome-evidence.md)). Any refusal is
the next thing to fix. If verifying where consumed requires an ungranted production deploy, verify
up to that boundary and leave the deploy owed until approved.

Classification follows these criteria, not actor preference. Qualifying Class A edits get no
feature branch, worktree, brainstorming, plan, delegation, independent review, or confirming
question merely because an agent performs them.

**Two gates Class A never waives:**
- **Behavior policy and privilege configs ([Policy authority](./policy-authority.md#changing-policy)):**
  Landing or installing any change under `policy/` or always-loaded global prompts still requires a
  working branch and exact-diff operator approval.
- **Protected harness files ([Protected files](./working.md#protected-files)):** Protected
  settings, global instruction installs, and global overlays require per-file Gate 1 permission
  with live before/after lines and why (unless directly instructed to edit that exact file), plus
  post-edit exact diff readback.

### Class B
`[policy:change.class-b]`

Real development (Class B) covers everything else and follows the repository's branch/worktree
isolation, proportionate checks and evidence-led review ([`review.md`](./review.md)), and trunk
integration route, while keeping the shared input-purity and action-authority duties above.

## Plan for change
`[policy:change.plan-for-change]`

Requirements come from the operator, binding policy, or your own chosen method. You may revise or
drop your own defective method (while still satisfying operator instructions and policy); never
silently drop or demote an explicit operator requirement.

Do not encode the immediate request's concrete examples as architecture or add branches
special-casing only those examples. Treat operational choices expected to change (model/provider
names, endpoints, thresholds, limits, timeouts, retries, ports, feature flags, routing priorities)
as configuration:

- Read from the existing authoritative config or policy source, or add the smallest coherent config
  boundary if none exists.
- Define each tunable once and derive or generate its consumers rather than duplicating literals or
  maintaining parallel lists by hand.
- Keep genuine system invariants in code; do not make stable invariants needlessly configurable.
- Before finishing, inspect changed code for copied names and numbers; replace improper literals
  with configuration references or document why they are stable invariants. When practical, test
  with a different configured value to prove generalization.

If the existing structure forces case-specific workarounds, fix the missing config boundary rather
than hiding it behind special cases; settle architectural doubts via
[The ladder](./auq.md#the-ladder), never by asking the operator a method question.

## Mechanical edits
`[policy:change.mechanical-edits]`

For targeted edits, make the narrowest source-preserving deterministic edit solving the request —
no speculative features, premature abstractions, or drive-by cleanup. Use parser-aware tools for
structured data and repeatable transforms for repeated changes; preserve unrelated control flow,
error handling, comments, formatting, and integration points; remove only what the change itself
orphans; inspect the final diff for unrelated churn.

**A measured value is a snapshot, not a constant.** If you can name the command, endpoint, file, or
registry that told you a value, the code reads that source and the value never appears in code —
not as a literal, not as a label, not as a fallback default (model/provider names, endpoints,
versions, hosts, ports, thresholds).

A comment saying `# measured on <date>` beside a literal is the failure, not the mitigation: the
author had the source and wrote down its answer instead of reading it. Names reporting what
something *is* (serving model, host) must come from the runtime at use time so reports cannot
outlive the mapping.

Only a genuine invariant — a value that cannot change without the code changing with it — may stay
literal, and its comment states *why* it is invariant rather than when it was observed.

## Backup copies
`[policy:change.backup-copies]`

Put rollback where it belongs: git for a clean tracked file without uncommitted edits; the owning
service's deploy/rollback procedure for an install; and for anything else (including a tracked file
carrying uncommitted changes) a single-file copy in a dedicated scratch directory (deleted in the
same run once verified; see [Scratch location](./working.md#scratch-location)).

Never stash or reset another session's changes to obtain a clean rollback. Never leave `*.bak`,
`*.bak-<ts>`, `*.orig`, `*.pre-<change>`, `*~`, or `.backup` files or directories beside originals
in repositories, home directories, or `/etc` — sidecars go stale, expose secrets, or masquerade as
live config.

Tools that snapshot before mutating keep snapshots in a separate tool-owned state or release
directory (or a private temp directory deleted in that run) — never beside the original, even
temporarily — and prune retained snapshots in the same run (bounded keep-N, normally 3, keeping the
newest without failing an otherwise good run, and reporting any incomplete prune).

## Landings
`[policy:change.landings]`

Finish authorized changes through integration, publication, consumer propagation, deployment,
verification, and cleanup.

### Land end to end
`[policy:change.land-end-to-end]`

Class A follows its owning route; Class B follows the repository's integration route.

Local integration (a commit advancing trunk or a merge to trunk), publication (push or release),
and activation (deploy, install, or service reload/restart) are **distinct gates**. Determine which
stages apply from the repository's actual structure and deployment footprint (remote vs.
local-only, installed services or consumers), check direct instructions and
[Standing grants](./standing-grants.md) for each applicable gate, and raise uncovered gates via
[The two gates](./auq.md#the-two-gates). Protected files follow
[Protected files](./working.md#protected-files); artifact-only scopes follow
[`outcome-evidence.md`](./outcome-evidence.md).

### Trace the consumers
`[policy:change.trace-consumers]`

Derive affected consumers from the repository's actual manifests, configs, generators, publishers,
deployment inventories (`package.json`, service units, CI workflows, runbooks), and targeted
reference searches (`git grep` / `rg`). Include transitive generated outputs, client/harness
configurations, installed artifacts, and deployment targets across affected repositories. Name any
consumer surface you cannot inspect rather than asserting coverage.

### Verify coverage
`[policy:change.verify-coverage]`

Reconcile the landing's target set against those discovered consumers and deployment targets before
calling it landed: account for each affected consumer as updated, confirmed unaffected, or
explicitly named as an unverified or blocked gap. Passing checks on a subset establishes only those
targets' status.

### Close the landing
`[policy:change.close-landing]`

Before claiming done or landed, reconcile these conditions against current state:

- **Remote trunk:** Where the repository uses a remote, commit, integrate, and push intended source
  and tracked generated changes to its authoritative remote trunk, verifying checks pass against
  the integrated result (tracking provenance across rebases or squash merges). A pushed feature
  branch or open PR is not trunk integration (and a required PR route stays owed until merged or
  explicitly deferred by the operator or an applicable grant). For local-only repositories, verify
  the authoritative local trunk directly.
- **Consumers:** Complete required regeneration, publication, reconfiguration, installation, or
  re-pinning for every affected consumer, plus required reloads or restarts.
- **Deployment:** Deploy and verify effective configuration on every target the repository's
  deployment footprint or operator request names, following migration order, rollback procedures,
  and [`production-boundary.md`](./production-boundary.md).
- **Local checkouts:** Fast-forward retained local trunk checkouts of affected repositories
  (including the primary checkout when pushed from another clone or worktree) to refreshed trunk
  where safe under [`concurrency.md`](./concurrency.md); account for any dirty or blocked checkout
  rather than discarding concurrent work.
- **Verification:** Confirm installed artifacts and effective configuration match committed or
  generated sources, and verify changed behavior where each consumer uses it
  ([`outcome-evidence.md`](./outcome-evidence.md)). Fix what failing pre-commit hooks report —
  never `git commit --no-verify`. Ground performance gates, baselines, or numeric thresholds in
  observed measurement runs (citing provenance for that run).
- **Cleanup:** Remove task-created temporary clones, retired worktrees, merged branches, scratch
  files, and temporary logs after preserving recoverable work; release task-owned locks/holders and
  restore temporary service/timer state. Confirm actual filesystem, ref, and runtime state without
  disturbing concurrent work or required rollback material.

### Reuse the evidence
`[policy:change.reuse-evidence]`

Reuse fresh check, apply, and verify output when it proves the delivered revision and target
([`outcome-evidence.md`](./outcome-evidence.md)). Use the existing task record for gaps,
exceptions, and parked work rather than creating a separate manual status matrix.

### Record durable work
`[policy:change.work-record]`

Never write `WORKLOG.md` or `DECISIONS.md` in a production checkout or unverified worktree; put
entries on the development branch that lands the work. Preserve historical entries, and treat
recorded approvals as advisory unless marked executed.

### Keep parked work visible
`[policy:change.parked-work]`

Preserve deliberate parked work under a durable named ref or artifact (location, owner if known,
reason, and resume condition) in the project's canonical task record, issue tracker, or
`WORKLOG.md` — never only in chat transcripts or unindexed rotated logs. Keep an open-item pointer
in the active index/log across session/worktree cleanup until resolved. Where an issue tracker and
project board are used together, the issue is the canonical work record (the board is a status/ordering
view, never a second copy); treat workflow status transitions carefully because states such as
`Done` may automatically trigger external mutations (like closing an underlying issue).

Read open pause records before touching shared consumed inputs. Settle undecided adjacent work
([Adjacent work](./auq.md#adjacent-work)) and report what was parked and where.

Report work the operator already denied or deferred as owed, never re-ask it
([`turn-ending-rules.md`](./turn-ending-rules.md)); required landing steps left unfinished stay
outstanding while authorized agent-doable work continues.

## Repeated corrections
`[policy:change.repeated-corrections]`

When the operator repeatedly makes the same correction despite written rules, fix the immediate
task first ([Cooling-off rule](./policy-authority.md#changing-policy)) and diagnose whether
unclear/bloated prose, missing tool UX, or broken isolation caused the slip before proposing a
guard.

Propose a mechanical hook or lint **only** for formal deterministic invariants (paths, mounts, git
refs, token scopes, numeric bounds, schema validation) or narrow, ultra-high-precision checks
(secret leaks, concrete tool-ledger facts such as non-zero exits or no-op edits) — **never**
regex-NLP heuristics over English prose/intent or arbitrary shell/Python/Node semantics.

Validate that the check catches the violation, avoids blocking legitimate work (using rare explicit
escape hatches where 1% edge cases exist), and covers applicable harnesses. Bring it to the
operator for approval (preferences never waive approval — see
[`operator-preferences.md`](./operator-preferences.md)); run record-only first and enable blocking
only once approved.
