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

# Instruction file per agent — loaded every session, makes skill loading
# instructed instead of hoped-for (availability != invocation).
declare -A INSTRUCTIONS=(
  [kilo]="$HOME/.kilo/AGENTS.md"
  [claude]="$HOME/.claude/CLAUDE.md"
  [opencode]="$HOME/.config/opencode/AGENTS.md"
)

MARK_START="# >>> vibecode skill >>>"
MARK_END="# <<< vibecode skill <<<"

ensure_instruction() {
  local file="$1"
  if [ -f "$file" ] && grep -qF "$MARK_START" "$file"; then
    return 0
  fi
  mkdir -p "$(dirname "$file")"
  {
    printf '\n%s\n' "$MARK_START"
    printf '%s\n' "For every coding task (feature, bugfix, refactor, review, debugging, design): first load and follow the **vibecode** skill — its SKILL.md is the operating rulebook."
    printf '%s\n' "On overlap with other instruction files, vibecode's precedence applies (security > correctness > simplicity > brevity). The user in chat always wins."
    printf '%s\n' "$MARK_END"
  } >> "$file"
}

if [ $# -gt 0 ]; then SELECTED=("$@"); else SELECTED=(kilo claude opencode); fi

installed=()
for name in "${SELECTED[@]}"; do
  dir="${TARGETS[$name]:-}"
  if [ -z "$dir" ]; then echo "unknown target: $name (kilo|claude|opencode)"; exit 1; fi
  if [ -d "$(dirname "$dir")" ]; then
    mkdir -p "$dir"
    rm -rf "$dir/$SRC"
    cp -r "$SRC" "$dir/$SRC"
    ensure_instruction "${INSTRUCTIONS[$name]}"
    installed+=("$name -> $dir/$SRC")
  else
    echo "skip $name: $(dirname "$dir") not found (agent not installed)"
  fi
done

echo "vibecode v$VERSION installed:"
printf '  %s\n' "${installed[@]:-none - no agent dirs found}"
