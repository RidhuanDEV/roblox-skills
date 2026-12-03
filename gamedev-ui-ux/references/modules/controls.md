# Controls (`gamedev-controls`)

> Maturity: reviewed · Parent: `gamedev-ui-ux` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the control scheme: the action list, bindings per device (touch, keyboard and mouse, gamepad), the choice of input API, device detection and hot-switching, glyph swapping, rebinding, stuck-input prevention, and touch thumb zones.

Does not own: timing windows, input buffering, coyote time and response curves (`gamedev-game-feel`), camera behaviour and sensitivity curves (`gamedev-camera`), screen layout (`gamedev-ui`), prompt flows (`gamedev-interaction-designer`), server validation of actions (`gamedev-security`). This module is the single place for glyph-swapping rules; other modules link here.

## Inputs required

- Target devices from G0. Console support decides whether every menu needs gamepad navigation.
- The action list from `gamedev-designer`: each action, its frequency, whether it is held, and whether it must be usable while moving.
- Existing input code (search for `ContextActionService`, `UserInputService`, `InputContext`) and who owns it (`gamedev-luau`).
- Whether players may rebind, and which actions are fixed.

## Decision framework

**Which API (none is declared preferred by Roblox; B5-UX-13):**

| Option | Strengths | Weaknesses | Choose when |
|---|---|---|---|
| Input Action System (`InputContext`, `InputAction`, `InputBinding`) | Edit-time bindings; per-action gamepad, keyboard/mouse and touch bindings; context priority and `Enabled` switching (B5-UX-10, B5-UX-11) | No documented rebinding API (B5-UX-12); newer; `InputActionLabel` is beta | New projects with clear action contexts (on foot, vehicle, menu) |
| `ContextActionService` | Contextual bind/unbind; built-in touch button; priority stack; Sink/Pass (B5-UX-06, B5-UX-07) | Default touch buttons need styling; unbind behaviour on held input undocumented (B5-UX-09) | Tool-based or contextual actions in existing projects |
| `UserInputService` events | Raw access, device info, `PreferredInput` | You build priority, touch buttons and context handling yourself | Device detection, custom gestures, camera input |

Rule: pick one binding system per project for gameplay actions; use `UserInputService` for detection regardless. Record the decision and the rejected option.

**Device detection:** use `UserInputService.PreferredInput` (Touch, Gamepad, KeyboardAndMouse) and react when it changes (B5-UX-01, B5-UX-03, B5-UX-29). `GetLastInputType` and `LastInputTypeChanged` exist (B5-UX-02) for finer cases. Do not infer "phone" from `TouchEnabled` (B5-UX-04): touch laptops and tablets with keyboards exist.

**Action map template (fill per project):**

| Action | Touch | Keyboard/mouse | Gamepad (B5-UX-14 conventions) | Hold? | Rebindable |
|---|---|---|---|---|---|
| Move | Default thumbstick | WASD | Left stick | — | No (platform) |
| Jump | Default jump button | Space | ButtonA | — | No |
| Primary action | Button right of jump | Left click | ButtonR2 | Optional | Yes |
| Interact | Tap prompt | E | The prompt's `GamepadKeyCode` (project choice; the default is not in an F2 row) | Per prompt | Yes |
| Inventory | HUD button | Tab / I | ButtonY | No | Yes |
| Back / close | Close button | Esc | ButtonB | No | No |

Conventions from Roblox (official guidance, B5-UX-14): A accepts and jumps, B cancels, left stick moves, right stick camera, triggers primary, shoulders/X/Y secondary.

**Input ownership:**

| Concern | Rule | Source |
|---|---|---|
| Menus versus gameplay | Switch whole contexts instead of guarding every handler with "is a menu open" checks. Gameplay context at a lower priority; the menu context above it sinks its keys and is enabled only while the menu is open, so menu keys never reach jump or attack. Priority and sinking live on the context (B5-UX-11). Contexts of equal priority have no documented order, so never share a key between them | IN-qa-uiux-sec-2-057 |
| Pause and input locks | Keep a set of named lock requests (menu, cutscene, tutorial) and lock while any is held, instead of one boolean the first closer clears. On load or rejoin rebuild locks from persisted facts; never restore a stuck lock | IN-eng-1-125 |
| Movement states | One owner per movement state. A dash or knockback takes control for its duration through one mechanism, then hands back; layering state changes from two systems makes them fight over the character | IN-design-1-057 |
| Press edges | Derive an action's press from all its bindings together: holding a second bound key does not retrigger it | IN-peripheral-1-083 |

**Rebinding spec (when in scope; no engine rebinding API is documented, B5-UX-12):**

- Persist only the player's overrides on top of shipped defaults; offer reset per binding and reset all (IN-peripheral-2-041).
- Capture: Escape (or ButtonB) cancels; mouse movement and other noisy inputs are ignored while capturing; the press that opened the prompt is ignored; each key of a composite (each WASD key) is rebound separately.
- Re-enable input contexts on the captured key's release, not its press, or the same press fires the new binding (IN-qa-uiux-sec-2-061).
- Detect conflicts and offer swap or cancel; refuse platform-reserved keys; keep one unbindable way back to pause (IN-eng-1-011). Avoid chords and function keys as defaults (laptops remap them); support WASD and arrows.
- Binding audit before release: list every action missing a binding on a targeted device, and keys shared by two actions in one context (allow-list pairs never active together).

**Virtual stick and aim on touch (craft heuristic):**

- A custom stick uses a floating origin where the thumb lands and a radial dead zone on the vector length, rescaled from the dead-zone edge; per-axis dead zones carve a square hole and snap diagonals (IN-eng-1-014). A starting stick dead zone near 0.15 (IN-qa-uiux-sec-1-095), tuned in playtest.
- Touch combat aim assist: a soft-lock cone of about 30-45 degrees with modest reach magnetism; a written auto-target priority (nearest in cone, then lowest health fraction, then last attacked; bosses tap-selectable); aimed skills drag to aim and drag back onto the button to cancel (IN-eng-1-058). Starting values only; tune with players.

**Thumb zones (craft heuristic; Roblox gives no sizes, B5-UX-27):** in landscape, bottom-left belongs to movement, bottom-right to jump and the primary action; place up to three frequent actions in an arc around the jump button (B5-UX-22); rare actions go top corners; destructive actions never in the thumb arc.

## Workflow

1. **Action list.** Output: action map table above, every action with a binding per targeted device.
2. **API decision.** Output: decision record with rejected option.
3. **Context map.** Which actions exist on foot, in vehicles, in menus, in dialogue; which contexts block others. Output: context table with priorities.
4. **Touch layout.** Place buttons over a gameplay screenshot on the smallest phone. Output: annotated screenshot with zones.
5. **Glyph set.** Icons for each action per device, sized from the icon rows of the [HUD token sheet](../../templates/hud-token-sheet.md). Output: glyph table; every label, prompt and tooltip uses it (B5-UX-26).
6. **Hot-switch test.** Switch device mid-play and mid-hold; record the input map and focus order in each [screen spec](../../templates/screen-spec.md). Output: test log.
7. **Stuck-input test.** Run the scenarios below. Output: test log.
8. **Rebinding (if in scope).** Output: settings screen spec with conflict handling and reset to defaults.

### Buffered intents and contexts

- Give every buffered intent (jump, attack, interact) an expiry window and clear it when the moment passes; an unconsumed one-shot request can fire later at a surprising moment. Use held state for sustained actions (IN-peripheral-2-029).
- Switch whole input contexts (gameplay, menu) instead of guarding each handler with an is-menu-open check. Opening a menu disables the gameplay context and closing it restores it. Which API carries the context is the decision record's choice (IN-peripheral-2-040).

## Roblox implementation

- `ContextActionService:BindAction(name, fn, createTouchButton, ...inputs)`: the third argument creates an on-screen touch button; `GetButton` yields and returns nothing on non-touch devices; `SetTitle`, `SetImage`, `SetPosition` customise it (B5-UX-06, B5-UX-08).
- The most recently bound action handles input first unless `BindActionAtPriority` sets an order; returning nil sinks, `Enum.ContextActionResult.Pass` forwards (B5-UX-07). A menu that binds Back must sink it; a HUD hint must pass.
- Input Action System: give each `InputAction` a gamepad, keyboard/mouse and touch binding; touch binds through a `GuiButton` in the binding's `UIButton`; switch contexts with `Enabled`; a context sinks its keys at its priority (B5-UX-10, B5-UX-11).
- `GamepadConnected` / `GamepadDisconnected` signal controller changes; haptics use `HapticEffect` (B5-UX-15).
- `UserInputService.ModalEnabled` is deprecated (B5-UX-05): do not use it to hide touch controls.
- The Input Action System draws no touch buttons of its own: build a `GuiButton` (heuristic size from `hit.min`, near and clear of jump, B5-UX-22) and point the touch binding's `UIButton` at it (B5-UX-11), showing it only while `PreferredInput` is Touch and re-checking on change (B5-UX-01, B5-UX-29; IN-design-4-057). A button that is also bound as an input-action touch binding was reported firing its own click one press late; handle the action, not the click (IN-qa-uiux-sec-2-058).
- Gamepad selection: set an initial `GuiService.SelectedObject` only after the target has rendered and only while `PreferredInput` is Gamepad; re-check when it changes and never force a selection on a touch-first screen (B5-UX-01, B5-UX-16 qualified; IN-qa-uiux-sec-1-014). A menu that opens with nothing selected is a FAIL for gamepad players.
- Honour the "already processed by the game" flag on input events so actions do not fire while the player types in chat or clicks UI (IN-qa-uiux-sec-1-095). The parameter is not in an F2 row: confirm it on the `UserInputService` reference. The reserved-key list is also unverified; test candidate keys in a published place.
- Bind per-character input on the spawn event, not once at startup, or it can die after respawn (IN-peripheral-2-055); the Player character events are not in an F2 row, so confirm them before citing.
- Haptics go through `HapticEffect` (B5-UX-15); `HapticService` is deprecated (B6-UX-16). Timing rules live in `gamedev-game-feel`.
- Test with the Device Simulator and Controller Emulator (B5-UX-37).

### Prompt hints

Under the Input Action System, drive the hint from `InputAction.PreferredBinding` so it refreshes when the player changes device, and show a binding's display name when no image exists (B9-07; IN-design-5-050).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- ContextActionService calls the next most recent handler when one returns Pass (B10-091; IN-peripheral-2-021).
- The Input Action Manager is a matrix tool to design and audit input (B10-097; IN-qa-uiux-sec-1-096).

## Worked example

**Simulator: auto-collect tool plus sell, phone landscape, keyboard, gamepad.** Illustrative design; not built or run.

- Actions: Collect (hold), Sell (prompt at counter), Shop (HUD), Rebirth (menu only).
- API: `ContextActionService` already used by the project's tools, so kept; Input Action System rejected to avoid two binding systems.
- Collect: touch button 15% left of jump, keyboard left mouse, gamepad R2; bound on tool equip, unbound on unequip.
- `PreferredInput` changes from Touch to Gamepad when the player pairs a controller: the game hides its custom touch buttons (this is game code, not documented engine behaviour), glyphs switch from "Tap" to the R2 icon within one frame of the change event, HUD layout does not move.
- Stuck test: hold R2 to collect, open the shop with Y (menu context sinks R2). On close, collecting does not resume until R2 is pressed again.
- Result: Studio emulator pass is NOT_RUN until executed; real-phone thumb reach is not measured until a playtest.

## Edge cases and failure handling

- **Device switch mid-hold:** treat the old device's hold as released; require a fresh press.
- **Focus lost / menu opened mid-hold:** release all held actions when a menu context takes input or the window loses focus; do not rely on receiving an "end" event (B5-UX-09 is undocumented).
- **Death or respawn mid-hold:** clear held state on character removal.
- **Unbind while held:** reset the action's state yourself after `UnbindAction`.
- **Gamepad disconnect:** pause or show a prompt; fall back to the remaining device.
- **Gamepad focus trap:** a menu with no selectable route to Close. Every menu reachable by gamepad needs Back (ButtonB) to close (B5-UX-14); navigation details in `gamedev-ui` and `gamedev-accessibility`.
- **Small phone:** too many buttons around jump. Cap at three; move the rest to a radial or menu.
- **Keyboard conflicts:** custom keys colliding with platform shortcuts; test in a published place on desktop.
- **Input buffering:** whether a press just before a window counts is a game-feel decision; hand to `gamedev-game-feel` with the action list.
- **Menu closes while touch controls were hidden:** restore them on every close path, including death and disconnect (IN-qa-uiux-sec-2-058).
- **Rotation or input switch:** ability buttons placed once at startup drift off the jump button; re-place them when the viewport size or `PreferredInput` changes (IN-qa-uiux-sec-2-058).
- **Closing press leaks into gameplay:** clear held and armed state at focus change, disconnect and scene boundaries (IN-peripheral-1-083).
- **Device switch removes the only hint:** input hints follow `PreferredInput`, but never remove the only explanation of an action mid-switch. The Controller Emulator proves mapping and navigation, not TV legibility; check readability separately at console distance (IN-qa-uiux-sec-1-016).
- **Non-QWERTY keyboards:** whether keyboard bindings follow physical key position or the layout's letter is not covered by any F2 row (IN-eng-1-012). Test WASD on an AZERTY layout before shipping keyboard defaults; until then, offer arrows as well.

## Anti-patterns

- **Keyboard-only actions.** Touch and gamepad players cannot progress. Instead bind every action per targeted device.
- **Device detection from screen size or `TouchEnabled`.** Misclassifies hybrids. Instead use `PreferredInput` and react to changes.
- **Glyphs fixed to one device.** "Press E" on a phone. Instead a glyph table driven by the current input.
- **Custom buttons over the thumbstick or jump.** Blocks movement. Instead arc around jump.
- **Hold state in a boolean that only an end event clears.** Stuck sprint. Instead clear on menu, death, focus loss and device switch.
- **Two binding systems for the same action.** Double fire. Instead one system per action.
- **One "paused" boolean shared by several systems.** The first closer unpauses everything. Instead named lock requests.
- **Is-menu-open checks in every handler.** One missed check and the menu key jumps. Instead context switching with sinking.
- **Hard-coded key images in prompts.** Wrong after a rebind or device switch. Instead look up the current binding through the glyph table.

## Handoffs

- `gamedev-game-feel`: action list with timing-sensitive actions; receives buffer and coyote windows.
- `gamedev-camera`: right-stick and mouse-look ownership; receives sensitivity ranges.
- `gamedev-ui`: touch zones and glyph sizes; receives layouts.
- `gamedev-interaction-designer`: prompt keys; receives flows to walk per input.
- `gamedev-accessibility`: action map for remapping and hold alternatives.
- `gamedev-luau`: binding decision and context map for implementation.
- `gamedev-testing`: stuck-input and hot-switch scripts.

## Acceptance criteria

- Every action in scope has a binding for every targeted device; none is reachable only by hover or a single device.
- Device hot-switch updates glyphs and on-screen controls with no layout jump.
- No held action stays active after menu open, death, focus loss, device switch or unbind.
- No custom touch control overlaps the default thumbstick or jump on the smallest target phone.
- Back closes every menu on gamepad.
- Binding audit shows no action without a binding on a targeted device and no unintended shared key within a context.
- Every gamepad-reachable menu opens with a valid selection when `PreferredInput` is Gamepad.
- With rebinding in scope: conflicts offer swap or cancel, a reset exists, and pause stays reachable.

## Evidence required

- **Static:** action map, API decision record, context table, glyph table.
- **Runtime:** emulator logs for hot-switch and stuck-input scripts. NOT_RUN until executed.
- **Human:** thumb reach and mis-tap counts on a real phone; gamepad navigation on a console or controller. NOT_RUN until produced.

## Sources

- B5-UX-01, B5-UX-02, B5-UX-03, B5-UX-04, B5-UX-29: PreferredInput, last-input members, TouchEnabled limits.
- B5-UX-05: ModalEnabled deprecated.
- B5-UX-06, B5-UX-07, B5-UX-08, B5-UX-09: ContextActionService touch button, priority, sink/pass, GetButton; unbind behaviour undocumented.
- B5-UX-10, B5-UX-11, B5-UX-12, B5-UX-13: Input Action System; no rebinding API; no stated preference.
- B5-UX-14, B5-UX-15: gamepad conventions, connection events, haptics.
- B5-UX-22, B5-UX-26, B5-UX-27: thumb reach near jump; glyphs match input; no size rule.
- B5-UX-37: Device Simulator and Controller Emulator.
- X-UX-01: remappable controls and large, spaced virtual controls (Basic).
- X-UX-02: input guidance.
- B6-UX-16: HapticService deprecated.
- Upstream insights (paraphrased, adapt-with-attribution): IN-qa-uiux-sec-2-057, IN-qa-uiux-sec-2-058, IN-qa-uiux-sec-2-061, IN-design-4-057 (upstream L, MIT); IN-eng-1-125 (upstream K, MIT); IN-design-1-057, IN-eng-1-011, IN-eng-1-012, IN-eng-1-014, IN-peripheral-1-083, IN-peripheral-2-041, IN-peripheral-2-055, IN-qa-uiux-sec-1-014, IN-qa-uiux-sec-1-016 (upstream A, Apache-2.0); IN-eng-1-058 (upstream B, MIT); IN-qa-uiux-sec-1-095 (upstream E, MIT).
- Upstream insights (paraphrased; attribution in `docs/sources/insights` of the package repository and THIRD_PARTY_NOTICES): IN-peripheral-2-029, IN-peripheral-2-040.
- B9-07: raw-page checks of 3 December 2026. IN-design-5-050 (upstream leads).
- B10-091, B10-097: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-peripheral-2-021, IN-qa-uiux-sec-1-096 (upstream leads).
