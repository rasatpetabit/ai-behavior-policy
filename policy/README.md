# Behavior policy — human guide

This directory (`policy/`) is the single source of truth for cross-repository, cross-harness
agent behavior rules. This page maps how instructions reach an agent and the fastest reading
order; [`index.md`](./index.md) owns decision routing, Q&A lookup, and terminology, and the
owning file governs if any summary differs.

## How instructions reach an agent

```text
  Layer 1 — Always-loaded summary     ~/AGENTS.md (rendered from prompts/shared-core.md + dev-core.md)
       │                              Codex ~/.codex/AGENTS.md embeds SHARED CORE by default (or pointer mode)
       ▼
  Layer 2 — Harness overlays          ~/.pi/agent/APPEND_SYSTEM.md -> ~/AGENTS.md, ~/.pi/agent/AGENTS.md
       │                              ~/.claude/CLAUDE.md (@~/AGENTS.md + Claude mechanics)
       │                              ~/.codex/AGENTS.md (Codex mechanics)
       ▼
  Layer 3 — Canonical behavior policy <POLICY_DIR>/policy/*.md + *.toml   ◄── YOU ARE HERE
       │                              (default install location: ~/.ai-behavior-policy/policy/)
       ▼
  Layer 4 — Workspace & repo files    <workspace>/AGENTS.md
                                      <repo>/AGENTS.md + thin <repo>/CLAUDE.md (@AGENTS.md)
```

- **Layer 1 — Always-loaded summary (`~/AGENTS.md`).** Rendered at `../prompts/AGENTS.md` from one
  authored universal core (`../prompts/shared-core.md`) plus the software-development pointer layer
  (`../prompts/dev-core.md`) via `../bin/render-core --write` (architecture note: [`CORE.md`](./CORE.md)).
  Pi loads `~/AGENTS.md` via `~/.pi/agent/APPEND_SYSTEM.md`; Claude Code imports it via
  `@~/AGENTS.md` in `~/.claude/CLAUDE.md`; Codex loads `~/.codex/AGENTS.md`, which embeds the exact
  same `SHARED CORE` block by default (or points to `~/AGENTS.md` on demand in pointer mode).
- **Layer 2 — Harness overlays (`../prompts/{pi,claude,codex}/` → live `$HOME`).** Harness-only
  tool names, UI caps, and command mechanics — never copies of universal behavior policy.
- **Layer 3 — Canonical behavior policy (`policy/`).** Authoritative behavioral rules and portable
  `.toml` tunables (`auq.toml`, `context.toml`, `lastmile.toml`, `verifyclaims.toml`, and
  `retired-ids.tsv`). Loaded on demand at the moment a decision occurs.
- **Layer 4 — Workspace & repo files (`<workspace>/AGENTS.md`, `<repo>/AGENTS.md`, `<repo>/CLAUDE.md`).**
  Workspace placement and repository-local commands, constraints, and safety facts only — never
  copies of global behavior policy or model matrices. `AGENTS.md` is canonical; `CLAUDE.md` is a
  line-1 `@AGENTS.md` shim plus Claude-only mechanics ([`instruction-files.md`](./instruction-files.md#scope-of-agentsmd-and-claudemd)).

## Recommended reading path

To understand the entire behavior system quickly, read these core files in order (then use
[`index.md`](./index.md) for decision routing and specific lookups):

1. [`INTENT.md`](./INTENT.md) — Purpose, top invariant, non-goals, posture, and rule-domain intents.
2. [`CORE.md`](./CORE.md) — Architecture of the concise always-loaded every-turn summary.
3. [`authority.md`](./authority.md) — IF/THEN decision matrix (act, climb the ladder, or ask) and what a direct instruction authorizes.
4. [`working.md`](./working.md) & [`tomsmykowski.md`](./tomsmykowski.md) — Task framing, upfront interpretation check-in and prompt translation, post-compaction constraint recovery, tool order, protected files, scratch hygiene, blockers (including timed-out write safety), fail-closed posture, and plain-English reporting.
5. [`turn-ending-rules.md`](./turn-ending-rules.md) — Permitted turn endings, continuation default, durable-work survey, and closing disclosure.
6. [`changes.md`](./changes.md) — Class A routine edits vs. Class B development, whole-input shared-apply checks, config SSOT, backup hygiene, end-to-end landings, and repeated-correction discipline.
7. [`review.md`](./review.md) & [`outcome-evidence.md`](./outcome-evidence.md) — Tier-0 readiness, R0–R3 risk profiles, targeted review lenses, ratchet stop, and consumed-surface proof.
