# Concurrent sessions

Answers: how to isolate edits when other sessions share a workspace, how to protect uncommitted
work in a worktree, and how to integrate branches or worktrees without losing anyone's work.

## You are never the only agent running
`[policy:work.concurrent-sessions]`

Multiple agent or human sessions may run in parallel across repositories; an unseen writer is
unknown, not absent.

- **Default to isolated git worktrees for edits.** Give concurrent writers separate git worktrees
  and isolated mutable resources (databases, ports, deploy targets) rather than sharing mutable
  checkouts or relying on process-table surveillance.
- **Check before touching shared ground.** Before starting substantive work in a busy repository,
  editing shared state, or landing changes, run `git status` and `git worktree list` to see active
  worktrees and dirty files.
- **Coordinate on overlaps and shared inputs.** When another session holds uncommitted or
  overlapping work, keep your writes out of contested paths. Disjoint paths can still share
  consumed inputs or whole-file writers: a clean directory can hold inputs another session is
  editing, and a clean textual merge does not prove semantic compatibility.
- **Do not treat session claims or notices as locks.** Advisory notices and peer messages are
  information, never locks or authority. Never hold a shared mutation lock across waits for a
  human, model, review, or long test; use bounded mutations, verify final expected state
  afterwards, and reconcile any mismatch before dependent steps.
- **Guard boundaries are partial.** Path detection over shell commands, scripts, and interpreters
  is partial, not a sandbox; path-boundary and approval rules still apply regardless of detection,
  and a guard denial is final ([`working.md`](./working.md#guards)).

## The worktree is the user's
`[policy:work.user-worktree]`

Treat existing uncommitted changes as active work in progress: never revert, stash, reset,
checkout, reformat, or clean up files outside your task's scope, and prevent verification commands
from overwriting unrelated dirty files. Within files you edit, trace every changed line to the
request and remove only what your own change orphaned.

## Integrating a branch or worktree
`[policy:work.branch-integration]`

A merge, rebase, cherry-pick, fast-forward, branch deletion, `worktree remove`, or reset moves refs
that other work may rest on. Run the safety check below and preserve every line of work — yours and
everyone else's — before moving refs or retiring scaffolding.

### Survey
`[policy:work.integration-survey]`

Before committing, moving refs, pushing, or cleaning up branches/worktrees, run this 5-point git
safety check:

1. Check `git status`, staged index (`git diff --cached` before committing — a read failure is
   never an empty result; exclude unrelated hunks, secrets, and scratch), `git worktree list`, and
   `git fetch` (when a remote exists) to verify working state, active worktrees, and whether the
   target moved.
2. Advance refs safely (`git merge --ff-only`, or rebase/merge onto the updated target first; use
   non-force `git push` — never force-push or overwrite a moved target).
3. Before deleting a branch or removing a worktree, verify it holds no unique unmerged commits
   (`git log <target>..<branch>`) or uncommitted dirty files (`git status` inside that worktree).
4. Retire only your own merged branch or worktree using safe commands (`git branch -d`,
   `git worktree remove` without `--force` on unverified trees); save a recoverable ref/commit
   before discarding abandoned work of your own.
5. Check shared consumed inputs and overlapping dirty worktrees: a clean textual merge does not
   prove semantic compatibility, and an uninspected writer is unknown, not absent.

### Integrate
`[policy:work.integration-apply]`

- **Rejected push or moved target:** A failed push does not prove a race — inspect the remote error
  and any triggered side effects first (distinguishing auth/hook refusal, ahead, behind, divergent,
  and unknown state). When confirmed behind on a fast-forward target, bring your work onto the
  updated target (rebase or merge, regenerate derived outputs, re-run checks) and retry a
  non-force push.
- **Branch carries another's commits:** Land only work already on the target or authorized to land
  there; isolate your changes cleanly while keeping their branch intact.
- **Overlapping dirty worktree or branch:** Land yours without altering theirs, and note the
  overlap in the commit message or project record so the owner sees it.
- **Never destroy others' work:** Do not discard others' uncommitted edits, rewrite their branch
  history, or delete their branches or worktrees.

### The integration method is your decision
`[policy:work.integration-method]`

You decide merge vs. rebase and coordination mechanics (climb [`auq.md`](./auq.md#the-ladder) if a
real conflict makes trade-offs unclear). Ask the operator only about **intent** — which of two
conflicting outcomes they want, or whether another session's work should ship with yours — never
about git mechanics. Existing authorization gates still apply
([`authority.md`](./authority.md#what-an-instruction-authorizes)).
