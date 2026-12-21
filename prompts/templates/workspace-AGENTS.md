# Workspace Rules

Facts true for every repository under this workspace root. Global behavior policy lives in
`~/AGENTS.md` and `~/.ai-behavior-policy/policy/`.

## Worktree Placement

- Create linked git worktrees inside the owning repository under `.worktrees/`.
- Do not leave active project worktrees inside global harness state directories (`~/.claude`,
  `~/.codex`, `~/.pi`).
- Preserve existing dirty worktree contents and never revert or stash another session's WIP.

## Archived Directories

- Treat `archived/` and `old/` (if present) as read-only archives — never edit, commit, review, or
  treat archived checkouts as live source unless explicitly named by the operator.

## No Loose Files in Workspace Root

- Do not write scratch files, audit reports, or temporary artifacts directly into the workspace
  root. Put persistent docs inside the owning repository's `docs/` tree and temporary scratch in a
  dedicated scratch directory cleaned up in the same run.

## Production Boundary

- Production services and installed runtimes never execute from, symlink into, or fall back to
  mutable development checkouts here (`~/.ai-behavior-policy/policy/production-boundary.md`).
