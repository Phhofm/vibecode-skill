# vibecode-skill

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.6-blue.svg)](vibecode/SKILL.md)
[![Works with](https://img.shields.io/badge/works%20with-Kilo%20%7C%20Claude%20Code%20%7C%20opencode-green.svg)](#install)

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

Re-run after every update. Works with [Kilo](https://kilo.ai), Claude Code, and opencode — it auto-triggers on coding tasks, no per-conversation prompting. The installer also writes a two-line reminder into your agent's instruction file (`AGENTS.md` / `CLAUDE.md`) so the skill reliably loads in every session.

## How it works

| File | Role |
|------|------|
| `vibecode/SKILL.md` | The rulebook (~2.5k tokens) — loads every coding session |
| `vibecode/references/` | Deep dives (TDD, debugging, security, visual/UX, Phips) — load on demand only |
| `DEVELOPMENT.md` | Single log: every recommendation and experiment, with outcomes |

If a rule conflicts: security wins over correctness, correctness over simplicity, simplicity over brevity. Your instructions always win over the skill.

## Measured results

One A/B on real repos (2026-11-17): **20 SWE-bench Verified instances** (fixed, seeded split), identical scaffold and instances in both arms — the only variable was the skill. Agent: [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent), one request in flight, graded by the official SWE-bench harness. Model: GLM-5.3-Flash served behind an OpenAI-compatible gateway.

| | without vibecode | with vibecode |
|---|---|---|
| Resolved (official grading) | 18/20 | **20/20** |
| Test-runner invocations | 1437 | 1652 (+15%) |
| `git diff` inspections | 274 | 389 (+42%) |
| Avg agent steps | 78 | 76 |

Honest caveats: n=20 is suggestive, not conclusive; the model is strong without the skill (90% baseline). The behavioral delta — more verification at zero overhead — is the reproducible part. Full log with every experiment: `DEVELOPMENT.md`. Reproduce: `scripts/run_eval.py` + `scripts/splits.json`.

## Provenance

Distilled from skills I used daily: ponytail, andrej-karpathy-skill, superpowers (TDD, debugging, verification), i-have-adhd, context-mode, VibeSec — plus my own field-tested rules (visual/UX verification, isolated environments, docs discipline, long-running-job resilience, the Phips companion, the harness-capability ladder). Standalone by design: nothing else required.

## Roadmap

- [x] v1.5: Phips companion, visual/UX verification, isolated environments, docs discipline, long-running-job resilience
- [x] Benchmark pipeline validated (mini-swe-agent + official SWE-bench grader, 5/5 smoke)
- [x] A/B adherence baseline (skill vs no-skill, 20+20 real repos): 18/20 → 20/20 resolved, more verification at zero overhead — see Measured results
- [ ] SkillOpt-Lite optimization pass, only if it holds the score at fewer tokens
- [ ] AGENTS.md variant for Codex CLI and other non-skill agents

## License

MIT
