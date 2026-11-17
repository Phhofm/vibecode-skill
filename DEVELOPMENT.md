# DEVELOPMENT.md

Development log of **Philip Hofmann (Phips)**, senior full-stack developer — appears as **"Phips:"** during development.

This file is maintained automatically by the vibecode skill. It records recommendations and measured experiments — hypothesis, metric + exact command, before → after — with their outcomes (ACCEPTED / REJECTED by the user, KEPT / DISCARDED by measurement), so nothing is decided on vibes and nothing goes stale. This is the single log: progress, decisions, and experiments live here, nowhere else.

| Date | Type | What | Evidence / metric | Before → After | Outcome | Reason |
|------|------|------|-------------------|----------------|---------|--------|
| 2026-11-10 | experiment | Unified skill beats five pasted skills per conversation (fewer tokens, same adherence) | manual: session boilerplate tokens, adherence spot-checks | ~4 pasted prompts/session → 1 skill trigger | KEPT (baseline) | Seed version; proper baseline before SkillOpt-Lite |
| 2026-11-10 | experiment | v1.1: added references/ deep dives + "verify unfamiliar APIs" rule | structural; adherence unmeasured | — | PENDING | Depth costs nothing until read; measure per-section adherence before SkillOpt pass |
| 2026-11-10 | experiment | v1.2: added Git workflow section (dev branch, verified increments, no unasked pushes) | structural; adherence unmeasured | — | PENDING | User-requested default; measures commit quality, not presence of git rules |
| 2026-11-10 | experiment | v1.3: measure-don't-guess split into internal (keep/discard) vs product-facing (advise with evidence, user decides) | structural | — | PENDING | Matches intended semantics: agent measures, user decides on product changes |
| 2026-11-11 | experiment | Smoke test: mini-swe-agent + GLM-5.3-Flash (team GLM instance) runs SWE-bench Verified rollouts and grades with the official harness | `mini-extra swebench --subset verified --slice 0:5 -w 1` + `swebench.harness.run_evaluation` | pipeline didn't exist → 5/5 rollouts, 5/5 resolved | KEPT (pipeline) | n=5 proves the chain works, not a skill effect; next: baseline with/without skill on a fixed split |
| 2026-11-16 | experiment | v1.4: Phips companion, visual/UX verification, isolated environments, docs-in-same-commit, full-suite-before-push | structural; adherence unmeasured | — | PENDING | From real friction (user paste-in prompt); adherence baseline decides what the optimizer may touch |
| 2026-11-16 | experiment | A/B baseline: skill vs no-skill on 20 fixed train-pool instances, GLM-5.3-Flash, `-w 1`, official grader | `scripts/run_eval.py --arm none\|skill --ids-from split:train:20` | none 18/20 → skill 20/20 resolved; flipped: xarray-6938, sympy-20916; adherence: +15% test-runner calls, +42% diff inspection, avg steps equal (78→76) | KEPT | skill adds verification behavior at zero overhead and converted both marginal instances; n=20 is suggestive not conclusive — val-split re-check before any headline claim |
| 2026-11-16 | fix | Field report: skill was listed but not auto-invoked at session start (Phips appeared only when asked); precedence question answered correctly from project context without the skill — availability ≠ invocation | other-window report; installer now writes a marked, idempotent instruction block into each agent's session instruction file (AGENTS.md / CLAUDE.md) | listed-only → instructed every session | KEPT | verified: block present exactly once per file after repeated installs |
| 2026-11-17 | fix | "17 h endpoint outage" was an endpoint migration: the old direct vLLM port stopped answering, GLM is now served only via our Bifrost gateway (OpenAI-compatible `/v1`, model id `vllm/GLM-5.3-Flash`) | health gate refused 17× then user provided correct endpoint; completion test: HTTP 200, `content: 'OK.'` | dead endpoint → working gateway | KEPT | health_gate.py + run_eval.py default updated; lesson: verify the endpoint contract with its operator, don't infer it from stale config |
| 2026-11-17 | experiment | v1.5: long-running jobs section — verify job actually started, checkpoint + resumable, max 2–3 attempts then diagnose external failures, periodic self check-ins | structural; from lived failures this session (inline-python job that never started, 2 h silent loss; hourly checks on a dead endpoint) | — | PENDING | Encodes the week's real failure modes; adherence measured in the baseline |
| 2026-11-17 | recommendation | Run a short SkillOpt-Lite night loop (compression goal: val-20 ≥ baseline at ≤1.8k tokens, rounds 2–3) | registered criterion + `--skill-file` runner support ready (`b93d2af`) | — | DEFERRED by user | Another night; prep stays in place — cron removed, relaunch is one command away |

## Rules

- Same command, same data, before AND after. One variable at a time.
- DISCARDED entries are as valuable as KEPT ones — they are the map of what not to retry.
- Recommendations are evidence-cited: no evidence, no recommendation. Contested changes get measured (A/B-style: same command before/after) before they're kept.
- The user decides ACCEPTED/REJECTED; measurement decides KEPT/DISCARDED. Both are logged here.
- Baselines measured before a change exists get an honest "unmeasured" note instead of invented numbers.
