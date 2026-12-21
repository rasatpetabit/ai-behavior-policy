# Always-loaded core summary architecture

Layer 1 always-loaded rules are split into **one universal shared core** plus a **development
pointer layer**, keeping every-turn startup context lean (~20 lines / ~2.6K tokens) while guaranteeing identical
core behavior across Pi, Claude Code, and Codex:

- **Universal shared core (`../prompts/shared-core.md`):** Single authored source of truth for
  cross-harness behavioral invariants — task framing, upfront interpretation check-in,
  post-compaction constraint recovery, untrusted external/tool output, tool order, memory honesty
  (`recording != fixing`), finishing runnable work without offloading commands, consumed-surface
  proof, timed-out write readback, fail-closed posture, zero litter, Two Gates + decision ladder,
  decision-complete structured questions + plain-text fallback, and plain-English reporting.
  Contains zero host-specific paths and declares its covered `[policy:<domain>.<slug>]` IDs in its
  leading `shared-core-covers:` metadata comment so `../bin/lint` and `../bin/policy-ids` verify
  that every referenced ID stays valid.
- **Development pointer layer (`../prompts/dev-core.md`):** Concise software-development,
  reproducer, review-cohort, Class A/B change, worktree, boundary, delegation, and owner pointers
  into `policy/*.md`, with a `<!-- SHARED_CORE_SLOT -->` placeholder.
- **Rendered outputs (`../bin/render-core --write`):**
  - `../prompts/AGENTS.md` (installed to `~/AGENTS.md`, symlinked by `~/.pi/agent/APPEND_SYSTEM.md`,
    and `@`-imported by `~/.claude/CLAUDE.md`).
  - `../prompts/codex/AGENTS.md` (installed to `~/.codex/AGENTS.md` in default embedded mode,
    splicing the exact same `<!-- BEGIN SHARED CORE ... --> ... <!-- END SHARED CORE -->` block
    with a SHA-256 content stamp alongside Codex-only mechanics).

Full authoritative rules live in [`index.md`](./index.md) and [`authority.md`](./authority.md#decision-table)
([`INTENT.md`](./INTENT.md)); if any always-loaded summary line differs, full policy governs.
