@~/AGENTS.md

# CLAUDE.md — Claude Code Global Overlay

Claude-Code-only mechanics. Universal behavior policy lives in `~/AGENTS.md` (imported above) and
`~/.ai-behavior-policy/policy/`; never restate it here.

- **Protected Claude files:** `~/.claude/settings.json`, `~/.claude.json`, and `~/.claude/CLAUDE.md`
  require per-file Gate 1 permission with live before/after lines before modifying
  (`~/.ai-behavior-policy/policy/working.md#protected-files`).
- **Repository split:** Every project repository keeps vendor-neutral rules in `AGENTS.md`; its
  sibling `CLAUDE.md` starts with `@AGENTS.md` on line 1 and holds Claude-only notes.

## AskUserQuestion

Contract: `~/.ai-behavior-policy/policy/auq.md` and
`~/.ai-behavior-policy/policy/turn-ending-rules.md`.

- **Decision-complete cards & schema caps:** Emit zero framing preambles or prose option lists
  before calling `AskUserQuestion`. Put complete plain-English context inside `question` + option
  `description`s (exact target, what it does today, why + checked dependencies/trade-offs, and
  concrete effect of each option — never bare 1-line prompts). Respect Claude Code's schema caps
  (`4` questions × `4` options, `12`-char headers per `~/.ai-behavior-policy/policy/auq.toml`);
  split extra gates across consecutive calls and handle >4 options via two-stage narrowing or
  batched multi-select without silently dropping choices.
- **Authored helper rows:** On single-select questions, author `Investigate further` (plus
  `You decide` when a slot remains; omit `You decide` on pure-preference questions — and remember
  `delegate` never authorizes hard-excluded Gate 1 acts per
  `~/.ai-behavior-policy/policy/standing-grants.md`) after real options; on multi-select questions,
  author `None of the above`. Never author `Other`, `Type something.`, `Chat about this`, or `Next`.
- **Declined calls:** Treat declined, cancelled, or empty `AskUserQuestion` responses as `escaped`
  (unresolved) — never fall through to `(Recommended)`.

## Subagents, Reviews, and Tools

- **Subagents (`Agent`):** Keep small certain edits inline; give concurrent writers isolated git
  worktrees. Avoid delegating primary-source reads that you must read personally
  (`~/.ai-behavior-policy/policy/sources.md#critical-documents`).
- **Independent review:** Claude's built-in `Agent` tool runs Anthropic models only and cannot by
  itself provide cross-vendor review (`~/.ai-behavior-policy/policy/outcome-evidence.md#review-before-approval`).
  When cross-vendor review is owed (`~/.ai-behavior-policy/policy/review.md`), use a configured
  cross-vendor review MCP server or secondary CLI reviewer when available (checking DLP first and
  recording observed served model); if only Claude is configured, run a fresh-context non-author
  review where permitted and disclose single-vendor residual risk plainly.
- **Skills & MCP:** Invoke installed skills via `Skill` and check configured documentation MCP
  servers (such as Context7, if configured) before relying on training recall for third-party APIs.
