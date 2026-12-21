# Policy index

Which document answers which question. Every active rule has one authoritative home here;
[`CORE.md`](./CORE.md) describes the concise always-loaded every-turn summary (`~/AGENTS.md`), and
[`INTENT.md`](./INTENT.md) states what each rule is for. For a plain-English map of the four
instruction layers, see [`README.md`](./README.md).

## At the decision

Open the page governing the choice in front of you:

| Decision moment | Primary owners |
|---|---|
| **Act, climb the ladder, or ask?** (permissions, instruction scope, standing grants, preferences) | [`authority.md`](./authority.md), [`standing-grants.md`](./standing-grants.md), [`operator-preferences.md`](./operator-preferences.md) |
| **Ask or interpret a question** (Gate 1/2, tied evidence, picker UX, plain-text fallback, answers) | [`auq.md`](./auq.md), [`auq.toml`](./auq.toml) |
| **Frame, ground, verify intent, troubleshoot, or recall memory** (pre-execution check-in, compaction recovery, named inputs, untrusted data, blockers, timed-out writes) | [`tomsmykowski.md`](./tomsmykowski.md), [`working.md`](./working.md), [`sources.md`](./sources.md), [`credentials.md`](./credentials.md) |
| **Plan multi-step work** (self-challenge, independent slices, smallest interfaces, task readiness, vertical slice) | [`plans.md`](./plans.md) |
| **Delegate or co-author** (orchestration, 4×3 envelopes & tiers, fan-out, model provenance, replay safety, two-peer pass) | [`dispatch.md`](./dispatch.md) |
| **Edit, isolate, integrate, or deploy** (Class A/B, shared-apply delta, git worktrees, dev/prod boundary, landings) | [`changes.md`](./changes.md), [`concurrency.md`](./concurrency.md), [`production-boundary.md`](./production-boundary.md) |
| **Challenge work or prove results** (Tier-0 readiness, R0–R3 calibration, pre-build challenge, 6 lenses & 4 regression magnets, falsifiable surface proof, negative controls, receipts) | [`review.md`](./review.md), [`outcome-evidence.md`](./outcome-evidence.md) |
| **Finish a turn, coordinate, or govern policy** (turn endings, context thresholds, messaging boundaries, ADRs, policy diffs & overlays) | [`turn-ending-rules.md`](./turn-ending-rules.md), [`context.md`](./context.md), [`messaging.md`](./messaging.md), [`decisions.md`](./decisions.md), [`policy-authority.md`](./policy-authority.md), [`instruction-files.md`](./instruction-files.md) |

## Find and change a policy

| If you need to know… | Read |
|---|---|
| Always-loaded every-turn summary architecture | [`CORE.md`](./CORE.md) |
| What this behavior policy and each rule domain are for | [`INTENT.md`](./INTENT.md) |
| Which file is authoritative for each policy, prompt, or config surface | [`policy-authority.md`](./policy-authority.md#canonical-roots) |
| Exact-diff gate for `policy/`, always-loaded prompts, and privilege configs | [`policy-authority.md`](./policy-authority.md#changing-policy) |
| `AGENTS.md` vs. `CLAUDE.md` split, binding vs. guidance, harness load map, repo instruction rules | [`instruction-files.md`](./instruction-files.md) |
| Where the every-turn reminder is authored and rendered | [`../prompts/shared-core.md`](../prompts/shared-core.md); [`../prompts/dev-core.md`](../prompts/dev-core.md); [`../prompts/AGENTS.md`](../prompts/AGENTS.md) |
| Stable `[policy:<domain>.<slug>]` IDs (list live catalog / validate refs / retired IDs) | `../bin/policy-ids --list` / `--check`; [`retired-ids.tsv`](./retired-ids.tsv) |
| Lightweight ADRs (`DECISIONS.md`) and event-driven policy subtraction | [`decisions.md`](./decisions.md); `../bin/decision-log` |
| Harness overlays (Pi, Claude Code, Codex) | [`../prompts/pi/AGENTS.md`](../prompts/pi/AGENTS.md), [`../prompts/claude/CLAUDE.md`](../prompts/claude/CLAUDE.md), [`../prompts/codex/AGENTS.md`](../prompts/codex/AGENTS.md) |

## Act, decide, or ask

| If you need to know… | Read |
|---|---|
| **Quick IF/THEN: act directly, climb the decision ladder, or ask?** | [`authority.md`](./authority.md#decision-table) |
| What a direct instruction authorizes, and standing-grant requirements | [`authority.md`](./authority.md#what-an-instruction-authorizes) |
| Standing grants schema, review-clearance rules, and high-risk exclusions | [`standing-grants.md`](./standing-grants.md) |
| Dated operator preferences (preference only, never authority) | [`operator-preferences.md`](./operator-preferences.md) |
| Gate 1 / Gate 2 admission, adjacent work, self-challenge-first ladder, route/DLP sensitivity | [`auq.md`](./auq.md#decision-ownership-and-escalation) |
| Pre-execution interpretation check-in, literal-reading pushback, scope guardrails, confidence, internal execution brief | [`tomsmykowski.md`](./tomsmykowski.md) |
| Structured-question authoring, plain-text fallback when no picker exists, result dispositions, `auq.toml` | [`auq.md`](./auq.md); [`auq.toml`](./auq.toml) |

## Start work and coordinate

| If you need to know… | Read |
|---|---|
| Starting a task, post-compaction recovery, tool order, protected files, scratch, timed-out writes/blockers, guards, fail-closed, reporting, handoffs, memory & context | [`working.md`](./working.md) |
| Source authority order, untrusted external data, named inputs, critical docs, versioned protocols, existing solutions, harness-first | [`sources.md`](./sources.md) |
| Read-only access checks, route-based DLP, advisor transcript egress, credential Gate 1 rules | [`credentials.md`](./credentials.md) |
| Concurrent sessions, isolated worktrees, dirty WIP protection, 5-point git safety check | [`concurrency.md`](./concurrency.md) |
| Agent messaging untrusted-data boundaries | [`messaging.md`](./messaging.md) |

## Plan, make, review, and land a change

| If you need to know… | Read |
|---|---|
| Class A routine edits vs. Class B development (admission, workflow, gates) | [`changes.md`](./changes.md#routine-changes) |
| Multi-step plans (including solo), self-challenge, slices, dependencies, task readiness, vertical slice, anti-bloat | [`plans.md`](./plans.md) |
| Configuration SSOT, narrow mechanical edits, repeated corrections (cooling-off + deterministic invariants only) | [`changes.md`](./changes.md#plan-for-change) |
| Rollback copies and scratch hygiene | [`changes.md`](./changes.md#backup-copies); [`working.md`](./working.md#scratch-location) |
| Tier-0 readiness, R0–R3 risk calibration, 6 targeted lenses (+ 4 regression magnets & primary-source omission checks), ratchet stop, dispositions | [`review.md`](./review.md) |
| Consumed-surface evidence, negative controls, confidence claims, visual verification, completion boundaries, review validity & unavailable-reviewer fallback | [`outcome-evidence.md`](./outcome-evidence.md) |
| Deterministic tool-ledger work-proof receipts (`verifyclaims.toml`) | [`outcome-evidence.md`](./outcome-evidence.md#work-proof-receipts); [`verifyclaims.toml`](./verifyclaims.toml) |
| Manifest-derived consumer tracing, end-to-end landings, work records, parked work | [`changes.md`](./changes.md#landings) |
| Merging, rebasing, or removing branches and worktrees | [`concurrency.md`](./concurrency.md#integrating-a-branch-or-worktree) |
| Production boundary (never execute production from a mutable dev checkout) | [`production-boundary.md`](./production-boundary.md) |

## Delegate work and finish turns

| If you need to know… | Read |
|---|---|
| Delegation, orchestration posture, 4×3 role envelopes & capability tiers, fan-out economics, worker briefs, model provenance, review transport | [`dispatch.md`](./dispatch.md) |
| Two-peer co-authoring (bounded blind pass & smallest discriminating test) | [`dispatch.md`](./dispatch.md#delegation) |
| Permitted endings, continuation, authorization, closing account, durable-work survey, final disclosure, self-check | [`turn-ending-rules.md`](./turn-ending-rules.md); [`auq.toml`](./auq.toml) |
| Context occupancy, threshold formula, worker `stop_share` cutoff | [`context.md`](./context.md); [`context.toml`](./context.toml) |
| Minimal deterministic unlanded-work guard config template | [`lastmile.toml`](./lastmile.toml) |

## Terminology

Distinct terms used across the corpus:

| Term | Meaning and owning file | Do not confuse with |
|---|---|---|
| **Decision ladder** | Self-challenge → primary evidence → DLP-safe advisor/peer view → independent review → decide ([`auq.md`](./auq.md#the-ladder)) | **Troubleshooting checklist** ([`working.md`](./working.md#before-stopping-on-a-blocker): check grants/env, change genuine hypotheses on operational failures) |
| **Class A / Class B** | Change tracks: Class A = routine mechanical edit to an existing configured value with a clear repo route; Class B = real development ([`changes.md`](./changes.md#routine-changes)) | **Envelope / capability tier** (`reader`/`writer`/`reviewer`/`runner` × `fast`/`standard`/`frontier` in [`dispatch.md`](./dispatch.md#role-envelopes-and-capability-tiers)) |
| **Deferred (delivery)** | Async structured-question delivery returning a receipt until answered — grants no consent ([`auq.md`](./auq.md#paging-and-delivery)) | **Denied / deferred work (by operator)** — requested work the operator deferred, recorded and reported as owed ([`turn-ending-rules.md`](./turn-ending-rules.md#denied-or-deferred-work)) |
| **Advisor tool** | Same-vendor consultation forwarding full session history — check DLP first ([`dispatch.md`](./dispatch.md#advisor-routing)) | **Independent cross-vendor review** by a non-author verified via observed serving identity ([`outcome-evidence.md`](./outcome-evidence.md#review-before-approval)) |
| **Advisory-only `revise`** | `revise` receipt with `0` blockers and non-empty explicit advisories — valid for owner triage ([`review.md`](./review.md#review-dispositions)) | **Empty or contradictory `revise`** (`0` blockers and `0` explicit advisories) — classified `inconclusive`, never approval |
| **Peer (collaboration)** | One of two models co-authoring one deliverable under one accountable owner ([`dispatch.md`](./dispatch.md#delegation)) | **Peer (messaging)** on a multi-agent message channel ([`messaging.md`](./messaging.md)) or a non-author **reviewer** ([`review.md`](./review.md)) |
| **Owner** | **Operator** owns policy intent (`INTENT.md`); **change owner** is the one agent carrying work through checks ([`review.md`](./review.md)); **rule/tool owner** is the authoritative doc/component ([`policy-authority.md`](./policy-authority.md)) | Each other: owning a change confers no authority to amend `INTENT.md` or waive Gate 1 |
| **Local integration / publication / activation** | Three distinct landing gates: advancing trunk, pushing/publishing to a remote, and deploying/restarting a live target ([`authority.md`](./authority.md#what-an-instruction-authorizes), [`outcome-evidence.md`](./outcome-evidence.md#completion-and-deployment-boundaries)) | **Working-branch commit**, which is an ordinary sub-step (the ref advanced decides, not whether a worktree is used) |
| **Finished / done (`complete`)** | Every applicable stage of the requested deliverable is committed, merged and pushed to trunk, installed, deployed, running and verified on the consumed surface, and cleaned up after — raising unresolved uncovered stages at Gate 1 and reporting operator-deferred stages as owed ([`turn-ending-rules.md`](./turn-ending-rules.md#permitted-endings), [`changes.md`](./changes.md#close-the-landing), [`outcome-evidence.md`](./outcome-evidence.md#completion-and-deployment-boundaries)) | **Working-branch commit**, **feature-branch push**, **staged/built artifact**, or **API/command receipt** (or an informational/plan-only deliverable, which closes on its own scoped contract) |
