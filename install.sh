#!/usr/bin/env bash
# Install the vibecode skill into detected coding agents' skill directories.
# Usage: ./install.sh            # all detected agents
#        ./install.sh kilo claude opencode pi codex   # explicit targets
#        ./install.sh --check    # report installed version + instruction blocks, exit 1 if stale/missing
set -euo pipefail
cd "$(dirname "$0")"

for cmd in grep awk cp rm mkdir dirname; do
  command -v "$cmd" >/dev/null 2>&1 || {
    echo "missing required tool: $cmd - run this script from WSL or Git Bash (see README)"
    exit 1
  }
done

SRC="vibecode"
VERSION=$(grep -m1 '^version:' "$SRC/SKILL.md" | awk '{print $2}')

# Target triple per agent: skills_dir|instruction_file|agent_root.
# Instruction file is loaded every session, making skill loading instructed
# instead of hoped-for (availability != invocation). Verified against agent
# docs: pi — docs.pi.dev/latest/configuration (agent dir ~/.pi/agent);
# codex — developers.openai.com/codex/skills (USER skills in ~/.agents/skills)
# and learn.chatgpt.com AGENTS.md guide (~/.codex/AGENTS.md).
_pick_candidate() {
  # $1 = pipe-separated candidate base dirs. First match wins:
  # 1) a candidate whose skills dir already exists (a real install),
  # 2) a candidate whose base dir exists (a configured home),
  # 3) the first candidate (created fresh for new setups).
  # Empty entries (unset env overrides) are skipped. Paths with spaces
  # survive: the candidates are iterated line-wise, never word-split.
  # The iteration runs in the main shell (no pipeline subshell): a
  # subshell's exit 0 stops only its own pipeline and the function
  # falls through — emitting the winner twice (found live).
  local c cands="$1"
  while [ -n "$cands" ]; do
    c="${cands%%|*}"
    if [ "$c" = "$cands" ]; then cands=""; fi
    cands="${cands#*|}"
    if [ -z "$c" ]; then continue; fi
    if [ -d "$c/skills" ]; then printf '%s\n' "$c"; return 0; fi
  done
  cands="$1"
  while [ -n "$cands" ]; do
    c="${cands%%|*}"
    if [ "$c" = "$cands" ]; then cands=""; fi
    cands="${cands#*|}"
    if [ -z "$c" ]; then continue; fi
    if [ -d "$c" ]; then printf '%s\n' "$c"; return 0; fi
  done
  printf '%s\n' "${1%%|*}"
}

target_info() {
  # Candidate lists are probed in order — LLM agents and distro
  # packages install their dirs in different locations (kilo lives at
  # ~/.config/kilo on some machines and ~/.kilo on others; found live
  # on a real machine 2026-12-02). Per-agent env overrides
  # (KILO_DIR, CLAUDE_DIR, ...) win over every candidate.
  local base
  case "$1" in
    kilo)     base=$(_pick_candidate "${KILO_DIR:+$KILO_DIR|}$HOME/.kilo|$HOME/.config/kilo");     echo "$base/skills|$base/AGENTS.md|$base" ;;
    claude)   base=$(_pick_candidate "${CLAUDE_DIR:+$CLAUDE_DIR|}$HOME/.claude");                  echo "$base/skills|$base/CLAUDE.md|$base" ;;
    opencode) base=$(_pick_candidate "${OPENCODE_DIR:+$OPENCODE_DIR|}$HOME/.config/opencode");     echo "$base/skills|$base/AGENTS.md|$base" ;;
    pi)       base=$(_pick_candidate "${PI_DIR:+$PI_DIR|}$HOME/.pi/agent");                        echo "$base/skills|$base/AGENTS.md|$base" ;;
    codex)    base=$(_pick_candidate "${CODEX_DIR:+$CODEX_DIR|}$HOME/.codex");                     echo "$HOME/.agents/skills|$base/AGENTS.md|$base" ;;
    *)        return 1 ;;
  esac
}

MARK_START="# >>> vibecode skill >>>"
MARK_END="# <<< vibecode skill <<<"

B0="vibecode skill: v$VERSION (this line updates on every ./install.sh run — if a loaded skill copy reports a different version, it is a stale session snapshot: read the skills-dir SKILL.md directly to reconcile)"
B1="For every coding task (feature, bugfix, refactor, review, debugging, design): first load and follow the **vibecode** skill — its SKILL.md is the operating rulebook."
B2="On overlap with other instruction files, vibecode's precedence applies (security > correctness > simplicity > brevity). The user in chat always wins."
# the backticks are markdown, intentionally inert in single quotes
# shellcheck disable=SC2016
B3='Existing repo? Read its progress/decision log (e.g. `DEVELOPMENT.md`) before planning — current state and open tasks live there, not in old chats. No log yet? Create one before starting.'

write_block() {
  printf '%s\n' "$MARK_START"
  printf '%s\n' "$B0"
  printf '%s\n' "$B1"
  printf '%s\n' "$B2"
  printf '%s\n' "$B3"
  printf '%s\n' "$MARK_END"
}

ensure_instruction() {
  local file="$1" tmp
  mkdir -p "$(dirname "$file")"
  if [ -f "$file" ] && grep -qF "$MARK_START" "$file"; then
    # refresh: replace the installer-owned block between the markers with the
    # current content, so block edits reach already-installed agents
    tmp="$file.tmp.$$"
    awk -v s="$MARK_START" -v e="$MARK_END" -v b0="$B0" -v b1="$B1" -v b2="$B2" -v b3="$B3" '
      $0 == s { print s; print b0; print b1; print b2; print b3; print e; skip = 1; next }
      skip && $0 == e { skip = 0; next }
      skip { next }
      { print }
    ' "$file" > "$tmp" && mv "$tmp" "$file"
  else
    printf '\n' >> "$file"
    write_block >> "$file"
  fi
}

check() {
  local fail=0 name dir instr root info iv
  echo "vibecode check (repo v$VERSION):"
  for name in "$@"; do
    if ! info=$(target_info "$name"); then
      echo "  $name: unknown target (kilo|claude|opencode|pi|codex)"; fail=1; continue
    fi
    IFS='|' read -r dir instr root <<< "$info"
    if [ ! -d "$root" ]; then echo "  $name: agent not installed - skipped"; continue; fi
    iv=$(grep -m1 '^version:' "$dir/$SRC/SKILL.md" 2>/dev/null | awk '{print $2}' || true)
    if [ ! -f "$dir/$SRC/SKILL.md" ]; then
      echo "  $name: skill missing ($dir/$SRC)"; fail=1
    elif [ "$iv" != "$VERSION" ]; then
      echo "  $name: stale (installed ${iv:-none}, repo v$VERSION) - re-run ./install.sh"; fail=1
    elif [ -f "$instr" ] && grep -qF "$MARK_START" "$instr" \
         && ! grep -qF "vibecode skill: v$VERSION" "$instr"; then
      echo "  $name: block version stale (block says another version than repo v$VERSION) - re-run ./install.sh"; fail=1
    elif ! grep -qF "$MARK_START" "$instr" 2>/dev/null; then
      echo "  $name: v$VERSION, instruction block missing ($instr) - re-run ./install.sh"; fail=1
    else
      echo "  $name: v$VERSION, block yes - OK"
    fi
  done
  return "$fail"
}

if [ $# -gt 0 ]; then SELECTED=("$@"); else SELECTED=(kilo claude opencode pi codex); fi

if [ "${SELECTED[0]}" = "--check" ]; then
  SELECTED=("${SELECTED[@]:1}")
  if [ ${#SELECTED[@]} -eq 0 ]; then SELECTED=(kilo claude opencode pi codex); fi
  rc=0
  check "${SELECTED[@]}" || rc=1
  exit "$rc"
fi

installed=()
for name in "${SELECTED[@]}"; do
  if ! info=$(target_info "$name"); then
    echo "unknown target: $name (kilo|claude|opencode|pi|codex)"; exit 1
  fi
  IFS='|' read -r dir instr root <<< "$info"
  if [ $# -gt 0 ]; then
    # Explicitly named host: install even on a machine where the agent
    # directory does not exist yet (the vibecode-harness bootstrap and
    # fresh setups rely on this — "install.sh kilo" means "install for
    # kilo", not "install for kilo if I already have it").
    mkdir -p "$root"
  fi
  if [ -d "$root" ]; then
    mkdir -p "$dir"
    rm -rf "${dir:?}/$SRC"
    cp -r "$SRC" "$dir/$SRC"
    ensure_instruction "$instr"
    installed+=("$name -> $dir/$SRC")
  else
    echo "skip $name: $root not found (agent not installed)"
  fi
done

echo "vibecode v$VERSION installed:"
printf '  %s\n' "${installed[@]:-none - no agent dirs found}"
