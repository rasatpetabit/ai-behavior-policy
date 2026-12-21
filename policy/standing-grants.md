# Standing grants

Records which acts the operator has pre-authorized agents to carry out without asking, how those
grants are verified and cleared, and what standing grants exclude. Repo-specific rows live under
`## Standing grants` in the owning repository's `AGENTS.md`; global grants live here.

> **Starter template:** This repository ships with **no pre-authorized global grants enabled by
> default** (fail closed). Add your own rows below only after explicitly granting them, quoting
> your own exact words, scope, date, and validity.

## Global grants
`[policy:auth.global-grants]`

### Direct-action grants

Carry out directly once verified, surveyed for concurrent work, and any required checks pass
(unless the operator says to hold or wait).

| Act and target | Operator's words | Given | Valid |
|---|---|---|---|
| *(None configured by default — add rows here if you want agents to e.g. merge verified work to local trunk, push non-force branches on owned repos, or retire merged worktrees without asking each time.)* | — | — | — |

### Reviewed, then reported grants

An independent cross-vendor reviewer must clear the exact act first ([Using a row](#using-a-row));
then act and report what was done and where (record rollback steps in the work record rather than
emitting automatic turn-end undo spam).

| Act and target | Operator's words | Given | Valid |
|---|---|---|---|
| *(None configured by default — add rows here for reversible release/config activations with a documented rollback procedure that you want cleared by independent cross-vendor review before execution.)* | — | — | — |

## Using a row
`[policy:auth.using-grants]`

- A row waives only the operator permission question. Verification (`outcome-evidence.md`), any
  required review ([`review.md`](./review.md#review-dispositions)), and concurrent-work checks
  ([`concurrency.md`](./concurrency.md)) still run first.
- Report what was landed under a grant and where in the closing account; store rollback procedures
  in the work record and do not emit automatic undo instructions at turn end unless asked or needed
  to act.
- Operator instructions in the conversation outrank any row ("do not push this", "wait").
- A row covers only its named act and target; never extrapolate to a neighboring act or target.
- **Clearance for reviewed-then-reported rows:** Before acting, obtain independent cross-vendor
  clearance from a non-author of a different model family and vendor by observed serving identity
  (`outcome-evidence.md` § "Review before approval"), reviewing the exact act, target, procedure
  with rollback, and verification. Clearance means one of:
  1. an **`accept`** verdict with zero blockers;
  2. an **advisory-only `revise`** receipt — `blockers[]` is empty (`0` blockers) and `advisories[]`
     is non-empty — once each advisory is triaged on its evidence (recorded in `DECISIONS.md` when
     carrying a consequential risk/trade-off per [`decisions.md`](./decisions.md), otherwise in the
     work record); or
  3. a **`revise` with blockers**, after fixing every reviewer-flagged blocker and returning to the
     same reviewer on a delta-pinned Round 2 (`prev..HEAD`, or updated content-hash snapshot on
     non-git `files:` scopes, stating the re-review scope and resolved `prior_blockers[]`) to
     confirm prior blockers are resolved and the fix introduced no new reachable defect (the author
     never self-clears a reviewer-flagged blocker without re-review; if Round 2 still returns
     `blockers[]`, stop per [`review.md` § "Ratchet stop"](./review.md#ratchet-stop-and-subtraction-before-addition)
     and ask at Gate 1 rather than looping).

  Preserve raw receipts verbatim. A missing review, a `reject` verdict, an `inconclusive` review
  (timeout, unparseable or missing coverage, `accept` with non-empty blockers, or an empty `revise`
  with zero blockers and zero advisories), an uncovered partial-coverage receipt
  (`regions_unreviewed > 0` or uncovered high-risk areas in `gaps[]` without companion slice
  coverage), or any unconfirmed blocker **never clears** the row. Without that clearance the row
  does not apply and the act is asked at Gate 1.

## What standing grants do not cover
`[policy:auth.grant-exclusions]`

These acts require a direct instruction naming the act and target, or a narrow repository
`AGENTS.md` standing-grant row explicitly naming them ([`authority.md`](./authority.md#what-an-instruction-authorizes));
otherwise ask at Gate 1 ([`auq.md`](./auq.md#the-two-gates)). External messages and landing or
installing changes under `policy/` are always shown and asked even when an instruction names them:

- a message, pull request, issue, or artifact sent outside your private workspace or team;
- a write in an external business or financial system (billing, CRM, accounting, production email);
- creating, rotating, or modifying a credential, exposing or transmitting one to a new or external
  destination, and anything that spends money;
- deleting data, backups, or work that is not merged;
- a force-push or any other rewrite of published history;
- a hand edit of a protected harness file ([`working.md`](./working.md#protected-files)): a general
  repository row does not replace per-file approval;
- landing or installing a change under `policy/` or always-loaded global prompts
  ([`policy-authority.md`](./policy-authority.md#changing-policy));
- production activation lacking a documented rollback procedure.

A `delegate` answer (`auq.md` § "Results") authorizes none of these exclusions, nor an act that
reduces operator control (disabling or weakening a guard, hook, permission, or required review, or
changing what a policy rule is for), nor changing something private to public (a repository,
package, or page): each stays blocked until an explicit chosen option grants it.

## Adding a row
`[policy:auth.adding-grants]`

Record a standing instruction as a dated quotation in the owning scope: `<repo>/AGENTS.md` §
`Standing grants` for one repository, or here for global grants (on a working branch per
[`policy-authority.md`](./policy-authority.md#changing-policy) — never by editing a deployed copy
directly). An eligible `delegate` answer to a Gate 1 question authorizes that named act on its
target and records a repo-scoped row (`auq.md` § "Results"), **except** for acts excluded in
[What standing grants do not cover](#what-standing-grants-do-not-cover), which never become standing
grants or execute on `delegate`, and never waiving reviewed-row clearance preconditions.
