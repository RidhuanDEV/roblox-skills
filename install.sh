#!/usr/bin/env bash
# Installs every GameDev skill (gamedev-*/SKILL.md) into the user skill folders of Claude Code, Codex,
# Gemini CLI and Antigravity. Only gamedev-* folders are replaced; other skills are left alone.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -n "${GAMEDEV_PROFILE_ROOT:-}" ]]; then
  [[ "$GAMEDEV_PROFILE_ROOT" == /* && -d "$GAMEDEV_PROFILE_ROOT" && ! -L "$GAMEDEV_PROFILE_ROOT" ]] ||
    { echo "error: GAMEDEV_PROFILE_ROOT must be an existing absolute directory" >&2; exit 1; }
  BASE_DIR="$(cd "$GAMEDEV_PROFILE_ROOT" && pwd -P)"
  [[ "$BASE_DIR" != / ]] || { echo "error: use a dedicated profile directory" >&2; exit 1; }
  CLAUDE_DIR="$BASE_DIR/.claude"
  CODEX_DIR="$BASE_DIR/.codex"
else
  BASE_DIR="$HOME"
  CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$BASE_DIR/.claude}"
  CODEX_DIR="${CODEX_HOME:-$BASE_DIR/.codex}"
fi

shopt -s nullglob
SKILLS=("$SCRIPT_DIR"/gamedev-*/SKILL.md)
[ ${#SKILLS[@]} -gt 0 ] || { echo "error: no gamedev-* skill folders found in $SCRIPT_DIR" >&2; exit 1; }
REGISTRY="$SCRIPT_DIR/registry/registry.json"
if [[ ! -f "$SCRIPT_DIR/gamedev-router/SKILL.md" || ! -f "$REGISTRY" ]]; then
  echo "error: the GameDev router and registry are required under $SCRIPT_DIR" >&2
  exit 1
fi

TARGET_ROOTS=(
  "$BASE_DIR/.gemini/config/skills"
  "$BASE_DIR/.gemini/skills"
  "$CLAUDE_DIR/skills"
  "$BASE_DIR/.agents/skills"
  "$CODEX_DIR/skills"
)

if [[ -n "${GAMEDEV_PROFILE_ROOT:-}" ]]; then
  for ROOT in "${TARGET_ROOTS[@]}"; do
    ANCESTOR="$ROOT"
    while [[ "$ANCESTOR" != "$BASE_DIR" ]]; do
      [[ ! -L "$ANCESTOR" ]] || { echo "error: isolated profile contains a linked directory: $ANCESTOR" >&2; exit 1; }
      ANCESTOR="$(dirname "$ANCESTOR")"
    done
  done
fi
for ROOT in "${TARGET_ROOTS[@]}"; do
  mkdir -p "$ROOT"
  for SKILL_MD in "${SKILLS[@]}"; do
    FOLDER="$(basename "$(dirname "$SKILL_MD")")"
    # rm on a symlink without a trailing slash removes the link, not its target.
    rm -rf "${ROOT:?}/$FOLDER"
    cp -R "$SCRIPT_DIR/$FOLDER" "$ROOT/$FOLDER"
    if [[ "$FOLDER" == gamedev-router ]]; then
      cp "$REGISTRY" "$ROOT/$FOLDER/registry.json"
    fi
  done
  echo "Synced ${#SKILLS[@]} GameDev skills to: $ROOT"
done
echo "Done. Restart your agent so it picks up the skills."
