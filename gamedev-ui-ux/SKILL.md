---
name: gamedev-ui-ux
description: "Use when designing or fixing Roblox in-game UI and UX: HUD, menus, inventory and shop screens, touch/gamepad/keyboard controls, camera, accessibility, playtest tasks. Not for web UI (claude-skills)."
---

# Roblox in-game UI and UX

Players read a HUD in the middle of a fight, on a phone, with thumbs covering part of the screen. Design for that: few things on screen, clear priority, every input supported, and evidence from real players before calling it good.

## Non-negotiables

1. **Design from the player's task.** Start from what the player must do under pressure ("equip the sword while fleeing"), not from a layout idea.
2. **Every supported input works.** Touch, mouse and keyboard, and gamepad if the game targets console. Nothing important is reachable only by hover or only by a key.
3. **Do not cover what matters.** Keep UI clear of the player's character, threats, the joystick and jump areas on touch devices, and the platform's own buttons. Check the current safe-area options of `ScreenGui` in the [engine reference](https://create.roblox.com/docs/reference/engine) before relying on them.
4. **States, not just screens.** Each screen has loading, empty, error, disabled and success states, and a way back.
5. **Readable and adjustable.** Text that stays legible on a small phone, meaning carried by more than colour, options to reduce motion and shake, captions or visual cues for important sounds.
6. **Player text is filtered** before others see it (`gamedev-security`).
7. **No claims without people.** Usability, clarity and "feels good" come from observed playtests, not from an AI review.

## Procedure

1. Gather the audience, devices, genre and the five most important player tasks. Look at how three to five comparable games solve the same tasks, and note patterns and trade-offs without copying their art.
2. Map the flow ([references/01-hud-and-input.md](references/01-hud-and-input.md)): first load, HUD, inventory, shop, settings, pause, tutorial, and the error and empty states of each.
3. Wireframe at real scale over gameplay screenshots on the smallest target screen. Decide what is always visible, what is contextual and what lives in menus.
4. Define a small design system: spacing, type scale, colour roles, icon style, motion rules with a reduced-motion setting.
5. Build in `StarterGui` with layout objects that adapt to screen size, and wire input through `ContextActionService` or `UserInputService` so each action has touch, keyboard and gamepad bindings where targeted.
6. Capture the UI in Studio on several device sizes with realistic game state, then run task-based playtests ([references/02-usability-and-accessibility.md](references/02-usability-and-accessibility.md)).

## Delivery gate

Before delivering anything from this skill, run [the rules](references/RULES.md) and report one line per applicable Hard Gate rule, plus each Purpose-Gate rule used: the rule ID, PASS, FAIL or NOT_RUN, and the concrete evidence (file and line, test output, capture). Write NOT_RUN where proof needs an approved runtime test or a human. A FAIL means do not deliver: fix it and run the gate again. Another workflow's summary never replaces this report.

## Audit mode

When asked to review existing work, change nothing. Write numbered findings to `gamedev-audit/audit-NNN-YYYY-MM-DD.md` in the game project, with numbers rising across audits. Each finding has a rule ID, a location, a one-line reason and a priority from the rule's tier (Hard Gate HIGH, Purpose-Gate MEDIUM, Quality Lock LOW). Fix only the numbers the owner approves, then write a follow-up report.

## Reference guide

| Task | Load |
|---|---|
| HUD hierarchy, screen flows, input mapping, camera comfort | [references/01-hud-and-input.md](references/01-hud-and-input.md) |
| Playtest protocol, metrics, accessibility checks | [references/02-usability-and-accessibility.md](references/02-usability-and-accessibility.md) |
| Tiered rules for the delivery gate and audits | [references/RULES.md](references/RULES.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Graded scenarios | [evaluations.md](evaluations.md) |
