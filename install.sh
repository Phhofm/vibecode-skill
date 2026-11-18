#!/usr/bin/env bash
# Install the vibecode skill into detected coding agents' skill directories.
# Usage: ./install.sh            # all detected agents
#        ./install.sh kilo claude opencode   # explicit targets
#        ./install.sh --check    # report installed version + instruction blocks, exit 1 if stale/missing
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

check() {
  local fail=0 name dir instr iv
  echo "vibecode check (repo v$VERSION):"
  for name in "$@"; do
    dir="${TARGETS[$name]:-}"
    if [ -z "$dir" ]; then echo "  $name: unknown target (kilo|claude|opencode)"; fail=1; continue; fi
    if [ ! -d "$(dirname "$dir")" ]; then echo "  $name: agent not installed - skipped"; continue; fi
    instr="${INSTRUCTIONS[$name]}"
    iv=$(grep -m1 '^version:' "$dir/$SRC/SKILL.md" 2>/dev/null | awk '{print $2}' || true)
    if [ ! -f "$dir/$SRC/SKILL.md" ]; then
      echo "  $name: skill missing ($dir/$SRC)"; fail=1
    elif [ "$iv" != "$VERSION" ]; then
      echo "  $name: stale (installed ${iv:-none}, repo v$VERSION) - re-run ./install.sh"; fail=1
    elif ! grep -qF "$MARK_START" "$instr" 2>/dev/null; then
      echo "  $name: v$VERSION, instruction block missing ($instr) - re-run ./install.sh"; fail=1
    else
      echo "  $name: v$VERSION, block yes - OK"
    fi
  done
  return "$fail"
}

if [ $# -gt 0 ]; then SELECTED=("$@"); else SELECTED=(kilo claude opencode); fi

if [ "${SELECTED[0]}" = "--check" ]; then
  SELECTED=("${SELECTED[@]:1}")
  if [ ${#SELECTED[@]} -eq 0 ]; then SELECTED=(kilo claude opencode); fi
  rc=0
  check "${SELECTED[@]}" || rc=1
  exit "$rc"
fi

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
