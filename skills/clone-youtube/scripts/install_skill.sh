#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

for PARENT in "$HOME/.gemini/config/skills" "$HOME/.claude/skills"; do
  mkdir -p "$PARENT"
  DST="$PARENT/clone-youtube"
  if [ "$REPO_ROOT" = "$DST" ]; then
    echo "[SKIP] Repo is already directly at $DST"
    continue
  fi
  rm -rf "$DST"
  ln -s "$REPO_ROOT" "$DST"
  echo "[INSTALLED] Symlinked: $DST -> $REPO_ROOT"
done
