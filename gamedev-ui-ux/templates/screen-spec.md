# Screen spec: <screen name>

Owner competency: `gamedev-ui` (layout), `gamedev-interaction-designer` (flow and states), `gamedev-controls` (input map) · Version: <n> · Date: <YYYY-MM-DD>

## 1. Purpose

| Field | Value |
|---|---|
| Player task this screen serves | <goal-phrased, e.g. "buy a better pickaxe"> |
| Frequency and pressure | <how often; can the player be attacked while it is open?> |
| Modal or non-modal | <choice and reason; multiplayer worlds do not pause> |
| Server-owned results shown here | <balance, ownership, grants; shown only after server confirmation> |
| Tokens used | Link to the project's HUD token sheet version <n> |

## 2. Entry and exit

| Entry point | Input that opens it | Pre-conditions |
|---|---|---|
| | | |

| Exit | Input (touch / KBM / gamepad) | What happens to unsaved choices |
|---|---|---|
| Close / Back | <button> / Esc / ButtonB (B5-UX-14) | |
| Death or respawn while open | — | Screen closes or invalidates; a later Confirm must not apply to a stale context |
| Disconnect | — | On rejoin, state is read from the server |

## 3. Layout per device class

Attach a wireframe over a real gameplay capture at real scale for each class in scope. Safe-area members exist but their semantics need a Device Simulator check (B5-UX-19).

| Device class | In scope? | `ScreenInsets` setting used | Clear of: thumbstick, jump, top bar, cutout? | Layout notes | Capture path |
|---|---|---|---|---|---|
| Phone portrait | | | | | |
| Phone landscape (cutout left and right) | | | | | |
| Tablet | | | | | |
| Desktop | | | | | |
| Console / TV (edge crop) | | | | | |

## 4. States

Every state needs a visual and a capture. "Not applicable" needs a reason.

| State | What is shown | Allowed inputs | Next state on event | Capture path |
|---|---|---|---|---|
| Default | | | | |
| Loading | Placeholders, never zeros | | | |
| Empty | What to do next, with a route | | | |
| Error | Plain reason, retry, nothing lost unless the server confirms | | | |
| Disabled | Why it is unavailable, and how to unlock | | | |
| Success | Result from the server | | | |
| Pending (if a server call is made) | Spinner on the control; double press does nothing | | | |

## 5. Input map and focus order

| Control | Touch | Keyboard / mouse | Gamepad | Hover state (mouse) | Pressed | Focused | Disabled (with reason) | Locked / loading / badge (if used) |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

Stack position: <base / overlay / modal>. Only the top screen takes input; the screen below restores its selection on close. Primary-action position matches the previous modal in the flow: <yes / no>.

Gamepad focus order (selection members exist but behaviour must be verified in the Controller Emulator, B5-UX-16, B5-UX-17, B5-UX-37):

| Order | Control | Up | Down | Left | Right | Default focus? |
|---|---|---|---|---|---|---|
| 1 | | | | | | Cancel for large or irreversible actions |

Hot-switch check: switch touch → gamepad → keyboard while the screen is open. Glyphs update, layout does not jump, no held input stays active. Result: <PASS / FAIL / NOT_RUN>

## 6. Localization expansion check

| String key | Source text | Longest translation or Elongate factor | Fits without truncating numbers? | `AutoLocalize` off? (names, brand words, B5-UX-40) |
|---|---|---|---|---|
| | | | | |

Run Pseudolocalize and Elongate in the Player Emulator (B5-UX-38). Elongate affects only text that goes through the translation system. No UI text inside images (B5-UX-39).

## 7. Acceptance

- [ ] Every in-scope device class has a capture with no overlap of default touch controls, top bar or cutout.
- [ ] Every state above has a capture or a reason for N/A.
- [ ] Every control has default, hover (mouse), pressed, focused and disabled visuals.
- [ ] The task completes with each targeted input, and Back closes the screen on gamepad.
- [ ] No server-owned result appears before confirmation.
- [ ] Elongate run: no clipped label, no truncated number.
- [ ] Human task result from `gamedev-ux-researcher`: <n/N unaided, or NOT_RUN>.
