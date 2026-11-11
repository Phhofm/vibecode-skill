# vibecode-skill

One unified, self-contained vibe-coding skill for LLM coding agents. Install it alone; nothing else required.

Instead of stacking five-plus skills per conversation (TDD, simplification, security, output style, context management), this is a single precedence-ordered rulebook (~1k tokens) with no contradictions:

**security > correctness > simplicity > brevity**

## Sections

1. Understand before coding (assumptions, one-question rule)
2. Simplicity ladder (YAGNI, reuse, stdlib-first, surgical diffs)
3. TDD (red-green-refactor, full-suite verification, 3-strike rule)
4. Debugging (root cause first, one hypothesis at a time)
5. Security checklist (IDOR, injection, XSS, SSRF, secrets, auth, mass assignment)
6. Verification before completion (evidence before claims)
7. Measure, don't guess (define metric first → baseline → change → same command → keep/discard for internal changes, advise-with-evidence for product-facing changes; logged in `experiments.md`)
8. Git workflow (dev branch, small verified commits, no unasked pushes)
9. Context discipline (no raw dumps into the conversation)
10. Output shape (next action first, numbered steps, no preamble)
11. When rules don't fit (destructive actions, explain requests)

## Layout

```
vibecode/
├── SKILL.md                    # the rulebook (~1k tokens, always what loads)
└── references/                 # deep dives, loaded on demand only
    ├── tdd-deep.md             # anti-rationalization tables, good-test rules
    ├── debugging-deep.md       # root-cause tracing, instrumentation, 3-strike rule
    └── security-deep.md        # full vulnerability checklist with bypass cases
```

## Do I need the source skills?

No — this is standalone. If you also have ponytail, superpowers, i-have-adhd, context-mode, or VibeSec installed, they still work when explicitly invoked; on overlap, vibecode's precedence rule applies. For maximum consistency, running vibecode alone is the cleanest setup — duplicate instructions are how models get confused.

## Install

Copy the `vibecode/` folder into your agent's skills directory:

```bash
# Kilo (global / project)
cp -r vibecode ~/.kilo/skills/
cp -r vibecode .kilo/skills/

# Claude Code
cp -r vibecode ~/.claude/skills/

# Cursor
cp -r vibecode ~/.cursor/skills/

# Codex / agents standard
cp -r vibecode ~/.agents/skills/
```

The skill auto-triggers on coding tasks via its description; no per-conversation prompting needed.

## Measure, don't guess

The skill enforces experiment logging in `experiments.md`: hypothesis, exact command, before/after, verdict, reason. This repo dogfoods its own rule — see the file for the running log.

## Roadmap

- [x] v1: hand-distilled unified rulebook
- [ ] Adherence baseline on GLM-5.3-Flash (does the model follow each section?)
- [ ] SkillOpt-Lite optimization pass, gated by measured adherence (target: final skill in the ~900-token range the paper reports)
- [ ] Team vs personal split (team rules vs output-style preferences)

## Provenance

Distilled from: [ponytail](https://github.com/) (ladder, surgical diffs), [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (assumptions, simplicity, surgical changes), superpowers (TDD, systematic-debugging, verification-before-completion), i-have-adhd (output shape), context-mode (context discipline), [VibeSec-Skill](https://github.com/BehiSecc/VibeSec-Skill) (security digest).

Standalone by design: the full sources are not required. If installed, they remain available for explicit invocation; this file wins on overlap.

## License

MIT
