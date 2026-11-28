#!/usr/bin/env bash
# Installs every GameDev skill (gamedev-*/SKILL.md) into the user skill folders of Claude Code, Codex,
# Gemini CLI and Antigravity. Only gamedev-* folders are replaced; other skills are left alone.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
CODEX_DIR="${CODEX_HOME:-$HOME/.codex}"

shopt -s nullglob
SKILLS=("$SCRIPT_DIR"/gamedev-*/SKILL.md)
[ ${#SKILLS[@]} -gt 0 ] || { echo "error: no gamedev-* skill folders found in $SCRIPT_DIR" >&2; exit 1; }

TARGET_ROOTS=(
  "$HOME/.gemini/config/skills"
  "$HOME/.gemini/skills"
  "$CLAUDE_DIR/skills"
  "$HOME/.agents/skills"
  "$CODEX_DIR/skills"
)

for ROOT in "${TARGET_ROOTS[@]}"; do
  mkdir -p "$ROOT"
  for SKILL_MD in "${SKILLS[@]}"; do
    FOLDER="$(basename "$(dirname "$SKILL_MD")")"
    # rm on a symlink without a trailing slash removes the link, not its target.
    rm -rf "${ROOT:?}/$FOLDER"
    cp -R "$SCRIPT_DIR/$FOLDER" "$ROOT/$FOLDER"
  done
  echo "Synced ${#SKILLS[@]} GameDev skills to: $ROOT"
done
echo "Done. Restart your agent so it picks up the skills."
