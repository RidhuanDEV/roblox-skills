# Accessibility (`gamedev-accessibility`)

> Maturity: reviewed · Parent: `gamedev-ui-ux` · Phases: R1-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the game's accessibility scope and checklist: what is supported, at which guideline level, how each item is checked, and what is documented as unsupported. Covers text size and contrast, colour independence, subtitles and visual sound cues, motion, input reachability, timing, and cognitive load. Extends the release minimum in [../02-usability-and-accessibility.md](../02-usability-and-accessibility.md) without repeating it.

Does not own: the fixes themselves (token changes in `gamedev-ui`, bindings in `gamedev-controls`, camera comfort in `gamedev-camera`, audio mixing in `gamedev-audio`, difficulty in `gamedev-balancing`), playtest execution (`gamedev-ux-researcher`). This module decides pass/fail and records evidence.

## Inputs required

- Target devices and audience age (from G0). Younger players raise reading-level and cognitive-load priority.
- Genre and core challenge: which parts are the intended challenge (precise jumps) and which are incidental barriers (tiny menu text).
- Current settings menu and token sheet.
- Owner's target level (for example "all Basic items plus selected Intermediate"). If missing, propose Basic as the floor and ask.

## Decision framework

**Scope by guideline level (X-UX-01 levels are about reach versus cost, not legal duty):**

| Level | Default stance | Rationale |
|---|---|---|
| Basic | Required for release unless documented as not applicable | Wide reach, low cost |
| Intermediate | Choose per game with the owner | Higher cost; strong value for core genre needs |
| Advanced | Only with a specific player need or owner request | High cost |

Neither guideline set is a compliance certificate (X-UX-01, X-UX-02). Never write "fully accessible".

**Intended challenge vs barrier:** if an obby is about timing jumps, timing is the challenge; offer alternatives (checkpoints, skip after repeated failure) rather than removing it. Menu timing, reading speed and tiny targets are never the challenge.

### Checklist (fill Status per project: PASS / FAIL / N/A / NOT_RUN)

| # | Item | Level (X-UX-01) | Check method | Owner of fix |
|---|---|---|---|---|
| A1 | Default text readable on the smallest supported screen | Basic | Screenshot at arm's length on smallest phone; no text below token minimum, never below MinTextSize 9 (B5-UX-23) | `gamedev-ui` |
| A2 | Text contrast against its panel ≥ 4.5:1 body, ≥ 3:1 large text and UI parts (X-UX-03 used as reference) | Reference (X-UX-03) | Contrast tool on captures over bright and dark scenes | `gamedev-ui` |
| A3 | No essential information by colour alone | Basic | Greyscale capture: every state still distinguishable | `gamedev-ui` |
| A4 | Subtitles for all important speech (Basic); visual cues for important sounds (project rule) | Basic / project rule | List of sound cues with their visual counterpart | `gamedev-audio`, `gamedev-ui` |
| A5 | Separate volume for music, effects, voice | Project rule | Settings check; `SoundGroup` volumes (B3-15) | `gamedev-audio` |
| A6 | Controls remappable or alternatives provided | Basic | Action map shows rebinding or documented limit (B5-UX-12: no documented engine rebinding API) | `gamedev-controls` |
| A7 | Interactive elements large and well spaced on touch | Basic | Mis-tap counts in playtest; token `hit.min` (heuristic, B5-UX-27) | `gamedev-ui` |
| A8 | Every action reachable with each supported input | Basic | Flow × input matrix | `gamedev-controls` |
| A9 | No flicker or repetitive patterns; shake and flashes optional | Basic | Effect list review; reduced-motion run; no more than three flashes in any one-second period (X-FE-10, web standard used by analogy) | `gamedev-game-feel` |
| A10 | Respects Roblox Reduce Motion and an in-game setting | Project rule | Toggle `GuiService.ReducedMotionEnabled` (B3-16) and in-game setting | `gamedev-camera`, `gamedev-game-feel` |
| A11 | Camera/controller movement mismatch avoidable | Intermediate | Camera comfort table | `gamedev-camera` |
| A12 | Simple, clear language; icons labelled on first use | Basic | Reading review of all strings | `gamedev-ui`, `gamedev-narrative` |
| A13 | No time limits on reading; menus have no precise timing | Project rule | Flow review | `gamedev-interaction-designer` |
| A14 | Precise timing not essential, or alternatives offered | Advanced | Design review of core challenge | `gamedev-designer` |
| A15 | Difficulty choice or assist options | Basic | Design review | `gamedev-balancing` |
| A16 | Hold actions have alternatives or adjustable duration | Project rule | Prompt list (B5-UX-30 HoldDuration) | `gamedev-interaction-designer` |
| A17 | Platform text preferences respected where used | Project rule | `GuiService.PreferredTextSize` / `PreferredTransparency` exist (B5-UX-18, behaviour unverified) | `gamedev-ui` |
| A18 | Gamepad focus visible and never trapped | Project rule | Navigate every menu by gamepad; focus ring ≥ 3:1 (B5-UX-16, B5-UX-17) | `gamedev-ui`, `gamedev-controls` |
| A19 | Localized text fits | Project rule | Elongate run (B5-UX-38) | `gamedev-ui` |
| A20 | Camera shake as an intensity level (0-100 %) plus separate reduce-flashing and reduce-camera-motion toggles; shake defaults to 0 when reduced motion is on | Project rule | Settings review; capture at 0 % and with reduced motion (IN-feel-1-012, IN-qa-uiux-sec-2-066) | `gamedev-camera`, `gamedev-game-feel` |
| A21 | No essential action needs simultaneous inputs or rapid mashing; a sequential, hold or toggle alternative exists | Project rule | Action map review (IN-eng-1-013, IN-peripheral-1-085) | `gamedev-controls` |
| A22 | Subtitles meet the spec below; gameplay sound captions on their own toggle | Project rule | Capture of the longest line on the smallest phone (IN-qa-uiux-sec-1-019, IN-qa-uiux-sec-2-013) | `gamedev-ui`, `gamedev-audio` |
| A23 | Settings controls are stepped (two buttons or left/right under gamepad selection), not drag-only sliders | Project rule | Navigate settings with gamepad and with one finger (IN-qa-uiux-sec-2-066) | `gamedev-ui` |
| A24 | Key accessibility settings reachable on first launch and from pause, and the switch for an assist is usable without that assist | Project rule | First-launch and pause flow review (IN-qa-uiux-sec-2-015) | `gamedev-interaction-designer` |

Levels for A1, A3, A4 (subtitles), A6, A7, A9, A11, A12, A14 and A15 follow guideline titles checked on X-UX-01 on 2026-12-01. Items marked "project rule" or "reference" are this package's defaults; check X-UX-01 and X-UX-02 for a matching guideline before citing a level.

### Access options versus challenge options

| Kind | Changes | Examples | Rule |
|---|---|---|---|
| Access option | How the player gets into the loop; the challenge stays | Remap, text size, subtitles, flash and shake toggles, hold-instead-of-mash | Never locked behind a difficulty, never shaming, never locks rewards |
| Challenge option | The game itself | Slower enemies, longer timers, extra checkpoints, skips | Needs an explicit design decision with the owner; lives in the accessibility menu with a visible reminder while active, so a player who chose a hard mode is not confused by an assist left on (IN-design-3-073, IN-qa-uiux-sec-2-011) |

Fix defaults before adding options: most players never open settings. Presets (vision, hearing, motor, cognitive) may set several options at once but leave every option individually editable (IN-qa-uiux-sec-1-021).

### Colour vision (order of work)

1. Accessible defaults: shape, icon or text with every colour; semantic colour roles in the token sheet; avoid red versus green as a default pair (IN-qa-uiux-sec-1-020, IN-qa-uiux-sec-2-016).
2. Colour-blind modes as a remap of semantic tokens (ally, enemy, danger, rarity), checked on the worst gameplay frames: no two semantic states may merge.
3. A full-screen filter only as a fallback for player-customised content too large to re-author; it changes all art and cannot split states sharing a hue. Tune it with colour-blind testers asked neutral questions.

### Contrast check in code

`Color3:GetContrastRatio` and `Color3:GetContrastingColor` exist (B6-UX-13, qualified: signatures only, the WCAG basis is reported upstream, not stated by Roblox). Use them in a token unit test and to pick label colour over player-chosen colours: keep the brand text colour when the ratio is at least 4.5 against its background, otherwise fall back to the contrasting colour. Compare against thresholds, never exact values, because results are floats (IN-eng-2-076, IN-design-5-024, IN-qa-uiux-sec-2-005). A contrast pass in code does not replace a capture over bright and dark scenes (A2).

### Subtitle spec (heuristic defaults, A22)

At most two lines of about 38 Latin characters on phone portrait, broken at sense boundaries; reading speed at most about 17 characters per second; each event on screen 1-7 s; background box near 60 % opacity and adjustable; speaker named in text (never colour alone) when off-screen; a consistent position clear of the HUD; important sounds as bracketed descriptions on a separate toggle; every line covered including the intro; a prompt to enable subtitles before the first spoken line (IN-qa-uiux-sec-1-019, IN-qa-uiux-sec-2-013).

### Text on TV

When console or TV is a target, use the Xbox guideline text floor as an external reference: upstream reports about 26 px at 1080p for TV against 18 px for PC, and scaling to 200 % without clipping (IN-qa-uiux-sec-1-003; check X-UX-02 before citing the numbers). Roblox publishes no floor (B5-UX-27).

### Preference resolution

Resolve each preference in this order: the in-game setting, then the platform preference (`GuiService.ReducedMotionEnabled`, B3-16), treating unknown as off. Re-read on change. Tests pin values in a way that stops the refresh (IN-peripheral-2-073). How the player's text-size preference interacts with `TextScaled` and size constraints is reported upstream but not verified (IN-qa-uiux-sec-2-064); A17 stays "behaviour unverified".

### Code-review red flags that block later assists (IN-qa-uiux-sec-2-012)

- Timing windows, damage and enemy speeds as scattered literals, so no global scale is possible.
- Speed tied to frame rate.
- Camera shake not multiplied by one global intensity.
- Prompts as fixed images instead of looked up from the current binding.
- Assist state stored where neither the UI nor the save can read it.
- Slow motion implemented by freezing UI and input rather than as a simulation time scale (IN-peripheral-1-085).

Flash safety depends on brightness, contrast and the area flashing, not frequency alone (IN-peripheral-1-085); the three-flash threshold (X-FE-10) is the floor, not the whole check.

## Workflow

1. **Scope.** Agree target level and supported devices with the owner at R1. Output: scope statement.
2. **Checklist.** Copy the table into the [accessibility checklist template](../../templates/accessibility-checklist.md), mark N/A with a reason. Output: project checklist.
3. **Static review at R3.** Tokens, sound-cue list, action map, effect list. Output: checklist with static statuses.
4. **Runtime review at R5.** Device Simulator captures, greyscale captures, reduced-motion run, gamepad navigation run. Then four barrier passes: play muted end to end, in greyscale, one-handed, and with a doubled timing window; log the exact moment each barrier blocks progress (IN-qa-uiux-sec-1-023). Complete one full playthrough on each advertised input device (IN-peripheral-1-085). Cognitive check: after a simulated long absence, a returning player identifies the next step within about 10 seconds, tutorials replay after completion, and every voice feature has a non-voice path such as quick chat or a ping (IN-qa-uiux-sec-1-024). Output: evidence paths per item and a barrier log.
5. **Human check at R6.** Include tasks touching A1, A4, A7, A8 in playtests (`gamedev-ux-researcher`); recruit players with relevant needs only with consent and the owner's process. Simulation finds visual and timing barriers, not fatigue or assistive-technology conflicts, so plan at least one session with disabled players per milestone where the owner's process allows it (IN-qa-uiux-sec-1-023). Record per session which options each player used and which barrier remained, not only whether a feature exists (IN-qa-uiux-sec-2-015). Output: findings.
6. **Statement.** Write the supported and unsupported list for the game page or settings. Output: accessibility statement.
7. **Regression at each update (R8).** Re-run failed or changed items. Output: updated checklist.

## Roblox implementation

- Text bounds: `UITextSizeConstraint` with MinTextSize no lower than 9 (B5-UX-23); official guidance asks for fonts readable on mobile and not thin or decorative (B5-UX-26).
- Reduced motion: read `GuiService.ReducedMotionEnabled` and respond to changes (B3-16).
- Volume groups: `SoundGroup.Volume` as a multiplier for music and effects groups (B3-15).
- Gamepad selection members exist (`GuiService.SelectedObject`, `GuiObject.Selectable`, `NextSelection*`) but their behaviour is not described on the reference pages (B5-UX-16, B5-UX-17); verify focus order with the Controller Emulator (B5-UX-37).
- Input coverage: Input Action System guidance is to bind gamepad, keyboard/mouse and touch per action (B5-UX-10).
- Localization length: Elongate and Pseudolocalize (B5-UX-38).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- StyleQuery conditions include preferred text size and preferred input (B10-027; IN-design-5-051, IN-qa-uiux-sec-2-010).

## Worked example

**Tycoon game, ages 9-15, phone and desktop, no console.** Illustrative scope and fixes; no capture or session has been run.

- Scope: all Basic items; Intermediate A11 included; Advanced excluded. Gamepad documented as unsupported.
- A3 fail: "affordable" upgrade buttons were green vs grey only. Fix: add price shortfall text and a lock icon. Greyscale recapture: NOT_RUN.
- A4: cash-register "ka-ching" signals income; added a "+$120" floating text. Static review only.
- A9: rebirth flash was 4 rapid white flashes; replaced with one fade, removed under reduced motion.
- A16: collect-cash prompt had 1.0 s hold on every collection (hundreds per session); changed to 0 s since nothing is lost.
- Statement published in settings: "Supported: text scale, reduced motion, separate volumes, colour-independent states. Not supported: gamepad, screen readers, rebinding."
- A1 and A7 human results NOT_RUN until the R6 playtest.

## Edge cases and failure handling

- **Busy backgrounds:** contrast passes on a dark sky but fails over a white build; capture both.
- **Notch and small phone:** captions moved under the cutout; check safe insets (`gamedev-ui`).
- **Many overlapping sound cues:** visual cues must queue and stay distinguishable.
- **Device switch:** focus visuals must appear when the player switches to gamepad mid-menu.
- **Late-loading images:** icons that carry meaning need a text fallback while loading.
- **Translations:** shorter languages can make labels ambiguous; longer ones overflow.
- **Players are children:** avoid recording health or disability data; ask only what the task needs.

## Anti-patterns

- **"Accessible" claim without a scope.** Misleading. Instead publish supported and unsupported lists.
- **Accessibility pass at the end.** Fixes become rewrites. Instead static review at R3.
- **Removing the challenge instead of offering options.** Changes the game for everyone. Instead assists and skips.
- **Settings hidden behind a long menu path.** Players who need them cannot reach them. Instead show key settings on first launch or in pause.
- **Relying only on the Roblox Reduce Motion flag.** Some players will not know it. Instead also offer an in-game toggle.
- **AI review as accessibility evidence.** It is a static check only. Instead record human results separately.
- **A full-screen colour filter as the colour-blind solution.** Recolours all art and cannot split states sharing a hue. Instead remap semantic tokens.
- **Assists that lock rewards or carry shaming labels.** Players avoid what they need. Instead neutral names, full rewards.
- **Drag-only sliders in settings.** Need a mouse or a precise finger. Instead stepped controls.

## Handoffs

- `gamedev-ui`: A1-A3, A7, A12, A17-A19 failures with captures.
- `gamedev-controls`: A6, A8, A18 failures.
- `gamedev-camera` and `gamedev-game-feel`: A9-A11 effect and motion failures.
- `gamedev-audio`: A4, A5.
- `gamedev-balancing` and `gamedev-designer`: A14, A15.
- `gamedev-ux-researcher`: tasks touching A1, A4, A7, A8 and the consent constraints.
- `gamedev-release-governance`: accessibility statement and open blockers for G4/G6.

## Acceptance criteria

- Every Basic item is PASS or N/A with a reason before G4.
- No critical blocker (a supported player cannot complete a core task) remains in supported scope.
- No effect exceeds three flashes in any one-second period; a failure blocks release regardless of other scores.
- The accessibility statement lists unsupported devices and features.
- Each PASS cites a static, runtime or human evidence path.

## Evidence required

- **Static:** scoped checklist, token sheet review, sound-cue list, action map, effect list.
- **Runtime:** captures (device, greyscale, Elongate), reduced-motion run, gamepad navigation run. NOT_RUN until produced.
- **Human:** playtest results for readability, reach and cue noticing. NOT_RUN; usability for players with disabilities is "not measured" unless such players took part.

## Sources

- B3-15: SoundGroup volume.
- B3-16: GuiService.ReducedMotionEnabled.
- B5-UX-10: bind each action per input type.
- B5-UX-12: no documented rebinding API.
- B5-UX-16, B5-UX-17, B5-UX-18: selection and preference members exist; behaviour unverified.
- B5-UX-23, B5-UX-26, B5-UX-27: text size bounds, readable fonts, no touch-target rule.
- B5-UX-30: prompt HoldDuration.
- B5-UX-37, B5-UX-38: emulators and Elongate.
- X-UX-01: guideline levels and item titles (Basic/Intermediate/Advanced).
- X-UX-02: XAG as best practice, not compliance.
- X-UX-03: contrast ratios as reference.
- X-FE-10: WCAG three-flashes threshold, applied to games by analogy.
- B6-UX-13: `Color3` contrast methods exist (qualified).
- Upstream insights (paraphrased, adapt-with-attribution): IN-design-3-073, IN-qa-uiux-sec-2-011, IN-qa-uiux-sec-2-012, IN-qa-uiux-sec-2-013, IN-qa-uiux-sec-2-015, IN-qa-uiux-sec-2-016 (upstream K, MIT); IN-qa-uiux-sec-1-019, IN-qa-uiux-sec-1-020, IN-qa-uiux-sec-1-021, IN-qa-uiux-sec-1-023, IN-qa-uiux-sec-1-024, IN-peripheral-2-073 (upstream B, MIT); IN-feel-1-012, IN-eng-1-013, IN-peripheral-1-085, IN-qa-uiux-sec-1-003 (upstream A, Apache-2.0); IN-qa-uiux-sec-2-066, IN-qa-uiux-sec-2-064 (upstream L, MIT); IN-eng-2-076, IN-design-5-024 (upstream M, MIT); IN-qa-uiux-sec-2-005 (upstream E, MIT).
- B10-027: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-5-051, IN-qa-uiux-sec-2-010 (upstream leads).
