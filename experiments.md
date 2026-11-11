# Experiments — measure, don't guess

Every measured experiment gets one row. A change without a row was either trivially obvious (fine) or guessed (bad).

| Date | Hypothesis | Metric + command | Before | After | Verdict | Reason |
|------|-----------|------------------|--------|-------|---------|--------|
| 2026-11-10 | Unified skill beats five pasted skills per conversation (fewer tokens, same adherence) | manual: session boilerplate tokens, adherence spot-checks | ~4 pasted prompts/session | 1 skill trigger | KEPT (baseline) | Seed version; proper baseline before SkillOpt-Lite |
| 2026-11-10 | v1.1: added references/ deep dives + "verify unfamiliar APIs" rule | structural; adherence unmeasured | — | — | PENDING | Depth costs nothing until read; measure per-section adherence before SkillOpt pass |
| 2026-11-10 | v1.2: added Git workflow section (dev branch, verified increments, no unasked pushes) | structural; adherence unmeasured | — | — | PENDING | User-requested default; measures commit quality, not presence of git rules |
| 2026-11-10 | v1.3: measure-don't-guess split into internal (keep/discard) vs product-facing (advise with evidence, user decides) | structural | — | — | PENDING | Matches intended semantics: agent measures, user decides on product changes |

## Rules

- Same command, same data, before AND after. One variable at a time.
- DISCARDED entries are as valuable as KEPT ones — they are the map of what not to retry.
- Product-facing experiments also record the recommendation given to the user (RECOMMENDED / NOT RECOMMENDED) — the user decides, the log proves the advice was measured.
- Baselines measured before a change exist get an honest "unmeasured" note instead of invented numbers.
