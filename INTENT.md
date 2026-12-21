# Intent: ai-behavior-policy

## Purpose

Provide a clean, portable, harness-agnostic behavioral policy system for AI coding agents
(**Pi**, **Claude Code**, and **Codex**) so any developer or agent can install disciplined
decision-making, pre-execution intent verification, authority boundaries, evidence-based review,
and clean turn-ending behavior in minutes without proprietary infrastructure.

## Top invariant

Every rule has one authoritative home in `policy/`, always-loaded prompt layers stay concise and
synchronized with `policy/`, and every instruction, link, prompt, and CLI tool works out of the
box on stock Pi, Claude Code, and Codex installations with zero hidden host dependencies.

## Non-goals

- **No proprietary runtime lock-in:** Do not require custom host daemons, private gateways,
  internal messaging buses, or non-standard fork hooks for the core policy and prompts to work.
- **No bloated always-loaded prompts:** Keep Layer 1 lean and pointer-driven;
  load deep `policy/*.md` files on demand at the decision point.
- **No external Python dependencies:** Keep all helper tools under `bin/` and `lib/` strictly
  Python 3 standard library plus POSIX/bash in `install.sh`.
- **No silent overwrites of user configs:** Installation must fail safe on unmanaged pre-existing
  harness files unless the user explicitly asks to back up and replace them.

## Audience

1. **Human engineers** adopting or customizing a rigorous AI agent behavior system across Pi,
   Claude Code, and Codex.
2. **AI coding agents** instructed directly by a user to install, verify, or follow this policy
   corpus (for example, `"Install https://github.com/rasatpetabit/ai-behavior-policy for my pi/claude/codex instance"`).

## Core bet

Separating behavioral instructions into four clean layers — a thin universal always-loaded core,
harness-specific overlays, a modular on-demand policy corpus with stable `[policy:<domain>.<slug>]`
IDs, and repo-local `AGENTS.md`/`CLAUDE.md` files — lets the same behavioral standards govern
every coding harness without copy-paste drift or context bloat.
