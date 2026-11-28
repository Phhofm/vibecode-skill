# vibecode-skill

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.16-blue.svg)](vibecode/SKILL.md)
[![Works with](https://img.shields.io/badge/works%20with-Kilo%20%7C%20Claude%20Code%20%7C%20opencode%20%7C%20Codex%20CLI%20%7C%20pi-green.svg)](#install)

A rulebook for LLM coding agents that makes vibe coding better — written by a full-stack developer who codes with LLMs every day.

## Meet Phips

I use LLMs to build software, and I kept pasting the same five skills and prompt paragraphs into every conversation. So I distilled everything I actually want into one skill — and gave it a face: during development, the agent signs off as **Phips**, like a senior developer friend sitting next to you.

Phips doesn't talk much. When it matters, it gives you one evidence-cited recommendation: the next best step, a simpler approach that dissolves the problem, or something it noticed in your code, tests, UX, or workflow. Never filler, never repeated after you declined it.

## The rules in one breath

**security > correctness > simplicity > brevity**

Understand before coding · simplicity ladder · TDD (behavior over coverage theater, testing-first on existing projects) · root-cause debugging · security checklist · evidence before claims · UI changes verified by *looking* (browser click-through, contrast, states) · docker-isolated environments · full suite before push · docs updated in the same commit · measure, don't guess · long jobs checkpointed and resumable, no silent retry loops · Phips signs off every answer

## Install

```bash
./install.sh          # all detected agents
./install.sh kilo     # or: kilo | claude | opencode
./install.sh --check  # installed version + instruction blocks per target (exit 1 if stale/missing)
```

Re-run after every update. Works with [Kilo](https://kilo.ai), Claude Code, opencode, [Codex CLI](https://developers.openai.com/codex), and [pi](https://pi.dev) — it auto-triggers on coding tasks, no per-conversation prompting. The installer also writes a two-line reminder into your agent's instruction file (`AGENTS.md` / `CLAUDE.md`) so the skill reliably loads in every session.

Targets verified against agent docs: Kilo/claude/opencode use their own skill dirs; Codex reads user skills from the Agent Skills standard location `~/.agents/skills` and global instructions from `~/.codex/AGENTS.md`; pi reads `~/.pi/agent/skills` and `~/.pi/agent/AGENTS.md` (and also honors `~/.agents/skills/`).

Platforms: Linux and macOS run `./install.sh` directly (verified under macOS's stock bash 3.2 — no bash 4+ features used). On Windows, run it from WSL or Git Bash (`bash install.sh`); the script fails with a friendly `missing required tool` hint if the shell lacks the tools instead of a cryptic error.

## How it works

| File | Role |
|------|------|
| `vibecode/SKILL.md` | The rulebook — loads every coding session |
| `vibecode/references/` | Deep dives (TDD, debugging, security, visual/UX, Phips) — load on demand only |
| `DEVELOPMENT.md` | Single log: every recommendation and experiment, with outcomes |

If a rule conflicts: security wins over correctness, correctness over simplicity, simplicity over brevity. Your instructions always win over the skill.

## Tested on

**Tested with Kilo Code VS Code Extension using GLM 5.3 Flash on Ubuntu Budgie.**

## Measured results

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

Honest caveats: n is small — suggestive, not conclusive; counting methods differ between runs (compare within a table, not across). Outcome direction is consistently non-negative: train +2, val 0 (95% ceiling — almost nothing left to convert), hard-9 +2 net over a fresh raw retry — but no single run reaches significance (p = 0.5 on the hard set; raw retries alone convert ~1/3 of their own failures, so fresh controls are mandatory). What replicates across every run is the behavior delta: more verification (test runs, diff inspections) at near-zero step overhead. The honest summary: the skill makes agents verify more and never loses ground on outcomes; outcome gains concentrate where the raw model has headroom. Chasing significance on the hard set would need ~40–50 pairs (~10 h of runs). Discordant pairs across runs: django-14534, django-13297, sympy-21596 skill-only; django-14376 none-only. Full log with every experiment: `DEVELOPMENT.md`. Reproduce: `scripts/run_eval.py` + `scripts/splits.json` (`scripts/run_smoke.sh` for the regression tier, `scripts/compare_runs.py` for the comparison tables).

## Pairs with

[**polycheck**](https://github.com/Phhofm/polycheck) — same author's static-analysis orchestrator (19 analyzers: ruff, mypy, eslint, tsc, gitleaks, scb-check AI-slop metrics, SonarQube via sonarless → one structured report the LLM triages instead of re-reading source). The skill wires the loop: `--profile deep` once per codebase (onboarding), `--profile pr` on every change afterwards, `polycheck baseline` so later runs judge only new findings, and the pre-push hook as the mechanical gate. Decline is always fine. Both tools are MIT and work standalone — polycheck does the cheap exhaustive pass, vibecode keeps the LLM disciplined.

[**vibecode-harness**](https://github.com/Phhofm/vibecode-harness) — one command that sets up both: clones this repo, pipx-installs polycheck, wires the skill + MCP config into your detected agent(s), and smoke-tests the verifier fleet (`polycheck verify-tools`).

## Provenance

Distilled from skills I used daily: ponytail, andrej-karpathy-skill, superpowers (TDD, debugging, verification), i-have-adhd, context-mode, VibeSec — plus my own field-tested rules (visual/UX verification, isolated environments, docs discipline, long-running-job resilience, the Phips companion, the harness-capability ladder). Standalone by design: nothing else required.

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
- [x] v2.13: polycheck setup loop + partial-profile honesty (§6/§9/§134) — drive installs from the doctor profile plan, re-verify readiness before scanning, report a partial deep as partial (polycheck 0.3.14 coverage block)
- [x] v2.16: no-shortcuts rule — no skeleton/always-pass tests, no stubs, no suppressed warnings to fake a goal; LLMs don't tire, so work continuously until the goal is genuinely met (complete, tested, verified)
- [x] v2.15: suppression is for false positives only — real findings get fixed in code, the goal is the improved codebase, not a zero report
- [x] v2.14: instruction block carries the installed version (staleness detectable in-session), polycheck doctor MCP tool noted (§6, polycheck 0.3.15)
- [x] Benchmark pipeline validated (mini-swe-agent + official SWE-bench grader, 5/5 smoke)
- [x] A/B adherence baseline (skill vs no-skill, 20+20 real repos): 18/20 → 20/20 resolved, more verification at zero overhead — see Measured results
- [x] Codex CLI and pi targets (verified against their docs: `~/.agents/skills` / `~/.codex/AGENTS.md`, `~/.pi/agent/skills` / `~/.pi/agent/AGENTS.md`)
- [x] Smoke-5 regression tier + hard-set protocol (calibration → frozen failures → A/B with fresh control) + val-20 both-arms gate — see Measured results
- [ ] SkillOpt-Lite optimization pass (parked — runs only on explicit manual OK, only if it holds the score at fewer tokens)
- [ ] AGENTS.md variant for non-skill agents

## License

MIT
