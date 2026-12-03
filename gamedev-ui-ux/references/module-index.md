# gamedev-ui-ux module index

Load **only** the module for the task at hand. Each module follows the competency module contract:
purpose and boundary, decision framework, workflow, Roblox implementation, examples, edge cases,
anti-patterns, handoffs, acceptance criteria, evidence and sources.

| Competency | Module | Maturity | Phases | Load when |
|---|---|---|---|---|
| `gamedev-ui` | [ui](modules/ui.md) | reviewed | R2-R6 | HUD, menus, screens, design tokens, adaptive layout · *HUD, UI game, menu* |
| `gamedev-ux-researcher` | [ux-researcher](modules/ux-researcher.md) | reviewed | R1-R8 | playtest protocol, observation, task metrics · *playtest, uji pemain, riset UX* |
| `gamedev-interaction-designer` | [interaction-designer](modules/interaction-designer.md) | reviewed | R2-R6 | task flows, feedback, confirm and undo, prompts · *alur interaksi, konfirmasi* |
| `gamedev-accessibility` | [accessibility](modules/accessibility.md) | reviewed | R1-R8 | readability, colour, subtitles, motion, input reach · *aksesibilitas* |
| `gamedev-camera` | [camera](modules/camera.md) | reviewed | R2-R6 | camera modes, collision, comfort, reduced motion · *kamera, sudut pandang* |
| `gamedev-controls` | [controls](modules/controls.md) | reviewed | R2-R6 | input mapping, touch/gamepad/keyboard, rebinding · *kontrol, input, gamepad, touch* |

Maturity: `draft` = written to the contract, not yet independently reviewed; `reviewed` = independent review passed;
`verified-artifact` = the module's runtime or human evidence was actually produced.
