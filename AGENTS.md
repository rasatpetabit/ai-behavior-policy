# ai-behavior-policy — Contributor & Agent Instructions

This repository contains a portable, harness-agnostic behavioral policy system for **Pi**,
**Claude Code**, and **Codex**, along with always-loaded master prompts, harness overlays,
project templates, a zero-dependency installer, and standalone Python 3 CLI helpers.

## Repository layout

| Path | Role |
|---|---|
| `policy/` | Canonical behavioral rules (`*.md`), portable tunables (`*.toml`), and `retired-ids.tsv` |
| `prompts/` | Layer 1 master prompts (`shared-core.md`, `dev-core.md`, rendered `AGENTS.md`), Layer 2 harness overlays (`pi/`, `claude/`, `codex/`), and Layer 4 starter templates (`templates/`) |
| `bin/` & `lib/` | Zero-dependency Python 3 CLI helpers: `render-core`, `policy-ids`, `decision-log`, `lint`, `sanitize-check` |
| `install.sh` | Zero-dependency bash installer for Pi, Claude Code, and Codex (`--dry-run`, `--check`, `--backup`, `--uninstall`) |
| `INSTALL.md` | Deterministic installation runbook designed for both humans and LLM agents |
| `tests/` | Automated `unittest` suite covering CLI helpers, sanitization checks, and isolated end-to-end installs |

## Single-owner rules

- **Policy rules:** Edit the owning file in `policy/`. Every normative section carries a stable
  `` `[policy:<domain>.<slug>]` `` anchor validated by `bin/policy-ids --check`.
- **Always-loaded prompts:** Never hand-edit `prompts/AGENTS.md` or the fenced `SHARED CORE`
  section of `prompts/codex/AGENTS.md`. Author universal rules in `prompts/shared-core.md` and
  dev pointers in `prompts/dev-core.md`, then run `bin/render-core --write`.
- **`AGENTS.md` vs `CLAUDE.md`:** `AGENTS.md` is canonical and vendor-neutral. `CLAUDE.md` must
  begin with `@AGENTS.md` on line 1 and contain Claude-Code-only mechanics.
- **Public hygiene:** Never commit private hostnames, internal URLs, credentials, or
  company-specific infrastructure details. `bin/sanitize-check` must pass on every change.

## Verification commands

Run from the repository root:

```bash
python3 -m unittest discover -s tests -v
./bin/render-core --check
./bin/policy-ids --check
./bin/lint --root .
./bin/sanitize-check --root .
./bin/decision-log check --repo .
```

All six commands must pass with exit code `0` before committing or merging.
