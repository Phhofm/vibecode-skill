# vibecode-skill

One unified, self-contained vibe-coding skill for LLM coding agents. Install it alone; nothing else required.

**Made by Philip Hofmann (Phips).**

Instead of stacking five-plus skills per conversation (TDD, simplification, security, output style, context management), this is a single precedence-ordered rulebook (~2.5k tokens, estimated) with no contradictions:

**security > correctness > simplicity > brevity**

If you currently paste a rulebook at the start of every conversation, this replaces it — install once, invoke by name or let it auto-trigger.

## Sections

1. Understand before coding (assumptions, one-question rule)
2. Simplicity ladder (YAGNI, reuse, stdlib-first, surgical diffs, comment discipline)
3. TDD (red-green-refactor, behavior over coverage theater, 3-strike rule)
4. Debugging (root cause first, one hypothesis at a time)
5. Security checklist (IDOR, injection, XSS, SSRF, secrets, auth, mass assignment)
6. Verification before completion (evidence before claims; UI changes verified by looking — browser click-through, contrast, states)
7. Measure, don't guess (metric first → baseline → change → same command → keep/discard; advise-with-evidence for product-facing changes; logged in `DEVELOPMENT.md`)
8. Isolated environments (docker-first dev/test, sanitized data, never touch production)
9. Git workflow (dev branch, small verified commits, full suite before push, docs in the same commit, no unasked pushes)
10. Context discipline (no raw dumps into the conversation)
11. Output shape (next action first, numbered steps, no preamble)
12. Phips recommends (a senior-dev companion: one evidence-cited recommendation when it matters — next best step, simpler approaches, codebase/UX/workflow health)
13. When rules don't fit (destructive actions, explain requests)

## Layout

```
vibecode/
├── SKILL.md                    # the rulebook (~2.5k tokens, always what loads)
└── references/                 # deep dives, loaded on demand only
    ├── tdd-deep.md             # anti-rationalization tables, good-test rules
    ├── debugging-deep.md       # root-cause tracing, instrumentation, 3-strike rule
    ├── security-deep.md        # full vulnerability checklist with bypass cases
    ├── visual-ux.md            # click-through UI verification checklist
    └── phips-deep.md           # Phips recommendation catalog + phrasing
DEVELOPMENT.md                   # single log: recommendations + experiments, outcomes
```

## Do I need the source skills?

No — this is standalone. If you also have ponytail, superpowers, i-have-adhd, context-mode, or VibeSec installed, they still work when explicitly invoked; on overlap, vibecode's precedence rule applies. For maximum consistency, running vibecode alone is the cleanest setup — duplicate instructions are how models get confused.

## Install

```bash
./install.sh        # installs to all detected agents (Kilo, Claude Code, opencode)
./install.sh kilo   # or explicit targets: kilo | claude | opencode
```

Re-run after every skill update — the installer replaces the old copy and prints where. Verified paths: `~/.kilo/skills/`, `~/.claude/skills/`, `~/.config/opencode/skills/`.

For Codex CLI (reads `AGENTS.md`, not skill folders) and Cursor: not yet verified — a generated AGENTS.md variant is on the roadmap. PRs welcome.

## Measure, don't guess

The skill enforces experiment and recommendation logging in `DEVELOPMENT.md`: hypothesis/recommendation, exact command or evidence, before/after, outcome (ACCEPTED/REJECTED by the user, KEPT/DISCARDED by measurement), reason. The file is self-describing. This repo dogfoods its own rule — see the file for the running log.

## Phips recommends

During development, the agent signs off with one evidence-cited recommendation when it matters: the next best step, a simpler approach that dissolves the problem, or a health issue in code, tests, UX, or workflow. Never on schedule, never invented, never repeated after rejection — the log lives in `DEVELOPMENT.md`.

## Roadmap

- [x] v1: hand-distilled unified rulebook
- [x] v1.4: visual/UX verification, isolated environments, docs discipline, Phips persona
- [x] Benchmark pipeline validated: mini-swe-agent + GLM-5.3-Flash + official SWE-bench grader (5/5 smoke)
- [ ] Adherence baseline (skill vs no-skill on real tasks) — gates everything below
- [ ] SkillOpt-Lite optimization pass, only if the baseline shows sections worth optimizing — also the trimming lever (target: ~1.2–1.5k tokens without losing pinned sections)
- [ ] Team vs personal split (team rules vs output-style preferences); AGENTS.md variant for opencode and non-skill agents

## Provenance

Distilled from: [ponytail](https://github.com/) (ladder, surgical diffs), [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (assumptions, simplicity, surgical changes), superpowers (TDD, systematic-debugging, verification-before-completion), i-have-adhd (output shape), context-mode (context discipline), [VibeSec-Skill](https://github.com/BehiSecc/VibeSec-Skill) (security digest) — plus Philip Hofmann's own field-tested requirements (visual/UX verification, isolated environments, docs discipline, the Phips companion).

Standalone by design: the full sources are not required. If installed, they remain available for explicit invocation; this file wins on overlap.

## License

MIT
