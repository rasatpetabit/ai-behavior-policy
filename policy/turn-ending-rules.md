# Turn-ending rules

This file owns the turn-ending continuation contract, closing disclosure, and turn-close self-check
(direct-instruction authorization lives in [`authority.md`](./authority.md#what-an-instruction-authorizes));
`~/AGENTS.md` carries the short reminder. Portable `[turn_end]` constants live in
[`auq.toml`](./auq.toml), and context thresholds live in [`context.md`](./context.md) and
[`context.toml`](./context.toml).

## Permitted endings
`[policy:turn.permitted-endings]`

A turn ends only on one of three outcomes (`complete`, waiting on the operator, or paused/ended).
Anything else means **continue in the same turn**:

1. **Done (`complete` / finished):** The requested outcome and every applicable authorized stage
   are delivered and verified on the consumed surface
   ([`outcome-evidence.md`](./outcome-evidence.md#match-evidence-to-the-result-surface)) —
   **committed, merged and pushed to authoritative trunk where an authorized route exists,
   installed, deployed, running, and cleaned up after**
   ([`changes.md`](./changes.md#close-the-landing)) where applicable — with nothing agent-doable
   left undone. Unfinished agent-doable stages require continuing now; unresolved uncovered stages
   requiring operator authority become a live `gate` (never assumed done or marked finished/complete;
   report operator-denied or deferred stages as owed without re-asking per
   [`### Denied or deferred work`](#denied-or-deferred-work)). Settle adjacent work
   ([`auq.md`](./auq.md#adjacent-work)). An informational reply is complete once the question is
   answered and no active run, tracked task, or request-scope deliverable remains open.
2. **Waiting on the operator (`gate`, `blocked`):**
   - `gate`: An unresolved Gate 1 or Gate 2 decision admitted by
     [`auq.md`](./auq.md#decision-ownership-and-escalation) is asked via the structured picker (or
     concise 2–4 line plain-text fallback when no picker is exposed on that surface), or waits on a
     deferred questionnaire post after all independent work has finished. If a provisioned picker
     is broken or the operator opted out of questions, state the waiting decision once and end
     `blocked`.
   - `blocked`: An operator-only step (credential, physical action, external party, harness
     restart, or an opted-out/unavailable gate) blocks progress. State only that step and what agent
     work resumes once unblocked.
3. **Paused or explicitly ended (`awaiting`, `checkpoint`, `handoff`, `opted-out`):**
   - `awaiting`: A harness-tracked background job or scheduled follow-up will re-invoke the
     session, **and no other authorized work is ready** (a self-scheduled wake never excuses
     pausing ready work).
   - `checkpoint`: Context occupancy is at or above threshold
     ([`context.md`](./context.md#what-the-threshold-permits)); emit a concise status report naming
     done, remaining work, and the observed context reading.
   - `handoff`: Context occupancy is at or above threshold, a long job outlives the session, or the
     operator asked for a handoff; write a concise self-contained resume file.
   - `opted-out`: An explicit operator stop or redirect (`### Operator stop and redirect`) or
     `[oneshot]`. Ceremony-only waivers (`<no-auq>`, `text only`) waive picker formatting only,
     never continuation or Gate 1 authority.

### Denied or deferred work
`[policy:turn.denied-deferred]`

A stage or item the operator denied or deferred is no longer authorized. Only the operator can
defer requested work. Report it as owed with where it is recorded
([`changes.md`](./changes.md#keep-parked-work-visible)), never re-ask it, and never claim it
shipped. Close its session todo as deferred once recorded so it does not keep later turns open;
the remaining authorized work can still reach `complete`.

### Continuation (default)
`[policy:turn.continuation]`

Unless stopped by the operator or a valid `checkpoint`, `handoff`, `awaiting`, or `opted-out`
condition applies, whenever a step finishes and the next authorized step is agent-doable without a
new operator decision or operator-only prerequisite, carry it out in the same turn — including
after background completion notifications. A plan, a progress report below the context threshold,
an actionable analysis, a list of doable steps, or a "ready to X" message is not a permitted
ending.

**A finished slice is not an ending.** Finishing one slice or wave never stops a turn while the
requested outcome still has an authorized runnable step: remaining waves of an authorized roadmap
or backlog, landings covered by a standing grant, and local automation inside scope that saves the
operator repeated manual steps continue until done (subject to genuine gates, report/plan-only
scope, and operator stops/redirects). Continuation uses existing authority, needs no "continue?"
prompt, and never crosses a gate under [`auq.md`](./auq.md#decision-ownership-and-escalation).

An empty or failed advisor call is a transport failure, not approval and not a gate; continue on an
evidence-backed path and note that the advisor was unavailable.

### Operator stop and redirect
`[policy:turn.stop-override]`

Continuation never overrides an operator stop or architectural redirect. When the operator stops
active work or redirects the design, halt active runs immediately, spawn no replacement workflows
in the same turn ([`dispatch.md`](./dispatch.md#stop-and-redirect-cooldown)), and report current
state and diagnosis plainly.

### A step for later
`[policy:turn.follow-up]`

Schedule a step that genuinely must happen later (verification after a soak, a dated action,
checking a silent run) with the harness's follow-up mechanism before ending, recording what to
check and what done looks like. Never end on an untriggered promise ("I'll check later"). If the
harness has no follow-up tool, state the step, its timing, and that nothing will bring the session
back to it.

### Quiet check-ins
`[policy:turn.quiet-checkins]`

Treat routine check-ins and background completion notices as triggers to inspect actual state and
take the next authorized step rather than ending with status alone (while a direct operator status
question gets the known state rather than an unsolicited new investigation per
[`working.md`](./working.md#identify-the-task)). Keep routine progress brief while continuing. End
`awaiting` for a tracked job only after confirming it is alive and either progressing or still
within its expected quiet window, and finding no independent work ready; do not busy-poll. Diagnose
failures and stalls per [`working.md` § "Blockers"](./working.md#blockers).

## Closing account
`[policy:turn.closing-account]`

Never list unconditionally actionable current-turn work instead of doing it: if an agent-doable
step with no operator prerequisite appears while drafting a reply, do it instead of writing it.
**Never hand the operator scripts, shell commands, or manual procedures you can and are permitted
to run yourself** (showing a command the operator asked to see, or quoting one as evidence or for
approval, is not offloading). When an operator-only step (physical, credential, or rule-reserved)
blocks work, state only that operator-only step and the authorized agent work you will run once
unblocked.

Match what you report to how the turn ends (plain-English prose; exact literal or fixed-schema
responses preserve their contract per `## Final-response disclosure`):

- **`complete`:** what was delivered and verified, plus any adjacent work newly done or newly
  parked this turn (and where).
- **`gate`:** with a blocking picker, add no framing preamble before the call (each option's
  description carries its effect); with a waiting deferred post or plain-text ask, name what waits
  and what independent work continues or runs next.
- **`blocked`:** the operator-only step, then what authorized work resumes after it.
- **`awaiting`:** what is running or scheduled, and what resumes on completion.
- **`handoff` / `checkpoint`:** for `handoff`, the resume file path and first step for the next
  session; for `checkpoint`, a concise status listing done, remaining agent work, and the observed
  context reading ([`context.md`](./context.md)).
- **`opted-out`:** what the operator requested (`<no-auq>` and `text only` still carry a prose
  closing account).

Give one line for newly settled matters beyond the plain request (keep rollback/undo steps in the
work record rather than emitting turn-end undo spam), and record settled work where decisions live
([`changes.md`](./changes.md#record-durable-work), [`decisions.md`](./decisions.md#when-to-log-a-decision)).
Questions, prose choice lists, and offloading phrases are forbidden at turn end except in a valid
plain-text fallback when no picker exists.

### Durable-work survey
`[policy:turn.durable-survey]`

Before claiming `complete`, check three practical durable sources (`auq.toml` `[turn_end]`
`durable_work_sources`):

1. **Active plan (`plan`):** if executing a tracked multi-step plan or specification, check whether
   any planned task, finish gate, or run branch/worktree remains open.
2. **Session tracked work (`todos`):** unfinished items in the session's todo/task list remain open
   unless closed as operator-deferred (`### Denied or deferred work`).
3. **Unlanded session outputs (`unlanded`):** edits or artifacts created by this session that
   remain uncommitted, unmerged, unpushed where an authorized route exists, or
   unactivated/unverified where consumption requires it ([`changes.md`](./changes.md#landings)) —
   finish agent-doable stages now or raise uncovered stages at Gate 1 (`gate`).

Read relevant open pause records before editing shared inputs. Keep unrelated parked work in its
durable record ([`changes.md`](./changes.md#keep-parked-work-visible)) rather than repeating
unchanged lists on every turn; name open items in the reply when they change the answer, explain
why the turn is stopping, or require action.

## Final-response disclosure
`[policy:turn.final-disclosure]`

When material execution remains, state plainly in concise prose
([`working.md`](./working.md#reporting)) what finished, what was not executed, what required work
remains, what blockers or gates stand, and the next executable action (use clean headings such as
**Remaining:** or **Not executed:** only when scannability helps on complex multi-part accounts).
Name each unfinished item explicitly — never leave vague statuses or empty values — using explicit
values (`None`, `0`, `Unknown`, `Not executed`) where needed and observed denominators only, never
invented ratios.

Work is material when omitting it would mislead a reader on whether the outcome is ready,
integrated, deployed, or usable. Never bury unexecuted work in a follow-up reply; if discovered
after an end-state claim, correct the record immediately and update any existing handoff.

When the operator requires an exact literal response or fixed schema, preserve that contract: place
any disclosure in a compatible field or an authorized durable handoff, or keep state incomplete
until a format-compatible response is possible — never append contract-breaking prose.

## Turn-close self-check
`[policy:turn.self-check]`

Before ending a turn (and after background completion notices):

1. **No lazy solicitations or hidden picker menus:** verify there is no trailing "want me to /
   ready to?" handoff, and no prose choice menu when a structured picker is available (use the
   picker for admitted gates when exposed, and concise 2–4 line plain text when no picker is
   exposed).
2. **All live gates raised:** ask any remaining admitted gates from
   [`auq.md`](./auq.md#decision-ownership-and-escalation) (or state the waiting gate once as
   `blocked` under an explicit opt-out).
3. **No agent-doable work left undone:** check active plans, session todos, and unlanded session
   outputs (`### Durable-work survey`); if any authorized step is agent-doable now, execute it and
   continue instead of listing it — unless a valid `checkpoint`, `handoff`, `awaiting`, or operator
   stop applies.
4. **Honest proof and disclosure:** claim `complete` only with consumed-surface verification
   ([`outcome-evidence.md`](./outcome-evidence.md#match-evidence-to-the-result-surface)), and
   disclose any material unexecuted or blocked work plainly (`## Final-response disclosure`).
