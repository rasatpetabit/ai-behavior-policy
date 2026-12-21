"""Validate and list [policy:<domain>.<slug>] anchors and references."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys

ALLOWED_DOMAINS: frozenset[str] = frozenset(
    {
        "auth",
        "auq",
        "change",
        "decision",
        "dispatch",
        "evidence",
        "meta",
        "plan",
        "review",
        "sec",
        "source",
        "turn",
        "work",
    }
)

DECL_LINE_RE = re.compile(r"^`\[policy:([^\]]+)\]`\s*$")
ID_RE = re.compile(r"^[a-z][a-z0-9-]*\.[a-z0-9][a-z0-9-]*$")
REF_RE = re.compile(r"\[policy:([a-zA-Z0-9_.-]+)\]")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
SHARED_CORE_COVERS_RE = re.compile(r"<!--\s*shared-core-covers:\s*(.*?)\s*-->", re.DOTALL)
EXAMPLE_PLACEHOLDER_IDS: frozenset[str] = frozenset({"domain.slug"})


@dataclass(frozen=True)
class PolicyDecl:
    policy_id: str
    rel_path: str
    line: int
    heading: str


@dataclass(frozen=True)
class RetiredEntry:
    policy_id: str
    retired_date: str
    replacement: str
    reason: str
    line: int


def _iter_non_fenced_lines(text: str):
    in_fence = False
    fence_char = ""
    fence_len = 0
    for idx, line in enumerate(text.splitlines(), start=1):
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
        if not in_fence:
            yield idx, line


def load_retired(root: Path) -> tuple[dict[str, RetiredEntry], list[str]]:
    retired_path = root / "policy" / "retired-ids.tsv"
    entries: dict[str, RetiredEntry] = {}
    errors: list[str] = []
    if not retired_path.exists():
        return entries, errors

    lines = retired_path.read_text(encoding="utf-8").splitlines()
    for idx, raw in enumerate(lines, start=1):
        if idx == 1 and raw.startswith("id\t"):
            continue
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        cols = raw.split("\t")
        if len(cols) != 4:
            errors.append(
                f"policy/retired-ids.tsv:{idx}: expected 4 tab-separated columns, got {len(cols)}"
            )
            continue
        pid, rdate, repl, reason = [c.strip() for c in cols]
        if not ID_RE.match(pid):
            errors.append(f"policy/retired-ids.tsv:{idx}: invalid retired ID syntax {pid!r}")
            continue
        if pid in entries:
            errors.append(
                f"policy/retired-ids.tsv:{idx}: duplicate retired ID {pid!r} "
                f"(first at line {entries[pid].line})"
            )
            continue
        entries[pid] = RetiredEntry(
            policy_id=pid,
            retired_date=rdate,
            replacement=repl,
            reason=reason,
            line=idx,
        )
    return entries, errors


def scan_declarations(root: Path) -> tuple[dict[str, PolicyDecl], list[str]]:
    policy_dir = root / "policy"
    decls: dict[str, PolicyDecl] = {}
    errors: list[str] = []
    if not policy_dir.is_dir():
        errors.append(f"{policy_dir}: policy directory not found")
        return decls, errors

    for md_path in sorted(policy_dir.glob("*.md")):
        rel = md_path.relative_to(root).as_posix()
        text = md_path.read_text(encoding="utf-8")
        current_heading = ""
        for idx, line in _iter_non_fenced_lines(text):
            hm = HEADING_RE.match(line)
            if hm:
                current_heading = hm.group(2).strip()
                continue
            dm = DECL_LINE_RE.match(line)
            if not dm:
                continue
            pid = dm.group(1).strip()
            if not ID_RE.match(pid):
                errors.append(f"{rel}:{idx}: invalid policy ID syntax {pid!r}")
                continue
            domain = pid.split(".", 1)[0]
            if domain not in ALLOWED_DOMAINS:
                errors.append(
                    f"{rel}:{idx}: unknown policy domain {domain!r} in {pid!r}"
                )
                continue
            if pid in decls:
                prev = decls[pid]
                errors.append(
                    f"{rel}:{idx}: duplicate active policy ID {pid!r} "
                    f"(first at {prev.rel_path}:{prev.line})"
                )
                continue
            decls[pid] = PolicyDecl(
                policy_id=pid,
                rel_path=rel,
                line=idx,
                heading=current_heading,
            )
    return decls, errors


def check_references_in_file(
    path: Path,
    root: Path,
    known_ids: frozenset[str],
) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return errors
    try:
        rel = path.relative_to(root).as_posix()
    except ValueError:
        rel = str(path)
    text = path.read_text(encoding="utf-8")
    for idx, line in _iter_non_fenced_lines(text):
        for match in REF_RE.finditer(line):
            pid = match.group(1)
            if pid in EXAMPLE_PLACEHOLDER_IDS or pid == "...":
                continue
            if not ID_RE.match(pid):
                errors.append(f"{rel}:{idx}: malformed policy reference [policy:{pid}]")
                continue
            if pid not in known_ids:
                errors.append(f"{rel}:{idx}: unknown policy reference [policy:{pid}]")
    if path.name == "shared-core.md":
        m = SHARED_CORE_COVERS_RE.search(text)
        if m:
            raw_ids = [item.strip() for item in m.group(1).split(",") if item.strip()]
            for pid in raw_ids:
                if pid not in known_ids:
                    errors.append(f"{rel}: shared-core-covers references unknown policy ID {pid!r}")
    return errors


def check_root(root: Path, extra_files: list[Path] | None = None) -> tuple[dict[str, PolicyDecl], list[str]]:
    decls, errors = scan_declarations(root)
    retired, retired_errors = load_retired(root)
    errors.extend(retired_errors)

    for pid, r_entry in retired.items():
        if pid in decls:
            d = decls[pid]
            errors.append(
                f"policy/retired-ids.tsv:{r_entry.line}: ID {pid!r} is both retired and "
                f"active at {d.rel_path}:{d.line}"
            )

    known_ids = frozenset(set(decls.keys()) | set(retired.keys()))
    targets: list[Path] = []
    policy_dir = root / "policy"
    if policy_dir.is_dir():
        targets.extend(sorted(policy_dir.glob("*.md")))
    prompts_dir = root / "prompts"
    if prompts_dir.is_dir():
        targets.extend(sorted(prompts_dir.rglob("*.md")))
    for root_doc in ("DECISIONS.md", "AGENTS.md", "README.md", "INTENT.md"):
        p = root / root_doc
        if p.is_file():
            targets.append(p)
    if extra_files:
        for p in extra_files:
            resolved = p if p.is_absolute() else (root / p)
            if resolved not in targets:
                targets.append(resolved)

    for target in targets:
        errors.extend(check_references_in_file(target, root, known_ids))

    return decls, errors


def _default_root() -> Path:
    return Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="List or validate [policy:<domain>.<slug>] declarations and references."
    )
    parser.add_argument("--root", type=Path, default=_default_root(), help="Policy repository root.")
    parser.add_argument("--list", action="store_true", help="List all active policy IDs.")
    parser.add_argument("--check", action="store_true", help="Validate declarations and references.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("files", nargs="*", type=Path, help="Extra files to check for references.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    do_list = args.list
    do_check = args.check or not do_list

    if do_list:
        decls, errors = scan_declarations(root)
        if errors:
            for err in errors:
                print(err, file=sys.stderr)
            return 1
        if args.json:
            payload = [
                {
                    "id": d.policy_id,
                    "path": d.rel_path,
                    "line": d.line,
                    "heading": d.heading,
                }
                for d in sorted(decls.values(), key=lambda x: x.policy_id)
            ]
            print(json.dumps(payload, indent=2))
        else:
            for d in sorted(decls.values(), key=lambda x: x.policy_id):
                print(f"{d.policy_id:<36} {d.rel_path}:{d.line}  ({d.heading})")
        return 0

    if do_check:
        decls, errors = check_root(root, extra_files=args.files)
        if args.json:
            for err in errors:
                print(json.dumps({"error": err}))
            if not errors:
                print(json.dumps({"ok": True, "active_ids": len(decls)}))
        else:
            for err in errors:
                print(err, file=sys.stderr)
            if not errors:
                print(f"policy-ids ok: {len(decls)} active IDs verified")
        return 1 if errors else 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
