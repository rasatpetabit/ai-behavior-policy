# Global Pi Instructions

Pi-specific mechanics only. Universal behavior policy lives in `~/AGENTS.md` (loaded via
`~/.pi/agent/APPEND_SYSTEM.md`) and `~/.ai-behavior-policy/policy/`.

- **Do not create a project-local `.pi/APPEND_SYSTEM.md`:** Pi replaces (does not merge) global
  `~/.pi/agent/APPEND_SYSTEM.md` with a trusted project-level file of the same name. Keep project
  instructions in `<repo>/AGENTS.md`.
- **Protected Pi files:** `~/.pi/agent/settings.json`, `~/.pi/agent/AGENTS.md`, and
  `~/.pi/agent/APPEND_SYSTEM.md` require per-file Gate 1 permission with live before/after lines
  before modifying (`~/.ai-behavior-policy/policy/working.md#protected-files`).

## Tools, Questions, and Turn Endings

- **Native tools:** Use `read` instead of `cat`/`sed`, `edit` for targeted replacements (batching
  disjoint edits to one file), `write` for new files or complete rewrites, and `bash` for shell
  commands and searches (`rg`, `fd`, `git`).
- **Structured questions vs. plain-text fallback:** Stock Pi has no built-in structured picker;
  apply `~/.ai-behavior-policy/policy/auq.md` § "Tool availability and plain-text fallback"
  (finish all unblocked work first, then ask a concise 2–4 line plain-text question holding gated
  acts). If a structured-question extension (such as `ask_user_question`) is installed in your Pi
  session, follow the full decision-complete picker contract with zero preamble before the picker,
  and treat deferred submission receipts or dismissed prompts as unresolved (never falling through
  to `(Recommended)`).
- **Turn endings & follow-ups:** Apply `~/.ai-behavior-policy/policy/turn-ending-rules.md`. Finish
  all authorized agent-doable work in the same turn, check open todos and git/landing state before
  claiming `complete`, and never hand the operator commands you can run yourself.

## Delegation, Reviews, and Skills

- **Delegation & independent review:** Keep small certain work inline. If your Pi setup includes
  subagent, workflow, or MCP review extensions, separate `gather -> assess -> implement -> verify`
  on substantive work (`~/.ai-behavior-policy/policy/dispatch.md`) and prefer a fresh-context
  non-author reviewer from a different model family when independent review is owed
  (`~/.ai-behavior-policy/policy/review.md`). On single-provider or extension-free Pi setups,
  strengthen Tier-0 deterministic verification and disclose single-vendor or unavailable review
  honestly (`~/.ai-behavior-policy/policy/outcome-evidence.md#unavailable-reviewer`).
- **Headless mode caveat:** Do not treat `pi -p` print-mode runs as proof of interactive Pi TUI
  behavior; test underlying files, scripts, and extensions directly.
- **Skills:** Read applicable `SKILL.md` files from `~/.agents/skills/` or `~/.pi/agent/skills/`
  before acting when a task matches a skill's description. Keep large logs and command output
  bounded so parent context stays clean.
