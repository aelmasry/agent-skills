#!/usr/bin/env bash
# Scan before publishing skills. Keep unrelated files and agent-managed skills.
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -I "$REPO_ROOT/scripts/skill_gate.py" "$@"
if (( $# )); then exit 0; fi

link_if_missing() {
  local source="$1" dest="$2"
  mkdir -p "$(dirname "$dest")"
  if [[ ! -e "$dest" && ! -L "$dest" ]]; then
    ln -s "$source" "$dest"
  fi
}

link_if_missing "$REPO_ROOT/references" "${CURSOR_SKILLS_DIR:-$HOME/.cursor/skills}/references"
link_if_missing "$REPO_ROOT/DISCUSSION-MODE.md" "$HOME/.agents/DISCUSSION-MODE.md"
if [[ ! -e "$HOME/.claude/CLAUDE.md" && ! -L "$HOME/.claude/CLAUDE.md" ]]; then
  mkdir -p "$HOME/.claude"
  printf '%s\n' '@~/.agents/DISCUSSION-MODE.md' > "$HOME/.claude/CLAUDE.md"
fi
