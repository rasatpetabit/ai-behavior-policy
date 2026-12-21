"""Public-hygiene leak scanner for ai-behavior-policy.

Scans text files for generic sensitive/private patterns (private IPs, real email
addresses, hardcoded user home paths, internal server roots, credential prefixes)
plus any optional local deny-list passed via --deny-file.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import sys

SKIP_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".worktrees",
        ".backups",
        "__pycache__",
        "node_modules",
        ".venv",
        "venv",
    }
)

# Generic leak classes only — never commit private company/host terms here.
GENERIC_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "private-ipv4",
        re.compile(
            r"\b(?:192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"
        ),
    ),
    (
        "hardcoded-home-path",
        re.compile(r"(?:/home/[a-zA-Z0-9._-]+|/Users/[a-zA-Z0-9._-]+)(?=/|[^a-zA-Z0-9._-]|$)"),
    ),
    (
        "internal-srv-path",
        re.compile(r"(?<![a-zA-Z0-9_.-])/srv/[a-zA-Z0-9._-]+"),
    ),
    (
        "credential-token",
        re.compile(
            r"(?:\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bsk-[A-Za-z0-9]{20,}\b|\bAKIA[0-9A-Z]{16}\b|-----BEGIN (?:RSA |EC |OPENSSH |)PRIVATE KEY-----)"
        ),
    ),
    (
        "email-address",
        re.compile(r"\b[a-zA-Z0-9._%+-]+@(?!example\.com\b|example\.org\b|users\.noreply\.github\.com\b)[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b"),
    ),
)

SELF_SKIP_PATHS: frozenset[str] = frozenset(
    {
        "lib/sanitize_check.py",
        "tests/test_sanitize_check.py",
    }
)


def _is_text_file(path: Path) -> bool:
    try:
        chunk = path.read_bytes()[:4096]
    except OSError:
        return False
    return b"\x00" not in chunk


def load_deny_patterns(deny_file: Path) -> list[tuple[str, re.Pattern[str]]]:
    patterns: list[tuple[str, re.Pattern[str]]] = []
    for idx, raw in enumerate(deny_file.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        patterns.append((f"deny-file:{idx}", re.compile(line, re.IGNORECASE)))
    return patterns


def scan_root(
    root: Path,
    *,
    extra_patterns: list[tuple[str, re.Pattern[str]]] | None = None,
    skip_self: bool = True,
) -> list[str]:
    findings: list[str] = []
    extra_rules = list(extra_patterns or [])

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_DIRS]
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if fpath.is_symlink() or not fpath.is_file():
                continue
            rel = fpath.relative_to(root).as_posix()
            if not _is_text_file(fpath):
                continue
            # Always run custom --deny-file patterns even on self files; only skip
            # generic regex literals in sanitize_check's own source/tests when skip_self=True.
            active_rules = extra_rules if (skip_self and rel in SELF_SKIP_PATHS) else (list(GENERIC_RULES) + extra_rules)
            if not active_rules:
                continue
            text = fpath.read_text(encoding="utf-8", errors="replace")
            for idx, line in enumerate(text.splitlines(), start=1):
                for rule_name, pattern in active_rules:
                    m = pattern.search(line)
                    if m:
                        if rule_name == "credential-token":
                            findings.append(f"{rel}:{idx}: [{rule_name}] matched [REDACTED]")
                        else:
                            findings.append(f"{rel}:{idx}: [{rule_name}] matched {m.group(0)!r}")
    return findings


def _default_root() -> Path:
    return Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Scan repository text file contents for accidental private paths, IPs, emails, "
            "tokens (redacted in output), or custom deny-list terms. Scans file contents only, "
            "not Git commit metadata or history."
        )
    )
    parser.add_argument("--root", type=Path, default=_default_root(), help="Root directory to scan.")
    parser.add_argument(
        "--deny-file",
        type=Path,
        default=None,
        help="Optional local file of regex patterns (one per line, # comments allowed) kept outside the repo.",
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not root.is_dir():
        print(f"sanitize-check error: root not found: {root}", file=sys.stderr)
        return 2

    extra: list[tuple[str, re.Pattern[str]]] = []
    if args.deny_file is not None:
        if not args.deny_file.is_file():
            print(f"sanitize-check error: deny-file not found: {args.deny_file}", file=sys.stderr)
            return 2
        extra = load_deny_patterns(args.deny_file)

    findings = scan_root(root, extra_patterns=extra)
    if findings:
        for f in findings:
            print(f, file=sys.stderr)
        return 1
    print(f"sanitize-check ok: 0 findings under {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
