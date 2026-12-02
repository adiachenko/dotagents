#!/usr/bin/env bash
set -euo pipefail
shopt -s nullglob

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_DIR="$HOME/.agents"

test -d "$SOURCE_DIR/skills"

mkdir -p "$REPO_DIR/instructions"
cp "$SOURCE_DIR/AGENTS.md" "$REPO_DIR/instructions/AGENTS.md"

rm -rf "$REPO_DIR/skills"
mkdir -p "$REPO_DIR/skills"

for src in "$SOURCE_DIR/skills"/*/; do
  [[ -f "$src/.shared" ]] || continue
  rsync -a --exclude='.shared' --exclude='.DS_Store' "$src" "$REPO_DIR/skills/$(basename "$src")/"
done
