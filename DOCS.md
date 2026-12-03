# vibecode-skill Documentation

Detailed reference for installation targets, platform compatibility, SWE-bench evaluations, and release history.

---

## Repository & Skill Layout

| File | Role |
|------|------|
| `vibecode/SKILL.md` | The operating rulebook — loads every coding session |
| `vibecode/references/` | Deep dives (TDD, debugging, security, visual/UX, Phips) — loaded on demand only |
| `install.sh` | Idempotent installer + `--check` staleness detector |
| `DEVELOPMENT.md` | Single log of experiments, decisions, and outcomes |

If rules conflict: **security > correctness > simplicity > brevity**. Your instructions in chat always override the skill.

---

## Supported Targets & Installed Paths

`install.sh` copies `vibecode/` into the agent's skill directory and stamps a versioned instruction block (`# >>> vibecode skill >>>`) into its global instruction file so the skill loads reliably every session:

```bash
./install.sh          # all detected agents
./install.sh kilo     # or: kilo | claude | opencode | pi | codex
./install.sh --check  # report installed version + instruction blocks (exit 1 if stale/missing)
```

| Target | Detection Root | Skills Directory | Instruction File |
|--------|---------------|------------------|------------------|
| `kilo` | `~/.kilo` *(legacy; `~/.config/kilo` probed too — first with a skills dir wins)* | `~/.kilo/skills/vibecode` | `~/.kilo/AGENTS.md` |
| `claude` | `~/.claude` | `~/.claude/skills/vibecode` | `~/.claude/CLAUDE.md` |
| `opencode` | `~/.config/opencode` | `~/.config/opencode/skills/vibecode` | `~/.config/opencode/AGENTS.md` |
| `pi` | `~/.pi/agent` | `~/.pi/agent/skills/vibecode` | `~/.pi/agent/AGENTS.md` |
| `codex` | `~/.codex` | `~/.agents/skills/vibecode` *(independent of the base dir)* | `~/.codex/AGENTS.md` |

All base dirs are **candidate lists probed in order** (first with a
`skills` dir, then first existing, then created fresh) with per-agent
env overrides winning over every candidate: `KILO_DIR`, `CLAUDE_DIR`,
`OPENCODE_DIR`, `PI_DIR`, `CODEX_DIR`. The probing mirrors between
install.sh and the harness bootstrap (consistency-tested).

Passing an explicit host name (e.g. `./install.sh kilo`) creates the root directory even on a fresh machine.

---

## Platform & Testing Notes

- **Linux & macOS:** Run `./install.sh` directly. Verified under macOS stock `bash 3.2` (no bash 4+ features).
- **Windows:** Run from WSL or Git Bash (`bash install.sh`). Missing core utilities fail with a `missing required tool` hint.
- **Tested on:** Kilo Code VS Code Extension using GLM 5.3 Flash on Ubuntu Budgie.

---

## Measured Results (SWE-bench Verified A/B)

Two A/Bs on real SWE-bench Verified instances (fixed, seeded splits), identical scaffold and instances in both arms — the only variable was the skill. Agent: [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent), graded by the official SWE-bench harness. Model: GLM-5.3-Flash served behind an OpenAI-compatible gateway.

**Train split, 20 instances (2026-11-16, v1.5 skill, one request in flight):**

| | without vibecode | with vibecode |
|---|---|---|
| Resolved (official grading) | 18/20 | **20/20** |
| Test-runner invocations | 1437 | 1652 (+15%) |
| `git diff` inspections | 274 | 389 (+42%) |
| Avg agent steps | 78 | 76 |

**Validation split, 20 untouched instances (2026-11-18, v2.1 skill, 4 parallel workers):**

| | without vibecode | with vibecode |
|---|---|---|
| Resolved (official grading) | 19/20 | 19/20 |
| Test-runner invocations | 151 | 221 (+46%) |
| `git diff` inspections | 20 | 60 (3×) |
| Total agent messages | 1489 | 1524 (+2%) |

**Hard set, 9 instances the raw model failed (2026-11-23, v2.2 skill, fresh stochastic control — both arms ran fresh):**

| | raw-model retry | with vibecode |
|---|---|---|
| Resolved (official grading) | 3/9 | **5/9** (strict superset) |
| `git diff` inspections | 8 | 25 |
| Total agent messages | 881 | 674 |

**Honest caveats:** `n` is small — suggestive, not conclusive; counting methods differ between runs (compare within a table, not across). Outcome direction is consistently non-negative (train +2, val 0 at 95% ceiling, hard-9 +2 net over a fresh raw retry), though no single run reaches statistical significance (`p = 0.5` on the hard set). What replicates across every run is the behavior delta: more verification (test runs, diff inspections) at near-zero step overhead. Discordant pairs across runs: `django-14534`, `django-13297`, `sympy-21596` skill-only; `django-14376` none-only.

Reproduce: `scripts/run_eval.py` + `scripts/splits.json` (`scripts/run_smoke.sh` for the regression tier, `scripts/compare_runs.py` for comparison tables). Full experiment log: [DEVELOPMENT.md](DEVELOPMENT.md).

---

## Roadmap

- [x] v1.4: Phips companion, visual/UX verification, isolated environments, docs discipline
- [x] v1.5: long-running-job resilience (verify job started, checkpoints, bounded retries, check-ins)
- [x] v1.6: mandatory Phips sign-off (heartbeat + drift detector), testing-first rule, health-check reference
- [x] v1.7: installer `--check`, Windows/macOS portability, Phips label rule (fixed in any language)
- [x] v1.8: oldest-runtime verification rule (bash 3.2 evidence) + consistency-test rule (badge↔version drift evidence)
- [x] v1.9: one recommendation, one slot — the Phips sign-off is the only recommendation slot
- [x] v2.0: fresh sessions read the project log first (§9 rule + installer block line; blocks self-update on re-install)
- [x] v2.1: hostile re-read patch — logging rule lives only in §7 (§12 points there); red-suite escape hatch for pre-existing failures (§9)
- [x] v2.2: challenge-the-goal rule (§1), deep modules + terminology reuse (§1/§2), irreversible decisions logged (§7)
- [x] v2.3: watcher discipline (§13: harness-native triggers, trigger never waives rules), static-analysis-first + polycheck suggestion (§6), short `Phips:` label (§12), first-encounter health-check offer (§9)
- [x] v2.4: two-strikes rule (§3) — repeated mistakes become lint rules / tests / hooks, not prose reminders
- [x] v2.5: polycheck review hook (§15) — reviewer-subagent delegation, ranked checklist walk with explicit user choice
- [x] v2.6: onboarding analysis loop (§9/§15) — `--profile deep` once per codebase, `--profile pr` on changes afterwards, baseline + pre-push hook as mechanical gate
- [x] v2.7: runtime polycheck self-discovery (§6/§9) — `doctor --json` + `polycheck://setup`, no separate skill install required; accept-path installs via polycheck's own guided workflow
- [x] v2.8: tiered readiness asks (§9) — one combined question at the moment of need; Docker is never auto-installed, remote install scripts are shown and never piped
- [x] v2.9: recommendation-labeled asks with one-word acceptance (§9), test-tier recognition incl. behavioral + light/dark verification (§3/§6)
- [x] v2.10: full onboarding for both repo kinds (§9) — guided interview on empty repos, ist/soll improvement plan, queue-not-wall deferral semantics; testing-insufficiency trigger (§3)
- [x] v2.11: skill-load responses state version + section count (§12) — stale copies and cached sessions become visible immediately
- [x] v2.12: production payload hygiene (§8) — dev deps/tooling never ship, prod image references pinned, registry-image deploys preferred
- [x] v2.13: polycheck setup loop + partial-profile honesty (§6/§9) — drive installs from the doctor profile plan, re-verify readiness before scanning, report a partial deep as partial (polycheck 0.3.14 coverage block)
- [x] v2.14: instruction block carries the installed version (staleness detectable in-session), polycheck doctor MCP tool noted (§6, polycheck 0.3.15)
- [x] v2.15: suppression is for false positives only — real findings get fixed in code, the goal is the improved codebase, not a zero report
- [x] v2.16: no-shortcuts rule — no skeleton/always-pass tests, no stubs, no suppressed warnings to fake a goal; LLMs don't tire, so work continuously until the goal is genuinely met (complete, tested, verified)
- [x] Benchmark pipeline validated (mini-swe-agent + official SWE-bench grader, 5/5 smoke)
- [x] A/B adherence baseline + val-20 + hard-9 runs
- [x] Codex CLI and pi targets
- [ ] SkillOpt-Lite optimization pass (parked — runs only on explicit manual OK, only if it holds the score at fewer tokens)
- [ ] AGENTS.md variant for non-skill agents

---

## License

MIT
