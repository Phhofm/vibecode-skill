# Design mockups — propose before you build

Load when: the user asks for a new UI, a redesign, mockups, or an
improvement pass on an existing site/app — before touching app source.

## The workflow — propose, pick, then build

1. **Check for `DESIGN.md`** in the target repo (colors, type scale,
   spacing, radii, elevation). Present? Follow it. Absent? Propose
   2–3 token directions (e.g. Clean Editorial / High-Contrast Modern /
   Compact Workspace), let the user pick one, and write the picked
   tokens to `DESIGN.md` so they persist across turns.
2. **Existing app? Screenshot it first** — browser tool: desktop
   1440×900 and mobile 390×844 (or the user's screenshots). Read the
   real UI before proposing anything: critique what IS, not what you
   imagine.
3. **Ground the design in the subject**: identify what the product is,
   who it is for, and what the page's primary job is — the industry's
   vernacular is where distinctiveness comes from (a toy for kids reads
   nothing like a dashboard for financial analysts).
4. **Build 2–3 distinct variants** as standalone single-file HTML/CSS
   pages — real copy in the user's conversation language, realistic
   data (never lorem), every state the flow needs. Before building,
   run the plan-stage check: if any part reads like the generic
   default you would produce for any similar page, revise the plan
   itself and say what changed.
4. **Make them interactive where it carries the design**: working
   nav/tabs/chips that jump or scroll, collapsible sections, resizable
   panels, hover states. A clickable prototype communicates more than
   a static picture; static is fine when interaction adds nothing.
5. **Render them in the chat** (the harness's inline HTML render).
   Large or heavily interactive mockups may open in a separate browser
   tab instead — both are fine; the chat render is the default.
6. **Self-critique against visual-ux.md BEFORE showing**: contrast
   ≥ 4.5:1, focal hierarchy, spacing rhythm, no horizontal overflow,
   both themes if the app has them, truncation. Fix defects first,
   then render.
7. **Label one recommendation** — which variant and why, one line.
8. **The pick gate**: present the variants and stop. The user picks;
   only then does app source change. After the pick, the user steers
   in plain words — "bolder", "quieter", "distill" — and each word
   gets a targeted revision of the picked variant. Mockups approximate
   the app's real constraints — say what the mockup does not yet cover.

## Scan reports — render what polycheck found

After a polycheck run (default or deep), the findings are not a wall
of text — render them:

1. Read `polycheck-reports/polycheck-report.json` — its
   `summary.severity_by_tool` (per-tool C/H/M/L/I) and
   `summary.by_severity` are the report's post-dedupe truth.
2. Build one inline HTML page (the harness's chat render) in this
   order:
   - **Headline cards: the post-dedupe truth** ("Zusammenfassung nach
     Dedupe") — Critical/High/Medium/Low/Gesamt from
     `summary.by_severity`.
   - **A muted raw strip below** ("wie die Tools gemeldet haben, vor
     Dedupe") — the sum of `tools[].finding_count` plus the dedupe
     delta. Visually secondary: the deduped truth is what the user
     acts on.
   - **The tool table**: `Meldete → Final` per tool (the arrow only
     when they differ, e.g. `1.182 ← 1.205 (−23)`) plus C/H/M/L
     columns from `summary.severity_by_tool`.
   - **Vorgeschlagene Schwerpunkte**: 3–5 bullets, each evidence-cited
     with `file:line`, grouped by theme (secrets, CVEs, the largest
     smell cluster, quick wins).
3. Keep it honest: the numbers come from the report, never from
   memory — and per-tool counts are post-dedupe (the report's
   `final_count`, not the tool's raw `finding_count`).
4. Pair the graphic with the triage walk-through: the ranked fix plan
   comes from the report's markdown file, not from the graphic.

## Modern platform guidance

Building web UI code (not just mockups)? The browser vendors' CLI has
curated, token-efficient platform guides — use it instead of trusting
training-data-era patterns:

- `npx modern-web-guidance@latest search "animate a dialog modal backdrop"`
- `npx modern-web-guidance@latest retrieve "<guide-id>"`

Stewarded by Chrome, Edge, Firefox and MDN teams (277 feature guides,
209 use cases — modern CSS, forms, accessibility, performance).

Sources distilled: Anthropic's frontend-design skill (Apache-2.0,
github.com/anthropics/skills) and the steering-vocabulary idea from
pbakaus/impeccable (Apache-2.0) — markdown rules only, no external
binaries.

## Design craft

- **Spend boldness in one place**: one element carries the memorable
  move, everything around it stays quiet and disciplined.
- **Typography carries the personality**: one family or two clearly
  distinct ones, chosen deliberately for this brief; line lengths
  under ~80 characters; type used as a display element acts, not
  delivers.
- **Motion sparingly**: one orchestrated moment (a page-load reveal)
  lands better than scattered fade-ups and hover transitions on every
  card — that scattered look is itself a generated-page tell. Motion
  that answers a user action (opening, expanding, confirming) is
  welcome.
- **Copy is design**: name things from the user's side ("manage
  notifications", not "webhook config"); active-voice CTAs that say
  what happens ("Save changes", not "Submit"); the same action keeps
  the same name through the whole flow; errors state what happened
  and how to fix it without apologizing; an empty screen is an
  invitation to act.

## Anti-template rules — the tells of a generated page

- No ALL-CAPS eyebrow labels over every heading; no meta strings
  joined with middle dots ("A · B · C"); no "WORD — fragment" labels.
- No numbered 01/02/03 markers unless the content really is a sequence.
- No single-word accent inside a headline (one italic/bold/colored
  word) — the commonest generated-page tell.
- No the SaaS-card kit: identical rounded cards, one border-radius on
  everything, the same soft grey shadow under each, gradient washes as
  decoration.
- No Inter for everything, purple-to-blue gradients, rounded-square
  icon tiles above every heading — the other half of the default kit.
- No default palettes as "choices": warm cream + serif + terracotta,
  near-black + single acid-green accent, broadsheet hairlines with
  zero radius — legitimate for some briefs, but only when chosen.
- No placeholder copy ("Lorem", "Your text here") — write the real thing.
- No decorative gradients or glassmorphism unless the brand calls for it.
- Restraint beats decoration: one accent color, whitespace as the tool.
- Typography hierarchy: 2–3 sizes per view, deliberate.
- Watch CSS selector specificity: generated classes that cancel each
  other out (a `.section` padding vs an element `.cta` margin) are a
  quiet layout-breaker.

## Honesty

- No browser tool available? Say so and ask the user to open the
  rendered file. Never claim "looks good" unseen (visual-ux.md rule).
- Interactive mockups are proposals, not the implementation — the
  picked design gets built into the app's real stack afterwards.
