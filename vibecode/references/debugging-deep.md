# Debugging — deep reference

Load when: root cause is elusive, the bug spans multiple components, or 2+ fixes have failed.

## Root-cause tracing (backward)

When the error is deep in a call stack:

1. Where does the bad value originate?
2. What called this with the bad value?
3. Keep tracing up until you find the source. Fix at the source, not at the symptom.

A guard added at the symptom leaves every sibling caller broken.

## Multi-component instrumentation

When the system has layers (client → API → service → DB → build → deploy), don't guess which layer fails:

1. For EACH component boundary, log what enters and what exits (one run, all boundaries).
2. Verify config/environment propagation at each layer.
3. Analyze the evidence: the first layer where invariants break is your suspect. Only then investigate that layer.

## Defense in depth (after root cause, not instead of it)

Once the root cause is fixed, add validation at multiple layers so the same class of failure can't recur silently elsewhere. Order matters: root fix first, layers second. Never use a downstream check as an excuse to skip the root fix.

## Condition-based waiting

Never fix flakiness with `sleep(5)`. Poll for the actual condition (element visible, port listening, row present) with a timeout. Arbitrary sleeps fail slow machines and waste fast ones.

## The 3-strike architecture rule

3+ fixes failed for the same symptom = architecture problem, not bad luck. Signals:

- Each fix reveals new shared state or coupling in a different place.
- The "right" fix requires massive refactoring.
- Each fix creates new symptoms elsewhere.

Stop. Question the pattern: is it fundamentally sound, or are we sticking with it through inertia? Surface to the human before attempting fix #4.

## Red flags mid-debugging

"Quick fix for now" / "just try changing X" / "probably X, let me fix that" / proposing solutions before tracing data flow / "one more fix attempt" after 2+ failures — all mean: back to Phase 1 (root cause).
