# Visual & UX pass — deep reference

Load when: a change touches UI, or a completion claim covers anything a user sees.

## Setup

1. Run the app in dev mode (or emulator for mobile), seed realistic data (fixtures, not lorem).
2. Open it with a browser tool (Playwright if available). Screenshots go to files, never raw into the conversation.

## The pass — as a user, not as a developer

1. **Primary flow end to end**: do the thing the feature is for, by clicking only what a user would see. No dev shortcuts.
2. **States**: empty (first run), loading (slow network), error (bad input, offline), success. Each gets looked at, not assumed.
3. **Forms**: submit invalid → are messages human and next to the field? Submit valid → where does the user land?
4. **Viewport**: narrow window / mobile width — does layout survive, or does content clip/overlap?
5. **Keyboard**: tab through the flow — is focus visible and order sane?

## Readability checklist (fail-fast order)

- **Contrast first**: no dark-on-dark or light-on-light. This is the most common LLM-introduced UI failure.
- Truncation and overflow: long names, long errors, long numbers.
- Font sizes and spacing consistent with the rest of the app.
- Icons/buttons labeled — color alone never carries meaning.

## Report

- What was opened, what was clicked, what was seen — with the screenshot file path(s) as evidence.
- No browser tool available? State it: "visual verification not possible here — please check X on your screen." Never claim "looks good" unseen.
