# TDD — deep reference

Load when: rationalizing skipping TDD, a test feels hard to write, or a regression test needs proving.

## The Iron Law

NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST. Wrote code before the test? Delete it — not "keep as reference", not "adapt while writing tests". Delete means delete; implement fresh from the tests.

## Regression test proof (red-green both ways)

```
Write test → run (pass) → revert the fix → run (MUST FAIL) → restore fix → run (pass)
```

A regression test that never failed once has proven nothing about its ability to catch the bug.

## Anti-rationalization table

| Excuse | Reality |
|--------|---------|
| "Too simple to test" | Simple code breaks. Test takes 30 seconds. |
| "I'll test after" | Tests written after pass immediately — which proves nothing. They verify the cases you remembered, not the ones you'd have discovered. |
| "Tests-after achieve the same goal" | Tests-after answer "what does this do?"; tests-first answer "what should this do?" |
| "Already manually tested" | No record, not re-runnable, easy to forget cases under pressure. |
| "Keep code as reference" | You'll adapt it. That's testing after. |
| "Need to explore first" | Fine — throw the exploration away, start with TDD. |
| "Test is hard to write" | The test is telling you the design is bad. Listen to it. |
| "TDD slows me down" | Debugging in production is slower. |
| "Just this once" | Rationalization. Start over. |

## Good test rules

- Name the production change that would make this test fail — before writing the test. Can't name it? The test tests nothing.
- Assert on real behavior, never on mock behavior.
- Test-only code stays in test utilities; never leak into production classes.
- Understand a dependency's side effects before mocking it.
- One behavior per test. "and" in the name? Split it.

## When stuck

| Problem | Move |
|---------|------|
| Don't know how to test | Write the wished-for API first; assertion before implementation. |
| Test too complicated | The design is too complicated. Simplify the interface. |
| Must mock everything | Code is too coupled. Introduce dependency injection. |
| Setup is huge | Extract helpers; still huge? Simplify the design. |
