# HUD, flows and input

Roblox's own guidance on UI/UX and adaptive design is at [UI/UX design](https://create.roblox.com/docs/production/game-design/ui-ux-design) and [adaptive design](https://create.roblox.com/docs/production/publishing/adaptive-design). Read them for the current platform conventions; this file is the working method.

## HUD hierarchy

| Tier | What | Rule |
|---|---|---|
| Always visible | Health or the core resource, the current objective, ability cooldowns in action games | As few as possible; placed at the edges, away from the centre of action |
| Contextual | Interaction prompts, damage numbers, pickups, timers | Appear when relevant, then leave |
| In menus | Inventory, shop, settings, quests | One tap or key away, with a clear way back |

Make the most important element the largest and highest-contrast one, and give every icon a label or a tooltip the first time it appears. Avoid generic dashboard styling (rows of cards, gradients, unnecessary panels) unless it fits the art direction.

## Flows to map

For each screen, write the entry points, the main task, and the loading, empty, error, disabled and success states:

- First load and spawn: what the player sees in the first ten seconds, and the first action they can take.
- HUD in play.
- Inventory: equip and unequip, a full inventory, an item that cannot be used now.
- Shop: price, what the player gets, confirmation before spending, the result, a failed purchase. The server decides the result (`gamedev-security`).
- Settings: sensitivity, volume, reduced motion, controls.
- Pause, death and respawn, and leaving the game.

## Input

- Bind each action through `ContextActionService` or `UserInputService` with a touch control, a keyboard key and, if targeted, a gamepad button.
- Touch targets are large and spaced; never put two destructive buttons side by side.
- Show the input glyph for the device the player is using.
- Rebinding and sensitivity settings help players with different needs.

## Camera comfort

- Keep the camera from clipping into walls on the critical path, and test tight spaces.
- Screen shake and flashes are short, optional and off when reduced motion is on.
- Do not take camera control away during combat without a clear signal.
