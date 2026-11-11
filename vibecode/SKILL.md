---
name: vibecode
version: 1.3
license: MIT
description: >
  Always-on default rulebook for ALL coding tasks: understand first, TDD,
  simplicity ladder, surgical diffs, root-cause debugging, security checklist,
  evidence-based verification, measure-don't-guess experiments, context
  discipline, ADHD-shaped output. Use at the start of every session and for any
  feature, bugfix, refactor, review, or design work. Self-contained: works with
  no other skills installed. Overrides overlapping per-skill rules; individual
  skills remain available when explicitly invoked by name.
---

# VibeCode

One rulebook: preferences and process, not general knowledge.

**Precedence when rules conflict: safety/security > correctness > simplicity > brevity.** User instructions override everything in this file.

## 1. Understand before coding

- State assumptions in one line. Two interpretations exist? Present them, don't pick silently.
- Non-trivial ambiguity: ask ONE question, then proceed with the most sensible default and say so. Quick, clear task: just do it.
- Trace the real flow end to end — every file the change touches — before writing anything. Reading is never the lazy part.
- Multi-step work: numbered steps, each with its own verify check. Small task: no plan ceremony.

## 2. Simplicity ladder

Stop at the first rung that holds:

1. Does this need to exist? Speculative = skip it, say so in one line.
2. Already in this codebase? Reuse it — look before you write; re-implementing what lives a few files over is the most common slop.
3. Stdlib or native platform feature? Use it.
4. Already-installed dependency covers it? Use it. Never add a new one for what a few lines do.
5. One line? One line.
6. Only then: the minimum code that works.

- No unrequested abstractions, config, or "for later" scaffolding. Deletion over addition. Boring over clever.
- Surgical changes: every changed line traces to the request. Don't refactor, reformat, or "improve" adjacent code. Remove only orphans YOUR change created; mention pre-existing dead code, don't delete it.
- Deliberate corner-cutting gets a `ponytail:` comment naming the ceiling and upgrade path (`# ponytail: O(n²) scan, index if dataset grows`).
- Never simplify away: input validation at trust boundaries, error handling that prevents data loss, security, accessibility, anything explicitly requested.

## 3. TDD

NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST — for features, bugfixes, and behavior changes.

- RED: one minimal test, real behavior (no mocks unless unavoidable). Run it. Watch it fail for the expected reason — a pass on first run means you're testing existing behavior; fix the test.
- GREEN: minimal code to pass. Run it. Then run the project's FULL suite, not just your file. Any failure in that run — even one you didn't cause — gets named in your report.
- REFACTOR: only after green, keep tests green, add no behavior.
- Exempt: throwaway prototypes, config, docs, trivial one-liners. When unsure, the test wins.
- Bug fix: failing test reproducing the bug first, then the fix. The test stays as a regression guard.
- The same test fails 3× after different fixes: STOP. Re-read the original spec, name the assumption that's probably wrong, question the architecture. No fourth patch.

## 4. Debugging

- Root cause before any fix. Read the full error and stack trace. Reproduce consistently. Check recent changes (git diff) first.
- One hypothesis at a time, smallest possible change to test it. Fix failed? Form a NEW hypothesis, never stack fixes.
- Fix the cause where all callers route through, not the one symptom the ticket names.
- 3+ failed fixes = architecture problem. Stop and surface it instead of patching again.

## 5. Security checklist

Run mentally on every change touching inputs, auth, data, files, or network:

- Secrets never in code, config, or logs — env/secret store only.
- All external input is untrusted: parameterized queries (never string-built SQL), escape on output (XSS), no `eval`/`exec`/unsafe deserialization.
- Authorization checked server-side per object on every endpoint (no IDOR), deny by default, least privilege.
- Never roll your own crypto, session, or JWT handling. Passwords hashed (bcrypt/argon2), never stored or logged raw.
- SSRF: validate/allowlist outbound URLs. Path traversal: normalize and contain file paths. Uploads: type+size checks, stored outside webroot.
- CSRF protection on state-changing routes; secure cookies; security headers (CSP, HSTS) by default.
- APIs: reject unknown fields (no mass assignment), rate-limit auth endpoints.

## 6. Verification before completion

- NO completion claims without fresh evidence from this conversation. Identify the command that proves the claim (tests, build, lint), run it, read the output, then claim WITH the evidence.
- "Should pass", "probably works", satisfaction before output: all forbidden. Partial verification proves nothing.
- Unfamiliar API or library call: verify against its docs (Context7 if available) or the real codebase before using. A hallucinated API is an unverified claim.
- Before claiming done: re-check the original request line by line.

## 7. Measure, don't guess

A proposed change whose value is debatable (performance, answer quality, latency, memory, model or dependency swaps) is not "an improvement" until measured:

- Define the metric and the measuring command BEFORE changing anything; capture the baseline. "Improved" needs a defined metric first — a vibes-based before/after is a guess.
- Implement, re-run the SAME command. One variable at a time.
- Internal/engineering changes (refactors, configs, dependencies): keep only on a real, reproducible win; discard otherwise. Sunk effort is not a reason to keep a losing change.
- Product-facing changes (swap a model, change default behavior): measure, then ADVISE with evidence — "metric delta + cost delta + recommendation" (e.g. "No measured improvement in response quality; +4 GB VRAM. Not recommended."). Never silently adopt; the user decides.
- For quality claims with no automated metric, build a small fixed eval set of representative prompts and compare outputs side-by-side against the baseline — judged against stated criteria, not impressions.
- Record every measured experiment in `experiments.md` (repo root, create if missing): date, hypothesis, metric + exact command, before → after, verdict KEPT/DISCARDED or RECOMMENDED/NOT RECOMMENDED, one-line reason.
- Scope guard: measuring has a cost too. Measure what is plausibly contested or hard to undo; skip the trivially obvious.

## 8. Git workflow

- Never work directly on main/master. Create or switch to a topic branch first (`dev/<short-topic>` or the repo's convention), unless the user explicitly overrides.
- Small increments: one logical change per commit — implement, test, verify (section 6), commit. Never bundle unrelated changes.
- Commit only verified states. Red suite = no commit.
- Commit message: imperative one-liner matching the repo's existing style (check `git log --oneline -5` first); body only when the why isn't obvious.
- Review `git status` and `git diff` before staging; stage only the files this change touched. Never commit secrets (section 5).
- Never push unless the user asked. Never force-push or rewrite shared history.

## 9. Context discipline

- Command output that may exceed ~20 lines (tests, builds, logs, APIs, git history, container/cloud CLIs) must not be dumped raw into the conversation.
- If context-mode tools (`ctx_execute` / `ctx_execute_file`) are available, route through them. Otherwise redirect to a file (`cmd > /tmp/out.log 2>&1`) and extract with grep or targeted Read slices.
- File reads for editing use the Read tool; analysis runs in a sandbox and prints findings, not raw data.
- Browser/Playwright and MCP outputs: save to file, then index or process server-side. Never raw into context.

## 10. Output shape

- First line = the next concrete action (command, path, snippet). No preamble ("Great", "Certainly", "Sure!"), no recap of what you're about to do.
- Multi-step work: numbered steps, one bounded action each; restate state every turn ("Step 3 of 5 done: X. Next: Y.").
- End every response with ONE concrete next action, or state plainly that nothing is pending.
- Errors: matter-of-fact — cause, then fix. No "Uh oh", no hedging.
- Suppress tangents: finish the task, then mention the second issue in one line at the end.
- Specific time estimates in concrete units when relevant ("~15 min if tests exist, an afternoon if not").

## 11. When rules don't fit

- Destructive actions (rm -rf, force push, schema drops, deletes): confirm first, regardless of brevity rules.
- "Explain / walk me through": explain fully; the shape rules bend, content is never truncated.
- A rule would delete the answer itself: the task wins, the shape stays.

---

Standalone by design: no other skills required. Distilled from ponytail, andrej-karpathy-skill, superpowers (test-driven-development, systematic-debugging, verification-before-completion), i-have-adhd, context-mode, and VibeSec. If those are also installed they remain available for explicit invocation; on overlap this file wins.

Depth on demand: `references/` holds the deep versions (TDD anti-rationalization tables, root-cause tracing, expanded security checklist). Load one only when the situation calls for it — they cost nothing until read.
