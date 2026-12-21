"""Manage lightweight 4-6 line ADR entries in DECISIONS.md."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import os
from pathlib import Path
import re
import sys
import tempfile

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX fallback
    fcntl = None

from lib.policy_ids import ID_RE, REF_RE, load_retired, scan_declarations

PENDING_PREFERENCE_ID = "auq.operator-preference-pending"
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

ENTRY_HEADING_RE = re.compile(
    r"^##\s+(\d{4}-\d{2}-\d{2})\s+—\s+(.+?)\s+\(`dec:([a-z0-9][a-z0-9-]*)`\)\s*$"
)
REQUIRED_FIELDS = ("Context", "Decision", "Risk & ref")
FIELD_RE = re.compile(r"^-\s+\*\*(Context|Decision|Risk & ref):\*\*\s*(.+)$")

DEFAULT_HEADER = (
    "# Decisions\n\n"
    "Lightweight Architecture Decision Record (ADR) log for consequential trade-offs, policy\n"
    "changes, carried risks, and overrides.\n"
)


def _slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug[:60].strip("-") or "decision"


def _resolve_policy_root(repo: Path, explicit_root: Path | None) -> Path | None:
    if explicit_root is not None:
        return explicit_root.resolve()
    candidates = [
        repo.resolve(),
        Path(__file__).resolve().parent.parent,
        Path.home() / ".ai-behavior-policy",
    ]
    for cand in candidates:
        if (cand / "policy").is_dir():
            return cand
    return None


def _known_policy_ids(policy_root: Path | None) -> frozenset[str] | None:
    if policy_root is None or not (policy_root / "policy").is_dir():
        return None
    decls, _ = scan_declarations(policy_root)
    retired, _ = load_retired(policy_root)
    return frozenset(set(decls.keys()) | set(retired.keys()))


def parse_entries(text: str) -> tuple[list[dict], list[str]]:
    """Parse ADR entries from DECISIONS.md and return (entries, format_errors)."""
    entries: list[dict] = []
    errors: list[str] = []
    lines = text.splitlines()

    current: dict | None = None
    in_comment = False
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if "<!--" in stripped and "-->" not in stripped:
            in_comment = True
            continue
        if in_comment:
            if "-->" in stripped:
                in_comment = False
            continue
        if line.startswith("## "):
            if current is not None:
                entries.append(current)
            m = ENTRY_HEADING_RE.match(line)
            if not m:
                errors.append(
                    f"DECISIONS.md:{idx}: invalid ADR heading format (expected '## YYYY-MM-DD — <title> (`dec:<slug>`)')"
                )
                current = None
                continue
            current = {
                "line": idx,
                "date": m.group(1),
                "title": m.group(2).strip(),
                "slug": m.group(3),
                "fields": {},
                "refs": [],
            }
            continue
        if current is not None:
            fm = FIELD_RE.match(line)
            if fm:
                current["fields"][fm.group(1)] = fm.group(2).strip()
            for rm in REF_RE.finditer(line):
                current["refs"].append((idx, rm.group(1)))

    if current is not None:
        entries.append(current)

    return entries, errors


def check_decisions_file(repo: Path, policy_root: Path | None = None) -> list[str]:
    decisions_path = repo / "DECISIONS.md"
    if not decisions_path.exists():
        return []
    if decisions_path.is_symlink():
        return [f"{decisions_path}: refuses symlinked DECISIONS.md"]

    text = decisions_path.read_text(encoding="utf-8")
    entries, errors = parse_entries(text)
    seen_slugs: dict[str, int] = {}
    known_ids = _known_policy_ids(_resolve_policy_root(repo, policy_root))

    for entry in entries:
        slug = entry["slug"]
        if slug in seen_slugs:
            errors.append(
                f"DECISIONS.md:{entry['line']}: duplicate decision slug dec:{slug} "
                f"(first at line {seen_slugs[slug]})"
            )
        else:
            seen_slugs[slug] = entry["line"]
        for field in REQUIRED_FIELDS:
            if field not in entry["fields"] or not entry["fields"][field]:
                errors.append(
                    f"DECISIONS.md:{entry['line']}: entry dec:{slug} missing required field '- **{field}:**'"
                )
        if known_ids is not None:
            for ref_line, pid in entry["refs"]:
                if pid == "domain.slug":
                    continue
                if not ID_RE.match(pid) or pid not in known_ids:
                    errors.append(
                        f"DECISIONS.md:{ref_line}: unknown policy reference [policy:{pid}]"
                    )
    return errors


def add_decision(
    repo: Path,
    title: str,
    context: str,
    decision: str,
    risk_and_ref: str,
    *,
    slug: str | None = None,
    entry_date: str | None = None,
    policy_refs: list[str] | None = None,
    policy_root: Path | None = None,
) -> str:
    decisions_path = repo / "DECISIONS.md"
    if decisions_path.is_symlink():
        raise ValueError(f"{decisions_path}: refuses writing through a symlink")

    resolved_slug = slug or _slugify(title)
    if not re.match(r"^[a-z0-9][a-z0-9-]*$", resolved_slug):
        raise ValueError(f"invalid slug {resolved_slug!r}; use lowercase alphanumeric and hyphens")

    resolved_date = entry_date or date.today().isoformat()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", resolved_date):
        raise ValueError(f"invalid date {resolved_date!r}; expected YYYY-MM-DD")

    known_ids = _known_policy_ids(_resolve_policy_root(repo, policy_root))
    all_refs = list(policy_refs or [])
    for text_field in (context, decision, risk_and_ref):
        for rm in REF_RE.finditer(text_field):
            all_refs.append(rm.group(1))
    for pid in all_refs:
        if not ID_RE.match(pid):
            raise ValueError(f"invalid policy ID syntax: {pid!r}")
        if known_ids is not None and pid not in known_ids:
            raise ValueError(f"unknown policy ID: {pid!r}")

    ctx_line = context.strip()
    if policy_refs:
        missing_tags = [
            f"`[policy:{pid}]`"
            for pid in policy_refs
            if f"[policy:{pid}]" not in ctx_line
            and f"[policy:{pid}]" not in decision
            and f"[policy:{pid}]" not in risk_and_ref
        ]
        if missing_tags:
            ctx_line = f"{ctx_line} ({', '.join(missing_tags)})"

    block = (
        f"## {resolved_date} — {title.strip()} (`dec:{resolved_slug}`)\n"
        f"- **Context:** {ctx_line}\n"
        f"- **Decision:** {decision.strip()}\n"
        f"- **Risk & ref:** {risk_and_ref.strip()}\n"
    )

    decisions_path.parent.mkdir(parents=True, exist_ok=True)
    lock_root = Path(os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache")) / "ai-behavior-policy" / "locks"
    lock_root.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(lock_root, 0o700)
    except OSError:
        pass
    lock_key = hashlib.sha256(str(decisions_path.resolve()).encode("utf-8")).hexdigest()[:16]
    lock_path = lock_root / f"decisions-{lock_key}.lock"
    lock_fh = open(lock_path, "a+", encoding="utf-8")
    try:
        if fcntl is not None:
            fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX)
        existing = decisions_path.read_text(encoding="utf-8") if decisions_path.exists() else DEFAULT_HEADER
        entries, _ = parse_entries(existing)
        if any(e["slug"] == resolved_slug for e in entries):
            return f"already recorded: dec:{resolved_slug}"

        first_entry_match = re.search(r"^## ", existing, re.MULTILINE)
        if first_entry_match:
            header = existing[: first_entry_match.start()].rstrip("\n")
            rest = existing[first_entry_match.start() :]
            updated = f"{header}\n\n{block}\n{rest}"
        else:
            updated = f"{existing.rstrip()}\n\n{block}"
        if not updated.endswith("\n"):
            updated += "\n"

        fd, tmp_name = tempfile.mkstemp(prefix=".DECISIONS.", dir=str(decisions_path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(updated)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp_name, decisions_path)
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
    finally:
        if fcntl is not None:
            fcntl.flock(lock_fh.fileno(), fcntl.LOCK_UN)
        lock_fh.close()

    return f"recorded: dec:{resolved_slug}"


def find_pending_preferences(
    roots: list[Path],
    *,
    max_depth: int = 4,
    prefs_path: Path | None = None,
    include_folded: bool = False,
) -> list[tuple[str, str, str, str]]:
    folded_text = prefs_path.read_text(encoding="utf-8") if (prefs_path and prefs_path.is_file()) else ""
    rows: list[tuple[str, str, str, str]] = []
    for root in roots:
        root = root.resolve()
        for dirpath, dirnames, filenames in os.walk(root):
            rel_parts = Path(dirpath).relative_to(root).parts
            if len(rel_parts) >= max_depth:
                dirnames[:] = []
            else:
                dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_DIRS]
            if "DECISIONS.md" not in filenames:
                continue
            dpath = Path(dirpath) / "DECISIONS.md"
            if dpath.is_symlink():
                continue
            entries, _ = parse_entries(dpath.read_text(encoding="utf-8"))
            for entry in entries:
                ref_ids = {pid for _, pid in entry["refs"]}
                if PENDING_PREFERENCE_ID not in ref_ids:
                    continue
                dec_id = f"dec:{entry['slug']}"
                if not include_folded and dec_id in folded_text:
                    continue
                rows.append((str(Path(dirpath)), entry["date"], dec_id, entry["title"]))
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage lightweight ADR entries in DECISIONS.md.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="Prepend a new ADR entry to DECISIONS.md.")
    p_add.add_argument("--repo", type=Path, default=Path("."), help="Target repository directory.")
    p_add.add_argument("--policy-root", type=Path, default=None, help="Policy repository root.")
    p_add.add_argument("--title", required=True, help="Short decision title.")
    p_add.add_argument("--slug", default=None, help="Optional explicit decision slug.")
    p_add.add_argument("--date", default=None, help="Optional YYYY-MM-DD date (default: today).")
    p_add.add_argument("--context", required=True, help="Context bullet text.")
    p_add.add_argument("--decision", required=True, help="Decision bullet text.")
    p_add.add_argument("--risk-and-ref", required=True, help="Risk & ref bullet text.")
    p_add.add_argument("--policy", action="append", default=[], help="Policy ID to cite (repeatable).")

    p_check = sub.add_parser("check", help="Validate DECISIONS.md formatting and policy ID references.")
    p_check.add_argument("--repo", type=Path, default=Path("."), help="Target repository directory.")
    p_check.add_argument("--policy-root", type=Path, default=None, help="Policy repository root.")

    p_list = sub.add_parser("list", help="List newest decision headings.")
    p_list.add_argument("--repo", type=Path, default=Path("."), help="Target repository directory.")
    p_list.add_argument("--limit", type=int, default=10, help="Maximum entries to show.")

    p_pend = sub.add_parser(
        "pending-preferences",
        help="Find DECISIONS.md entries tagged with [policy:auq.operator-preference-pending].",
    )
    p_pend.add_argument("--root", type=Path, action="append", default=[], help="Workspace root to scan.")
    p_pend.add_argument("--max-depth", type=int, default=4, help="Maximum directory depth.")
    p_pend.add_argument("--prefs", type=Path, default=None, help="Path to operator-preferences.md.")
    p_pend.add_argument("--all", action="store_true", help="Include entries already cited in prefs.")

    args = parser.parse_args(argv)
    if args.cmd == "add":
        try:
            msg = add_decision(
                args.repo.resolve(),
                args.title,
                args.context,
                args.decision,
                args.risk_and_ref,
                slug=args.slug,
                entry_date=args.date,
                policy_refs=args.policy,
                policy_root=args.policy_root,
            )
        except ValueError as exc:
            print(f"decision-log error: {exc}", file=sys.stderr)
            return 1
        print(msg)
        return 0

    if args.cmd == "check":
        errors = check_decisions_file(args.repo.resolve(), policy_root=args.policy_root)
        if errors:
            for err in errors:
                print(err, file=sys.stderr)
            return 1
        print(f"decision-log ok: {args.repo.resolve() / 'DECISIONS.md'}")
        return 0

    if args.cmd == "list":
        dpath = args.repo.resolve() / "DECISIONS.md"
        if not dpath.is_file():
            print("no DECISIONS.md found")
            return 0
        entries, _ = parse_entries(dpath.read_text(encoding="utf-8"))
        for e in entries[: args.limit]:
            print(f"{e['date']} — {e['title']} (`dec:{e['slug']}`)")
        return 0

    if args.cmd == "pending-preferences":
        roots = args.root or [Path(".").resolve()]
        for r in roots:
            if not r.is_dir():
                print(f"decision-log error: root directory not found: {r}", file=sys.stderr)
                return 2
        prefs = args.prefs
        if prefs is None:
            default_prefs = Path(__file__).resolve().parent.parent / "policy" / "operator-preferences.md"
            if default_prefs.is_file():
                prefs = default_prefs
        rows = find_pending_preferences(
            roots, max_depth=args.max_depth, prefs_path=prefs, include_folded=args.all
        )
        if not rows:
            print("no pending operator preferences")
            return 0
        for repo_str, edate, dec_id, title in rows:
            print(f"{repo_str}\t{edate}\t{dec_id}\t{title}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
