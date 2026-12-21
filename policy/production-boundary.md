# Production boundary

Answers: why production never runs from a mutable development tree, what counts as a violation, and
the declared data-subject exception.

## Production never runs from a mutable dev tree
`[policy:sec.production-boundary]`

**Your development checkout is the mutable workspace where coding agents and humans edit source.
Production never executes from, imports from, symlinks into, resolves through, or falls back to a
mutable development checkout.** Only a declared data subject under § "Subject versus root" is
permitted.

The deploy direction is one-way: **install or deploy committed snapshots from the development tree
to the production root; never point a production root, service unit, config, or symlink back at an
active development checkout.**

All of these are violations:

- A **service unit** (systemd, launchd, container, or cron job) whose `ExecStart*`,
  `WorkingDirectory`, `EnvironmentFile`, or undeclared bind mount names a mutable development path.
- A **production install root** that is a symlink to a development checkout or contains symlinks
  (`node_modules`, `dist`, `bin`, etc.) resolving back into one.
- An **agent-harness runtime pointer** (MCP server command, hook entrypoint, installed package)
  silently executing out of an uncommitted development branch when a deployed install root exists.
- A **service config** or fallback loader silently dropping back to a development directory when a
  production path is missing.
- Any "point it at the dev checkout for now" deploy shortcut or workaround to make a deploy-gated
  check pass.

Running production from a mutable development tree executes uncommitted or half-finished edits with
no release boundary, version pin, rollback, or review. A production root is populated only by a
deliberate install of a clean, committed snapshot. If a service lacks an installer, building that
installer is the work to do — if blocked on one, report the block and stop rather than bridging the
gap with a symlink to a dev checkout.

### Subject versus root
`[policy:sec.production-subject-root]`

A maintenance job such as a workspace integrity sweep or coding-agent runner may legitimately
operate *on* a development workspace as data (**subject**), because pointing it at a frozen release
would miss live workspace issues. This exception is gated by directive channel, never by path
string:

- **Never, no exemption:** Executable paths (`ExecStart*`, `WorkingDirectory`, `EnvironmentFile`,
  `RootDirectory`, or writable code mounts) naming a mutable development root. A working directory
  resolves relative program paths, `PYTHONPATH`, and `node_modules` into the dev tree, so a data
  subject never arrives as `cwd`.
- **Only when explicitly declared:** Pass a data subject explicitly via a named CLI flag,
  environment variable, or read-only mount alongside an explicit inline declaration (for example,
  an `[X-ProductionBoundary]` section in a systemd unit or equivalent manifest comment) naming the
  subject path, variable, access mode, and why a snapshot cannot serve — verifying that code itself
  executes strictly from the deployed production root.
