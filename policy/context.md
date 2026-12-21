# Context capacity

Answers: how a session's context occupancy is observed, when it permits stopping, when a runtime
tells a non-compacting worker to wrap up, and where thresholds live.

## Read it, never estimate it
`[policy:turn.context-read]`

Read context occupancy and capacity from the harness's reported context observation (or its native
context-reading check); never estimate from transcript length, compaction summary counts, or a
model's advertised window.

When occupancy is unavailable or unknown, context is never a reason to end the turn. In a
checkpoint closing account, state concisely that occupancy met the threshold without dumping raw
telemetry blocks.

## Capacity
`[policy:turn.context-capacity]`

Capacity is the occupancy at which the harness compacts on its own (or the active model window when
automatic compaction is off). Observing capacity at runtime lets model switches, smaller-window
fallbacks, or changed compaction reserves take effect with no policy edit.

When a harness reports its window without a valid compaction trigger (absent or above the window),
the window stands in conservatively as an over-estimate so the threshold is never triggered early.
A harness reporting no capacity leaves only the ceiling below.

## Threshold
`[policy:turn.context-threshold]`

One threshold governs both context-based endings:

    threshold = min(ceiling_tokens, floor(capacity_share * capacity))

- **Ceiling:** absolute occupancy at which a context ending is permitted regardless of capacity
  (and fallback when capacity is unknown).
- **Share:** fraction of capacity at which an ending is permitted whenever its product is smaller
  than the ceiling.

Occupancy `>= threshold` meets it. Both values (and the worker `stop_share` below) live solely in
[`context.toml`](./context.toml); no other file restates them.

## What the threshold permits
`[policy:turn.context-exemptions]`

| Occupancy | Permits |
|---|---|
| At or above threshold | A `checkpoint` ending ([`turn-ending-rules.md`](./turn-ending-rules.md#permitted-endings)), or a `handoff` ending on the ground of context. Other `handoff` grounds do not depend on context. |
| Below threshold or unknown | Nothing: context is no ground for either ending, and a progress report is not an ending. |

Reaching the threshold **permits** stopping; it never compels stopping. Automatic compaction keeps
a session working past it, so continuing authorized work remains valid at any occupancy.

## Workers
`[policy:turn.context-workers]`

Delegated workers typically do not auto-compact: a request exceeding their route limit fails with
nothing returned. Where an orchestrator runtime monitors worker occupancy, act at two shares of
the worker's active context limit:

| Worker occupancy | Runtime action |
|---|---|
| At or above `capacity_share` of limit | Tell the worker once to wrap up its current step, preserve work per brief, start nothing new, and return its result with done and remaining work (tools remain available). |
| At or above `stop_share` of limit | Withdraw the worker's tools and request a successor-handoff report. |

`ceiling_tokens` does not apply to workers (so large-window workers are not cut off early). Workers
with unknown occupancy receive neither signal.

A worker stopped at `stop_share` has **not** produced its deliverable or review verdict: the call
settles as `stopped` (missing result per [`working.md`](./working.md#fail-closed)), returning only
a state report for a successor.
