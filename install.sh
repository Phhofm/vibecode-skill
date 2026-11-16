#!/usr/bin/env bash
# Install the vibecode skill into detected coding agents' skill directories.
# Usage: ./install.sh            # all detected agents
#        ./install.sh kilo claude opencode   # explicit targets
set -euo pipefail
cd "$(dirname "$0")"

SRC="vibecode"
VERSION=$(grep -m1 '^version:' "$SRC/SKILL.md" | awk '{print $2}')

declare -A TARGETS=(
  [kilo]="$HOME/.kilo/skills"
  [claude]="$HOME/.claude/skills"
  [opencode]="$HOME/.config/opencode/skills"
)

if [ $# -gt 0 ]; then SELECTED=("$@"); else SELECTED=(kilo claude opencode); fi

installed=()
for name in "${SELECTED[@]}"; do
  dir="${TARGETS[$name]:-}"
  if [ -z "$dir" ]; then echo "unknown target: $name (kilo|claude|opencode)"; exit 1; fi
  if [ -d "$(dirname "$dir")" ]; then
    mkdir -p "$dir"
    rm -rf "$dir/$SRC"
    cp -r "$SRC" "$dir/$SRC"
    installed+=("$name -> $dir/$SRC")
  else
    echo "skip $name: $(dirname "$dir") not found (agent not installed)"
  fi
done

echo "vibecode v$VERSION installed:"
printf '  %s\n' "${installed[@]:-none - no agent dirs found}"
