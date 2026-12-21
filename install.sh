#!/usr/bin/env bash
# Portable, zero-dependency installer for ai-behavior-policy (Pi, Claude Code, Codex).
# Safe by default: never silently overwrites unmanaged user files.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="$SCRIPT_DIR"
HARNESS=""
CODEX_MODE="embedded"
ACTION="install"
DRY_RUN=0
DO_BACKUP=0
MANAGED_MARKER_PREFIX="<!-- managed-by: ai-behavior-policy"

sha256_12() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum | awk '{print substr($1, 1, 12)}'
  else
    shasum -a 256 | awk '{print substr($1, 1, 12)}'
  fi
}

PI_DIR="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
CODEX_DIR="${CODEX_HOME:-$HOME/.codex}"
HOME_AGENTS="$HOME/AGENTS.md"

usage() {
  cat <<'EOF'
Usage: ./install.sh --harness <pi|claude|codex|all|comma-list> [options]

Options:
  --harness <target>        Required. One of: pi, claude, codex, all, or comma-separated (e.g. pi,claude)
  --dir <path>              Path to the ai-behavior-policy repository (default: directory of install.sh)
  --codex-mode <mode>       Codex install style: embedded (default, includes SHARED CORE) or pointer
  --dry-run                 Show planned changes without modifying any files
  --backup                  Back up pre-existing unmanaged target files to <dir>/.backups/<timestamp>/ before replacing
  --check                   Verify installed files, symlinks, and policy links for the selected harness(es)
  --uninstall               Remove only files/symlinks managed by ai-behavior-policy for the selected harness(es)
  -h, --help                Show this help

Environment overrides (optional):
  PI_CODING_AGENT_DIR       Pi agent directory (default: ~/.pi/agent)
  CLAUDE_CONFIG_DIR         Claude Code config directory (default: ~/.claude)
  CODEX_HOME                Codex home directory (default: ~/.codex)
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --harness)
      [ "$#" -ge 2 ] || { echo "Error: --harness requires a value" >&2; exit 2; }
      HARNESS="$2"
      shift 2
      ;;
    --dir)
      [ "$#" -ge 2 ] || { echo "Error: --dir requires a value" >&2; exit 2; }
      INSTALL_DIR="$2"
      shift 2
      ;;
    --codex-mode)
      [ "$#" -ge 2 ] || { echo "Error: --codex-mode requires a value" >&2; exit 2; }
      CODEX_MODE="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --backup)
      DO_BACKUP=1
      shift
      ;;
    --check)
      ACTION="check"
      shift
      ;;
    --uninstall)
      ACTION="uninstall"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [ -z "$HARNESS" ]; then
  echo "Error: --harness is required (pi, claude, codex, or all)." >&2
  usage >&2
  exit 2
fi

case "$CODEX_MODE" in
  embedded|pointer) ;;
  *)
    echo "Error: --codex-mode must be 'embedded' or 'pointer' (got: $CODEX_MODE)" >&2
    exit 2
    ;;
esac

# Resolve INSTALL_DIR cleanly.
if [ ! -d "$INSTALL_DIR" ]; then
  echo "Error: policy repository directory not found: $INSTALL_DIR" >&2
  exit 1
fi
INSTALL_DIR="$(cd "$INSTALL_DIR" && pwd)"

if [ ! -f "$INSTALL_DIR/policy/index.md" ] || [ ! -f "$INSTALL_DIR/prompts/AGENTS.md" ]; then
  echo "Error: $INSTALL_DIR does not look like an ai-behavior-policy checkout (missing policy/index.md or prompts/AGENTS.md)" >&2
  exit 1
fi

# Determine path string to embed into installed prompt links.
DEFAULT_DIR="$HOME/.ai-behavior-policy"
if [ "$INSTALL_DIR" = "$DEFAULT_DIR" ]; then
  POLICY_LINK_ROOT="~/.ai-behavior-policy"
else
  POLICY_LINK_ROOT="$INSTALL_DIR"
fi

USE_PI=0
USE_CLAUDE=0
USE_CODEX=0

IFS=',' read -r -a HARNESS_LIST <<< "$HARNESS"
for item in "${HARNESS_LIST[@]}"; do
  case "$item" in
    pi) USE_PI=1 ;;
    claude) USE_CLAUDE=1 ;;
    codex) USE_CODEX=1 ;;
    all) USE_PI=1; USE_CLAUDE=1; USE_CODEX=1 ;;
    *)
      echo "Error: unsupported harness '$item' (expected pi, claude, codex, or all)" >&2
      exit 2
      ;;
  esac
done

BACKUP_STAMP=""
BACKUP_ROOT=""

ensure_backup_dir() {
  if [ -z "$BACKUP_STAMP" ]; then
    BACKUP_STAMP="$(date -u +%Y%m%dT%H%M%SZ)-$$"
    BACKUP_ROOT="$INSTALL_DIR/.backups/$BACKUP_STAMP"
  fi
  mkdir -p "$BACKUP_ROOT"
}

prune_backups() {
  local base="$INSTALL_DIR/.backups"
  [ -d "$base" ] || return 0
  local count=0
  local entry
  while IFS= read -r entry; do
    [ -n "$entry" ] || continue
    count=$((count + 1))
    if [ "$count" -gt 3 ]; then
      rm -rf "$base/$entry"
    fi
  done < <(ls -1t "$base" 2>/dev/null || true)
}

backup_existing() {
  local target="$1"
  ensure_backup_dir
  local safe_name
  safe_name="${target#"$HOME"/}"
  safe_name="${safe_name#/}"
  local dest="$BACKUP_ROOT/$safe_name"
  mkdir -p "$(dirname "$dest")"
  mv "$target" "$dest"
  echo "backup: $target -> $dest"
}

render_source_to_stdout() {
  local src="$1"
  local body_tmp
  body_tmp="$(mktemp)"
  if [ "$POLICY_LINK_ROOT" = "~/.ai-behavior-policy" ]; then
    cat "$src" > "$body_tmp"
  else
    awk -v old="~/.ai-behavior-policy" -v rep="$POLICY_LINK_ROOT" '{
      out = ""
      rest = $0
      while ((idx = index(rest, old)) > 0) {
        out = out substr(rest, 1, idx - 1) rep
        rest = substr(rest, idx + length(old))
      }
      print out rest
    }' "$src" > "$body_tmp"
  fi
  local digest
  digest="$(sha256_12 < "$body_tmp")"
  cat "$body_tmp"
  printf '\n%s sha256:%s -->\n' "$MANAGED_MARKER_PREFIX" "$digest"
  rm -f "$body_tmp"
}

is_managed_file() {
  local target="$1"
  [ -f "$target" ] && [ ! -L "$target" ] || return 1
  local last_line
  last_line="$(tail -n 1 "$target")"
  local stamped
  stamped="$(printf '%s\n' "$last_line" | sed -n 's/^<!-- managed-by: ai-behavior-policy sha256:\([0-9a-f]\{12\}\) -->$/\1/p')"
  [ -n "$stamped" ] || return 1
  local actual
  actual="$(awk 'NR > 1 { print prev } { prev = $0 }' "$target" | awk 'NR > 1 { print prev } { prev = $0 }' | sha256_12)"
  # Strip the trailing blank separator line and marker line to match rendered body_tmp.
  if [ "$actual" = "$stamped" ]; then
    return 0
  fi
  return 1
}

has_managed_marker_any() {
  local target="$1"
  [ -f "$target" ] && [ ! -L "$target" ] && grep -Fq "$MANAGED_MARKER_PREFIX" "$target"
}

CONFLICTS=0

install_rendered_file() {
  local src="$1"
  local target="$2"
  local tmp
  tmp="$(mktemp)"
  render_source_to_stdout "$src" > "$tmp"

  if [ -e "$target" ] || [ -L "$target" ]; then
    if [ -f "$target" ] && [ ! -L "$target" ] && cmp -s "$tmp" "$target"; then
      echo "unchanged: $target"
      rm -f "$tmp"
      return 0
    fi
    if is_managed_file "$target"; then
      if [ "$DRY_RUN" -eq 1 ]; then
        echo "dry-run update: $target (from $src)"
      else
        mkdir -p "$(dirname "$target")"
        mv "$tmp" "$target"
        echo "updated: $target"
        return 0
      fi
      rm -f "$tmp"
      return 0
    fi
    # Unmanaged existing file or symlink.
    if [ "$DO_BACKUP" -eq 1 ]; then
      if [ "$DRY_RUN" -eq 1 ]; then
        echo "dry-run backup+install: $target (from $src)"
      else
        backup_existing "$target"
        mkdir -p "$(dirname "$target")"
        mv "$tmp" "$target"
        echo "installed: $target"
        return 0
      fi
      rm -f "$tmp"
      return 0
    else
      if has_managed_marker_any "$target"; then
        echo "conflict: $target has local edits since it was installed by ai-behavior-policy (re-run with --backup to archive your changes before replacing)" >&2
      else
        echo "conflict: $target already exists and is not managed by ai-behavior-policy (re-run with --backup to archive and replace)" >&2
      fi
      CONFLICTS=$((CONFLICTS + 1))
      rm -f "$tmp"
      return 0
    fi
  fi

  if [ "$DRY_RUN" -eq 1 ]; then
    echo "dry-run create: $target (from $src)"
    rm -f "$tmp"
    return 0
  fi

  mkdir -p "$(dirname "$target")"
  mv "$tmp" "$target"
  echo "installed: $target"
}

install_symlink() {
  local link_target="$1"
  local dest="$2"

  if [ -L "$dest" ]; then
    local cur
    cur="$(readlink "$dest")"
    if [ "$cur" = "$link_target" ]; then
      echo "unchanged: $dest -> $link_target"
      return 0
    fi
  fi

  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ "$DO_BACKUP" -eq 1 ]; then
      if [ "$DRY_RUN" -eq 1 ]; then
        echo "dry-run backup+symlink: $dest -> $link_target"
        return 0
      fi
      backup_existing "$dest"
    else
      echo "conflict: $dest already exists and does not point to $link_target (re-run with --backup to archive and replace)" >&2
      CONFLICTS=$((CONFLICTS + 1))
      return 0
    fi
  fi

  if [ "$DRY_RUN" -eq 1 ]; then
    echo "dry-run symlink: $dest -> $link_target"
    return 0
  fi

  mkdir -p "$(dirname "$dest")"
  ln -s "$link_target" "$dest"
  echo "symlinked: $dest -> $link_target"
}

check_policy_refs_in_file() {
  local file="$1"
  local failed=0
  local matched=0
  local prefix="$POLICY_LINK_ROOT/policy/"
  local rel_target
  while IFS= read -r rel_target; do
    [ -n "$rel_target" ] || continue
    matched=$((matched + 1))
    local clean="${rel_target%%#*}"
    local resolved="$INSTALL_DIR/policy/$clean"
    if [ ! -e "$resolved" ]; then
      echo "check fail: $file references missing policy file policy/$clean (expected: $resolved)" >&2
      failed=1
    fi
  done < <(awk -v prefix="$prefix" '{
    rest = $0
    while ((idx = index(rest, prefix)) > 0) {
      rest = substr(rest, idx + length(prefix))
      if (match(rest, /^[A-Za-z0-9._#-]+/)) {
        print substr(rest, 1, RLENGTH)
        rest = substr(rest, RLENGTH + 1)
      }
    }
  }' "$file" 2>/dev/null | sort -u || true)
  if [ "$matched" -eq 0 ]; then
    echo "check fail: $file contains no policy references rooted at $prefix (wrong --dir or stale install)" >&2
    failed=1
  fi
  if [ "$POLICY_LINK_ROOT" != "~/.ai-behavior-policy" ] && grep -Fq "~/.ai-behavior-policy/policy/" "$file"; then
    echo "check fail: $file still references ~/.ai-behavior-policy/policy/ instead of $prefix" >&2
    failed=1
  fi
  return "$failed"
}

check_managed_installed_file() {
  local file="$1"
  local src="$2"
  local failed=0
  if [ ! -f "$file" ]; then
    echo "check fail: missing $file" >&2
    return 1
  fi
  if ! is_managed_file "$file"; then
    echo "check fail: $file is missing the ai-behavior-policy managed marker" >&2
    failed=1
  fi
  local tmp
  tmp="$(mktemp)"
  render_source_to_stdout "$src" > "$tmp"
  if ! cmp -s "$tmp" "$file"; then
    echo "check fail: $file differs from rendered source $src for policy root $POLICY_LINK_ROOT" >&2
    failed=1
  fi
  rm -f "$tmp"
  check_policy_refs_in_file "$file" || failed=1
  return "$failed"
}

run_check() {
  local errors=0

  check_managed_installed_file "$HOME_AGENTS" "$INSTALL_DIR/prompts/AGENTS.md" || errors=$((errors + 1))

  if [ "$USE_PI" -eq 1 ]; then
    local pi_append="$PI_DIR/APPEND_SYSTEM.md"
    local pi_agents="$PI_DIR/AGENTS.md"
    if [ ! -e "$pi_append" ]; then
      echo "check fail: missing $pi_append" >&2
      errors=$((errors + 1))
    elif [ ! -L "$pi_append" ]; then
      echo "check fail: $pi_append must be a symlink to $HOME_AGENTS" >&2
      errors=$((errors + 1))
    else
      local link_dst
      link_dst="$(readlink "$pi_append")"
      if [ "$link_dst" != "$HOME_AGENTS" ]; then
        echo "check fail: $pi_append points to $link_dst instead of $HOME_AGENTS" >&2
        errors=$((errors + 1))
      fi
    fi
    check_managed_installed_file "$pi_agents" "$INSTALL_DIR/prompts/pi/AGENTS.md" || errors=$((errors + 1))
  fi

  if [ "$USE_CLAUDE" -eq 1 ]; then
    local claude_md="$CLAUDE_DIR/CLAUDE.md"
    if [ -f "$claude_md" ]; then
      local first_line
      first_line="$(head -n 1 "$claude_md")"
      if [ "$first_line" != "@~/AGENTS.md" ]; then
        echo "check fail: $claude_md line 1 must be '@~/AGENTS.md' (got: '$first_line')" >&2
        errors=$((errors + 1))
      fi
    fi
    check_managed_installed_file "$claude_md" "$INSTALL_DIR/prompts/claude/CLAUDE.md" || errors=$((errors + 1))
  fi

  if [ "$USE_CODEX" -eq 1 ]; then
    local codex_md="$CODEX_DIR/AGENTS.md"
    local codex_src="$INSTALL_DIR/prompts/codex/AGENTS.md"
    if [ "$CODEX_MODE" = "pointer" ]; then
      codex_src="$INSTALL_DIR/prompts/codex/AGENTS.pointer.md"
    fi
    if [ -f "$codex_md" ] && [ "$CODEX_MODE" = "embedded" ] && ! grep -Fq "<!-- BEGIN SHARED CORE" "$codex_md"; then
      echo "check fail: $codex_md missing embedded SHARED CORE block (pass --codex-mode pointer if pointer mode was intended)" >&2
      errors=$((errors + 1))
    fi
    check_managed_installed_file "$codex_md" "$codex_src" || errors=$((errors + 1))
  fi

  if [ "$errors" -gt 0 ]; then
    echo "check failed with $errors error(s)" >&2
    return 1
  fi
  echo "check ok: ai-behavior-policy verified for harness=$HARNESS (policy root: $INSTALL_DIR/policy)"
  return 0
}

remove_if_managed_file() {
  local target="$1"
  if [ ! -e "$target" ] && [ ! -L "$target" ]; then
    echo "absent: $target"
    return 0
  fi
  if is_managed_file "$target"; then
    if [ "$DRY_RUN" -eq 1 ]; then
      echo "dry-run remove: $target"
    else
      rm -f "$target"
      echo "removed: $target"
    fi
  else
    echo "kept unmanaged: $target"
  fi
}

remove_if_managed_symlink() {
  local dest="$1"
  local expected_target="$2"
  if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$expected_target" ]; then
    if [ "$DRY_RUN" -eq 1 ]; then
      echo "dry-run remove symlink: $dest"
    else
      rm -f "$dest"
      echo "removed symlink: $dest"
    fi
  elif [ -e "$dest" ] || [ -L "$dest" ]; then
    echo "kept unmanaged: $dest"
  else
    echo "absent: $dest"
  fi
}

run_uninstall() {
  if [ "$USE_PI" -eq 1 ]; then
    remove_if_managed_symlink "$PI_DIR/APPEND_SYSTEM.md" "$HOME_AGENTS"
    remove_if_managed_file "$PI_DIR/AGENTS.md"
  fi
  if [ "$USE_CLAUDE" -eq 1 ]; then
    remove_if_managed_file "$CLAUDE_DIR/CLAUDE.md"
  fi
  if [ "$USE_CODEX" -eq 1 ]; then
    remove_if_managed_file "$CODEX_DIR/AGENTS.md"
  fi

  # Remove ~/AGENTS.md only if no other managed harness still uses it.
  local still_in_use=0
  if [ "$USE_PI" -eq 0 ] && { is_managed_file "$PI_DIR/AGENTS.md" || { [ -L "$PI_DIR/APPEND_SYSTEM.md" ] && [ "$(readlink "$PI_DIR/APPEND_SYSTEM.md")" = "$HOME_AGENTS" ]; }; }; then
    still_in_use=1
  fi
  if [ "$USE_CLAUDE" -eq 0 ] && is_managed_file "$CLAUDE_DIR/CLAUDE.md"; then
    still_in_use=1
  fi
  if [ "$USE_CODEX" -eq 0 ] && is_managed_file "$CODEX_DIR/AGENTS.md"; then
    still_in_use=1
  fi

  if [ "$still_in_use" -eq 0 ]; then
    remove_if_managed_file "$HOME_AGENTS"
  else
    echo "kept shared: $HOME_AGENTS (still used by another installed harness)"
  fi
}

run_install() {
  # Pre-flight check for conflicts before mutating anything.
  local pre_conflicts=0
  local targets_to_check=("$HOME_AGENTS")
  [ "$USE_PI" -eq 1 ] && targets_to_check+=("$PI_DIR/AGENTS.md")
  [ "$USE_CLAUDE" -eq 1 ] && targets_to_check+=("$CLAUDE_DIR/CLAUDE.md")
  [ "$USE_CODEX" -eq 1 ] && targets_to_check+=("$CODEX_DIR/AGENTS.md")

  if [ "$DO_BACKUP" -eq 0 ] && [ "$DRY_RUN" -eq 0 ]; then
    local t
    for t in "${targets_to_check[@]}"; do
      if { [ -e "$t" ] || [ -L "$t" ]; } && ! is_managed_file "$t"; then
        if has_managed_marker_any "$t"; then
          echo "conflict: $t has local edits since it was installed by ai-behavior-policy (re-run with --backup to archive your changes before replacing)" >&2
        else
          echo "conflict: $t already exists and is not managed by ai-behavior-policy (re-run with --backup to archive and replace)" >&2
        fi
        pre_conflicts=$((pre_conflicts + 1))
      fi
    done
    if [ "$USE_PI" -eq 1 ]; then
      local pi_append="$PI_DIR/APPEND_SYSTEM.md"
      if { [ -e "$pi_append" ] || [ -L "$pi_append" ]; }; then
        if ! { [ -L "$pi_append" ] && [ "$(readlink "$pi_append")" = "$HOME_AGENTS" ]; }; then
          echo "conflict: $pi_append already exists and does not point to $HOME_AGENTS (re-run with --backup to archive and replace)" >&2
          pre_conflicts=$((pre_conflicts + 1))
        fi
      fi
    fi
    if [ "$pre_conflicts" -gt 0 ]; then
      echo "Aborted without modifying any files ($pre_conflicts conflict(s))." >&2
      return 1
    fi
  fi

  install_rendered_file "$INSTALL_DIR/prompts/AGENTS.md" "$HOME_AGENTS"

  if [ "$USE_PI" -eq 1 ]; then
    install_symlink "$HOME_AGENTS" "$PI_DIR/APPEND_SYSTEM.md"
    install_rendered_file "$INSTALL_DIR/prompts/pi/AGENTS.md" "$PI_DIR/AGENTS.md"
  fi

  if [ "$USE_CLAUDE" -eq 1 ]; then
    install_rendered_file "$INSTALL_DIR/prompts/claude/CLAUDE.md" "$CLAUDE_DIR/CLAUDE.md"
  fi

  if [ "$USE_CODEX" -eq 1 ]; then
    if [ "$CODEX_MODE" = "pointer" ]; then
      install_rendered_file "$INSTALL_DIR/prompts/codex/AGENTS.pointer.md" "$CODEX_DIR/AGENTS.md"
    else
      install_rendered_file "$INSTALL_DIR/prompts/codex/AGENTS.md" "$CODEX_DIR/AGENTS.md"
    fi
  fi

  if [ "$DO_BACKUP" -eq 1 ] && [ "$DRY_RUN" -eq 0 ]; then
    prune_backups
  fi

  if [ "$CONFLICTS" -gt 0 ]; then
    return 1
  fi

  if [ "$DRY_RUN" -eq 0 ]; then
    echo "Done. Verify anytime with: $INSTALL_DIR/install.sh --check --harness $HARNESS --codex-mode $CODEX_MODE"
  fi
}

case "$ACTION" in
  install) run_install ;;
  check) run_check ;;
  uninstall) run_uninstall ;;
esac
