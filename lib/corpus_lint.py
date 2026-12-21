"""Portable corpus linter for AGENTS.md/CLAUDE.md split, policy IDs, shared-core sync, and markdown links."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover - Python 3.9/3.10 fallback
    tomllib = None

from lib import policy_ids, shared_core

VALID_SHIM_FIRST_LINES: frozenset[str] = frozenset(
    {"@AGENTS.md", "@./AGENTS.md", "@~/AGENTS.md"}
)
SKIP_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".worktrees",
        ".backups",
        "node_modules",
        "__pycache__",
        "archived",
        "old",
        ".venv",
        "venv",
        "dist",
        "build",
    }
)
MAX_DEPTH = 4
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")


def _parse_simple_toml(text: str) -> dict:
    """Minimal TOML subset parser for Python 3.9/3.10 fallback (tables, bools, strings, string lists)."""
    data: dict = {}
    current = data
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            parts = [p.strip() for p in line[1:-1].split(".")]
            target = data
            for part in parts:
                target = target.setdefault(part, {})
            current = target
            continue
        if "=" not in line:
            continue
        key, val = [x.strip() for x in line.split("=", 1)]
        if val in ("true", "false"):
            current[key] = val == "true"
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            if not inner:
                current[key] = []
            else:
                current[key] = [
                    item.strip().strip('"').strip("'")
                    for item in inner.split(",")
                    if item.strip()
                ]
        elif (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            current[key] = val[1:-1]
        else:
            try:
                current[key] = int(val)
            except ValueError:
                current[key] = val
    return data


def load_config(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if tomllib is not None:
        cfg = tomllib.loads(text)
    else:
        cfg = _parse_simple_toml(text)
    rules = cfg.get("rules", {})
    if not isinstance(rules, dict):
        raise ValueError("lint.toml: [rules] must be a table")
    for name, rule in rules.items():
        if not isinstance(rule, dict):
            raise ValueError(f"lint.toml: [rules.{name}] must be a table")
        if not isinstance(rule.get("enabled"), bool) or not isinstance(rule.get("enforce"), bool):
            raise ValueError(f"lint.toml: [rules.{name}] requires boolean enabled and enforce")
    return cfg


def gfm_slug(heading: str) -> str:
    """Compute a GitHub-Flavored Markdown heading slug."""
    cleaned = heading.strip().lower()
    cleaned = re.sub(r"`([^`]*)`", r"\1", cleaned)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = re.sub(r"[^\w\s-]", "", cleaned)
    cleaned = re.sub(r"\s+", "-", cleaned)
    return cleaned


def extract_heading_slugs(path: Path) -> set[str]:
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        m = FENCE_RE.match(line)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            continue
        if in_fence:
            continue
        hm = HEADING_RE.match(line)
        if not hm:
            continue
        base = gfm_slug(hm.group(2))
        if not base:
            continue
        n = counts.get(base, 0)
        slug = base if n == 0 else f"{base}-{n}"
        counts[base] = n + 1
        slugs.add(slug)
    return slugs


def _resolve_link_target(md_path: Path, raw_link: str, root: Path) -> tuple[Path | None, str | None]:
    if raw_link.startswith(("http://", "https://", "mailto:")):
        return None, None
    anchor: str | None = None
    path_part = raw_link
    if "#" in raw_link:
        path_part, anchor = raw_link.split("#", 1)
    if not path_part:
        return md_path, anchor
    if path_part.startswith("~/.ai-behavior-policy/"):
        rel = path_part[len("~/.ai-behavior-policy/") :]
        return root / rel, anchor
    if path_part.startswith(("~/", "/")):
        return None, None
    return (md_path.parent / path_part).resolve(), anchor


def lint_root(root: Path, cfg: dict) -> list[dict]:
    findings: list[dict] = []
    rules = cfg.get("rules", {})
    skip_paths = set(cfg.get("skip", {}).get("paths", []))

    def add(rule: str, path: str, message: str) -> None:
        r = rules.get(rule, {"enabled": True, "enforce": True})
        if not r.get("enabled", True):
            return
        findings.append(
            {
                "rule": rule,
                "enforced": bool(r.get("enforce", True)),
                "path": path,
                "message": message,
            }
        )

    heading_cache: dict[Path, set[str]] = {}

    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root)
        if len(rel_dir.parts) >= MAX_DEPTH:
            dirnames[:] = []
        else:
            dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_DIRS]

        rel_dir_str = "." if str(rel_dir) == "." else rel_dir.as_posix()
        if rel_dir_str in skip_paths:
            dirnames[:] = []
            continue

        has_agents = "AGENTS.md" in filenames
        has_claude = "CLAUDE.md" in filenames
        is_global_claude_overlay = rel_dir_str == "prompts/claude"

        if has_claude:
            cpath = Path(dirpath) / "CLAUDE.md"
            crel = cpath.relative_to(root).as_posix()
            if not has_agents and not is_global_claude_overlay:
                add(
                    "shim-without-agents",
                    crel,
                    "CLAUDE.md has no sibling AGENTS.md (vendor-neutral rules belong in AGENTS.md)",
                )
            first_line = cpath.read_text(encoding="utf-8").splitlines()[0].strip() if cpath.read_text(encoding="utf-8").splitlines() else ""
            if first_line not in VALID_SHIM_FIRST_LINES:
                add(
                    "shim-first-line",
                    crel,
                    f"CLAUDE.md line 1 must import AGENTS.md (@AGENTS.md, @./AGENTS.md, or @~/AGENTS.md), found {first_line!r}",
                )

        if rules.get("broken-links", {}).get("enabled", True):
            for fname in sorted(filenames):
                if not fname.endswith(".md"):
                    continue
                md_path = Path(dirpath) / fname
                mrel = md_path.relative_to(root).as_posix()
                if mrel in skip_paths:
                    continue
                in_fence = False
                fence_char = ""
                fence_len = 0
                for idx, line in enumerate(md_path.read_text(encoding="utf-8").splitlines(), start=1):
                    fm = FENCE_RE.match(line)
                    if fm:
                        marker = fm.group(1)
                        if not in_fence:
                            in_fence = True
                            fence_char = marker[0]
                            fence_len = len(marker)
                        elif marker[0] == fence_char and len(marker) >= fence_len:
                            in_fence = False
                        continue
                    if in_fence:
                        continue
                    for lm in MD_LINK_RE.finditer(line):
                        raw_link = lm.group(1)
                        target_path, anchor = _resolve_link_target(md_path, raw_link, root)
                        if target_path is None:
                            continue
                        if not target_path.exists():
                            add(
                                "broken-links",
                                f"{mrel}:{idx}",
                                f"link target does not exist: {raw_link}",
                            )
                            continue
                        if anchor and target_path.is_file():
                            slugs = heading_cache.get(target_path)
                            if slugs is None:
                                slugs = extract_heading_slugs(target_path)
                                heading_cache[target_path] = slugs
                            if anchor not in slugs:
                                try:
                                    target_display = target_path.relative_to(root).as_posix()
                                except ValueError:
                                    target_display = str(target_path)
                                add(
                                    "broken-links",
                                    f"{mrel}:{idx}",
                                    f"link anchor #{anchor} not found in {target_display}",
                                )

    if (root / "policy").is_dir() and rules.get("policy-ids", {}).get("enabled", True):
        _, pid_errors = policy_ids.check_root(root)
        for err in pid_errors:
            add("policy-ids", "policy/", err)

    if (root / "prompts" / "shared-core.md").is_file() and rules.get("shared-core-sync", {}).get("enabled", True):
        _, sc_errors = shared_core.check_root(root)
        for err in sc_errors:
            add("shared-core-sync", "prompts/", err)

    return findings


def _default_root() -> Path:
    return Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Lint AGENTS.md/CLAUDE.md split, policy IDs, shared-core sync, and markdown links."
    )
    parser.add_argument("--root", type=Path, default=_default_root(), help="Root directory to lint.")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(__file__).resolve().parent / "lint.toml",
        help="Path to lint.toml configuration.",
    )
    parser.add_argument("--human", action="store_true", help="Print human-readable lines instead of JSONL.")
    parser.add_argument("--stats", action="store_true", help="Print always-loaded prompt size stats.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not root.is_dir():
        print(f"lint error: root directory not found: {root}", file=sys.stderr)
        return 2
    try:
        cfg = load_config(args.config)
    except (OSError, ValueError) as exc:
        print(f"lint error: {exc}", file=sys.stderr)
        return 2

    findings = lint_root(root, cfg)
    for f in findings:
        if args.human:
            sev = "ERROR" if f["enforced"] else "WARN"
            print(f"[{sev}] {f['rule']} {f['path']}: {f['message']}")
        else:
            print(json.dumps(f))

    if args.stats:
        for rel in ("prompts/AGENTS.md", "prompts/codex/AGENTS.md", "prompts/pi/AGENTS.md", "prompts/claude/CLAUDE.md"):
            p = root / rel
            if p.is_file():
                text = p.read_text(encoding="utf-8")
                print(
                    f"size: {rel} = {len(text)} chars (~{shared_core.approx_tokens(text)} tokens)",
                    file=sys.stderr,
                )

    enforced_failures = [f for f in findings if f["enforced"]]
    if not findings and args.human:
        print("lint ok: 0 findings")
    return 1 if enforced_failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
