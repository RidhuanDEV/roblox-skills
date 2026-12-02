# gamedev-ui-ux rules

The modules hold the knowledge; these rules turn it into checks that run before delivery and during audits. The structure follows the package's rules contract and the owner's antislop pattern, adapted to in-game Roblox UI: a HUD read mid-fight on a phone, menus driven by touch, mouse and gamepad, and a camera the player did not ask to lose.

## Tiers

| Tier | Meaning | Audit priority |
|---|---|---|
| Hard Gate | Absolute. A FAIL blocks delivery whatever the reason: a supported player blocked on a critical flow, accidental spending, a photosensitivity risk, a privacy failure with players, or a claim made without evidence | HIGH |
| Purpose-Gate | The technique is allowed only with a written reason tied to the brief, recorded where the decision is made (screen spec, comfort table, interrupt policy) | MEDIUM |
| Quality Lock | Consistency and craft floor: states, tokens, glyphs, recorded checks | LOW |

**Delivery:** the SKILL.md delivery gate lists PASS/FAIL for every applicable Hard Gate and every Purpose-Gate used. Runtime and human checks are NOT_RUN until they have been done; NOT_RUN is not PASS. **Audits:** findings cite the rule ID; the tier sets the priority.

Evidence kinds in **Check**: *static* (spec, table, code review), *runtime* (Studio capture, emulator log, scripted test), *human* (observed players).

## Hard Gate

### GD-UX-R01 — Every critical action reachable on every supported input
- **Tier:** Hard Gate
- **Rule:** Bind every action on a critical flow (move, core verb, buy, equip, close, settings) for each input the brief targets, with no action reachable only by hover, only by one key, or only through a device the player may not have.
- **Why:** A touch or gamepad player who cannot reach an action cannot progress, and the build ships broken for that whole audience.
- **Check:** Static: action map with a binding per targeted device and the binding audit (no gaps). Runtime: flow × input walkthrough in the Device Simulator and Controller Emulator. Human: one full playthrough per advertised input.
- **Source:** [controls](modules/controls.md) · B5-UX-10, B5-UX-11, B5-UX-14 · X-UX-01 · IN-design-4-057, IN-eng-1-011, IN-peripheral-1-085

### GD-UX-R02 — Critical information never by colour alone
- **Tier:** Hard Gate
- **Rule:** Give every state that a decision depends on (danger, affordable, rarity, team, ready, low health) a second channel: icon, text, shape, fill or position.
- **Why:** Colour-blind players and anyone on a washed-out phone screen misread colour-only states, which costs deaths, wrong purchases and trust.
- **Check:** Runtime: greyscale capture of every screen state and the worst gameplay frame; each state still distinguishable. Static: token sheet lists a non-colour cue per state colour.
- **Source:** [accessibility](modules/accessibility.md) · X-UX-01, X-UX-03 · IN-qa-uiux-sec-1-020, IN-qa-uiux-sec-2-016, IN-peripheral-1-027, IN-qa-uiux-sec-1-044

### GD-UX-R03 — No spending without a deliberate confirmation
- **Tier:** Hard Gate
- **Rule:** Map every action that spends currency, consumes items or is irreversible to a recoverability row, so no single accidental tap spends; let the Roblox purchase prompt be the only confirm for Robux, and never draw a dialog that imitates it.
- **Why:** Accidental spends on touch are the most common shop failure, and a fake platform dialog misleads players, many of them children.
- **Check:** Static: recovery matrix, shop state machine with Cancel as default focus on large costs, primary-action position stable across consecutive modals. Runtime: double-tap and mash tests in Pending.
- **Source:** [interaction-designer](modules/interaction-designer.md) · B5-UX-30 · X-UX-05 · IN-qa-uiux-sec-1-088, IN-qa-uiux-sec-2-111

### GD-UX-R04 — Server-owned results appear only after confirmation
- **Tier:** Hard Gate
- **Rule:** Show grants, balances, ownership and inventory changes only after the server confirms them; until then show a pending state.
- **Why:** An optimistic grant that the server rejects makes items vanish and reads as theft or a bug; a pending double tap can buy twice.
- **Check:** Static: state machine with Pending, Failed and Unknown states. Runtime: forced server rejection and disconnect in Pending.
- **Source:** [interaction-designer](modules/interaction-designer.md) · F2 batch 1 claim 9, B2-10 · IN-peripheral-1-084

### GD-UX-R05 — Reduced motion honoured
- **Tier:** Hard Gate
- **Rule:** Read `GuiService.ReducedMotionEnabled` and an in-game setting, respond when either changes, and replace UI motion, camera shake, FOV pulses and camera blends with static or instant versions that carry the same information.
- **Why:** Motion causes discomfort and nausea for some players; a setting the game ignores leaves them unable to play.
- **Check:** Static: every motion row in the timing sheet and comfort table has a reduced-motion version. Runtime: capture with the platform flag on, with the in-game toggle on, and toggled mid-session; shake intensity 0 gives zero camera offset.
- **Source:** [accessibility](modules/accessibility.md), [camera](modules/camera.md) · B3-16 · X-UX-01, X-FE-10 · IN-feel-1-012, IN-qa-uiux-sec-1-010, IN-peripheral-2-073

### GD-UX-R06 — No flashing above three per second
- **Tier:** Hard Gate
- **Rule:** Never let any UI or screen effect flash more than three times in any one-second period, and treat large bright areas as riskier than small ones.
- **Why:** Flashing can trigger seizures in photosensitive players; no design reason outweighs it.
- **Check:** Runtime: frame-stepped capture of every flash, pulse and blink; count transitions per second and note the screen area. Static: effect list review.
- **Source:** [accessibility](modules/accessibility.md) · X-FE-10 · IN-peripheral-1-085

### GD-UX-R07 — Every screen has a way back on every input
- **Tier:** Hard Gate
- **Rule:** Give every menu and modal a close path for each targeted input (close button, Escape, ButtonB), never trap gamepad focus, and never open a gamepad-reachable menu with nothing selected.
- **Why:** A modal with no exit on one input type is a soft lock; the player has to leave the game.
- **Check:** Runtime: Controller Emulator navigation of every menu, including opening each with `PreferredInput` Gamepad and switching device while it is open. Static: focus-order table per screen spec.
- **Source:** [controls](modules/controls.md), [interaction-designer](modules/interaction-designer.md) · B5-UX-14, B5-UX-16, B5-UX-17 · IN-qa-uiux-sec-1-004, IN-qa-uiux-sec-1-014, IN-qa-uiux-sec-2-060

### GD-UX-R08 — Critical text readable on the smallest supported device
- **Tier:** Hard Gate
- **Rule:** Keep critical HUD and flow text at or above its token minimum, never below MinTextSize 9, at or above 4.5:1 against its panel, and unclipped at Elongate on the smallest supported device.
- **Why:** If the player cannot read health, price or the next step on their phone, the flow is blocked for them.
- **Check:** Runtime: Device Simulator capture on the smallest profile, over the brightest and darkest scene, and an Elongate run. Static: token sheet with measured contrast.
- **Source:** [ui](modules/ui.md), [accessibility](modules/accessibility.md) · B5-UX-23, B5-UX-26, B5-UX-38 · X-UX-03 · IN-qa-uiux-sec-1-078

### GD-UX-R09 — No usability claim without human evidence
- **Tier:** Hard Gate
- **Rule:** Never state that a screen is clear, usable, accessible or "feels good" unless observed players produced that result; label agent, expert and mock reviews as such and keep them out of human counts.
- **Why:** An AI or developer review cannot see what new players miss; a fabricated result sends broken flows to release.
- **Check:** Static: every claim in the report carries an evidence label (Observed, Reported, Inferred, AI review, Not measured) and n/N. Human: session notes exist for any Observed claim.
- **Source:** [ux-researcher](modules/ux-researcher.md) · B3-17 · X-UX-10 · IN-qa-uiux-sec-2-110, IN-qa-uiux-sec-2-112

### GD-UX-R10 — Players in studies are protected
- **Tier:** Hard Gate
- **Rule:** Run playtests only under the owner's recruitment and consent process (guardian consent for minors), store participant codes only, and keep recordings and health or disability information out of the repo.
- **Why:** Many Roblox players are children; identifying data or unconsented media in a repository is a child-safety and privacy failure.
- **Check:** Static: study plan shows the consent process; repo search finds no names, usernames, user IDs or media from sessions.
- **Source:** [ux-researcher](modules/ux-researcher.md) · B5-UX-42, B2-13

## Purpose-Gate

### GD-UX-R11 — Extra always-visible HUD elements need a decision
- **Tier:** Purpose-Gate
- **Rule:** Add an always-visible HUD element beyond the first three only with a written reason naming the in-session decision it serves, and keep the combat HUD within the agreed count.
- **Why:** Every persistent element competes with threats and the character for a phone screen; unused elements bury tier-1 state.
- **Check:** Static: HUD decision inventory row per element with decision, read frequency and misread cost. Runtime: HUD composite check over environment shots.
- **Source:** [ui](modules/ui.md) · B5-UX-28 · IN-qa-uiux-sec-1-044, IN-design-4-012, IN-mixed-1-049

### GD-UX-R12 — Custom cameras need a reason and a restore path
- **Tier:** Purpose-Gate
- **Rule:** Replace or override the default camera only with a written reason tied to the genre's need, and record entry, exit and restore behaviour, including death, skip and disconnect.
- **Why:** A custom camera takes control from the player and is the usual source of stuck cameras and motion sickness.
- **Check:** Static: camera state and transition tables with the rejected alternative. Runtime: corridor course and cutscene death/skip/disconnect captures; dt-stepping test for smoothing.
- **Source:** [camera](modules/camera.md) · B5-UX-32, B5-UX-36 · IN-eng-1-001, IN-eng-1-002, IN-eng-1-003

### GD-UX-R13 — Camera shake and FOV kicks need a reason
- **Tier:** Purpose-Gate
- **Rule:** Apply shake or FOV change only for events whose feedback tier calls for it, with the reason written in the comfort table, within the shake limits, and scaled by the player's intensity setting.
- **Why:** Shake on everything hides the important hit and causes discomfort; unscaled shake ignores the players who turned it down.
- **Check:** Static: comfort table row per shaking event with tier and reason. Runtime: capture at 100 %, 0 % and reduced motion.
- **Source:** [camera](modules/camera.md) · B5-FE-31, B3-16 · IN-feel-1-009, IN-feel-1-029, IN-feel-1-044

### GD-UX-R14 — Interruptions follow the interrupt policy
- **Tier:** Purpose-Gate
- **Rule:** Add a blocking modal, offer or notification outside the interrupt policy (one before first play, one per round end, offers last) only with an owner-approved reason.
- **Why:** Stacked modals delay play and push offers onto players who came to play, which reads as pressure.
- **Check:** Static: interrupt policy and the list of modals per flow. Runtime: fresh-account first session capture counting modals before control.
- **Source:** [interaction-designer](modules/interaction-designer.md) · IN-qa-uiux-sec-1-084, IN-qa-uiux-sec-1-045

### GD-UX-R15 — Challenge options are explicit decisions
- **Tier:** Purpose-Gate
- **Rule:** Add an option that changes the challenge (speed, timers, skips) only with a written intent decision, list it in the accessibility menu with a visible reminder while active, and never lock access options behind a difficulty.
- **Why:** Mixing access and challenge options confuses players who chose a hard mode and hides the assists others need.
- **Check:** Static: options list split into access and challenge, each challenge option with its decision record.
- **Source:** [accessibility](modules/accessibility.md) · X-UX-01 · IN-design-3-073, IN-qa-uiux-sec-2-011, IN-qa-uiux-sec-1-021

## Quality Lock

### GD-UX-R16 — Five interactive states on every control
- **Tier:** Quality Lock
- **Rule:** Give every interactive control default, hover (mouse), pressed, focused/selected and disabled visuals, plus locked, loading or badge where used; disabled stays visible with its reason.
- **Why:** Missing states are invented differently by each feature, and an unfocused control is invisible to gamepad players.
- **Check:** Static: component state matrix and screen-spec input map. Runtime: capture of each state, focus ring ≥ 3:1.
- **Source:** [ui](modules/ui.md) · B5-UX-17, B5-UX-28 · X-UX-03 · IN-qa-uiux-sec-1-080

### GD-UX-R17 — Tokens, not raw values
- **Tier:** Quality Lock
- **Rule:** Reference colours, type sizes, spacing, radii and motion through the token sheet, with themes as token modes and a loud fallback for missing tokens.
- **Why:** Raw values drift per widget, break theme swaps and make state colours inconsistent.
- **Check:** Static: search for raw colour literals in UI code; token sheet version referenced by each screen spec. Runtime: capture with one token removed shows the fallback.
- **Source:** [ui](modules/ui.md) · B5-UX-28 · IN-qa-uiux-sec-1-083, IN-qa-uiux-sec-2-009, IN-qa-uiux-sec-2-056

### GD-UX-R18 — Glyphs swap with the active input
- **Tier:** Quality Lock
- **Rule:** Drive every prompt, label and tooltip glyph from the glyph table and `PreferredInput`, updating on change without moving the layout or removing the only explanation of an action.
- **Why:** "Press E" on a phone teaches nothing and reads as an unfinished port.
- **Check:** Runtime: hot-switch test touch → gamepad → keyboard on each screen. Static: no hard-coded key images in prompts.
- **Source:** [controls](modules/controls.md) · B5-UX-01, B5-UX-26, B5-UX-29 · IN-qa-uiux-sec-1-016, IN-qa-uiux-sec-2-012

### GD-UX-R19 — Touch controls stay clear of platform controls
- **Tier:** Quality Lock
- **Rule:** Keep custom buttons near but never over the default thumbstick, jump button, top bar, chat area or cutout, and re-place them on rotation and input change.
- **Why:** A button over jump blocks movement; a button under the notch cannot be pressed.
- **Check:** Runtime: layout check at real viewport sizes on the smallest phone in both orientations.
- **Source:** [controls](modules/controls.md), [ui](modules/ui.md) · B5-UX-19, B5-UX-22 · IN-qa-uiux-sec-2-058, IN-peripheral-2-014

### GD-UX-R20 — Every screen has its full state table
- **Tier:** Quality Lock
- **Rule:** Specify and capture default, loading, empty, error, disabled and success states for every in-scope screen, plus pending where a server call is made.
- **Why:** Zeros while loading look like lost currency; an empty screen with no route looks like a missing feature.
- **Check:** Static: filled screen spec. Runtime: one capture per state per device class.
- **Source:** [ui](modules/ui.md), [interaction-designer](modules/interaction-designer.md) · B5-UX-28 · IN-qa-uiux-sec-1-080

### GD-UX-R21 — Stress and layout checks recorded
- **Tier:** Quality Lock
- **Rule:** Record a stress pass (maximum values, longest names, +40 % strings, enlarged text) and a layout check at real viewport sizes for each screen before review.
- **Why:** Layouts that look right with sample data break with a nine-digit balance or a German label.
- **Check:** Runtime: stress captures and the per-device layout list with PASS/FAIL.
- **Source:** [ui](modules/ui.md) · B5-UX-37, B5-UX-38 · IN-qa-uiux-sec-1-078, IN-peripheral-2-014

### GD-UX-R22 — Looks like this game, not a dashboard
- **Tier:** Quality Lock
- **Rule:** Build screens from the game's shapes, materials and icon language, grouped by player task, with no default grids of identical shadowed cards, sidebars, thin grey type or stock gradients.
- **Why:** Generic tool styling breaks immersion and makes the game indistinguishable from others.
- **Check:** Static: screenshot rubric "Style fit" scored 2 on each screen, with the art direction reference named.
- **Source:** [ui](modules/ui.md) · B5-UX-28 · X-UX-08

### GD-UX-R23 — Motion and smoothing are frame-rate independent
- **Tier:** Quality Lock
- **Rule:** Time UI motion and camera or HUD smoothing in seconds with exponential blends scaled by dt, and cancel the previous tween before starting another on the same property.
- **Why:** Fixed per-frame lerps behave differently at 30 and 144 fps; competing tweens leave panels invisible but still blocking input.
- **Check:** Static: code review for fixed lerp fractions and uncancelled tweens. Runtime: dt-stepping test and fast open-close test.
- **Source:** [camera](modules/camera.md), [ui](modules/ui.md) · B5-FE-30 · IN-eng-1-001, IN-qa-uiux-sec-1-047, IN-qa-uiux-sec-1-010
