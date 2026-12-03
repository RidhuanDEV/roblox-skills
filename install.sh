#!/usr/bin/env bash
# Installs every GameDev skill (gamedev-*/SKILL.md) into the user skill folders of Claude Code, Codex,
# Gemini CLI and Antigravity. Only gamedev-* folders are replaced; other skills are left alone.
#
# The install is transactional: every skill is staged and verified first, then swapped in by rename.
# Any failure restores the previous folders in every root already changed.
#
# Usage: ./install.sh [--dry-run] [--target claude|codex|agents|gemini|gemini-config|all]...
set -euo pipefail

usage() { echo "usage: $0 [--dry-run] [--target claude|codex|agents|gemini|gemini-config|all]..." >&2; exit 2; }

DRY_RUN=0
SELECTED=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --target) [[ $# -ge 2 ]] || usage; SELECTED+=("$2"); shift ;;
    -h|--help) usage ;;
    *) echo "error: unknown argument: $1" >&2; usage ;;
  esac
  shift
done
[[ ${#SELECTED[@]} -gt 0 ]] || SELECTED=(all)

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
FOLDERS=()
for SKILL_MD in "${SKILLS[@]}"; do FOLDERS+=("$(basename "$(dirname "$SKILL_MD")")"); done

TARGET_ROOTS=()
add_root() {
  local existing
  for existing in ${TARGET_ROOTS[@]+"${TARGET_ROOTS[@]}"}; do
    [[ "$existing" != "$1" ]] || return 0
  done
  TARGET_ROOTS+=("$1")
}
add_target() {
  case "$1" in
    gemini-config) add_root "$BASE_DIR/.gemini/config/skills" ;;
    gemini) add_root "$BASE_DIR/.gemini/skills" ;;
    claude) add_root "$CLAUDE_DIR/skills" ;;
    agents) add_root "$BASE_DIR/.agents/skills" ;;
    codex) add_root "$CODEX_DIR/skills" ;;
    *) echo "error: unknown target: $1" >&2; usage ;;
  esac
}
for NAME in "${SELECTED[@]}"; do
  if [[ "$NAME" == all ]]; then
    for EACH in gemini-config gemini claude agents codex; do add_target "$EACH"; done
  else
    add_target "$NAME"
  fi
done

if [[ -n "${GAMEDEV_PROFILE_ROOT:-}" ]]; then
  for ROOT in "${TARGET_ROOTS[@]}"; do
    ANCESTOR="$ROOT"
    while [[ "$ANCESTOR" != "$BASE_DIR" ]]; do
      [[ ! -L "$ANCESTOR" ]] || { echo "error: isolated profile contains a linked directory: $ANCESTOR" >&2; exit 1; }
      ANCESTOR="$(dirname "$ANCESTOR")"
    done
  done
fi

# Leftovers from an interrupted run hold the only copy of a previous install: never delete them here.
for ROOT in "${TARGET_ROOTS[@]}"; do
  for LEFTOVER in "$ROOT"/.gamedev-staging-* "$ROOT"/.gamedev-backup-*; do
    echo "error: an interrupted install left $LEFTOVER" >&2
    echo "       Restore any gamedev-* folder inside a .gamedev-backup-* directory to $ROOT, then remove both leftovers." >&2
    exit 1
  done
done

if [[ $DRY_RUN -eq 1 ]]; then
  for ROOT in "${TARGET_ROOTS[@]}"; do
    echo "Would sync ${#FOLDERS[@]} GameDev skills to: $ROOT"
    for FOLDER in "${FOLDERS[@]}"; do
      if [[ -L "$ROOT/$FOLDER" ]]; then echo "  replace link  $FOLDER"
      elif [[ -e "$ROOT/$FOLDER" ]]; then echo "  replace       $FOLDER"
      else echo "  install       $FOLDER"; fi
    done
  done
  echo "Dry run: nothing was changed."
  exit 0
fi

TXN="$(date +%Y%m%d%H%M%S)-$$"
FAIL_AT="${GAMEDEV_PROFILE_ROOT:+${GAMEDEV_TEST_FAIL_AFTER_SWAPS:-}}"  # test hook, isolated profiles only
SWAPS=()  # "root|folder", recorded before each swap starts
SWAP_COUNT=0
COMMITTED=0
ACTIVE_ROOTS=()  # physical skill roots staged by this run; aliased roots are skipped

# A placed folder is ours only if its staged copy has already been moved out of staging.
rollback() {
  local index entry root folder kept=0
  for (( index=${#SWAPS[@]}-1; index>=0; index-- )); do
    entry="${SWAPS[$index]}"
    root="${entry%%|*}"
    folder="${entry#*|}"
    if [[ ! -e "$root/.gamedev-staging-$TXN/$folder" ]] && [[ -e "$root/$folder" || -L "$root/$folder" ]]; then
      rm -rf "${root:?}/$folder"
    fi
    if [[ -e "$root/.gamedev-backup-$TXN/$folder" || -L "$root/.gamedev-backup-$TXN/$folder" ]]; then
      mv "$root/.gamedev-backup-$TXN/$folder" "$root/$folder"
    fi
  done
  for ROOT in ${ACTIVE_ROOTS[@]+"${ACTIVE_ROOTS[@]}"}; do
    rm -rf "$ROOT/.gamedev-staging-$TXN"
    if [[ -d "$ROOT/.gamedev-backup-$TXN" ]] && ! rmdir "$ROOT/.gamedev-backup-$TXN" 2>/dev/null; then
      echo "warning: kept $ROOT/.gamedev-backup-$TXN; it still holds part of the previous install" >&2
      kept=1
    fi
  done
  return $kept
}

on_exit() {
  local status=$?
  if [[ $COMMITTED -eq 0 ]]; then
    echo "error: install failed; restoring the previous GameDev skills" >&2
    if rollback; then
      echo "Rolled back. No GameDev skill folder was changed." >&2
    else
      echo "Rollback incomplete: restore the folders listed above by hand." >&2
    fi
  fi
  exit "$status"
}
trap on_exit EXIT
trap 'exit 130' INT TERM

# Phase 1: stage and verify every root. Nothing installed is touched yet.
for ROOT in "${TARGET_ROOTS[@]}"; do
  mkdir -p "$ROOT"
  STAGE="$ROOT/.gamedev-staging-$TXN"
  if [[ -e "$STAGE" ]]; then
    echo "Skipping $ROOT: it is the same folder as a root already staged"
    continue
  fi
  mkdir "$STAGE"
  ACTIVE_ROOTS+=("$ROOT")
  for FOLDER in "${FOLDERS[@]}"; do
    cp -R "$SCRIPT_DIR/$FOLDER" "$STAGE/$FOLDER"
    find "$STAGE/$FOLDER" -type d -name __pycache__ -prune -exec rm -rf {} +
    diff -rq -x __pycache__ "$SCRIPT_DIR/$FOLDER" "$STAGE/$FOLDER" >/dev/null ||
      { echo "error: staged copy of $FOLDER does not match the source" >&2; exit 1; }
    if [[ "$FOLDER" == gamedev-router ]]; then
      cp "$REGISTRY" "$STAGE/$FOLDER/registry.json"
      cmp -s "$REGISTRY" "$STAGE/$FOLDER/registry.json" || { echo "error: staged registry differs" >&2; exit 1; }
    fi
  done
done

# Phase 2: swap by rename. Each swap is recorded before it starts so a failure can be undone.
for ROOT in "${ACTIVE_ROOTS[@]}"; do
  BACKUP="$ROOT/.gamedev-backup-$TXN"
  mkdir "$BACKUP"
  for FOLDER in "${FOLDERS[@]}"; do
    if [[ -n "$FAIL_AT" && $SWAP_COUNT -ge $FAIL_AT ]]; then
      echo "error: injected failure after $SWAP_COUNT swaps" >&2
      exit 1
    fi
    SWAPS+=("$ROOT|$FOLDER")
    if [[ -e "$ROOT/$FOLDER" || -L "$ROOT/$FOLDER" ]]; then
      # mv on a symlink moves the link, never the folder it points to.
      mv "$ROOT/$FOLDER" "$BACKUP/$FOLDER"
    fi
    mv "$ROOT/.gamedev-staging-$TXN/$FOLDER" "$ROOT/$FOLDER"
    SWAP_COUNT=$((SWAP_COUNT + 1))
  done
done
COMMITTED=1

# Phase 3: the new install is in place everywhere; remove this run's staging and backups.
# rm -rf removes symlinks inside the backup as links; it never follows them.
for ROOT in "${ACTIVE_ROOTS[@]}"; do
  rmdir "$ROOT/.gamedev-staging-$TXN"
  rm -rf "$ROOT/.gamedev-backup-$TXN"
  echo "Synced ${#FOLDERS[@]} GameDev skills to: $ROOT"
done
echo "Done. Restart your agent so it picks up the skills."
