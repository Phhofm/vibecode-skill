# vibecode-skill

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.30-blue.svg)](vibecode/SKILL.md)
[![Works with](https://img.shields.io/badge/works%20with-Kilo%20%7C%20Claude%20Code%20%7C%20opencode%20%7C%20Codex%20CLI%20%7C%20pi-green.svg)](#quickstart)

An operating rulebook for AI coding agents that turns vibe coding into disciplined engineering — and loads reliably in every new session.

## Why

Coding with LLMs breaks down when you have to re-paste the same rules into every chat, and agents still skip tests, over-engineer, or claim success without verifying.

`vibecode-skill` distills field-tested engineering habits into a single rulebook so every session starts with the same standards automatically. The skill also renders polycheck scan reports as visual summaries and proposes design mockups before any UI code changes (see the skill's `references/`).

## How It Works

Every rule follows one strict precedence: **security > correctness > simplicity > brevity** (and your instructions in chat always win).

- **Core rulebook (`vibecode/SKILL.md`):** Understand before coding, simplicity ladder, TDD, root-cause debugging, security checklist, verification before completion, and isolated environments.
- **Session persistence:** `install.sh` stamps a versioned reminder into `AGENTS.md` / `CLAUDE.md` so the skill actually loads every session and detects stale copies.
- **Phips companion:** Signs off every answer with at most one evidence-cited recommendation — never filler, never repeated after you decline.
- **Depth on demand:** `vibecode/references/` holds deep checklists (TDD, debugging, security, visual/UX) that load only when needed.

## What It Is / Best Used For

- **Standalone skill + installer:** Works on its own with **Kilo Code, Claude Code, OpenCode, Codex CLI, and pi**.
- **Pairs with [polycheck](https://github.com/Phhofm/polycheck):** Wires the onboarding deep scan (28 bundled analyzers), `pr` change-only checks, `baseline`, and pre-push gate.
- **Want both in one command?** Use **[vibecode-harness](https://github.com/Phhofm/vibecode-harness)** to install and wire `vibecode-skill` + `polycheck` together.

## Quickstart

### Install with an AI Agent

Paste this prompt into your coding agent (Claude Code, OpenCode, Kilo Code, pi, Codex, Antigravity, etc.):

```text
Inspect https://github.com/Phhofm/vibecode-skill (read README.md and DOCS.md first).

1. Check which coding agent directories exist on my machine (`~/.kilo`, `~/.claude`, `~/.config/opencode`, `~/.pi/agent`, `~/.codex`).
2. Summarize the exact skill files and `AGENTS.md`/`CLAUDE.md` instruction blocks you plan to write, and wait for my confirmation before running anything.
3. Once confirmed, clone the repo, run `./install.sh`, and verify with `./install.sh --check`.
4. If I also want static-analysis verification, ask if I want to use https://github.com/Phhofm/vibecode-harness instead so polycheck is wired too.
```

### Manual Quickstart

```bash
git clone https://github.com/Phhofm/vibecode-skill
cd vibecode-skill
./install.sh          # install for all detected agents
./install.sh --check  # verify installed version + instruction blocks
```

Re-run `./install.sh` after pulling updates.

## Foundations & References

- **SWE-bench Verified A/B runs (mini-swe-agent + GLM-5.3-Flash):** Across Train-20 (`18/20 -> 20/20`), Val-20 (`19/20 -> 19/20`), and Hard-9 (`3/9 -> 5/9`), the skill consistently increased verification behavior (+15% to +46% test runs, 3× `git diff` inspections) at near-zero step overhead. Full tables and caveats are in [DOCS.md](DOCS.md).
- **Provenance:** Distilled from `ponytail`, `andrej-karpathy-skill`, `superpowers`, `i-have-adhd`, `context-mode`, and `VibeSec`, plus field-tested visual/UX, Docker, and long-running-job rules.

## Documentation

See **[DOCS.md](DOCS.md)** for exact per-agent install paths, platform notes (macOS `bash 3.2` / Windows WSL & Git Bash), full SWE-bench evaluation tables, and the v1.4–v2.22 roadmap.
