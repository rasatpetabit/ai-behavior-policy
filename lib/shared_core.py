"""Render always-loaded Layer 1 prompts from prompts/shared-core.md + prompts/dev-core.md."""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import re
import sys
import tempfile

from lib.policy_ids import ID_RE, SHARED_CORE_COVERS_RE

DEFAULT_POLICY_DIR = "~/.ai-behavior-policy"
SHARED_CORE_REL = Path("prompts/shared-core.md")
DEV_CORE_REL = Path("prompts/dev-core.md")
RENDERED_AGENTS_REL = Path("prompts/AGENTS.md")
CODEX_AGENTS_REL = Path("prompts/codex/AGENTS.md")

SLOT_MARKER = "<!-- SHARED_CORE_SLOT -->"
BEGIN_FENCE_RE = re.compile(r"^<!-- BEGIN SHARED CORE \(sha256:([0-9a-f]{12})\) -->$", re.MULTILINE)
END_FENCE = "<!-- END SHARED CORE -->"


def _normalize_lf(text: str, label: str) -> str:
    if "\r" in text:
        raise ValueError(f"{label}: CRLF line endings are not permitted; use LF only")
    return text


def parse_shared_core(text: str, label: str = "prompts/shared-core.md") -> tuple[list[str], str, str]:
    """Return (covered_ids, body, sha256_12) from shared-core.md."""
    text = _normalize_lf(text, label)
    m = SHARED_CORE_COVERS_RE.match(text)
    if not m:
        raise ValueError(f"{label}: must begin with <!-- shared-core-covers: ... -->")
    covered = [item.strip() for item in m.group(1).split(",") if item.strip()]
    if not covered:
        raise ValueError(f"{label}: shared-core-covers list must not be empty")
    for pid in covered:
        if not ID_RE.match(pid):
            raise ValueError(f"{label}: invalid policy ID in shared-core-covers: {pid!r}")
    body = text[m.end() :].strip("\n")
    if not body.strip():
        raise ValueError(f"{label}: body must not be empty")
    if "<!-- BEGIN SHARED CORE" in body or END_FENCE in body:
        raise ValueError(f"{label}: body must not contain SHARED CORE fence markers")
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()[:12]
    return covered, body, digest


def format_fenced_core(body: str, digest: str) -> str:
    return f"<!-- BEGIN SHARED CORE (sha256:{digest}) -->\n{body}\n{END_FENCE}"


def render_agents_md(dev_core_text: str, fenced_core: str, policy_dir: str = DEFAULT_POLICY_DIR) -> str:
    dev_core_text = _normalize_lf(dev_core_text, "prompts/dev-core.md")
    count = dev_core_text.count(SLOT_MARKER)
    if count != 1:
        raise ValueError(f"prompts/dev-core.md: expected exactly 1 {SLOT_MARKER}, found {count}")
    rendered = dev_core_text.replace(SLOT_MARKER, fenced_core, 1)
    if policy_dir != DEFAULT_POLICY_DIR:
        rendered = rendered.replace(DEFAULT_POLICY_DIR, policy_dir)
    if not rendered.endswith("\n"):
        rendered += "\n"
    return rendered


def splice_fenced_core(target_text: str, fenced_core: str, label: str) -> str:
    target_text = _normalize_lf(target_text, label)
    begin_matches = list(BEGIN_FENCE_RE.finditer(target_text))
    if len(begin_matches) != 1:
        raise ValueError(f"{label}: expected exactly 1 BEGIN SHARED CORE fence, found {len(begin_matches)}")
    end_idx = target_text.find(END_FENCE)
    if end_idx == -1 or target_text.count(END_FENCE) != 1:
        raise ValueError(f"{label}: expected exactly 1 {END_FENCE} marker")
    begin_start = begin_matches[0].start()
    if end_idx < begin_matches[0].end():
        raise ValueError(f"{label}: END SHARED CORE appears before BEGIN SHARED CORE")
    end_after = end_idx + len(END_FENCE)
    result = target_text[:begin_start] + fenced_core + target_text[end_after:]
    if not result.endswith("\n"):
        result += "\n"
    return result


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def approx_tokens(text: str) -> int:
    return max(1, (len(text) + 3) // 4)


def check_root(root: Path, policy_dir: str = DEFAULT_POLICY_DIR) -> tuple[str, list[str]]:
    errors: list[str] = []
    shared_path = root / SHARED_CORE_REL
    dev_path = root / DEV_CORE_REL
    agents_path = root / RENDERED_AGENTS_REL
    codex_path = root / CODEX_AGENTS_REL

    if not shared_path.is_file():
        return "", [f"missing {SHARED_CORE_REL}"]
    if not dev_path.is_file():
        return "", [f"missing {DEV_CORE_REL}"]

    try:
        _, body, digest = parse_shared_core(shared_path.read_text(encoding="utf-8"))
        fenced = format_fenced_core(body, digest)
        expected_agents = render_agents_md(dev_path.read_text(encoding="utf-8"), fenced, policy_dir=policy_dir)
    except ValueError as exc:
        return "", [str(exc)]

    if not agents_path.is_file():
        errors.append(f"missing rendered {RENDERED_AGENTS_REL} (run bin/render-core --write)")
    else:
        actual = agents_path.read_text(encoding="utf-8")
        if actual != expected_agents:
            errors.append(f"{RENDERED_AGENTS_REL} is out of date (run bin/render-core --write)")

    if codex_path.is_file():
        actual_codex = codex_path.read_text(encoding="utf-8")
        try:
            expected_codex = splice_fenced_core(actual_codex, fenced, str(CODEX_AGENTS_REL))
        except ValueError as exc:
            errors.append(str(exc))
        else:
            if actual_codex != expected_codex:
                errors.append(f"{CODEX_AGENTS_REL} SHARED CORE block is out of date (run bin/render-core --write)")

    return digest, errors


def write_root(root: Path, policy_dir: str = DEFAULT_POLICY_DIR) -> tuple[str, dict[str, int]]:
    shared_path = root / SHARED_CORE_REL
    dev_path = root / DEV_CORE_REL
    agents_path = root / RENDERED_AGENTS_REL
    codex_path = root / CODEX_AGENTS_REL

    _, body, digest = parse_shared_core(shared_path.read_text(encoding="utf-8"))
    fenced = format_fenced_core(body, digest)
    rendered_agents = render_agents_md(dev_path.read_text(encoding="utf-8"), fenced, policy_dir=policy_dir)
    _atomic_write(agents_path, rendered_agents)
    stats = {str(RENDERED_AGENTS_REL): approx_tokens(rendered_agents)}

    if codex_path.is_file():
        updated_codex = splice_fenced_core(
            codex_path.read_text(encoding="utf-8"), fenced, str(CODEX_AGENTS_REL)
        )
        _atomic_write(codex_path, updated_codex)
        stats[str(CODEX_AGENTS_REL)] = approx_tokens(updated_codex)

    return digest, stats


def _default_root() -> Path:
    return Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render or verify prompts/AGENTS.md and prompts/codex/AGENTS.md from prompts/shared-core.md."
    )
    parser.add_argument("--root", type=Path, default=_default_root(), help="Policy repository root.")
    parser.add_argument(
        "--policy-dir",
        default=DEFAULT_POLICY_DIR,
        help=f"Policy directory path to embed in rendered links (default: {DEFAULT_POLICY_DIR}).",
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Verify rendered outputs match sources.")
    mode.add_argument("--write", action="store_true", help="Render and write prompts/AGENTS.md and codex overlay.")
    mode.add_argument("--print-core", action="store_true", help="Print the fenced SHARED CORE block to stdout.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if args.print_core:
        shared_path = root / SHARED_CORE_REL
        try:
            _, body, digest = parse_shared_core(shared_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"render-core error: {exc}", file=sys.stderr)
            return 1
        print(format_fenced_core(body, digest))
        return 0

    if args.write:
        try:
            digest, stats = write_root(root, policy_dir=args.policy_dir)
        except (OSError, ValueError) as exc:
            print(f"render-core error: {exc}", file=sys.stderr)
            return 1
        summary = ", ".join(f"{k} (~{v} tokens)" for k, v in stats.items())
        print(f"render-core wrote sha256:{digest}: {summary}")
        return 0

    digest, errors = check_root(root, policy_dir=args.policy_dir)
    if errors:
        for err in errors:
            print(f"render-core error: {err}", file=sys.stderr)
        return 1
    print(f"render-core ok: shared-core sha256:{digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
