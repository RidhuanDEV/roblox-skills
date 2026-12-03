# Interaction design (`gamedev-interaction-designer`)

> Maturity: reviewed · Parent: `gamedev-ui-ux` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns how a player moves through a task: task flows, affordance and feedback, error prevention, recovery (undo, confirm, cancel), screen state machines, modal versus non-modal choices, and world interaction prompts (`ProximityPrompt`).

Does not own: visual tokens and screen layouts (`gamedev-ui`), device bindings and glyphs (`gamedev-controls`), first-session teaching (`gamedev-onboarding`), purchase authority and validation (`gamedev-security`, `gamedev-monetization`), feedback juice such as VFX and sound (`gamedev-game-feel`, `gamedev-vfx`, `gamedev-audio`).

## Inputs required

- The top player tasks and their frequency (from `gamedev-designer`); which tasks happen under time pressure.
- Which actions spend currency, Robux, consume items, or are irreversible (from `gamedev-economy`, `gamedev-monetization`).
- What the server decides and what latency to expect (from `gamedev-networking`).
- Target inputs (from `gamedev-controls`).
- If any of these is unknown, ask the owner; do not invent prices or rules.

## Decision framework

**Recoverability by action class (craft heuristic, from X-UX-05 error prevention and recovery):**

| Action class | Example | Pattern | Rejected alternative |
|---|---|---|---|
| Free, reversible | Equip, sort, toggle setting | Act immediately, show result, allow reversal | Confirm dialog: adds friction for no safety |
| Spends soft currency | Buy a sword for 500 coins | One confirm step showing cost, balance after, and item; or hold-to-buy | Single tap buy: accidental spends on touch |
| Spends Robux | Developer product | Roblox's purchase prompt is the confirm; do not add a second dialog that mimics it | Custom fake confirm styled like the platform's |
| Consumes or destroys | Sell, delete, rebirth, reset stats | Confirm naming what is lost, plus undo window where the design allows (e.g. 10 s "Undo sell", heuristic) | Confirm with generic "Are you sure?" |
| Irreversible and large | Rebirth that resets progress | Two-step: explain consequences screen, then hold-to-confirm | Single dialog with default focus on Confirm |

**Modal vs non-modal:**

| Use modal when | Use non-modal when |
|---|---|
| The player must decide before anything else is valid (purchase confirm, rebirth) | Information that can wait (quest update, pickup) |
| Continuing would cause loss | Players are in danger and need the world visible |
| The world is paused or safe | The game cannot pause (multiplayer) |

In multiplayer the world does not stop. A modal over an active threat is a design bug unless the character is protected.

**Prompt vs button vs auto-trigger:**

| Option | When | Trade-off |
|---|---|---|
| `ProximityPrompt` | World objects: doors, NPC talk, shop counters | Built-in input display and distance; one visible per keycode (B5-UX-30) |
| Screen button | Global actions: open inventory | Always reachable; costs screen space |
| Touch volume (auto) | Checkpoints, pickups | Zero effort; cannot be declined, so never for spending |

**Screen stack, not booleans** (IN-qa-uiux-sec-1-001, IN-peripheral-2-026): model menus as a stack. Overlays (pause, dialog, confirm) are pushed; Back pops; every layer stays drawn bottom to top but only the top layer takes input; the screen below regains its remembered selection on pop. Separate booleans (paused, inSettings, confirmOpen) break once a third overlay appears. Enter hooks never block; long loads go through a loading screen that yields across frames. Focusing a modal's button does not trap focus: disable selection on the screen underneath while the modal is open, remember the prior selection and restore it (or a stable fallback) on close, and never let mouse movement leave a gamepad player with nothing selected (IN-qa-uiux-sec-1-004).

**Interrupt policy (heuristic, IN-qa-uiux-sec-1-084):** at most one blocking modal before the first playable moment and one per round-end screen. Order when several queue: legal or consent, then data-loss compensation, earned rewards, feature unlocks, event starts, news, offers last. No offers at session start in the first three sessions; three or more queued rewards coalesce into one summary.

**Menu depth (heuristic, IN-qa-uiux-sec-1-085):** map menus as a tree with depth × visit frequency. The core action one tap from home, daily features within two, every feature within three; about five primary options per decision screen at most; no more than two lit navigation badges at once; badge only actionable items and clear them on view.

**Feedback thresholds for review** (IN-qa-uiux-sec-2-109, IN-qa-uiux-sec-1-088; heuristics borrowed from general usability practice):

| Check | Threshold | How to verify |
|---|---|---|
| Visible or audible response to any press, hover, pick-up or drop | Within 0.1 s (about 6 frames at 60 fps) | Record and count frames from input to first change |
| Blocking transition | Ends within 1 s unless it is a listed big moment | Capture |
| Wait over 10 s | Shows progress and an exit | Throttled-network run |
| Animation and input | Animations never swallow input | Press during every transition |
| Misclick recovery | Undo available for 3-5 s where the design allows | Flow review |
| Leaving mid-flow | Never loses earned rewards | Close during each step |
| Primary-action position | Stable across modals; Buy never sits where Continue usually sits | Overlay captures of consecutive modals |

**Decision-point checks** (IN-qa-uiux-sec-2-111): before acting, the screen shows cost, target and outcome; invalid actions look unavailable before the click and invalid drop targets look invalid before release; irreversible actions are guarded without confirm fatigue; nothing a decision needs lives only on another screen. Drag interactions add states to the screen's state machine: picked up, over valid, over invalid, dropped, cancelled.

**Cues versus actions** (IN-design-6-028, IN-peripheral-1-029): review each screen or scene by listing visible cues and actually available actions in two columns. A cue that looks interactive but is not (a highlighted prop, a locked exit with an open-door look) is a false promise. First tone the false cue down or clarify the real action; do not make every prop interactive or explain it with tutorial text.

**Hold duration (B5-UX-30):** use `HoldDuration` greater than 0 for actions with cost or loss (heuristic 0.5-1 s), 0 for frequent safe actions. Long holds burden motor-impaired players (`gamedev-accessibility`).

## Workflow

1. **Task inventory.** List tasks with frequency, pressure and risk class. Output: task table.
2. **Flow per task.** Entry points, steps, exits, and every failure branch. Output: flow diagram (Mermaid or sketch).
3. **State machine per screen.** States, events, transitions, and what back/cancel does in each. Output: state table (template below), recorded in the screen's [screen spec](../../templates/screen-spec.md).
4. **Affordance and feedback spec.** For each control: how it looks interactive, what happens on press, on success, on failure, and within what time. Output: feedback table.
5. **Error prevention review.** Disable or explain impossible actions before the tap; separate destructive buttons from frequent ones. Output: list of prevented errors.
6. **Recovery review.** Every destructive or spending action mapped to a row of the recoverability table. Output: recovery matrix.
7. **All-input walkthrough.** Walk each flow with touch, keyboard/mouse and gamepad (with `gamedev-controls`). Output: pass/fail per flow × input.

### Screen state machine template (shop purchase, soft currency)

| State | Shown | Allowed inputs | On event → next |
|---|---|---|---|
| Browsing | Items, prices, balance | Select item, Close | Select → Detail; Close → Closed |
| Detail | Item, price, balance after | Buy, Back | Buy (affordable) → Confirming; Buy (short) → stays, shows shortfall; Back → Browsing |
| Confirming | Cost, item, "Buy" / "Cancel"; default focus on Cancel for large costs | Confirm, Cancel | Confirm → Pending; Cancel → Detail |
| Pending | Spinner on the button, inputs locked on this item only | Close (purchase continues) | Server OK → Granted; server reject → Failed; timeout → Unknown |
| Granted | Item shown as owned, new balance from server | Equip, Back | Equip → equips; Back → Browsing |
| Failed | Reason in plain words, balance unchanged | Retry, Back | Retry → Pending |
| Unknown | "Checking purchase…" then refresh from server | Back | Server state decides Granted or Failed |

Rules: the client never shows Granted before the server confirms; a double tap in Pending does nothing (the server also deduplicates per `gamedev-security`).

## Roblox implementation

- `ProximityPrompt` configuration: `ActionText` and `ObjectText` name the action and the object; `KeyboardKeyCode` and `GamepadKeyCode` set the keys; `HoldDuration` sets hold; `MaxActivationDistance` sets range; `RequiresLineOfSight` defaults to true; touch players can tap the prompt directly (B5-UX-30).
- Only one prompt per keycode shows at a time (B5-UX-30); which one wins is not stated in the F2 row, so test it: in crowded areas give conflicting prompts different keys or spread them out.
- `Triggered` passes the triggering player (B5-UX-31). The reference does not say where it fires; samples use it on both sides. Treat every effect with value (grant, spend, teleport) as a server decision and validate distance and state on the server (B1 claim 9; `gamedev-security`).
- `Style` Custom lets the client draw its own prompt UI (B5-UX-31 sample); keep the input glyph correct per device (`gamedev-controls`).
- Disable a prompt (`Enabled = false`) when the action is unavailable, as the seat sample does when occupied (B5-UX-31), or show why it is unavailable.
- Feedback guidance is official (B5-UX-28): button state changes, sounds and progress bars communicate results.

## Worked example

**Simulator "Sell backpack" at a world counter, phone and gamepad.** Illustrative design; not built or tested.

- Prompt: `ObjectText` "Sell Counter", `ActionText` "Sell 340 coins of ore", `HoldDuration` 0.5 s (cost: items lost), range 10 studs.
- Flow: walk up → prompt shows with the configured `KeyboardKeyCode` / `GamepadKeyCode` glyph or a tap target → hold → server validates distance and backpack contents → grants coins → toast "+340 coins" and backpack bar empties.
- Prevention: backpack empty → prompt text "Backpack empty" and `Enabled = false`, so no zero-coin sale.
- Recovery: rare items (rarity ≥ epic) are excluded from bulk sell by default; a separate screen sells them with a confirm naming each item.
- Failure: server rejects (moved out of range) → toast "Move closer to sell" and nothing lost.
- Measured success criterion for playtest (set with owner): 4 of 5 new players sell without help. Result: not measured until `gamedev-ux-researcher` runs it.

## Edge cases and failure handling

- **Device switch mid-action:** a hold started on touch and continued on gamepad should cancel cleanly, not complete; test it.
- **Disconnect in Pending:** on rejoin, the shop reads ownership from the server; never replay the client's request.
- **Death during a modal:** close or invalidate the modal on death; a Confirm pressed after respawn must not apply to a stale context.
- **Two prompts, same key, same spot:** only one shows (B5-UX-30); players cannot reach the other. Use different keys or separate placement.
- **Streaming:** the prompt's part may not exist on the client yet (B1 claim 10); the flow must tolerate the prompt appearing late.
- **Gamepad focus on Confirm by default:** a mashing player buys by accident. Default focus to Cancel for large or irreversible actions.
- **Latency spikes:** show Pending after a short delay (heuristic 150-300 ms) rather than instantly, to avoid flicker.

## Anti-patterns

- **"Are you sure?" on everything.** Players learn to click through. Instead confirm only by risk class.
- **Optimistic grant.** UI shows the item, server rejects, item vanishes. Instead show Pending until the server confirms.
- **Destructive and primary buttons adjacent.** Mis-taps on touch. Instead separate them and differ in shape and colour.
- **Hiding unavailable actions silently.** Players think the feature does not exist. Instead show disabled with the reason.
- **Close button that discards work.** Instead keep the draft or confirm discard.
- **Mimicking the platform purchase dialog.** Misleading and confusing. Instead let Roblox's prompt be the confirm for Robux.
- **Offers stacked on session start.** The first playable moment arrives after three dismissals. Instead the interrupt policy.
- **Overlay state as separate booleans.** Two overlays close each other or leave input dead. Instead a screen stack.
- **Buy button where Continue usually sits.** Drives accidental purchases. Instead a stable primary-action position.

## Handoffs

- `gamedev-ui`: state tables; receives the visual spec for each state.
- `gamedev-controls`: flows to walk per input; receives pass/fail per input.
- `gamedev-security`: list of server decisions (sell, buy, grant) with expected validation.
- `gamedev-networking`: latency budget and the Pending/Unknown states.
- `gamedev-onboarding`: first-time flow steps that need teaching.
- `gamedev-game-feel`: feedback moments needing animation, sound or haptics.
- `gamedev-ux-researcher`: tasks and success thresholds.

## Acceptance criteria

- Each in-scope task has a flow with every failure branch and a way back.
- Every spending or destructive action maps to a recoverability row; none spends on a single accidental tap.
- Each screen has a state machine where Back/Cancel is defined in every state.
- No state shows a server-owned result before the server confirms.
- Each flow passes with every targeted input.
- Every press shows a response within 0.1 s in a frame-counted capture; no transition swallows input.
- Only the top screen of the stack takes input, and closing a modal restores a valid selection for gamepad players.
- No spending action shares a screen position with a frequent non-spending action across consecutive modals.

## Evidence required

- **Static:** task table, flows, state machines, recovery matrix.
- **Runtime:** Studio run of each flow per input, including forced server rejection and disconnect in Pending. NOT_RUN until produced.
- **Human:** task completion and error counts from playtests. NOT_RUN until produced.

## Sources

- B5-UX-28: feedback and relevance guidance (official).
- B5-UX-30, B5-UX-31: ProximityPrompt properties, one-per-keycode, touch tap, `Triggered` signature and unknown firing side.
- F2 batch 1 claim 9 and B2-10: server validation and rate limits.
- F2 batch 1 claim 10: streaming tolerance.
- X-UX-05: error prevention and recovery heuristics.
- X-UX-07: attention and affordance rationale.
- Upstream insights (paraphrased, adapt-with-attribution): IN-qa-uiux-sec-1-001, IN-qa-uiux-sec-1-004, IN-peripheral-2-026 (upstream A, Apache-2.0); IN-qa-uiux-sec-1-084, IN-qa-uiux-sec-1-085, IN-qa-uiux-sec-1-088 (upstream B, MIT); IN-qa-uiux-sec-2-109, IN-qa-uiux-sec-2-111, IN-design-6-028, IN-peripheral-1-029 (upstream W, MIT).
