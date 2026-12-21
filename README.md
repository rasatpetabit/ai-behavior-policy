# ai-behavior-policy

A portable, harness-agnostic behavioral policy system, prompt architecture, and CLI toolkit for
**Pi**, **Claude Code**, and **Codex**.

Instead of stuffing hundreds of ad-hoc rules into one giant `CLAUDE.md` or `AGENTS.md` that drifts
across tools and bloats every turn, `ai-behavior-policy` organizes agent behavior into four clean
layers:

- **Layer 1 (`~/AGENTS.md`):** A concise always-loaded summary (~20 lines / ~2.6K tokens) rendered from one single
  authored source (`prompts/shared-core.md` + `prompts/dev-core.md`).
- **Layer 2 (Harness overlays):** Harness-specific tool names, UI schema limits, and loading hooks
  for **Pi**, **Claude Code**, and **Codex** (`prompts/{pi,claude,codex}/`).
- **Layer 3 (`policy/`):** 25 policy documents (21 rule files + 4 guides/indexes) and 4 portable
  `.toml` config schemas with stable `[policy:<domain>.<slug>]` anchors. Agents open the exact file
  governing the decision in front of them rather than carrying everything in startup context.
- **Layer 4 (Workspace & repo files):** Canonical `<repo>/AGENTS.md` + thin `<repo>/CLAUDE.md`
  (`@AGENTS.md` on line 1) templates (`prompts/templates/`).

---

## Quick Start

### Option 1 — Ask your AI agent to install it

Paste this directly into **Pi**, **Claude Code**, or **Codex**:

```text
Install https://github.com/rasatpetabit/ai-behavior-policy for my pi instance. Follow INSTALL.md.
```

*(Replace `pi` with `claude`, `codex`, or `pi,claude,codex`.)*

### Option 2 — Install from your terminal

```bash
git clone https://github.com/rasatpetabit/ai-behavior-policy.git ~/.ai-behavior-policy
~/.ai-behavior-policy/install.sh --harness pi      # or: claude, codex, all, or pi,claude
~/.ai-behavior-policy/install.sh --check --harness pi
```

Preview without touching any files first:

```bash
~/.ai-behavior-policy/install.sh --dry-run --harness all
```

If you already have custom `~/AGENTS.md` or harness instruction files — or if you later customize
an installed file locally — `install.sh` refuses to overwrite them silently (ownership is verified
by content SHA-256 stamp, not a bare comment). Re-run with `--backup` to archive existing files
cleanly into `<POLICY_DIR>/.backups/<timestamp>/` (never leaving `*.bak` sidecars beside originals)
before installing. Note that `--check` verifies on-disk wiring, links, and content hashes; start a
new session (or run `/reload` in Pi) so the harness loads the new instructions.

See [`INSTALL.md`](./INSTALL.md) for the complete installation, customization, update, and
uninstall runbook (written for both humans and LLM agents).

---

## What This Policy System Enforces

| Pillar | What it solves | Owning policy |
|---|---|---|
| **Pre-execution check-in ("Tom Smykowski")** | Prevents confident misreadings of shorthand prompts by pausing once after read-only grounding to verify reframed goal, scope boundaries, pushback, and genuine alternatives before mutating code. | [`policy/tomsmykowski.md`](./policy/tomsmykowski.md) |
| **Two Gates + Decision Ladder** | Keeps agents from asking tedious technical-method questions while strictly gating irreversible, outward-facing, credential, protected-file, and policy acts (Gate 1) and goal ambiguity / literal-reading risks (Gate 2). | [`policy/authority.md`](./policy/authority.md), [`policy/auq.md`](./policy/auq.md) |
| **Decision-Complete Questions** | Eliminates bare 1-line prompts and lazy trailing `"want me to...?"` handoffs. Structured pickers stand alone in plain English; non-answers never fall through to `(Recommended)`. | [`policy/auq.md`](./policy/auq.md), [`policy/auq.toml`](./policy/auq.toml) |
| **Consumed-Surface Outcome Evidence** | Treats exit codes, commits, and API receipts as activity, not proof. Requires verification on the surface the user actually consumes (real callers over dual mocks, allowed + refused guard cases, visual inspection for UI). | [`policy/outcome-evidence.md`](./policy/outcome-evidence.md) |
| **R0–R3 Review & Ratchet Stop** | Runs Tier-0 deterministic checks before LLM review, sizes review lenses by risk (R0–R3), hunts 4 high-frequency regression magnets, and stops patching after Round 2 instead of spiraling into defensive bloat. | [`policy/review.md`](./policy/review.md) |
| **Class A vs. Class B Changes** | Fast-tracks reversible mechanical config edits (Class A) while protecting real development (Class B) with worktrees, consumer tracing, and explicit integration / publication / activation gates. | [`policy/changes.md`](./policy/changes.md), [`policy/concurrency.md`](./policy/concurrency.md) |
| **Finish Runnable Work** | Agents execute authorized runnable work end-to-end instead of stopping at plans, partial slices, or handing users shell commands the agent can run itself. | [`policy/turn-ending-rules.md`](./policy/turn-ending-rules.md) |
| **4×3 Delegation & Worker Briefs** | Separates `gather -> assess -> implement -> verify` across 4 envelopes (`reader`, `writer`, `reviewer`, `runner`) × 3 capability tiers (`fast`, `standard`, `frontier`) with author-independent review. | [`policy/dispatch.md`](./policy/dispatch.md) |
| **Single-Owner Instructions & ADRs** | Keeps `AGENTS.md` canonical, `CLAUDE.md` a thin `@AGENTS.md` shim, and consequential trade-offs in 4–6 line `DECISIONS.md` entries with an event-driven rule-subtraction loop. | [`policy/instruction-files.md`](./policy/instruction-files.md), [`policy/decisions.md`](./policy/decisions.md) |

---

## Harness Wiring Summary

| Harness | Installed files | How it loads |
|---|---|---|
| **Pi** | `~/AGENTS.md`<br>`~/.pi/agent/APPEND_SYSTEM.md -> ~/AGENTS.md`<br>`~/.pi/agent/AGENTS.md` | Pi appends `APPEND_SYSTEM.md` to its system prompt and loads `~/.pi/agent/AGENTS.md` across all working directories. Respects `$PI_CODING_AGENT_DIR`. |
| **Claude Code** | `~/AGENTS.md`<br>`~/.claude/CLAUDE.md` (line 1: `@~/AGENTS.md`) | Claude Code loads `~/.claude/CLAUDE.md`, which natively imports `~/AGENTS.md` via `@~/AGENTS.md`. Respects `$CLAUDE_CONFIG_DIR`. |
| **Codex** | `~/AGENTS.md`<br>`~/.codex/AGENTS.md` | Codex loads `~/.codex/AGENTS.md` at startup. Default `--codex-mode embedded` includes the fenced `SHARED CORE` block directly so universal rules apply on turn 1; `--codex-mode pointer` keeps startup minimal and points to `~/AGENTS.md` on demand. Respects `$CODEX_HOME`. |

---

## Repository Structure

```text
.
├── README.md                    # Overview and quick start (human + LLM)
├── INSTALL.md                   # Deterministic installation runbook (human + LLM)
├── llms.txt                     # Concise machine-readable index for agents
├── install.sh                   # Zero-dependency installer (Pi, Claude Code, Codex)
├── policy/                      # Layer 3: Canonical rules (*.md), tunables (*.toml), retired-ids.tsv
│   ├── index.md                 # Fast decision-moment routing table & terminology
│   ├── README.md                # 4-layer guide & recommended reading order
│   ├── INTENT.md                # Purpose, top invariant, non-goals, and rule intents
│   ├── authority.md             # IF/THEN decision matrix & instruction scope
│   ├── tomsmykowski.md          # Pre-execution check-in & prompt translation
│   ├── auq.md / auq.toml        # Two gates, decision ladder, structured questions
│   ├── review.md                # Tier-0 readiness, R0-R3 profiles, 6 lenses, ratchet stop
│   ├── outcome-evidence.md      # Consumed-surface proof & review validity
│   ├── changes.md               # Class A/B, config SSOT, backup hygiene, landings
│   ├── dispatch.md              # 4x3 delegation envelopes, briefs, model provenance
│   ├── turn-ending-rules.md     # Continuation default, closing account, self-check
│   ├── standing-grants.md       # Pre-authorized act schema (empty fail-closed starter)
│   ├── operator-preferences.md  # Durable preference defaults (starter template)
│   └── ...                      # working, sources, credentials, plans, concurrency, context, decisions, etc.
├── prompts/                     # Layer 1, Layer 2, and Layer 4 prompts & templates
│   ├── shared-core.md           # Single authored universal core (7 dense bullets)
│   ├── dev-core.md              # Software-dev pointer wrapper
│   ├── AGENTS.md                # Rendered Layer 1 master file (generated by bin/render-core)
│   ├── pi/AGENTS.md             # Pi global overlay
│   ├── claude/CLAUDE.md         # Claude Code global overlay (@~/AGENTS.md)
│   ├── codex/AGENTS.md          # Codex global overlay (embedded SHARED CORE)
│   ├── codex/AGENTS.pointer.md  # Codex global overlay (minimal pointer mode)
│   └── templates/               # Starter workspace-AGENTS.md, project-AGENTS.md, project-CLAUDE.md, DECISIONS.md
├── bin/ & lib/                  # Zero-dependency Python 3 CLI helpers (stdlib only)
│   ├── render-core              # Renders prompts/AGENTS.md and prompts/codex/AGENTS.md from shared-core.md
│   ├── policy-ids               # Lists & validates all [policy:<domain>.<slug>] anchors and refs
│   ├── decision-log             # Adds, lists, validates 4-6 line ADRs in DECISIONS.md
│   ├── lint                     # Checks AGENTS/CLAUDE split, broken links/anchors, policy IDs, prompt sync
│   └── sanitize-check           # Scans for accidental private paths, IPs, emails, tokens, or custom deny terms
└── tests/                       # Stdlib unittest suite (CLI helpers + isolated E2E install tests)
```

---

## Portable CLI Tools (Python 3 stdlib only)

Every helper under `bin/` requires only Python 3.9+ with zero third-party packages:

```bash
# Re-render prompts/AGENTS.md and prompts/codex/AGENTS.md after editing prompts/shared-core.md
./bin/render-core --write
./bin/render-core --check

# List or validate every [policy:<domain>.<slug>] ID and cross-reference
./bin/policy-ids --list
./bin/policy-ids --check

# Manage lightweight 4-6 line Architecture Decision Records in any repository
./bin/decision-log add --repo . \
  --title "Use SQLite WAL mode for local cache" \
  --context "Concurrent reader/writer contention on cache.db" \
  --decision "Enable WAL mode with busy_timeout=5000 instead of a background daemon" \
  --risk-and-ref "Local filesystem only; revisit if multi-host sharing is needed" \
  --policy source.harness-first
./bin/decision-log check --repo .
./bin/decision-log list --repo .

# Lint AGENTS.md/CLAUDE.md splits, broken markdown links/anchors, policy IDs, and prompt sync
./bin/lint --root . --human --stats

# Scan for accidental private IPs, emails, hardcoded home paths, tokens, or a local --deny-file
./bin/sanitize-check --root .
```

---

## Customizing for Your Own Environment

1. **Fork or clone locally** (default `~/.ai-behavior-policy`).
2. **Add standing grants (optional):** Edit `policy/standing-grants.md` (global) or a repo's
   `AGENTS.md` § `Standing grants` to pre-authorize specific verified acts (such as pushing feature
   branches or merging to local trunk on your own repos). By default, no global grants are enabled
   (fail closed).
3. **Add personal preferences (optional):** Customize `policy/operator-preferences.md` with your
   durable style/UX defaults.
4. **Tune thresholds (optional):** Edit `policy/context.toml`, `policy/auq.toml`,
   `policy/verifyclaims.toml`, or `policy/lastmile.toml`.
5. **Re-render and verify:** If you edit `prompts/shared-core.md` or `prompts/dev-core.md`, run
   `./bin/render-core --write`, `./bin/lint --root . --human`, and re-run
   `./install.sh --harness <target>`.
6. **Adopt Layer 4 in your repos:** Copy `prompts/templates/project-AGENTS.md` and
   `prompts/templates/project-CLAUDE.md` into your repositories.

## Verification

```bash
python3 -m unittest discover -s tests -v
./bin/render-core --check
./bin/policy-ids --check
./bin/lint --root . --human
./bin/decision-log check --repo .
./bin/sanitize-check --root .
```

## License

[MIT](./LICENSE)
