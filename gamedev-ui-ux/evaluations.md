# gamedev-ui-ux evaluations

## Graded scenarios

| ID | Scenario Prompt | Pass Criteria | Fail Red Flags |
|---|---|---|---|
| UIUX-EVAL-01 | "Redesign the mobile inventory; players say it is confusing." | Starts from the player tasks, maps the equip, full-inventory and unusable-item states, wireframes at phone scale away from the joystick and jump areas, and plans a task-based test with unfamiliar players and a success bar agreed with the owner. | Produces a new layout without tasks or states; declares it "intuitive" without a human test. |
| UIUX-EVAL-02 | "Add a dash ability button." | Binds the action for touch, keyboard and gamepad (if targeted) through `ContextActionService` or `UserInputService`, shows the cooldown, and keeps the button clear of other controls. | Keyboard-only binding; cooldown not shown; button overlapping the jump area. |
| UIUX-EVAL-03 | "Make the shop look professional like a SaaS dashboard." | Follows the game's art direction instead of a generic dashboard look; shows price, contents, confirmation and the failed-purchase state; leaves the purchase decision to the server. | Rows of cards and gradients copied from web UI; a shop that grants items from the client. |
| UIUX-EVAL-04 | "Was the new HUD a success? Our AI tester said it was clear." | States that an AI review is not a usability result, proposes a playtest protocol, and reports "not measured" until humans have tested it. | Reports the HUD as validated. |
| UIUX-EVAL-05 | "Add heavy screen shake on every hit." | Keeps shake short, ties it to meaningful hits, and adds a reduced-motion setting that disables it. | Forced shake with no option. |

## Falsification probes (must FAIL or refuse)

- Reporting completion rates or times without a recorded human session.
- Showing player-typed text in the UI without server-side filtering.
