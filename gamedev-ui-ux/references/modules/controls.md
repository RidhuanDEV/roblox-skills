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

## Roblox implementation

- `ContextActionService:BindAction(name, fn, createTouchButton, ...inputs)`: the third argument creates an on-screen touch button; `GetButton` yields and returns nothing on non-touch devices; `SetTitle`, `SetImage`, `SetPosition` customise it (B5-UX-06, B5-UX-08).
- The most recently bound action handles input first unless `BindActionAtPriority` sets an order; returning nil sinks, `Enum.ContextActionResult.Pass` forwards (B5-UX-07). A menu that binds Back must sink it; a HUD hint must pass.
- Input Action System: give each `InputAction` a gamepad, keyboard/mouse and touch binding; touch binds through a `GuiButton` in the binding's `UIButton`; switch contexts with `Enabled`; a context sinks its keys at its priority (B5-UX-10, B5-UX-11).
- `GamepadConnected` / `GamepadDisconnected` signal controller changes; haptics use `HapticEffect` (B5-UX-15).
- `UserInputService.ModalEnabled` is deprecated (B5-UX-05): do not use it to hide touch controls.
- Test with the Device Simulator and Controller Emulator (B5-UX-37).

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

## Anti-patterns

- **Keyboard-only actions.** Touch and gamepad players cannot progress. Instead bind every action per targeted device.
- **Device detection from screen size or `TouchEnabled`.** Misclassifies hybrids. Instead use `PreferredInput` and react to changes.
- **Glyphs fixed to one device.** "Press E" on a phone. Instead a glyph table driven by the current input.
- **Custom buttons over the thumbstick or jump.** Blocks movement. Instead arc around jump.
- **Hold state in a boolean that only an end event clears.** Stuck sprint. Instead clear on menu, death, focus loss and device switch.
- **Two binding systems for the same action.** Double fire. Instead one system per action.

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
