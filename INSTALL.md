# Installation Guide (Humans & AI Agents)

This guide covers installing, verifying, updating, and uninstalling `ai-behavior-policy` for
**Pi**, **Claude Code**, and **Codex**.

---

## For AI Agents: Deterministic Installation Protocol

If a user asked you to *"install `https://github.com/rasatpetabit/ai-behavior-policy` for my
pi/claude/codex instance"*, follow these exact steps without guessing:

### 1. Choose target harness(es) and checkout directory

- Determine which harness(es) the user named: `pi`, `claude`, `codex`, comma-separated (e.g.
  `pi,claude`), or `all`.
- Set `POLICY_DIR` once and reuse it in every step below (default: `$HOME/.ai-behavior-policy`;
  use a custom path only if requested):

```bash
POLICY_DIR="$HOME/.ai-behavior-policy"
```

### 2. Clone fresh (or fetch & review diff before updating)

- **Fresh install** (directory does not exist yet):

```bash
git clone https://github.com/rasatpetabit/ai-behavior-policy.git "$POLICY_DIR"
```

- **Updating an existing installation:** Because updating changes always-loaded global prompts,
  `policy/` files, and installer/CLI scripts (`policy/policy-authority.md` § "Changing policy"),
  fetch first, pin the exact commit SHA, inspect the full diff, and obtain operator approval of
  that exact commit before fast-forwarding and re-installing:

```bash
git -C "$POLICY_DIR" fetch origin
TARGET_SHA="$(git -C "$POLICY_DIR" rev-parse origin/main)"
git -C "$POLICY_DIR" diff "HEAD..$TARGET_SHA"
```

After the operator approves the diff for `$TARGET_SHA`:

```bash
git -C "$POLICY_DIR" merge --ff-only "$TARGET_SHA"
```

### 3. Dry-run first to inspect exact targets and detect conflicts

*(Note: `--dry-run` exits `1` when conflicts are detected; capture the output rather than letting
`set -e` abort before inspecting conflicts.)*

```bash
"$POLICY_DIR/install.sh" --dir "$POLICY_DIR" --dry-run --harness <pi|claude|codex|all|pi,claude> || true
```

Check the output carefully:

- **If no `conflict:` lines appear:**
  - On a **fresh install** of absent target files, proceed directly to Step 4 (the operator's
    explicit install request authorizes creating absent files per
    `policy/policy-authority.md#deployment-and-installation`).
  - On an **update** where `dry-run update:` would modify existing live global prompts, verify
    that the operator approved the exact diff from Step 2 (including any drift between live files
    and proposed outputs) before proceeding to Step 4.
- **If any `conflict:` line appears:** an existing user-authored file — or a previously installed
  file with local edits (detected via its SHA-256 stamp) — exists at a global harness instruction
  path (`~/AGENTS.md`, `~/.pi/agent/AGENTS.md`, `~/.pi/agent/APPEND_SYSTEM.md`,
  `~/.claude/CLAUDE.md`, or `~/.codex/AGENTS.md`). **Do not overwrite it blindly.** Show the user
  the conflicting path(s) and confirm whether to archive them into
  `"$POLICY_DIR/.backups/<timestamp>/"` using `--backup` (or merge their custom notes afterward).

### 4. Run the installer

Without conflicts (fresh install of absent files, or approved update of unmodified managed files):

```bash
"$POLICY_DIR/install.sh" --dir "$POLICY_DIR" --harness <pi|claude|codex|all|pi,claude>
```

With user-approved backup of pre-existing unmanaged or locally edited files:

```bash
"$POLICY_DIR/install.sh" --dir "$POLICY_DIR" --harness <pi|claude|codex|all|pi,claude> --backup
```

Optional flags:

- `--dir "$POLICY_DIR"` — ensures installed prompt links resolve to `"$POLICY_DIR/policy/"`
  whenever `POLICY_DIR` is not the default `~/.ai-behavior-policy`.
- `--codex-mode pointer` — install Codex in minimal pointer mode (no inline `SHARED CORE` block;
  reads `~/AGENTS.md` on demand). Default is `--codex-mode embedded`, which embeds the fenced
  `SHARED CORE` block directly into `~/.codex/AGENTS.md` so universal rules apply on turn 1.

### 5. Verify on disk (mandatory)

```bash
"$POLICY_DIR/install.sh" --dir "$POLICY_DIR" --check --harness <pi|claude|codex|all|pi,claude>
```

*(Add `--codex-mode pointer` if you installed Codex in pointer mode.)*

Also verify the installed `$HOME/AGENTS.md` and `"$POLICY_DIR/policy/index.md"` are readable
(expanding `~` to `$HOME` when opening linked paths programmatically). Note that `--check` verifies
on-disk files, symlinks, and SHA-256 stamps — live harness startup loading takes effect on the next
session or `/reload`.

### 6. Report completion cleanly

Report:
- exact files/symlinks created or updated,
- any backup archive path if `--backup` ran,
- that `--check` passed, and
- tell the user to start a new session (or run `/reload` in Pi) so the harness loads the new global
  instructions.

---

## Per-Harness Details

### Pi

Files installed (respecting `$PI_CODING_AGENT_DIR`, default `~/.pi/agent`):

- `~/AGENTS.md` — Always-loaded Layer 1 summary + policy pointers.
- `~/.pi/agent/APPEND_SYSTEM.md` → symlink to `~/AGENTS.md` (Pi appends this to its system prompt).
- `~/.pi/agent/AGENTS.md` — Pi-specific mechanics overlay.

**Important Pi rule:** Never create a project-local `.pi/APPEND_SYSTEM.md`, because Pi replaces
global `~/.pi/agent/APPEND_SYSTEM.md` instead of merging it. Put project rules in `<repo>/AGENTS.md`.

### Claude Code

Files installed (respecting `$CLAUDE_CONFIG_DIR`, default `~/.claude`):

- `~/AGENTS.md` — Always-loaded Layer 1 summary + policy pointers.
- `~/.claude/CLAUDE.md` — Starts with `@~/AGENTS.md` on line 1 (native Claude import) followed by
  Claude-Code-specific mechanics (`AskUserQuestion` 4×4 schema caps, subagents, review routes).

### Codex

Files installed (respecting `$CODEX_HOME`, default `~/.codex`):

- `~/AGENTS.md` — Always-loaded Layer 1 summary + policy pointers.
- `~/.codex/AGENTS.md` — Codex global overlay:
  - **Embedded mode (default):** Embeds the fenced `<!-- BEGIN SHARED CORE ... -->` block directly
    inside `~/.codex/AGENTS.md` so stock Codex receives every universal rule on turn 1 with zero
    extra reads.
  - **Pointer mode (`--codex-mode pointer`):** Minimal overlay instructing Codex to read
    `~/AGENTS.md` and `<POLICY_DIR>/policy/index.md` before substantive work.

---

## Updating

Review the exact upstream diff first (required for AI agents under `policy/policy-authority.md`
§ "Changing policy"), pinning the inspected commit SHA so a later push cannot slip in unreviewed:

```bash
POLICY_DIR="${POLICY_DIR:-$HOME/.ai-behavior-policy}"
git -C "$POLICY_DIR" fetch origin
TARGET_SHA="$(git -C "$POLICY_DIR" rev-parse origin/main)"
git -C "$POLICY_DIR" diff "HEAD..$TARGET_SHA"
```

After reviewing (and, for AI agents, receiving operator approval of) the diff for `$TARGET_SHA`,
fast-forward and re-install:

```bash
git -C "$POLICY_DIR" merge --ff-only "$TARGET_SHA"
"$POLICY_DIR/install.sh" --dir "$POLICY_DIR" --harness <pi|claude|codex|all>
"$POLICY_DIR/install.sh" --dir "$POLICY_DIR" --check --harness <pi|claude|codex|all>
```

Managed files carry a trailing SHA-256 stamp
(`<!-- managed-by: ai-behavior-policy sha256:... -->`) so approved updates replace unmodified
managed files cleanly while refusing to overwrite locally customized files without `--backup`.

## Uninstalling

```bash
POLICY_DIR="${POLICY_DIR:-$HOME/.ai-behavior-policy}"
"$POLICY_DIR/install.sh" --dir "$POLICY_DIR" --uninstall --harness <pi|claude|codex|all|pi,claude>
```

`--uninstall` removes **only** unmodified files and symlinks managed by `ai-behavior-policy`
(verified by SHA-256 stamp). Unmanaged or locally edited user files are never deleted. If multiple
harnesses are installed and you uninstall only one, `~/AGENTS.md` is kept until the last managed
harness is uninstalled.

## Adding Layer 4 Templates to a Project

```bash
cp ~/.ai-behavior-policy/prompts/templates/project-AGENTS.md /path/to/your-repo/AGENTS.md
cp ~/.ai-behavior-policy/prompts/templates/project-CLAUDE.md /path/to/your-repo/CLAUDE.md
```

Then verify your repository's `AGENTS.md`/`CLAUDE.md` split anytime with:

```bash
~/.ai-behavior-policy/bin/lint --root /path/to/your-repo --human
```
