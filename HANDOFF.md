# HANDOFF — vibecode improvements (v1.6 → v1.7)

Written 2026-11-18 by the previous session. **Fresh session instructions: load the vibecode skill first, then work top-down.** Delete this file when done — its content lives on in `DEVELOPMENT.md` and the code.

## State (as of writing)

- v1.6 shipped & pushed: mandatory Phips sign-off (heartbeat, 3 forms), testing-first rule, `references/health-check.md`, installer writes instruction blocks for kilo/claude/opencode
- A/B baseline done: none 18/20 vs skill 20/20 resolved (SWE-bench Verified, GLM-5.3-Flash, official grader) — see `DEVELOPMENT.md` and README "Measured results"
- SkillOpt-Lite compression loop DEFERRED by user — prep complete: `run_eval.py --skill-file`, `scripts/splits.json`, registered criterion in `DEVELOPMENT.md`
- Tests: `pytest tests/` (12 passing), CI on push
- Known quirk: harnesses cache skill content per session — after reinstalling, only fresh sessions reliably load the new version. Verify with a v1.6-only question (e.g. "Wie endet laut vibecode jede finale Antwort?").

## Tasks (in order)

1. **`install.sh --check`**: prints installed skill version + instruction-block presence per target (kilo/claude/opencode), exit 1 if stale or missing. Acceptance: on this machine it reports v1.6 + all 3 instruction blocks; verify by running it after a fresh `./install.sh`.
2. **More agent targets**: verify where `pi` and `codex` read skills/instructions (research their docs first — evidence before claims). Add targets to `install.sh` only if verified; otherwise document findings in the README roadmap. User's agent matrix: Linux + macOS + Windows × Kilo, opencode, pi, Codex, Claude Code.
3. **Windows/macOS support**: README note — Windows runs `install.sh` via WSL or Git Bash (add a friendly guard/error if the shell lacks required tools); verify the script is OS-agnostic otherwise (`$HOME`-based paths; nothing Linux-specific).
4. **`phips-deep.md`**: add rule "the label stays `Phips:` in any language; the content follows the user's language" (a German window wrote "Phips sagt:" — deviates from the heartbeat format).
5. **Optional, only in the 22:00–06:00 window**: start the deferred SkillOpt-Lite night loop per the registered criterion in `DEVELOPMENT.md` (`--skill-file` rounds, val-20). Otherwise leave prepped for another night.

## Constraints (the vibecode skill applies to its own development)

- TDD for testable logic; `pytest tests/` must stay green; CI runs on push
- One logical commit per change; `DEVELOPMENT.md` row per change; **Phips sign-off in every final answer** (v1.6 heartbeat — prove it works on this repo)
- No internal hostnames, no secrets, ever
- Push at the end of the task set

## Verification before done

- `pytest tests/` green (full suite, not just your file)
- `./install.sh` then `./install.sh --check` shows correct state for every target
- `git log --oneline` shows small revertible commits; `DEVELOPMENT.md` rows added
- README badge version matches the new SKILL.md version
