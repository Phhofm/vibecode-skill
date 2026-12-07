# Agent Setup Playbook

Wiring, verifying, updating, and removing the vibecode stack
(vibecode skill + polycheck) across coding agents. The bootstrap script
is the source of truth for all of it — do not hand-wire what it automates.

## Ground truth

- `bootstrap.sh` (in the vibecode-harness clone) installs and wires
  everything: it clones the skill repo, pipx-installs polycheck, and
  calls the skill's `install.sh` per agent. Idempotent — safe to rerun.
- Skill dirs are probed, not assumed: kilo uses `~/.kilo/skills` or
  `~/.config/kilo/skills` (whichever exists), claude uses
  `~/.claude/skills`, opencode `~/.config/opencode/skills`.
- polycheck init artifacts (global scope): kilo
  `~/.config/kilo/commands/polycheck.md` +
  `~/.config/kilo/agents/polycheck-reviewer.md`, opencode
  `~/.config/opencode/commands/polycheck.md` + `.../agents/polycheck-reviewer.md`,
  claude `~/.claude/skills/polycheck/SKILL.md` +
  `~/.claude/agents/polycheck-reviewer.md`.

## First setup

```
git clone https://github.com/Phhofm/vibecode-harness
cd vibecode-harness
./bootstrap.sh            # all detected agents; or: ./bootstrap.sh kilo claude
```

The bootstrap prints a completion block to paste into the agent. Do that
in a fresh agent window — the skill's instruction block is only loaded
by a new session.

## Verify

```
./bootstrap.sh --health --json   # machine-readable wiring report
cd <skill-clone> && ./install.sh --check <host>   # per-agent wiring check
```

`--health` reports per host: skill dir, instruction block, polycheck
config, hook. Anything `warn` names the fix.

## Add an agent later

`./bootstrap.sh kilo` (just the host name) — wires only that host,
leaves the rest untouched. Then verify with `--health --json`.

## Update

- `./bootstrap.sh --check-update` — is the harness clone behind
  origin/main? Informational only.
- `./bootstrap.sh --update` — re-fetch the skill, reinstall polycheck,
  restamp every wired agent. Run it, then open fresh agent windows.

## Uninstall

```
./bootstrap.sh --uninstall --dry-run   # the removal plan, removes nothing
./bootstrap.sh --uninstall --yes       # removes skill, polycheck, artifacts
```

Kept on purpose: `polycheck-reports/` and `polycheck-baseline*` (your
scan history). The MCP server entries in kilo.jsonc / opencode.jsonc /
.claude.json are NOT auto-edited — remove the `polycheck` block by hand
(JSONC editing in bash without python3 is fragile).

## Hard enforcement (hooks)

The harness ships `hooks/` in the vibecode-harness clone:
`session-health.sh <host>` (non-blocking session-start probe that
closes the "instruction block without skill files" failure mode) and
`pre-commit-main-guard.sh` (blocks direct commits on main; bypass with
`VIBECODE_ALLOW_MAIN=1`). Wiring snippets per host live in
`hooks/README.md` in the harness clone; the git-hook form works in
every harness.

## Pitfalls

- After `pipx ensurepath`, the current shell still lacks `~/.local/bin`
  — open a new shell before anything that calls polycheck.
- The pre-push hook runs polycheck on push; if it fails, fix or run
  `polycheck run . --profile pr` to see why — do not `--no-verify` past
  real findings.
- sonarless (SonarQube) needs Docker; everything else degrades to
  warnings if a binary is missing — check `polycheck doctor --json`.
