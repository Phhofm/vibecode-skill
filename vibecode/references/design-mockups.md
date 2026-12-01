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
3. **Build 2–3 distinct variants** as standalone single-file HTML/CSS
   pages — real copy in the user's conversation language, realistic
   data (never lorem), every state the flow needs.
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
   only then does app source change. Mockups approximate the app's
   real constraints — say what the mockup does not yet cover.

## Anti-template rules

- No generic ALL-CAPS eyebrow labels over every heading.
- No placeholder copy ("Lorem", "Your text here") — write the real thing.
- No decorative gradients or glassmorphism unless the brand calls for it.
- Restraint beats decoration: one accent color, whitespace as the tool.
- Typography hierarchy: 2–3 sizes per view, deliberate.

## Honesty

- No browser tool available? Say so and ask the user to open the
  rendered file. Never claim "looks good" unseen (visual-ux.md rule).
- Interactive mockups are proposals, not the implementation — the
  picked design gets built into the app's real stack afterwards.
