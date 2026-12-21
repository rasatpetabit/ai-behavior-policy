# Instruction boundary policy

## Ownership
`[policy:meta.instruction-ownership]`

The `AGENTS.md` / `CLAUDE.md` split in § "Scope of AGENTS.md and CLAUDE.md" applies to every
harness regardless of which files that harness loads. A repo-level `CLAUDE.md` shim's line-1
`@AGENTS.md` (or `@./AGENTS.md`) import is load-bearing, not stylistic: a prose mention silently
drops everything vendor-neutral on Claude Code.

File owners across the four layers:

- **`~/AGENTS.md` (rendered from `prompts/shared-core.md` + `prompts/dev-core.md` via `bin/render-core`):**
  Always-loaded every-turn summary of universal invariants (fenced `SHARED CORE`) plus development
  pointers into `policy/`. If any reminder line disagrees with `policy/`, follow the full policy
  text and report the drift.
- **Global harness overlays (`prompts/{pi,claude,codex}/` → `~/.pi/agent/AGENTS.md`, `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`):**
  Harness-only tool names, UI caps, and command mechanics.
- **Workspace `AGENTS.md` (optional Layer 4):** Concise workspace facts (worktree placement,
  archive roots, loose-file hygiene) and dev/production boundary pointer.
- **Repository `AGENTS.md`:** Repo-local purpose, layout, commands, domain constraints, standing
  grants, and local safety facts.
- **`policy/*.md`:** Canonical cross-repo behavior policy (see [Policy authority](./policy-authority.md)
  for canonical roots and mutation gates; delegation starts at [`dispatch.md`](./dispatch.md)).

Never put generic build commands, routing matrices, AUQ essays, secret rules, or project guidance
in `CLAUDE.md`, and never duplicate universal bodies across harness overlays.

## Scope of AGENTS.md and CLAUDE.md
`[policy:meta.agents-claude-split]`

**Across global, workspace, and repository files, `AGENTS.md` is canonical and `CLAUDE.md` holds
Claude-Code-specific mechanics only.**

- **`AGENTS.md` holds everything vendor-neutral:** repository conventions, workflow, invariants,
  and anything needed by Pi, Codex, or other agents (which read `AGENTS.md` directly and never load
  `CLAUDE.md`).
- **`CLAUDE.md` holds Claude-only mechanics:** Claude tool names, hooks, slash commands,
  plugin/skill wiring, and a line-1 `@AGENTS.md` import whenever a sibling `AGENTS.md` exists.
- **Single-owner test:** If a rule still applies outside Claude Code, put it in `AGENTS.md` (or
  `policy/`). Never keep duplicate copies in both files. Mentioning another harness by name only as
  a pointer or contrast is fine; duplicating rules or burying cross-harness behavior inside
  `CLAUDE.md` is not.
- **Fix violations in place:** Move misplaced prose to its single owner ([`index.md`](./index.md)
  lists rule homes), delete the duplicate, and leave a pointer only if needed.

## Repo instruction policy
`[policy:meta.repo-instruction-policy]`

Repo-local `AGENTS.md` files may point to the centralized policy directory for delegation and model
routing rather than maintaining local copies. They must not copy model matrices, forbidden-model
lists, fallback chains, or reviewer-routing recipes that go stale as models change.

## Binding rules and guidance
`[policy:meta.binding-vs-guidance]`

- **Binding invariants:** Unmarked imperatives in `policy/*.md` on authority, safety, security,
  privacy, and hard boundaries bind unconditionally unless an explicit exception applies (reinforce
  critical rules with `must`, `never`, or **Hard invariant:**).
- **Default guidance:** Weighable operational or workflow defaults start with `Guidance:` and yield
  to binding invariants and observed task context.
- **Explanations:** Rationale or system behavior notes carry no independent normative force.

## A rule carries the principle, not the incident
`[policy:meta.principle-not-incident]`

State the rule and the test for applying it, never the dated incident, session ID, or postmortem
war story that prompted it; history lives in commits, worklogs, and `DECISIONS.md`. Apply the
pruning test: if a reader who was not there acts identically without a date, number, or narrative,
delete it.

## Documentation is componentized
`[policy:meta.componentized-docs]`

Split substantial documentation by reader task behind an index naming what each component answers,
keeping each rule in one authoritative owner that others link to. Keep compact cohesive documents
as one file instead of over-fragmenting, and keep deep operational runbooks out of always-loaded
context so they load on demand.

## Harness load map
`[policy:meta.host-load-map]`

- **`~/AGENTS.md` (rendered from `prompts/shared-core.md` + `prompts/dev-core.md`):** Always-loaded
  every-turn reminder (`SHARED CORE` + development pointers).
- **Pi:** `~/.pi/agent/APPEND_SYSTEM.md` (or `$PI_CODING_AGENT_DIR/APPEND_SYSTEM.md`) symlinks to
  `~/AGENTS.md` so Pi appends the always-loaded summary to its system prompt. **Do not create a
  project-local `.pi/APPEND_SYSTEM.md`**, because Pi replaces (does not combine) the global
  `APPEND_SYSTEM.md` with a trusted project copy. `~/.pi/agent/AGENTS.md` carries Pi-only
  mechanics, and project `AGENTS.md` files load per working directory.
- **Claude Code:** `~/.claude/CLAUDE.md` (or `$CLAUDE_CONFIG_DIR/CLAUDE.md`) imports `@~/AGENTS.md`
  on line 1 and carries Claude-only mechanics. Project `<repo>/CLAUDE.md` imports `@AGENTS.md` on
  line 1.
- **Codex:** `~/.codex/AGENTS.md` (or `$CODEX_HOME/AGENTS.md`) loads globally at startup. In
  default **embedded mode**, it embeds the single-source fenced `SHARED CORE` block directly
  alongside Codex-only mechanics so universal rules reach Codex on turn 1 without an extra read. In
  optional **pointer mode**, it stays minimal and directs Codex to read `~/AGENTS.md` and
  `policy/index.md` on demand before substantive work. Nested project `AGENTS.md` files refine,
  never replace, global rules.

Run `./install.sh --check` to verify that every installed harness file and symlink resolves cleanly
to existing policy files on disk.
