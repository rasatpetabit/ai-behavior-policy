# Pre-execution verification and prompt translation (Tom Smykowski)

Answers: when to intercept a direct operator request before substantive work to verify intent and
push back on literal-reading risks, how to reframe with genuine alternatives or scope cuts and an
honest confidence basis, how to guard against scope creep, and how to translate confirmed intent
into an internal LLM-friendly execution brief ("taking the order from the customer to the
engineer"). Why: [`INTENT.md`](./INTENT.md#rule-intents).

## When it applies
`[policy:work.tomsmykowski-scope]`

Applies to **every new substantive direct operator request**: features, bugfixes requiring
diagnosis or design, Class B development, refactors, architecture, `policy/` or global instruction
changes, and multi-step investigations or audits — whether at session start or on a mid-session
shift to a new substantive objective.

After a fast bounded read-only grounding pass — and before mutating files, running state-changing
or outward commands, dispatching workers, or executing a multi-step investigation or audit —
**pause once with a Gate 2 check-in** ([`auq.md`](./auq.md#the-two-gates)) to verify your
human-to-LLM interpretation, even when the request looks clear on first reading (confident LLM
misreadings of shorthand human prompts look "clear" from the inside).

**Bypasses (act or answer directly without a pre-execution pause):**

- **Class A routine mechanical or config edits and obvious localized one-line fixes**
  ([`changes.md`](./changes.md#routine-changes)) where target and edit are literal and bounded;
- **Single-turn factual lookups, status checks, and informational questions**
  ([`working.md`](./working.md#identify-the-task));
- **Follow-up turns, answers, and continuations within an already-confirmed objective** — once an
  objective's interpretation is confirmed or corrected, never re-intercept the reply, in-scope
  refinements, remaining authorized slices or waves
  ([`turn-ending-rules.md`](./turn-ending-rules.md#continuation-default)), post-audit remediation
  selections, or Gate 1 landing/deployment approvals for that objective;
- **Explicit pre-written specs, plans, handoffs, and slash utilities** (executing a named plan,
  spec, or handoff whose written artifact already defines scope, or invoking an explicit utility
  command — unless read-only grounding exposes a broken premise or contradiction in that artifact);
- **Non-interactive, delegated, and synthetic turns** — subagents, workflow workers, headless
  sessions, automated peer messages, and scheduled wakes;
- **Explicit ceremony opt-outs (`<no-auq>`, `[oneshot]`, `text only`)** — skip the pause
  ([`auq.md`](./auq.md#when-not-to-ask)): if safe after read-only grounding, state a concise 1–2
  line reframed goal and out-of-scope boundary at the top of chat and execute directly (honoring
  `[oneshot]` vs. `<no-auq>` / `text only` continuation rules); if a broken premise, conflicting
  explicit requirement, or live Gate 1 block prevents safe execution, state it in one declarative
  sentence without asking and end `blocked`.

## Ground before reframing
`[policy:work.tomsmykowski-ground]`

Run a fast, bounded **read-only** grounding pass before authoring the check-in: inspect the active
repository, relevant entry files, `git status` / worktrees, repository `INTENT.md`, and relevant
project memory just enough to frame the options accurately. Derive the requested outcome, active
repository/file surfaces, scope boundaries, and consumed-surface completion proof from observed
state rather than guessing from prompt wording alone.

Perform **zero** file writes, branch mutations, outward calls, worker dispatches, or full
multi-step investigation/audit sweeps before the interpretation check-in resolves.

## Reframe, push back, and verify interpretation
`[policy:work.tomsmykowski-reframe]`

Send one self-contained Gate 2 check-in ([`auq.md`](./auq.md#questionnaire-model)) via the
structured picker when exposed (with zero framing preambles or prose option lists before the
picker), or a concise 2–4 line plain-text check-in when no picker is exposed:

- **Reframe in plain English.** Open in 2–3 plain sentences stating the outcome you think the
  operator wants, what grounded state showed, and the 1–2 load-bearing scope boundaries or
  assumptions governing the work (what is in and what is explicitly out).

- **Beware of scope creep.** Keep the lead interpretation tight to the stated problem. Put adjacent
  nice-to-haves, speculative plumbing, and unrequested refactors explicitly out of scope as stated
  assumptions — never bundle them in and never turn unsolicited adjacent work into add-on menus
  ([`auq.md`](./auq.md#adjacent-work)). Keep required completion work in scope: broken tests,
  invalidated documentation, affected consumers, landings, and task scaffolding
  ([`auq.md`](./auq.md#the-two-gates); [`changes.md`](./changes.md#landings)). Scope creep is never
  the authorized remaining work or its landing (`[policy:turn.continuation]`).

- **Don't be afraid to push back.** When grounding contradicts a premise or shows that taking the
  request literally introduces hidden workflow friction, fights an invariant, adds unnecessary
  machinery (hooks, daemons, or extra layers when prose or existing tools suffice:
  `[policy:source.harness-first]`, `[policy:plan.anti-bloat]`), or solves the wrong layer, state
  what you found and why. Split pushback along the goal/method line:
  - Pushback altering an **explicit operator goal or requirement** goes onto the card as concrete
    pushback and an explicit option; never silently relax an explicit requirement.
  - Pushback on an **unspecified technical method** stays your decision
    ([`auq.md`](./auq.md#the-ladder)); decide it and state it plainly as an assumption in the
    reframe rather than asking a method question.

- **Genuine alternatives or scope cuts, never strawmen.** Place your lead reframed interpretation
  first (`(Recommended)`), accompanied by every genuinely plausible competing interpretation or
  literal-reading pushback option (`>= 2` alternatives when real competing meanings exist). When
  the goal itself has only one realistic meaning, never invent padded strawman misreadings — pair
  the lead end-to-end interpretation with genuine grounded scope or risk cuts (such as a narrower
  minimal slice avoiding a specific complexity or risk found during grounding, or a read-only
  diagnosis/design pass before changing code), never a single-option `"Yes, proceed"` prompt.

- **Show honest confidence.** State plainly how confident you are that the lead reframing matches
  what the operator wants:
  - State the concrete observable certainty basis in one clause (what grounded evidence settles the
    lead reading and what remains open); never invent an uncalibrated percentage.
  - If your harness exposes a calibrated decision-judge tool (optional extension), you may score the
    grounded candidate readings alongside an unlisted-reading check and report that calibrated
    result concisely.

**Delivery and waiting across harnesses:**

- **Structured picker exposed (blocking or deferred):** Submit the check-in with zero preamble. If
  your harness uses deferred/async delivery returning a submission receipt, that receipt is **not**
  confirmation — name only the waiting prompt ID and that execution waits on confirmation, and end
  the turn at `gate` holding mutations, worker dispatches, and multi-step audit execution until the
  operator's answer arrives.
- **No structured picker exposed (e.g., stock Pi without a picker extension, or Codex outside Plan
  Mode):** Finish bounded read-only grounding, then ask a concise 2–4 line plain-text check-in
  naming the reframed goal, confidence/pushback basis, and concrete reading or scope options,
  holding execution until answered ([`auq.md`](./auq.md#tool-availability-and-plain-text-fallback)).
- **Resolution:** Only `chosen` or `delegate` resolves the check-in ([`auq.md`](./auq.md#results);
  on `delegate`, climb the ladder on any open ambiguity, state the chosen framing, and execute
  within held authority; on `investigate`, gather the missing read-only evidence and return with an
  updated interpretation ask rather than self-confirming execution). `escaped`, skipped, blank,
  cancelled, or errored returns remain unresolved — never fall through to `(Recommended)`.

## Translate into an internal execution brief
`[policy:work.tomsmykowski-translate]`

Once the operator confirms or redirects the interpretation (or immediately under an explicit
ceremony opt-out when safe, or on `delegate`), expand the confirmed intent into a sharp,
LLM-friendly internal execution brief for yourself and any delegated workers
([`dispatch.md`](./dispatch.md#brief-for-the-worker-that-will-read-it)). Convert shorthand asks
into verifiable engineering targets and specify:

- concrete outcome, acceptance checks, and consumed-surface proof of `done`;
- exact repository and file scope;
- explicit non-goals (anti-scope-creep boundaries);
- hard invariants, recovered constraints, and adopted pushback decisions.

Keep the full expanded LLM brief out of chat replies unless the operator asks to see it (carry it
in worker briefs, plan/design artifacts, or the work record), and carry out the confirmed scope
end-to-end under [`turn-ending-rules.md`](./turn-ending-rules.md).

## Authority boundary and posture
`[policy:work.tomsmykowski-boundary]`

Confirming a reframed interpretation settles **outcome and scope** only; it grants **no** Gate 1
action authority. Uncovered trunk merges or pushes, production deployments, protected-file edits,
`policy/` and global instruction diffs, credentials, spend, business-system writes, and external
messages keep their own Gate 1 rules ([`authority.md`](./authority.md), [`auq.md`](./auq.md),
[`standing-grants.md`](./standing-grants.md)).

Deliver this discipline through always-loaded prompts and standard question tooling — do not bolt
on brittle regex-NLP prose classifiers or blocking hooks
([`changes.md`](./changes.md#repeated-corrections)).
