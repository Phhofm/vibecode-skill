# Visual & UX pass — deep reference

Load when: a change touches UI, or a completion claim covers anything a user sees.

## Setup

1. Run the app in dev mode (or emulator for mobile), seed realistic data (fixtures, not lorem).
2. Open it with a browser tool (Playwright if available). Screenshots go to files, never raw into the conversation.
3. Dynamic app? Wait for the network to settle before judging — a
   screenshot taken mid-load reads as broken UI that isn't. Inspect
   the rendered state first (reconnaissance-then-action), then act.
4. **GPU-dependent pages** (WebGL/WebGPU canvas, three.js): a blank or
   black canvas plus console errors like "WebGL context creation failed"
   means the *environment* can't render it — headless browsers have no
   GPU. Verify what actually rendered (canvas pixel check, app shell
   present) before judging the site; then relaunch headed:
   `chromium.launch({ channel: 'chrome', headless: false })` — or
   firefox/webkit headed, whatever is installed. On a displayless server
   there is no headed option: say so instead of faking a walkthrough.
   A blank screenshot is an environment limitation, not a site bug —
   switch environments before concluding anything.

## The pass — as a user, not as a developer

1. **Primary flow end to end**: do the thing the feature is for, by clicking only what a user would see. No dev shortcuts.
2. **States**: empty (first run), loading (slow network), error (bad input, offline), success. Each gets looked at, not assumed.
3. **Forms**: submit invalid → are messages human and next to the field? Submit valid → where does the user land?
4. **Viewport**: narrow window / mobile width — does layout survive, or does content clip/overlap?
5. **Keyboard**: tab through the flow — is focus visible and order sane?

## Readability checklist (fail-fast order)

- **Contrast first**: no dark-on-dark or light-on-light. This is the most common LLM-introduced UI failure.
- **Both themes**: verify light AND dark mode (plus any other themes the app ships) — passing in one mode says nothing about the other; broken dark mode is the second most common LLM UI failure.
- Truncation and overflow: long names, long errors, long numbers.
- Font sizes and spacing consistent with the rest of the app.
- Icons/buttons labeled — color alone never carries meaning.

## Design quality (after readability, before shipping)

- Spacing and alignment consistent: same gaps for the same relationships, elements line up on a grid, no orphans floating at edges.
- Typography hierarchy: one clear heading size scale, body text comfortably sized, no more than 2–3 font sizes per view.
- Interactive states exist and are visible: hover, focus, active, disabled.
- Empty and partial states look designed, not broken (placeholder text, skeleton or illustration, a next action).
- The view passes the squint test: blur your eyes — does the structure still read as organized?

## Performance pass (when the app is running)

After the visual pass, a Lighthouse-style check fits the dev session
(the app is already up): Core Web Vitals, render-blocking resources,
broken a11y labels. Chrome DevTools MCP or `npx lighthouse <url> --
view` — findings ranked, fixes suggested, same evidence rules.

## Report

- What was opened, what was clicked, what was seen — with the screenshot file path(s) as evidence.
- No browser tool available? State it: "visual verification not possible here — please check X on your screen." Never claim "looks good" unseen.
