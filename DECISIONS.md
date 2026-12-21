# Decisions

Lightweight Architecture Decision Record (ADR) log for consequential trade-offs, policy changes,
carried risks, and overrides. Format and rules: [`policy/decisions.md`](./policy/decisions.md).

## 2026-12-20 — Default Codex installation to embedded SHARED CORE with pointer-mode opt-in (`dec:codex-embedded-core-default`)
- **Context:** Stock Codex automatically loads `~/.codex/AGENTS.md` at startup without Claude Code's `@~/AGENTS.md` import syntax; `[policy:meta.host-load-map]` and `[policy:meta.instruction-ownership]` require universal behavioral invariants to reach agents reliably without bloating context.
- **Decision:** Default `install.sh` to `--codex-mode embedded` (embedding the fenced `SHARED CORE` block directly inside `~/.codex/AGENTS.md` via `bin/render-core`) while offering `--codex-mode pointer` for users who prefer minimal startup tokens and on-demand reads of `~/AGENTS.md`.
- **Risk & ref:** Embedded mode adds ~1.7K tokens to Codex startup context (~2.3K tokens embedded vs ~560 tokens pointer, measured via `bin/lint --stats`); revisit if Codex adds native `@path` file imports (`prompts/codex/AGENTS.md`, `install.sh`).
