# README & DOCS.md — structure and currency

Load when: creating or reworking a project's README/DOCS, or shipping a
change that makes existing docs stale.

## The split

- **README**: the WHY → HOW → WHAT pitch plus a runnable quickstart.
  Lean, human, first-person where honest. No deep reference material.
- **DOCS.md**: the deep documentation, written for LLMs and humans to
  look things up (schemas, tables, per-tool details). The README links
  to it; the README never bloats.

## Golden Circle (inside-out)

- **WHY first**: the problem, measured where possible — real numbers
  and links to sources, not the feature list. One paragraph, the
  origin story where one exists, no marketing boilerplate.
- **HOW**: the approach or mechanism, contrasted with the flawed
  default it replaces.
- **WHAT last**: the quickstart with every command runnable, the
  capability specifics, links to the deep docs.

## Anti-tells

- No emoji section headers, no "Built with ❤️", no badge wall beyond
  version/license/CI.
- Real numbers over adjectives ("105.720 → 2.487 findings" beats
  "massively cleaner").
- First person where honest ("I built this because…", the origin
  story).
- No template skeletons ("Prerequisites/Installation/Usage" with empty
  sections) — every section earns its place.

## Currency rules

- Docs are part of the change: README/DOCS updated in the SAME commit
  as the behavior they describe, when applicable.
- A new capability ships → its README mention, its DOCS row/schema
  line, and version badges go with it in that commit.
- Consistency guards: whenever two places carry the same fact (README
  count vs registry, badge vs version, docs vs behavior), add a
  mechanical test asserting they match — prose reminders decay, tests
  don't.
- A doc that says something the code no longer does is a bug: fix the
  doc or the code in the same pass, never defer.
