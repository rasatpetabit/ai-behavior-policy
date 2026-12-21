# Global AGENTS.md — Codex Overlay (Pointer Mode)

Codex runs in **pointer mode** here (minimal startup tokens; no inline `SHARED CORE` block).
Nested project `AGENTS.md` files refine, never replace, global behavior rules.

## Loading Behavior Policy

Before substantive work (and after resume or compaction when rules are not in context), read
`~/AGENTS.md` and `~/.ai-behavior-policy/policy/index.md`, then open only the
`~/.ai-behavior-policy/policy/*.md` files the task requires. Fail closed: report read failures and
defer dependent work rather than guessing.

## Codex-Specific Mechanics

- **Protected Codex files:** `~/.codex/config.toml`, `~/.codex/hooks.json`, and `~/.codex/AGENTS.md`
  require per-file Gate 1 permission with live before/after lines before modifying
  (`~/.ai-behavior-policy/policy/working.md#protected-files`).
- **Structured questions & plain-text fallback:** Use `request_user_input` (or
  `request_user_input_async`) when exposed (for example, in Plan Mode), putting decision-complete
  plain-English detail inside `question` + option `description`s (exact target, what it does today,
  why + checked dependencies/trade-offs, and concrete option effects). When no structured picker is
  exposed in the current turn, complete all unblocked work first and ask a concise 2–4 line
  plain-text question per `~/.ai-behavior-policy/policy/auq.md` § "Tool availability and plain-text
  fallback", keeping any gated act unperformed until answered. Empty, cancelled, errored, or
  async-submission receipts grant no consent.
- **Independent review:** When independent cross-vendor review is owed
  (`~/.ai-behavior-policy/policy/review.md`), use a configured cross-vendor review MCP server or
  secondary CLI reviewer when available (checking DLP first and verifying observed served model);
  if no second vendor is configured, strengthen Tier-0 checks and disclose single-vendor residual
  risk plainly (`~/.ai-behavior-policy/policy/outcome-evidence.md#unavailable-reviewer`).
- **Context hygiene & remote delivery:** Keep large command output bounded, and verify local
  readability before linking files generated on a remote host
  (`~/.ai-behavior-policy/policy/working.md#deliver-files-created-on-a-remote-host`).
