# App health check — deep reference

Load when: the user accepts a Phips review offer, or a milestone warrants a structured audit.

Goal: a findings list with concrete improvement suggestions — measured where possible, honest where not. One pass, all areas; report first, then the user picks what to act on.

## The pass

1. **Automated tests**: does a suite exist and run? Which paths are untested (entry points, money/security paths, error handlers)? Flaky tests? Command to run the suite?
2. **Security** (§5 checklist applied to the real code): trust boundaries, authz per endpoint, secrets handling, injection surfaces, uploads/SSRF.
3. **Dependencies**: unused ones, stale ones with known CVEs, anything installed twice.
4. **Code structure**: zombie files (no imports), dead exports, duplication, files doing three jobs, folder structure matching reality.
5. **UX & workflows** (if UI, via browser tool): primary flows click-through, contrast/readability, empty/error states, extra clicks a user doesn't need.
6. **Docs & deploy**: README current? Deploy documented and scripted or tribal knowledge?
7. **Performance**: only measured claims — profile before listing.

## Report format

```
## Befund (findings)
- [severity] area: observation (evidence: file:line / command output)
## Empfohlene Verbesserungen
1. ... (effort: S/M/L, risk it removes)
```

Severity: HIGH (data loss, security, broken core flow), MEDIUM (maintainability, untested critical path), LOW (polish). No invented findings — every line cites evidence.
