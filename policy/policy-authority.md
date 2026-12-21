# Policy authority

Author global reminders, harness overlays, and behavior rules in their canonical repository
sources — never by editing live `$HOME` copies ahead of review and approval.

## Canonical roots
`[policy:meta.canonical-roots]`

| Concern | Canonical authority | Mutation and delivery rule |
|---|---|---|
| Behavior policy & privilege-boundary configs | `policy/` (all `policy/*.md`, `policy/*.toml`, and `policy/retired-ids.tsv`) | Edit on a working branch or worktree; land and install only per § "Changing policy". |
| Always-loaded summary & universal shared core | `../prompts/shared-core.md` (universal core) + `../prompts/dev-core.md` (dev pointers) → rendered [`../prompts/AGENTS.md`](../prompts/AGENTS.md) and embedded [`../prompts/codex/AGENTS.md`](../prompts/codex/AGENTS.md) | Author universal rules in `shared-core.md` and dev pointers in `dev-core.md`, render via `../bin/render-core --write`, obtain exact-diff operator approval, and deliver via `../install.sh`. |
| Global harness overlays | `../prompts/pi/AGENTS.md`, `../prompts/claude/CLAUDE.md`, `../prompts/codex/AGENTS.md` (and `AGENTS.pointer.md`) | Author in `prompts/`, obtain exact-diff operator approval, and install to `$HOME` via `../install.sh`. Live settings and overlays remain protected files ([`working.md`](./working.md#protected-files)). |
| Workspace & repository instructions | `<workspace>/AGENTS.md`, `<repo>/AGENTS.md`, and thin `<repo>/CLAUDE.md` (`@AGENTS.md`) | Owned by each repository; keep free of global policy duplicates or model matrices ([`instruction-files.md`](./instruction-files.md)). |
| Operational runbooks & machine config | Repository `docs/`, `config/`, and CLI `--help` | Standard development, test, and landing flow outside the behavioral policy gate (destructive-action guards and protected-file lists stay operator-gated). |

One owner per meaning: follow [Instruction files](./instruction-files.md#scope-of-agentsmd-and-claudemd)
for the `AGENTS.md` / `CLAUDE.md` split. Route edits by **why a fact changes** (axis of volatility):

- Cross-repo operator decision or behavioral boundary → the owning file in `policy/` (with triggers at decision points, never duplicate copies).
- How a repository builds, tests, or delivers → its `<repo>/AGENTS.md` (durable purpose in `INTENT.md`, operator-amended only).
- Specialized or repeatable procedure → an owning skill, runbook, or CLI `--help`.
- Client instruction loading or tool/hook syntax → its harness overlay (`prompts/{pi,claude,codex}/`).
- Model routes, endpoints, limits, labels, or registries → authored configuration — keep model lists, snapshots, incident history, examples, and audits out of binding `policy/*.md`.

Nothing may be reintroduced as an authority by pointing at a removed path.

## Changing policy
`[policy:meta.policy-change]`

- **Exact-diff gate:** Changes to any file under `policy/`, always-loaded global instructions
  (`prompts/shared-core.md`, `prompts/dev-core.md`, `prompts/AGENTS.md`, harness overlays), or
  privilege-boundary/guard configs land on trunk or live `$HOME` **only** after the operator
  approves that exact `git diff` in session.
- **No autonomous policy merges:** Unsolicited or autonomous policy merges and live installs are
  forbidden. No standing grant (`delegate`, landing grant, Class A shortcut, or reviewer
  acceptance) replaces exact-diff approval, and a general instruction to land or deploy that did
  not show the exact diff is not approval. Editing and committing on a working branch needs no
  approval.
- **Keep ops plumbing out of `policy/`:** Volatile operational config (IPs, local app paths, timer
  schedules, container specs, CLI runbooks) belongs outside `policy/` so routine ops edits use
  normal repository routes rather than living inside the behavioral policy gate.
- **Cooling-off rule:** Never author a new behavioral policy rule or regex guard in the same breath
  as fixing an immediate task failure. Fix the immediate task or bug first; propose a rule or
  deterministic guard later, deliberately, only when the failure class genuinely repeats and cannot
  be fixed structurally in tooling, isolation, or code.
- **Visible always-loaded size impact:** Every diff touching `prompts/shared-core.md`,
  `prompts/dev-core.md`, `prompts/AGENTS.md`, harness overlays, or `policy/` should report the
  approximate always-loaded token/character delta alongside the diff (`../bin/lint --root .` and
  `../bin/render-core --check`) so prompt bloat stays visible without arbitrary hard line caps.
- **Direct in-session approval:** Obtain independent cross-vendor review before Gate 1 on
  substantive policy changes (`review.md` § "How much"). Show the exact `git diff`, state plainly
  what changes and why, include any open review findings, and land/install only on explicit
  approval of those bytes. Re-confirm if a rebase or edit changes the diff. A revert restoring
  `policy/` to the currently installed state needs only the operator's confirmation of that revert.

## Authored versus generated
`[policy:meta.authored-vs-generated]`

Never hand-edit machine-generated outputs (such as `prompts/AGENTS.md` or the fenced `SHARED CORE`
block inside `prompts/codex/AGENTS.md`, or compiled/generated artifacts in any repository). Author
changes in the owning source and re-render deterministically (`../bin/render-core --write`). A drift
report means re-rendering from source, never patching the generated output directly.

## Deployment and installation
`[policy:meta.deployment]`

Keep development edits separate from your live installed policy checkout ([`production-boundary.md`](./production-boundary.md)).
Install or update live harness files through the repository installer (`../install.sh --dry-run`
first, then `../install.sh --harness <target>`, verified with `../install.sh --check`) rather than
copying files ad hoc or symlinking live tools into an uncommitted working branch.

- **Bootstrap vs. live updates:** An operator's explicit request to install `ai-behavior-policy`
  for named harness(es) authorizes creating **absent** global instruction files via `../install.sh`.
  Whenever a target global file already exists (whether unmanaged or locally customized since
  installation, detected via the SHA-256 managed stamp), `../install.sh` refuses to overwrite it
  until the operator approves backing up and replacing it (`--backup`). Updating an existing
  installation with new upstream policy or prompt bytes still requires reviewing and approving the
  exact diff (including any drift between live files and proposed output) before applying.
- **No local edits inside a deployed checkout:** Develop on a branch or separate clone, verify with
  the repository test suite (`python3 -m unittest discover -s tests`), `../bin/render-core --check`,
  `../bin/policy-ids --check`, and `../bin/lint --root .`, then fast-forward or re-install cleanly.
- **Verification completes installation:** An install is complete only after `../install.sh --check`
  passes and the target harness's live instruction paths resolve cleanly on disk.
- **Rollback:** Revert the commit on the policy repository and re-run `../install.sh`, or restore
  from the timestamped backup archive written under `<INSTALL_DIR>/.backups/` when `--backup` was
  used.
